
import csv
import json
import logging

from pathlib import Path

from backend.accounts.manager import account_manager


logger = logging.getLogger("TelegramManager.Importer")


class AccountImporter:

    def import_json(self, file_path):
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError("Файл не найден")

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("JSON должен содержать список аккаунтов")

        return self._import_accounts(data)

    def import_csv(self, file_path):
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError("Файл не найден")

        with path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            data = list(reader)

        return self._import_accounts(data)

    def _import_accounts(self, accounts):
        imported = 0
        skipped = 0
        errors = []

        for index, account in enumerate(accounts, start=1):

            try:
                phone = account.get("phone")

                if not phone:
                    raise ValueError("Не указан номер телефона")

                account_manager.add_account(
                    phone=phone,
                    telegram_id=account.get("telegram_id") or None,
                    username=account.get("username") or None,
                    first_name=account.get("first_name") or None,
                    last_name=account.get("last_name") or None
                )

                imported += 1

            except ValueError as error:
                skipped += 1
                errors.append({
                    "row": index,
                    "error": str(error)
                })

            except Exception:
                skipped += 1

                logger.exception(
                    "Ошибка импорта строки %s",
                    index
                )

                errors.append({
                    "row": index,
                    "error": "Внутренняя ошибка импорта"
                })

        return {
            "total": len(accounts),
            "imported": imported,
            "skipped": skipped,
            "errors": errors
        }


account_importer = AccountImporter()
