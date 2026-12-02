
# view/PlannerView.py

import customtkinter as ctk

from view_model.PlannerViewModel import PlannerViewModel


class PlannerView(ctk.CTk):

    def __init__(self, view_model):

        super().__init__()

        self.view_model = view_model

        self.title("My Planner")
        self.geometry("850x650")

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.build_ui()

        # Start processing ViewModel events.
        self.after(100, self.process_events)

    def build_ui(self):

        self.title_label = ctk.CTkLabel(
            self,
            text="My Planner",
            font=("Arial", 28, "bold")
        )

        self.title_label.pack(pady=20)

        # Task creation frame.
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        self.task_input = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="Task title"
        )

        self.task_input.pack(
            fill="x",
            padx=10,
            pady=10
        )

        self.description_input = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="Description"
        )

        self.description_input.pack(
            fill="x",
            padx=10,
            pady=10
        )

        self.priority_input = ctk.CTkOptionMenu(
            self.input_frame,
            values=["Low", "Medium", "High"]
        )

        self.priority_input.pack(pady=10)

        self.add_button = ctk.CTkButton(
            self.input_frame,
            text="Add Task",
            command=self.add_task
        )

        self.add_button.pack(pady=10)

        # Task list.
        self.task_frame = ctk.CTkScrollableFrame(
            self,
            label_text="Tasks"
        )

        self.task_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        # Status.
        self.status_label = ctk.CTkLabel(
            self,
            text="Ready"
        )

        self.status_label.pack(pady=10)

        self.refresh_tasks()

    # -------------------------
    # GUI actions
    # -------------------------

    def add_task(self):

        title = self.task_input.get()
        description = self.description_input.get()
        priority = self.priority_input.get()

        success = self.view_model.add_task(
            title=title,
            description=description,
            priority=priority
        )

        if success:
            self.task_input.delete(0, "end")
            self.description_input.delete(0, "end")

    def refresh_tasks(self):

        for widget in self.task_frame.winfo_children():
            widget.destroy()

        tasks = self.view_model.get_tasks()

        for task in tasks:

            frame = ctk.CTkFrame(self.task_frame)
            frame.pack(
                fill="x",
                padx=5,
                pady=5
            )

            title = task.title

            if task.completed:
                title = "[COMPLETED] " + title

            label = ctk.CTkLabel(
                frame,
                text=f"{title} | {task.priority}"
            )

            label.pack(
                side="left",
                padx=10,
                pady=10
            )

            complete_button = ctk.CTkButton(
                frame,
                text="Undo" if task.completed else "Complete",
                width=90,
                command=lambda tid=task.task_id:
                    self.toggle_complete(tid)
            )

            complete_button.pack(
                side="right",
                padx=5
            )

            delete_button = ctk.CTkButton(
                frame,
                text="Delete",
                width=70,
                fg_color="#B22222",
                hover_color="#8B0000",
                command=lambda tid=task.task_id:
                    self.delete_task(tid)
            )

            delete_button.pack(
                side="right",
                padx=5
            )

        self.status_label.configure(
            text=f"Total tasks: {len(tasks)}"
        )

    def toggle_complete(self, task_id):

        tasks = self.view_model.get_tasks()

        task = next(
            (t for t in tasks if t.task_id == task_id),
            None
        )

        if task is None:
            return

        if task.completed:
            self.view_model.mark_incomplete(task_id)
        else:
            self.view_model.complete_task(task_id)

    def delete_task(self, task_id):

        self.view_model.delete_task(task_id)

    # -------------------------
    # Thread event processing
    # -------------------------

    def process_events(self):

        try:
            while True:

                event, message = self.view_model.events.get_nowait()

                if event in ("loaded", "updated"):
                    self.refresh_tasks()

                elif event == "saved":
                    self.status_label.configure(
                        text="All changes saved"
                    )

                elif event == "error":
                    self.status_label.configure(
                        text=message
                    )

        except Exception as error:
            import queue

            if not isinstance(error, queue.Empty):
                raise

        self.after(100, self.process_events)

    # -------------------------
    # Application shutdown
    # -------------------------

    def on_close(self):

        self.view_model.stop()
        self.destroy()
