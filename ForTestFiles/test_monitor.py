
from pprint import pprint

from backend.monitoring.monitor import application_monitor


def main():
    print("=" * 45)
    print("       ТЕСТ MONITORING & LOGGING")
    print("=" * 45)

    print("\n1. Запись тестового события")

    application_monitor.log_event(
        event="monitoring_test",
        message="Проверка работы системы мониторинга",
        status="success"
    )

    print("Событие записано")

    print("\n2. История операций")

    history = application_monitor.get_operation_history(limit=10)

    if history:
        pprint(history)
    else:
        print("История пока пустая")

    print("\n3. Статистика задач")

    statistics = application_monitor.get_task_statistics()
    pprint(statistics)

    print("\n4. Статистика аккаунтов")

    accounts = application_monitor.get_account_statistics()
    pprint(accounts)

    print("\n5. Подключённые аккаунты")

    connected = application_monitor.get_connected_accounts()
    pprint(connected)

    print("\n6. Общая информация")

    dashboard = application_monitor.get_dashboard()
    pprint(dashboard)

    print("\nТест мониторинга завершён")


if __name__ == "__main__":
    main()
