
import sqlite3

from contextlib import contextmanager

from config import DATABASE_PATH, DATABASE_TIMEOUT


class Database:

    def __init__(self):
        self.database_path = DATABASE_PATH
        self.timeout = DATABASE_TIMEOUT

    def connect(self):
        """Создание подключения к базе данных."""

        connection = sqlite3.connect(
            self.database_path,
            timeout=self.timeout
        )

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        connection.execute("PRAGMA synchronous = NORMAL")
        connection.execute("PRAGMA busy_timeout = 30000")

        return connection

    @contextmanager
    def transaction(self):
        """Выполнение транзакции."""

        connection = self.connect()

        try:
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def fetch_one(self, query, parameters=()):
        with self.connect() as connection:
            result = connection.execute(
                query,
                parameters
            ).fetchone()

            return dict(result) if result else None

    def fetch_all(self, query, parameters=()):
        with self.connect() as connection:
            results = connection.execute(
                query,
                parameters
            ).fetchall()

            return [dict(row) for row in results]

    def execute(self, query, parameters=()):
        with self.transaction() as connection:
            cursor = connection.execute(
                query,
                parameters
            )

            return cursor.lastrowid

    def execute_many(self, query, parameters):
        with self.transaction() as connection:
            connection.executemany(
                query,
                parameters
            )


db = Database()
