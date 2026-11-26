
import asyncio
from datetime import datetime
from pathlib import Path

from telethon import TelegramClient

from config import (
    BASE_DIR,
    SESSIONS_DIR,
    TELEGRAM_API_ID,
    TELEGRAM_API_HASH,
    MAX_CONCURRENT_TASKS
)

from backend.accounts.manager import account_manager
from backend.database.connection import db


class AccountChecker:

    def __init__(self):
        self.semaphore = asyncio.Semaphore(MAX_CONCURRENT_TASKS)

    def _get_session_path(self, account):
        session_path = account.get("session_path")

        if session_path:
            path = Path(session_path)
            if not path.is_absolute():
                path = BASE_DIR / path
        else:
            path = SESSIONS_DIR / f"account_{account['id']}"

        if path.suffix == ".session":
            path = path.with_suffix("")

        return path

    def _update_account(self, account_id, status, authorized):
        checked_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        db.execute(
            """
            UPDATE accounts
            SET status = ?,
                is_authorized = ?,
                last_check_at = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                status,
                int(authorized),
                checked_at,
                checked_at,
                account_id
            )
        )

    def _save_check(self, account_id, status, details):
        columns = db.fetch_all("PRAGMA table_info(account_checks)")

        if not columns:
            return

        available = {column["name"] for column in columns}

        values = {
            "account_id": account_id,
            "status": status,
            "details": details,
            "message": details,
            "checked_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        fields = [
            name for name in values
            if name in available
        ]

        if not fields:
            return

        placeholders = ", ".join(["?"] * len(fields))
        field_names = ", ".join(fields)
        field_values = [values[name] for name in fields]

        db.execute(
            f"""
            INSERT INTO account_checks ({field_names})
            VALUES ({placeholders})
            """,
            tuple(field_values)
        )

    async def check_account(self, account_id):
        async with self.semaphore:
            account = account_manager.get_account(account_id)

            if not account:
                return {
                    "success": False,
                    "account_id": account_id,
                    "status": "not_found",
                    "message": "Аккаунт не найден"
                }

            session_path = self._get_session_path(account)
            session_file = Path(str(session_path) + ".session")

            if not session_file.exists():
                status = "missing_session"
                message = "Файл сессии не найден"

                self._update_account(account_id, status, False)
                self._save_check(account_id, status, message)

                return {
                    "success": False,
                    "account_id": account_id,
                    "status": status,
                    "message": message
                }

            if not TELEGRAM_API_ID or not TELEGRAM_API_HASH:
                return {
                    "success": False,
                    "account_id": account_id,
                    "status": "configuration_error",
                    "message": "Не настроены Telegram API credentials"
                }

            client = TelegramClient(
                str(session_path),
                int(TELEGRAM_API_ID),
                TELEGRAM_API_HASH,
                flood_sleep_threshold=0
            )

            try:
                await client.connect()

                authorized = await client.is_user_authorized()

                if not authorized:
                    status = "unauthorized"
                    message = "Сессия больше не авторизована"

                    self._update_account(account_id, status, False)
                    self._save_check(account_id, status, message)

                    return {
                        "success": False,
                        "account_id": account_id,
                        "status": status,
                        "message": message
                    }

                profile = await client.get_me()

                status = "active"
                message = "Аккаунт доступен"

                self._update_account(account_id, status, True)
                self._save_check(account_id, status, message)

                return {
                    "success": True,
                    "account_id": account_id,
                    "status": status,
                    "message": message,
                    "profile": {
                        "telegram_id": profile.id,
                        "username": profile.username,
                        "first_name": profile.first_name,
                        "last_name": profile.last_name
                    }
                }

            except Exception as error:
                status = "connection_error"
                message = str(error)

                self._update_account(account_id, status, False)
                self._save_check(account_id, status, message)

                return {
                    "success": False,
                    "account_id": account_id,
                    "status": status,
                    "message": message
                }

            finally:
                if client.is_connected():
                    await client.disconnect()

    async def check_all_accounts(self):
        accounts = account_manager.get_all_accounts()

        if not accounts:
            return []

        tasks = [
            self.check_account(account["id"])
            for account in accounts
        ]

        return await asyncio.gather(*tasks)


account_checker = AccountChecker()
