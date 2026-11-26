
import logging

from telethon.errors import (
    FloodWaitError,
    SessionPasswordNeededError
)

from backend.telegram.client import TelegramAccountClient
from backend.telegram.session_manager import session_manager
from backend.accounts.manager import account_manager


logger = logging.getLogger("TelegramManager.ConnectionManager")


class ConnectionManager:

    def __init__(self):

        self.clients = {}
        self.pending_codes = {}

    async def connect_account(self, account_id):
        """Подключение существующей сессии."""

        if account_id in self.clients:
            return {
                "success": True,
                "message": "Аккаунт уже подключён"
            }

        account = account_manager.get_account(account_id)

        if not account:
            raise ValueError("Аккаунт не найден")

        if not session_manager.session_exists(account_id):
            raise FileNotFoundError("Файл сессии не найден")

        client = TelegramAccountClient(
            account_id,
            account["phone"],
            session_manager.get_session_path(account_id)
        )

        try:
            authorized = await client.connect()

            if not authorized:
                await client.disconnect()

                account_manager.update_account(
                    account_id,
                    {
                        "status": "unauthorized",
                        "is_authorized": False
                    }
                )

                return {
                    "success": False,
                    "message": "Требуется авторизация"
                }

            self.clients[account_id] = client

            profile = await client.get_profile()

            account_manager.update_account(
                account_id,
                {
                    "telegram_id": profile["telegram_id"],
                    "username": profile["username"],
                    "first_name": profile["first_name"],
                    "last_name": profile["last_name"],
                    "status": "online",
                    "is_authorized": True
                }
            )

            logger.info("Подключён аккаунт ID=%s", account_id)

            return {
                "success": True,
                "profile": profile
            }

        except Exception:
            await client.disconnect()
            logger.exception(
                "Ошибка подключения аккаунта ID=%s",
                account_id
            )
            raise

    async def request_code(self, account_id):
        """Запрос кода авторизации."""

        account = account_manager.get_account(account_id)

        if not account:
            raise ValueError("Аккаунт не найден")

        if account_id in self.clients:
            raise RuntimeError("Аккаунт уже подключён")

        client = TelegramAccountClient(
            account_id,
            account["phone"],
            session_manager.get_session_path(account_id)
        )

        try:
            result = await client.send_code()

            self.pending_codes[account_id] = {
                "client": client,
                "phone_code_hash": result.phone_code_hash
            }

            return {
                "success": True,
                "message": "Код отправлен"
            }

        except Exception:
            await client.disconnect()
            raise

    async def complete_authorization(self, account_id, code):
        """Подтверждение кода авторизации."""

        pending = self.pending_codes.get(account_id)

        if not pending:
            raise ValueError("Сначала запросите код авторизации")

        client = pending["client"]

        try:
            await client.sign_in(
                code=code,
                phone_code_hash=pending["phone_code_hash"]
            )

            profile = await client.get_profile()

            self.clients[account_id] = client
            self.pending_codes.pop(account_id, None)

            account_manager.update_account(
                account_id,
                {
                    "telegram_id": profile["telegram_id"],
                    "username": profile["username"],
                    "first_name": profile["first_name"],
                    "last_name": profile["last_name"],
                    "session_path": str(
                        session_manager.get_session_path(account_id)
                    ),
                    "status": "online",
                    "is_authorized": True
                }
            )

            logger.info("Авторизован аккаунт ID=%s", account_id)

            return {
                "success": True,
                "profile": profile
            }

        except SessionPasswordNeededError:
            return {
                "success": False,
                "password_required": True,
                "message": "Требуется пароль двухэтапной проверки"
            }

        except Exception:
            await self.disconnect_pending(account_id)
            raise

    async def complete_password(self, account_id, password):
        """Подтверждение пароля двухэтапной проверки."""

        pending = self.pending_codes.get(account_id)

        if not pending:
            raise ValueError("Нет ожидающей авторизации")

        client = pending["client"]

        try:
            await client.sign_in_password(password)

            profile = await client.get_profile()

            self.clients[account_id] = client
            self.pending_codes.pop(account_id, None)

            account_manager.update_account(
                account_id,
                {
                    "telegram_id": profile["telegram_id"],
                    "username": profile["username"],
                    "first_name": profile["first_name"],
                    "last_name": profile["last_name"],
                    "session_path": str(
                        session_manager.get_session_path(account_id)
                    ),
                    "status": "online",
                    "is_authorized": True
                }
            )

            return {
                "success": True,
                "profile": profile
            }

        except Exception:
            await self.disconnect_pending(account_id)
            raise

    async def disconnect_pending(self, account_id):
        pending = self.pending_codes.pop(account_id, None)

        if pending:
            await pending["client"].disconnect()

    async def disconnect_account(self, account_id):
        """Отключение аккаунта без выхода из Telegram."""

        client = self.clients.pop(account_id, None)

        if not client:
            return False

        await client.disconnect()

        account_manager.update_account(
            account_id,
            {
                "status": "offline"
            }
        )

        logger.info("Отключён аккаунт ID=%s", account_id)

        return True

    async def disconnect_all(self):
        """Отключение всех активных клиентов."""

        account_ids = list(self.clients.keys())

        for account_id in account_ids:
            await self.disconnect_account(account_id)

        for account_id in list(self.pending_codes.keys()):
            await self.disconnect_pending(account_id)

    def get_connected_accounts(self):
        return list(self.clients.keys())


connection_manager = ConnectionManager()
