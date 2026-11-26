
from datetime import datetime

from backend.database.connection import db
from backend.accounts.manager import account_manager
from backend.telegram.connection_manager import connection_manager
from backend.tasks.queue import task_queue
from backend.monitoring.logger import app_logger


class ApplicationMonitor:

    def _get_table_columns(self, table_name):
        rows = db.fetch_all(f"PRAGMA table_info({table_name})")
        return {row["name"] for row in rows}

    def log_event(
        self,
        event,
        message,
        account_id=None,
        status="info"
    ):
        app_logger.info(
            "[%s] %s | account_id=%s",
            event,
            message,
            account_id
        )

        try:
            columns = self._get_table_columns("operation_logs")

            values = {
                "account_id": account_id,
                "action": event,
                "operation": event,
                "status": status,
                "details": message,
                "message": message,
                "created_at": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            }

            fields = [
                name for name in values
                if name in columns
            ]

            if not fields:
                return

            placeholders = ", ".join(["?"] * len(fields))
            field_names = ", ".join(fields)

            db.execute(
                f"""
                INSERT INTO operation_logs ({field_names})
                VALUES ({placeholders})
                """,
                tuple(values[name] for name in fields)
            )

        except Exception:
            app_logger.exception("Не удалось сохранить событие в SQLite")

    def get_operation_history(self, account_id=None, limit=100):
        limit = max(1, min(int(limit), 500))

        columns = self._get_table_columns("operation_logs")

        if not columns:
            return []

        selected = [
            name for name in (
                "id",
                "account_id",
                "action",
                "operation",
                "status",
                "details",
                "message",
                "created_at",
                "finished_at"
            )
            if name in columns
        ]

        if not selected:
            return []

        query = (
            f"SELECT {', '.join(selected)} "
            "FROM operation_logs"
        )

        params = []

        if account_id is not None and "account_id" in columns:
            query += " WHERE account_id = ?"
            params.append(account_id)

        if "id" in columns:
            query += " ORDER BY id DESC"
        elif "created_at" in columns:
            query += " ORDER BY created_at DESC"

        query += " LIMIT ?"
        params.append(limit)

        rows = db.fetch_all(query, tuple(params))

        return [dict(row) for row in rows]

    def get_task_statistics(self):
        tasks = task_queue.get_all()

        statistics = {
            "total": len(tasks),
            "pending": 0,
            "running": 0,
            "completed": 0,
            "failed": 0,
            "cancelled": 0
        }

        for task in tasks:
            status = task.get("status")

            if status in statistics:
                statistics[status] += 1

        return statistics

    def get_account_statistics(self):
        return account_manager.get_statistics()

    def get_connected_accounts(self):
        return connection_manager.get_connected_accounts()

    def get_dashboard(self):
        return {
            "application": "Telegram Account Manager",
            "timestamp": datetime.now().isoformat(),
            "accounts": self.get_account_statistics(),
            "connected_accounts": self.get_connected_accounts(),
            "tasks": self.get_task_statistics()
        }


application_monitor = ApplicationMonitor()
