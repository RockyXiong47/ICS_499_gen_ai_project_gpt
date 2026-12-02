
from models.Task import Task
from storage.PlannerStorage import PlannerStorage


def test_storage():
    storage = PlannerStorage()

    # Create test planner.
    from models.Planner import Planner

    planner = Planner()

    planner.add_task(
        Task(
            title="Test Task",
            description="Testing JSON persistence",
            priority="High"
        )
    )

    # Export JSON.
    storage.save(planner)

    print("JSON exported!")

    # Read JSON back.
    loaded_planner = storage.load()

    print("JSON imported!")

    # Verify data.
    for task in loaded_planner.get_all_tasks():
        print("--------------------")
        print("ID:", task.task_id)
        print("Title:", task.title)
        print("Description:", task.description)
        print("Priority:", task.priority)
        print("Completed:", task.completed)

    assert loaded_planner.get_task_count() == 1
    assert loaded_planner.get_all_tasks()[0].title == "Test Task"
