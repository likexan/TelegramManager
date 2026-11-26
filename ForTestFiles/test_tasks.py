
import asyncio

from backend.telegram.connection_manager import connection_manager
from backend.tasks.scheduler import task_scheduler


async def main():
    print("=" * 45)
    print("           ТЕСТ TASK ENGINE")
    print("=" * 45)

    account_id = input("\nID аккаунта: ").strip()

    if not account_id.isdigit():
        print("Некорректный ID")
        return

    account_id = int(account_id)

    try:
        print("\nПодключение аккаунта...")

        await connection_manager.connect_account(account_id)

        await task_scheduler.start()

        task = task_scheduler.submit(
            action="get_profile",
            account_id=account_id,
            priority=1
        )

        print("\nЗадача добавлена в очередь")
        print("ID:", task["id"])
        print("Статус:", task["status"])

        await task_scheduler_queue_wait()

        result = task_scheduler.get_task(task["id"])

        print("\nРезультат:")
        print("Статус:", result["status"])

        if result["result"]:
            print("Данные:", result["result"])
        else:
            print("Ошибка:", result["error"])

    except Exception as error:
        print("\nОшибка:", error)

    finally:
        await task_scheduler.stop()
        await connection_manager.disconnect_account(account_id)
        print("\nРабота завершена")


async def task_scheduler_queue_wait():
    from backend.tasks.queue import task_queue

    await task_queue.queue.join()


if __name__ == "__main__":
    asyncio.run(main())
