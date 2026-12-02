

from dataclasses import dataclass, field
from datetime import datetime
import uuid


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
        return cls(**data)
