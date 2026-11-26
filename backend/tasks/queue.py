
import asyncio
import uuid

from datetime import datetime


class TaskQueue:

    def __init__(self):
        self.queue = asyncio.PriorityQueue()
        self.tasks = {}
        self.counter = 0

    def submit(self, action, account_id, params=None, priority=5, max_attempts=3):
        task_id = str(uuid.uuid4())

        task = {
            "id": task_id,
            "action": action,
            "account_id": account_id,
            "params": params or {},
            "priority": max(1, min(int(priority), 10)),
            "max_attempts": max(1, int(max_attempts)),
            "attempts": 0,
            "status": "pending",
            "result": None,
            "error": None,
            "created_at": datetime.now().isoformat(),
            "started_at": None,
            "finished_at": None
        }

        self.tasks[task_id] = task

        self.counter += 1

        self.queue.put_nowait((
            task["priority"],
            self.counter,
            task_id
        ))

        return task

    async def get(self):
        return await self.queue.get()

    def get_task(self, task_id):
        return self.tasks.get(task_id)

    def get_all(self):
        return list(self.tasks.values())

    def update(self, task_id, **kwargs):
        task = self.tasks.get(task_id)

        if task:
            task.update(kwargs)

        return task

    def cancel(self, task_id):
        task = self.tasks.get(task_id)

        if not task:
            return False

        if task["status"] != "pending":
            return False

        task["status"] = "cancelled"
        task["finished_at"] = datetime.now().isoformat()

        return True

    def pending_count(self):
        return sum(
            task["status"] == "pending"
            for task in self.tasks.values()
        )


task_queue = TaskQueue()
