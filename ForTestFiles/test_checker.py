
import asyncio

from backend.checker.checker import account_checker


async def main():
    print("=" * 45)
    print("       ПРОВЕРКА TELEGRAM-АККАУНТОВ")
    print("=" * 45)

    account_id = input("\nВведите ID аккаунта: ").strip()

    if not account_id.isdigit():
        print("Некорректный ID")
        return

    result = await account_checker.check_account(int(account_id))

    print("\nРезультат проверки:")
    print(f"Статус: {result['status']}")
    print(f"Сообщение: {result['message']}")

    if result.get("profile"):
        print("\nПрофиль:")
        for key, value in result["profile"].items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    asyncio.run(main())
