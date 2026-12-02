from pathlib import Path

from models.Planner import Planner
from models.Task import Task
from parser_exporter.JsonExporter import JsonExporter
from parser_exporter.JsonParser import JsonParser


class PlannerStorage:

    def __init__(self, filename=None):

        # Always locate data relative to the project root.
        project_root = Path(__file__).resolve().parents[1]

        if filename is None:
            filename = project_root / "data" / "planner.json"

        self.filename = Path(filename).resolve()

    def save(self, planner: Planner):

        data = {
            "tasks": [
                task.to_dict()
                for task in planner.get_all_tasks()
            ]
        }

        JsonExporter.export(data, self.filename)

    def load(self) -> Planner:

        planner = Planner()

        # First launch: no save file exists yet.
        if not self.filename.exists():
            self.save(planner)
            return planner

        # Read JSON using the parser.
        data = JsonParser.parse(self.filename)

        if not isinstance(data, dict):
            raise ValueError("Invalid planner JSON format")

        tasks_data = data.get("tasks", [])

        if not isinstance(tasks_data, list):
            raise ValueError("Planner tasks must be a list")

        # Reconstruct task objects.
        for item in tasks_data:

            if not isinstance(item, dict):
                raise ValueError("Invalid task entry")

            task = Task.from_dict(item)

            planner.add_task(task)

        return planner