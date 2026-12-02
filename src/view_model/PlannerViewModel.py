

import threading
import queue
import copy

from models.Task import Task
from models.Planner import Planner
from storage.PlannerStorage import PlannerStorage


class PlannerViewModel:

    def __init__(self):

        self.planner = Planner()
        self.storage = PlannerStorage()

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

        self.started = True

        # Load existing data before accepting user changes.
        self.load_data()

        self.save_thread = threading.Thread(
            target=self._save_worker,
            daemon=True,
            name="planner-save-thread"
        )

        self.save_thread.start()

    def load_data(self):

        try:
            loaded_planner = self.storage.load()

            with self.lock:
                self.planner = loaded_planner

            self.events.put(("loaded", None))

        except (OSError, ValueError, TypeError, KeyError) as error:
            self.events.put(("error", f"Loading failed: {error}"))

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

    def delete_task(self, task_id):

        with self.lock:
            self.planner.remove_task(task_id)

        self.save_data()
        self.events.put(("updated", None))

    def complete_task(self, task_id):

        with self.lock:
            task = self.planner.get_task(task_id)

            if task is None:
                return

            task.mark_completed()

    def mark_incomplete(self, task_id):

        with self.lock:
            task = self.planner.get_task(task_id)

            if task is None:
                return

            task.mark_incomplete()

        self.save_data()
        self.events.put(("updated", None))

        self.save_data()
        self.events.put(("updated", None))

    def get_tasks(self):

        with self.lock:
            return copy.deepcopy(
                self.planner.get_all_tasks()
            )

    def get_task_count(self):

        with self.lock:
            return self.planner.get_task_count()

    # -------------------------
    # Background saving
    # -------------------------

    def save_data(self):
        self.save_event.set()

    def _save_worker(self):

        while True:

            self.save_event.wait()

            if self.stop_event.is_set():
                break

            self.save_event.clear()

            try:
                with self.lock:
                    snapshot = copy.deepcopy(self.planner)

                self.storage.save(snapshot)

                self.events.put(("saved", None))

            except (OSError, TypeError, ValueError) as error:
                self.events.put(
                    ("error", f"Saving failed: {error}")
                )

            # If another save was requested during the save,
            # save_event remains set and the next iteration runs.

    # -------------------------
    # Shutdown
    # -------------------------

    def stop(self):

        if not self.started:
            return

        # Prevent further changes while shutting down.
        with self.lock:
            snapshot = copy.deepcopy(self.planner)

        self.stop_event.set()
        self.save_event.set()

        if self.save_thread:
            self.save_thread.join(timeout=5)

        # Perform a final synchronous save to ensure the
        # latest planner snapshot is persisted.
        self.storage.save(snapshot)

        self.started = False
