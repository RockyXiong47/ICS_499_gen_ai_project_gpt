

import copy
import queue
import threading
from datetime import datetime, date

from models.Planner import Planner
from models.Task import Task
from storage.PlannerStorage import PlannerStorage


class PlannerViewModel:

    def __init__(self):

        self.planner = Planner()
        self.storage = PlannerStorage()
        self.deleted_tasks = []

        # Protects planner data.
        self.lock = threading.RLock()

        # Communicates background events to the GUI.
        self.events = queue.Queue()

        # Background thread controls.
        self.stop_event = threading.Event()
        self.save_event = threading.Event()

        self.save_thread = None
        self.started = False

    # -------------------------
    # Application startup
    # -------------------------

    def start(self):

        if self.started:
            return

        # Load data before starting the background worker.
        self.load_data()

        self.stop_event.clear()
        self.save_event.clear()

        self.save_thread = threading.Thread(
            target=self._save_worker,
            daemon=True,
            name="planner-save-thread"
        )

        self.save_thread.start()
        self.started = True

    def load_data(self):

        try:
            loaded_planner = self.storage.load()

            with self.lock:
                self.planner = loaded_planner

            print(f"Loaded {self.planner.get_task_count()} tasks")
            print(f"Save file: {self.storage.filename}")

            self.events.put(("loaded", None))

        except (OSError, ValueError, TypeError, KeyError) as error:

            print(f"Planner loading error: {error}")

            self.events.put((
                "error",
                f"Loading failed: {error}"
            ))

    # -------------------------
    # Task operations
    # -------------------------

    def add_task(
            self,
            title,
            description="",
            due_date="",
            priority="Medium"
    ):

        if not title.strip():
            return False

        # Validate date if provided.
        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                self.events.put((
                    "error",
                    "Invalid date. Use YYYY-MM-DD."
                ))
                return False

        task = Task(
            title=title.strip(),
            description=description,
            due_date=due_date,
            priority=priority
        )

        with self.lock:
            self.planner.add_task(task)

        self.save_data()
        self.events.put(("updated", None))

        return True

    def set_task_completed(self, task_id, completed):

        with self.lock:
            task = self.planner.get_task(task_id)

            if task is None:
                return

            if completed:
                task.mark_completed()
            else:
                task.mark_incomplete()

        self.save_data()
        self.events.put(("updated", None))

    def delete_task(self, task_id):

        with self.lock:
            task = self.planner.get_task(task_id)

            if task is None:
                return False

            self.planner.remove_task(task_id)

            # Store deleted task for undo.
            self.deleted_tasks.append(task)

        self.save_data()
        self.events.put(("updated", None))
        self.events.put(("deleted", task.title))

        return True

    def undo_delete(self):

        with self.lock:
            if not self.deleted_tasks:
                return False

            task = self.deleted_tasks.pop()

            self.planner.add_task(task)

        self.save_data()
        self.events.put(("updated", None))
        self.events.put(("restored", task.title))

        return True

    def edit_task(
            self,
            task_id,
            title,
            description="",
            due_date="",
            priority="Medium"
    ):

        if not title.strip():
            return False

        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                self.events.put((
                    "error",
                    "Invalid date. Use YYYY-MM-DD."
                ))
                return False

        with self.lock:

            task = self.planner.get_task(task_id)

            if task is None:
                return False

            task.title = title.strip()
            task.description = description
            task.due_date = due_date
            task.priority = priority

        self.save_data()
        self.events.put(("updated", None))

        return True

    def complete_task(self, task_id):

        with self.lock:
            task = self.planner.get_task(task_id)

            if task is None:
                return False

            task.mark_completed()

        self.save_data()
        self.events.put(("updated", None))

        return True

    def mark_incomplete(self, task_id):

        with self.lock:
            task = self.planner.get_task(task_id)

            if task is None:
                return False

            task.mark_incomplete()

        self.save_data()
        self.events.put(("updated", None))

        return True

    def get_tasks(self):

        with self.lock:
            return copy.deepcopy(
                self.planner.get_all_tasks()
            )

    def get_task_count(self):

        with self.lock:
            return self.planner.get_task_count()

    def get_filtered_tasks(
            self,
            search_text="",
            status_filter="All",
            priority_filter="All",
            date_filter="All",
            sort_by="Newest First"
    ):

        with self.lock:
            tasks = copy.deepcopy(
                self.planner.get_all_tasks()
            )

        # -------------------------
        # Search
        # -------------------------

        search_text = search_text.strip().lower()

        if search_text:
            tasks = [
                task for task in tasks
                if search_text in task.title.lower()
                   or search_text in task.description.lower()
            ]

        # -------------------------
        # Completion filter
        # -------------------------

        if status_filter == "Pending":
            tasks = [
                task for task in tasks
                if not task.completed
            ]

        elif status_filter == "Completed":
            tasks = [
                task for task in tasks
                if task.completed
            ]

        # -------------------------
        # Priority filter
        # -------------------------

        if priority_filter != "All":
            tasks = [
                task for task in tasks
                if task.priority == priority_filter
            ]

        # -------------------------
        # Date filter
        # -------------------------

        today = date.today()

        def parse_due_date(task):

            if not task.due_date:
                return None

            try:
                return datetime.strptime(
                    task.due_date,
                    "%Y-%m-%d"
                ).date()

            except ValueError:
                return None

        if date_filter == "Overdue":
            tasks = [
                task for task in tasks
                if not task.completed
                   and parse_due_date(task) is not None
                   and parse_due_date(task) < today
            ]

        elif date_filter == "Due Today":
            tasks = [
                task for task in tasks
                if parse_due_date(task) == today
            ]

        elif date_filter == "Upcoming":
            tasks = [
                task for task in tasks
                if parse_due_date(task) is not None
                   and parse_due_date(task) > today
            ]

        elif date_filter == "No Deadline":
            tasks = [
                task for task in tasks
                if not task.due_date
            ]

        # -------------------------
        # Sorting
        # -------------------------

        priority_order = {
            "High": 0,
            "Medium": 1,
            "Low": 2
        }

        if sort_by == "Due Date":

            # Tasks without dates appear last.
            tasks.sort(
                key=lambda task: (
                    parse_due_date(task) is None,
                    parse_due_date(task) or date.max
                )
            )

        elif sort_by == "Name":

            tasks.sort(
                key=lambda task: task.title.lower()
            )

        elif sort_by == "Priority":

            tasks.sort(
                key=lambda task: priority_order.get(
                    task.priority, 3
                )
            )

        elif sort_by == "Newest First":

            tasks.sort(
                key=lambda task: task.created_at,
                reverse=True
            )

        return tasks

    def can_undo(self):

        with self.lock:
            return bool(self.deleted_tasks)

    # -------------------------
    # Background saving
    # -------------------------

    def save_data(self):
        self.save_event.set()

    def _save_worker(self):

        while not self.stop_event.is_set():

            self.save_event.wait()

            if self.stop_event.is_set():
                break

            self.save_event.clear()

            try:
                with self.lock:
                    snapshot = copy.deepcopy(self.planner)

                self.storage.save(snapshot)

                print("Planner saved successfully")

                self.events.put(("saved", None))

            except (OSError, ValueError, TypeError) as error:

                print(f"Planner saving error: {error}")

                self.events.put((
                    "error",
                    f"Saving failed: {error}"
                ))

            # If another save was requested during the save,
            # save_event remains set and the next iteration runs.

    # -------------------------
    # Shutdown
    # -------------------------

    def stop(self):

        if not self.started:
            return

        self.stop_event.set()
        self.save_event.set()

        if self.save_thread:
            self.save_thread.join()

        # Take the latest snapshot after the worker has stopped.
        with self.lock:
            snapshot = copy.deepcopy(self.planner)

        # Final synchronous save.
        self.storage.save(snapshot)

        self.started = False
