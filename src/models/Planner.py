from models.Task import Task


class Planner:

    def __init__(self):
        self.tasks: dict[str, Task] = {}

    def add_task(self, task: Task):
        self.tasks[task.task_id] = task

    def remove_task(self, task_id: str):
        self.tasks.pop(task_id, None)

    def get_task(self, task_id: str):
        return self.tasks.get(task_id)

    def get_all_tasks(self):
        return list(self.tasks.values())

    def get_pending_tasks(self):
        return [
            task for task in self.tasks.values()
            if not task.completed
        ]

    def get_completed_tasks(self):
        return [
            task for task in self.tasks.values()
            if task.completed
        ]

    def get_task_count(self):
        return len(self.tasks)

    def clear(self):
        self.tasks.clear()