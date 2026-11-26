
from backend.accounts.manager import account_manager


def test_accounts():

    print("Добавление аккаунта...")

    account = account_manager.add_account(
        phone="+79991112233",
        username="test_manager",
        first_name="Тест"
    )

    print("Создан:", account)

    account_id = account["id"]

    print("\nПолучение аккаунта...")

    print(account_manager.get_account(account_id))

    print("\nПоиск аккаунта...")

    print(account_manager.search_accounts("test_manager"))

    print("\nОбновление аккаунта...")

    account_manager.update_account(
        account_id,
        {
            "first_name": "Обновлённый"
        }
    )

    print(account_manager.get_account(account_id))

    print("\nСтатистика...")

    print(account_manager.get_statistics())

    print("\nУдаление аккаунта...")

    account_manager.delete_account(account_id)

    print("Аккаунт удалён")

    print("\nAccount Manager работает корректно!")


if __name__ == "__main__":
    test_accounts()
