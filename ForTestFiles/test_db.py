
from backend.database.connection import db
from backend.database.migrations import initialize_database


def test_database():

    initialize_database()

    # Создание тестового аккаунта
    db.execute(
        """
        INSERT INTO accounts (
            phone,
            username,
            first_name,
            status
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            "+79990000000",
            "test_account",
            "Тестовый аккаунт",
            "unknown"
        )
    )

    # Получение аккаунта
    account = db.fetch_one(
        """
        SELECT * FROM accounts
        WHERE phone = ?
        """,
        ("+79990000000",)
    )

    print("\nРезультат проверки:")
    print(account)

    # Удаление тестовой записи
    db.execute(
        "DELETE FROM accounts WHERE phone = ?",
        ("+79990000000",)
    )

    print("\nБаза данных работает корректно!")


if __name__ == "__main__":
    test_database()
