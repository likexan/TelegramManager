
import asyncio

from backend.telegram.connection_manager import connection_manager
from backend.actions.actions import telegram_actions


async def main():
    print("=" * 45)
    print("          ТЕСТ ACTION ENGINE")
    print("=" * 45)

    account_id = input("\nID аккаунта: ").strip()

    if not account_id.isdigit():
        print("Некорректный ID")
        return

    account_id = int(account_id)

    try:
        print("\nПодключение аккаунта...")

        await connection_manager.connect_account(account_id)

        print("\nПолучение профиля...")

        profile = await telegram_actions.get_profile(account_id)

        if profile["success"]:
            for key, value in profile["profile"].items():
                print(f"{key}: {value}")
        else:
            print("Ошибка:", profile["message"])
            return

        print("\nПолучение диалогов...")

        dialogs = await telegram_actions.get_dialogs(
            account_id,
            limit=20
        )

        if dialogs["success"]:
            print(f"\nНайдено диалогов: {dialogs['count']}")

            for dialog in dialogs["dialogs"]:
                print("-" * 35)
                print("Название:", dialog["name"])
                print("ID:", dialog["id"])
                print("Username:", dialog["username"])
                print("Тип:", dialog["type"])
                print("Непрочитанные:", dialog["unread_count"])
        else:
            print("Ошибка:", dialogs["message"])

    except Exception as error:
        print("\nОшибка:", error)

    finally:
        await connection_manager.disconnect_account(account_id)
        print("\nАккаунт отключён")


if __name__ == "__main__":
    asyncio.run(main())
