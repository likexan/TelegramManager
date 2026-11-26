
from backend.database.connection import db


class AccountRepository:

    def create(self, data):
        """Создание аккаунта."""

        return db.execute(
            """
            INSERT INTO accounts (
                telegram_id,
                phone,
                username,
                first_name,
                last_name,
                session_path,
                status,
                is_authorized
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.get("telegram_id"),
                data.get("phone"),
                data.get("username"),
                data.get("first_name"),
                data.get("last_name"),
                data.get("session_path"),
                data.get("status", "unknown"),
                int(data.get("is_authorized", False))
            )
        )

    def get_by_id(self, account_id):
        return db.fetch_one(
            "SELECT * FROM accounts WHERE id = ?",
            (account_id,)
        )

    def get_by_phone(self, phone):
        return db.fetch_one(
            "SELECT * FROM accounts WHERE phone = ?",
            (phone,)
        )

    def get_all(self):
        return db.fetch_all(
            "SELECT * FROM accounts ORDER BY id DESC"
        )

    def search(self, query):
        query = f"%{query}%"

        return db.fetch_all(
            """
            SELECT * FROM accounts
            WHERE
                phone LIKE ?
                OR username LIKE ?
                OR first_name LIKE ?
                OR last_name LIKE ?
                OR CAST(telegram_id AS TEXT) LIKE ?
            ORDER BY id DESC
            """,
            (query, query, query, query, query)
        )

    def filter_by_status(self, status):
        return db.fetch_all(
            """
            SELECT * FROM accounts
            WHERE status = ?
            ORDER BY id DESC
            """,
            (status,)
        )

    def update(self, account_id, data):
        """Обновление данных аккаунта."""

        allowed_fields = {
            "telegram_id",
            "phone",
            "username",
            "first_name",
            "last_name",
            "session_path",
            "status",
            "is_authorized"
        }

        fields = {
            key: value
            for key, value in data.items()
            if key in allowed_fields
        }

        if not fields:
            return False

        if "is_authorized" in fields:
            fields["is_authorized"] = int(fields["is_authorized"])

        assignments = ", ".join(
            f"{field} = ?" for field in fields
        )

        values = list(fields.values())

        values.append(account_id)

        db.execute(
            f"""
            UPDATE accounts
            SET {assignments},
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            tuple(values)
        )

        return True

    def delete(self, account_id):
        return db.execute(
            "DELETE FROM accounts WHERE id = ?",
            (account_id,)
        )

    def delete_many(self, account_ids):
        if not account_ids:
            return

        placeholders = ", ".join(
            "?" for _ in account_ids
        )

        db.execute(
            f"""
            DELETE FROM accounts
            WHERE id IN ({placeholders})
            """,
            tuple(account_ids)
        )

    def count(self):
        result = db.fetch_one(
            "SELECT COUNT(*) AS total FROM accounts"
        )

        return result["total"]

    def get_statistics(self):
        return db.fetch_one(
            """
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status = 'online' THEN 1 ELSE 0 END) AS online,
                SUM(CASE WHEN status = 'offline' THEN 1 ELSE 0 END) AS offline,
                SUM(CASE WHEN status = 'error' THEN 1 ELSE 0 END) AS errors,
                SUM(CASE WHEN is_authorized = 1 THEN 1 ELSE 0 END) AS authorized
            FROM accounts
            """
        )


account_repository = AccountRepository()
