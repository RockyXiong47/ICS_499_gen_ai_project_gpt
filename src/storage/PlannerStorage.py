import json
from pathlib import Path

from src.models.Task import Task


class PlannerStorage:

    def __init__(self, filename="data/planner.json"):
        self.filename = Path(filename)

    def save(self, planner):
        self.filename.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        data = [
            task.to_dict()
            for task in planner.get_all_tasks()
        ]

        with self.filename.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def load(self, planner):
        if not self.filename.exists():
            return

        with self.filename.open("r", encoding="utf-8") as file:
            data = json.load(file)

        planner.tasks.clear()

        for item in data:
            task = Task(
                task_id=item["task_id"],
                title=item["title"],
                description=item["description"],
                due_date=item["due_date"],
                priority=item["priority"],
                completed=item["completed"],
                created_at=item["created_at"]
            )

            planner.add_task(task)