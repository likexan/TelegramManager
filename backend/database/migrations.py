
import logging

from backend.database.connection import db
from backend.database.models import TABLES, INDEXES


logger = logging.getLogger("TelegramManager.Database")


def initialize_database():
    """Инициализация структуры базы данных."""

    logger.info("Инициализация базы данных")

    with db.transaction() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS schema_version (
                version INTEGER NOT NULL
            )
        """)

        for table_name, query in TABLES.items():

            connection.execute(query)

            logger.info(
                "Таблица проверена: %s",
                table_name
            )

        for query in INDEXES:
            connection.execute(query)

        cursor = connection.execute(
            "SELECT COUNT(*) FROM schema_version"
        )

        if cursor.fetchone()[0] == 0:
            connection.execute(
                "INSERT INTO schema_version (version) VALUES (?)",
                (1,)
            )

    logger.info("База данных успешно инициализирована")


def get_database_version():
    result = db.fetch_one(
        "SELECT version FROM schema_version LIMIT 1"
    )

    return result["version"] if result else 0
