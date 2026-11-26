
import logging

from backend.accounts.repository import account_repository


logger = logging.getLogger("TelegramManager.Accounts")


class AccountManager:

    def __init__(self):
        self.repository = account_repository

    def add_account(
        self,
        phone,
        telegram_id=None,
        username=None,
        first_name=None,
        last_name=None,
        session_path=None
    ):
        """Добавление аккаунта."""

        if not phone:
            raise ValueError("Номер телефона обязателен")

        if self.repository.get_by_phone(phone):
            raise ValueError("Аккаунт с таким номером уже существует")

        data = {
            "phone": phone,
            "telegram_id": telegram_id,
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "session_path": session_path
        }

        account_id = self.repository.create(data)

        logger.info(
            "Добавлен аккаунт ID=%s",
            account_id
        )

        return self.repository.get_by_id(account_id)

    def get_account(self, account_id):
        return self.repository.get_by_id(account_id)

    def get_all_accounts(self):
        return self.repository.get_all()

    def search_accounts(self, query):
        if not query:
            return self.get_all_accounts()

        return self.repository.search(query)

    def filter_accounts(self, status):
        return self.repository.filter_by_status(status)

    def update_account(self, account_id, data):
        account = self.get_account(account_id)

        if not account:
            raise ValueError("Аккаунт не найден")

        if "phone" in data and data["phone"]:
            existing = self.repository.get_by_phone(data["phone"])

            if existing and existing["id"] != account_id:
                raise ValueError("Такой номер уже используется")

        result = self.repository.update(
            account_id,
            data
        )

        logger.info(
            "Обновлён аккаунт ID=%s",
            account_id
        )

        return result

    def delete_account(self, account_id):
        if not self.get_account(account_id):
            raise ValueError("Аккаунт не найден")

        self.repository.delete(account_id)

        logger.info(
            "Удалён аккаунт ID=%s",
            account_id
        )

        return True

    def delete_accounts(self, account_ids):
        if not account_ids:
            return 0

        unique_ids = list(set(account_ids))

        for account_id in unique_ids:
            if not isinstance(account_id, int) or account_id <= 0:
                raise ValueError("Некорректный ID аккаунта")

        self.repository.delete_many(unique_ids)

        logger.info(
            "Массовое удаление аккаунтов: %s",
            len(unique_ids)
        )

        return len(unique_ids)

    def get_statistics(self):
        return self.repository.get_statistics()


account_manager = AccountManager()
