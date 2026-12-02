

import uuid
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Task:

    title: str
    description: str = ""
    due_date: str = ""
    priority: str = "Medium"
    completed: bool = False

    task_id: str = field(
        default_factory=lambda: str(uuid.uuid4())
    )

    created_at: str = field(
        default_factory=lambda: datetime.now().isoformat()
    )

    def mark_completed(self):
        self.completed = True

    def mark_incomplete(self):
        self.completed = False

    def set_due_date(self, date: str):
        if date:
            datetime.strptime(date, "%Y-%m-%d")

        self.due_date = date

    def to_dict(self):

        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "priority": self.priority,
            "completed": self.completed,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data):

        return cls(
            task_id=data.get("task_id", str(uuid.uuid4())),
            title=data["title"],
            description=data.get("description", ""),
            due_date=data.get("due_date", ""),
            priority=data.get("priority", "Medium"),
            completed=data.get("completed", False),
            created_at=data.get(
                "created_at",
                datetime.now().isoformat()
            )
        )