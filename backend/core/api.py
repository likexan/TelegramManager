
import asyncio

from backend.accounts.manager import account_manager
from backend.checker.checker import account_checker
from backend.monitoring.monitor import application_monitor
from backend.telegram.connection_manager import connection_manager
from backend.tasks.scheduler import task_scheduler


class DesktopAPI:

    def __init__(self):
        self.loop = None

    def set_loop(self, loop):
        self.loop = loop

    def _run_async(self, coroutine):
        if self.loop is None or not self.loop.is_running():
            raise RuntimeError("Асинхронный цикл не запущен")

        future = asyncio.run_coroutine_threadsafe(
            coroutine,
            self.loop
        )

        return future.result(timeout=120)

    def get_dashboard(self):
        return application_monitor.get_dashboard()

    def get_accounts(self):
        return account_manager.get_all_accounts()

    def get_account(self, account_id):
        return account_manager.get_account(int(account_id))

    def search_accounts(self, query):
        return account_manager.search_accounts(query)

    def get_account_statistics(self):
        return account_manager.get_statistics()

    def add_account(self, phone, first_name=None, last_name=None):
        try:
            account = account_manager.add_account(
                phone=phone,
                first_name=first_name,
                last_name=last_name
            )

            return {"success": True, "account": account}

        except Exception as error:
            return {"success": False, "message": str(error)}

    def delete_account(self, account_id):
        try:
            account_manager.delete_account(int(account_id))

            return {
                "success": True,
                "message": "Аккаунт удалён"
            }

        except Exception as error:
            return {"success": False, "message": str(error)}

    def check_account(self, account_id):
        try:
            return self._run_async(
                account_checker.check_account(int(account_id))
            )
        except Exception as error:
            return {"success": False, "message": str(error)}

    def check_all_accounts(self):
        try:
            return self._run_async(
                account_checker.check_all_accounts()
            )
        except Exception as error:
            return {"success": False, "message": str(error)}

    def connect_account(self, account_id):
        try:
            return self._run_async(
                connection_manager.connect_account(int(account_id))
            )
        except Exception as error:
            return {"success": False, "message": str(error)}

    def disconnect_account(self, account_id):
        try:
            return self._run_async(
                connection_manager.disconnect_account(int(account_id))
            )
        except Exception as error:
            return {"success": False, "message": str(error)}

    def get_connected_accounts(self):
        return application_monitor.get_connected_accounts()

    def get_operation_history(self, account_id=None, limit=100):
        return application_monitor.get_operation_history(
            account_id=account_id,
            limit=limit
        )

    def get_tasks(self):
        return task_scheduler.get_all_tasks()

    def get_task_statistics(self):
        return application_monitor.get_task_statistics()

    def submit_task(
        self,
        action,
        account_id,
        params=None,
        priority=5
    ):
        try:
            task = task_scheduler.submit(
                action=action,
                account_id=int(account_id),
                params=params,
                priority=priority
            )

            return {"success": True, "task": task}

        except Exception as error:
            return {"success": False, "message": str(error)}

    def cancel_task(self, task_id):
        success = task_scheduler.cancel_task(task_id)

        return {
            "success": success,
            "message": (
                "Задача отменена"
                if success
                else "Не удалось отменить задачу"
            )
        }

    def start_scheduler(self):
        try:
            self._run_async(task_scheduler.start())

            return {
                "success": True,
                "message": "Планировщик запущен"
            }

        except Exception as error:
            return {"success": False, "message": str(error)}
