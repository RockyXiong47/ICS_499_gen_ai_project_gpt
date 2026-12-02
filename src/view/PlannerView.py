import queue

import tkinter as tk
import customtkinter as ctk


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

        self.date_input = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="Due date (YYYY-MM-DD)"
        )

        self.date_input.pack(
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

    def set_task_completed(self, task_id, completed):

        self.view_model.set_task_completed(
            task_id,
            completed
        )

    def refresh_tasks(self):

        # Remove previous task widgets.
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

            # Checkbox state.
            completed_var = tk.BooleanVar(
                value=task.completed
            )

            checkbox = ctk.CTkCheckBox(
                frame,
                text="",
                variable=completed_var,
                onvalue=True,
                offvalue=False,
                width=25,
                command=lambda tid=task.task_id,
                               var=completed_var:
                self.set_task_completed(tid, var.get())
            )

            checkbox.pack(
                side="left",
                padx=10,
                pady=10
            )

            # Task information.
            task_text = task.title

            if task.completed:
                task_text = f"✓ {task_text}"

            if task.due_date:
                task_text += f" | Due: {task.due_date}"
            else:
                task_text += " | No deadline"

            task_text += f" | {task.priority}"

            label = ctk.CTkLabel(
                frame,
                text=task_text,
                anchor="w"
            )

            label.pack(
                side="left",
                fill="x",
                expand=True,
                padx=5
            )

            # Delete button.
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
                padx=10
            )

        completed_count = sum(
            1 for task in tasks if task.completed
        )

        self.status_label.configure(
            text=(
                f"Total: {len(tasks)} | "
                f"Completed: {completed_count} | "
                f"Pending: {len(tasks) - completed_count}"
            )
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

    import queue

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

        except queue.Empty:
            pass

        self.after(100, self.process_events)
    # -------------------------
    # Application shutdown
    # -------------------------

    def on_close(self):

        self.view_model.stop()
        self.destroy()
