
import asyncio
from getpass import getpass

from backend.accounts.manager import account_manager
from backend.telegram.connection_manager import connection_manager


async def test_telegram():

    try:
        account_id = int(input("ID аккаунта в базе данных: "))

        account = account_manager.get_account(account_id)

        if not account:
            print("Аккаунт не найден")
            return

        print("\nЗапрашиваем код авторизации...")

        result = await connection_manager.request_code(account_id)

        print(result["message"])

        code = input("\nВведите код из Telegram: ").strip()

        result = await connection_manager.complete_authorization(
            account_id,
            code
        )

        if result.get("password_required"):
            password = getpass(
                "Введите пароль двухэтапной проверки: "
            )

            result = await connection_manager.complete_password(
                account_id,
                password
            )

        if result["success"]:
            print("\nАвторизация успешна!")
            print("\nИнформация об аккаунте:")

            for key, value in result["profile"].items():
                print(f"{key}: {value}")

        else:
            print(result)

    except Exception as error:
        print(f"\nОшибка: {error}")

    finally:
        await connection_manager.disconnect_all()


if __name__ == "__main__":
    asyncio.run(test_telegram())
