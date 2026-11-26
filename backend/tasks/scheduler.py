
import asyncio
import logging

from datetime import datetime

from config import MAX_CONCURRENT_TASKS, TASK_TIMEOUT

from backend.tasks.queue import task_queue
from backend.actions.executor import action_executor
from backend.database.connection import db


class TaskScheduler:

    def __init__(self):
        self.workers = []
        self.is_running = False
        self.logger = logging.getLogger("TelegramManager.Tasks")

    def _save_log(self, task):
        columns = db.fetch_all("PRAGMA table_info(operation_logs)")

        if not columns:
            return

        available = {column["name"] for column in columns}

        values = {
            "account_id": task["account_id"],
            "action": task["action"],
            "operation": task["action"],
            "status": task["status"],
            "details": str(task.get("error") or task.get("result") or ""),
            "message": str(task.get("error") or task.get("result") or ""),
            "created_at": task["created_at"],
            "finished_at": task.get("finished_at")
        }

        fields = [
            name for name in values
            if name in available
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

    async def start(self):
        if self.is_running:
            return

        self.is_running = True

        worker_count = max(1, MAX_CONCURRENT_TASKS)

        self.workers = [
            asyncio.create_task(self._worker(index))
            for index in range(worker_count)
        ]

        self.logger.info(
            "Планировщик запущен. Рабочих процессов: %s",
            worker_count
        )

    async def _worker(self, worker_id):
        while self.is_running:
            try:
                priority, counter, task_id = await asyncio.wait_for(
                    task_queue.get(),
                    timeout=1
                )
            except asyncio.TimeoutError:
                continue

            task = task_queue.get_task(task_id)

            if not task or task["status"] == "cancelled":
                task_queue.queue.task_done()
                continue

            task_queue.update(
                task_id,
                status="running",
                started_at=datetime.now().isoformat(),
                attempts=task["attempts"] + 1
            )

            task = task_queue.get_task(task_id)

            try:
                result = await asyncio.wait_for(
                    action_executor.execute(
                        action=task["action"],
                        account_id=task["account_id"],
                        params=task["params"]
                    ),
                    timeout=TASK_TIMEOUT
                )

                task_queue.update(
                    task_id,
                    status="completed",
                    result=result,
                    finished_at=datetime.now().isoformat()
                )

                self.logger.info(
                    "Задача %s успешно выполнена",
                    task_id
                )

            except asyncio.CancelledError:
                task_queue.update(
                    task_id,
                    status="cancelled",
                    finished_at=datetime.now().isoformat()
                )
                raise

            except Exception as error:
                task = task_queue.get_task(task_id)

                if task["attempts"] < task["max_attempts"]:
                    task_queue.update(
                        task_id,
                        status="pending",
                        error=str(error)
                    )

                    await asyncio.sleep(min(task["attempts"] * 2, 10))

                    task_queue.counter += 1

                    task_queue.queue.put_nowait((
                        task["priority"],
                        task_queue.counter,
                        task_id
                    ))

                else:
                    task_queue.update(
                        task_id,
                        status="failed",
                        error=str(error),
                        finished_at=datetime.now().isoformat()
                    )

                    self.logger.error(
                        "Задача %s завершилась ошибкой: %s",
                        task_id,
                        error
                    )

            finally:
                task = task_queue.get_task(task_id)

                if task and task["status"] in (
                    "completed",
                    "failed",
                    "cancelled"
                ):
                    try:
                        self._save_log(task)
                    except Exception:
                        self.logger.exception(
                            "Не удалось сохранить историю задачи"
                        )

                task_queue.queue.task_done()

    async def stop(self):
        if not self.is_running:
            return

        self.is_running = False

        for worker in self.workers:
            worker.cancel()

        await asyncio.gather(
            *self.workers,
            return_exceptions=True
        )

        self.workers.clear()

        self.logger.info("Планировщик остановлен")

    def submit(self, action, account_id, params=None, priority=5, max_attempts=3):
        return task_queue.submit(
            action=action,
            account_id=account_id,
            params=params,
            priority=priority,
            max_attempts=max_attempts
        )

    def get_task(self, task_id):
        return task_queue.get_task(task_id)

    def get_all_tasks(self):
        return task_queue.get_all()

    def cancel_task(self, task_id):
        return task_queue.cancel(task_id)


task_scheduler = TaskScheduler()
