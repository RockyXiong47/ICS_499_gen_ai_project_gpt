import queue
import tkinter as tk
from datetime import datetime
from tkinter import messagebox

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

        # -------------------------
        # Search and filter toolbar
        # -------------------------

        self.toolbar = ctk.CTkFrame(self)
        self.toolbar.pack(
            fill="x",
            padx=20,
            pady=10
        )

        # Search field.
        self.search_input = ctk.CTkEntry(
            self.toolbar,
            placeholder_text="Search tasks..."
        )

        self.search_input.pack(
            fill="x",
            padx=10,
            pady=10
        )

        self.search_input.bind(
            "<KeyRelease>",
            lambda event: self.refresh_tasks()
        )

        # Filter controls.
        self.filter_frame = ctk.CTkFrame(
            self.toolbar,
            fg_color="transparent"
        )

        self.filter_frame.pack(
            fill="x",
            padx=10,
            pady=5
        )

        # Status filter.
        self.status_filter = ctk.CTkOptionMenu(
            self.filter_frame,
            values=[
                "All",
                "Pending",
                "Completed"
            ],
            command=lambda value: self.refresh_tasks()
        )

        self.status_filter.pack(
            side="left",
            padx=5
        )

        # Priority filter.
        self.priority_filter = ctk.CTkOptionMenu(
            self.filter_frame,
            values=[
                "All",
                "Low",
                "Medium",
                "High"
            ],
            command=lambda value: self.refresh_tasks()
        )

        self.priority_filter.pack(
            side="left",
            padx=5
        )

        # Date filter.
        self.date_filter = ctk.CTkOptionMenu(
            self.filter_frame,
            values=[
                "All",
                "Overdue",
                "Due Today",
                "Upcoming",
                "No Deadline"
            ],
            command=lambda value: self.refresh_tasks()
        )

        self.date_filter.pack(
            side="left",
            padx=5
        )

        # Sort selection.
        self.sort_filter = ctk.CTkOptionMenu(
            self.filter_frame,
            values=[
                "Newest First",
                "Due Date",
                "Name",
                "Priority"
            ],
            command=lambda value: self.refresh_tasks()
        )

        self.sort_filter.pack(
            side="right",
            padx=5
        )

        self.undo_button = ctk.CTkButton(
            self,
            text="Undo Last Delete",
            command=self.undo_delete,
            state="disabled",
            width=150
        )

        self.undo_button.pack(
            anchor="e",
            padx=20,
            pady=5
        )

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
        due_date = self.date_input.get().strip()
        priority = self.priority_input.get()

        success = self.view_model.add_task(
            title=title,
            description=description,
            due_date=due_date,
            priority=priority
        )

        if success:
            self.task_input.delete(0, "end")
            self.description_input.delete(0, "end")
            self.date_input.delete(0, "end")

    def edit_task(self, task):

        edit_window = ctk.CTkToplevel(self)

        edit_window.title("Edit Task")
        edit_window.geometry("450x500")
        edit_window.transient(self)
        edit_window.grab_set()

        # Task title.
        ctk.CTkLabel(
            edit_window,
            text="Task Title"
        ).pack(pady=(15, 5))

        title_input = ctk.CTkEntry(
            edit_window,
            width=350
        )

        title_input.pack(pady=5)
        title_input.insert(0, task.title)

        # Description.
        ctk.CTkLabel(
            edit_window,
            text="Description"
        ).pack(pady=(10, 5))

        description_input = ctk.CTkTextbox(
            edit_window,
            width=350,
            height=120
        )

        description_input.pack(pady=5)

        description_input.insert(
            "1.0",
            task.description
        )

        # Due date.
        ctk.CTkLabel(
            edit_window,
            text="Due Date (YYYY-MM-DD)"
        ).pack(pady=(10, 5))

        date_input = ctk.CTkEntry(
            edit_window,
            width=350,
            placeholder_text="YYYY-MM-DD"
        )

        date_input.pack(pady=5)
        date_input.insert(0, task.due_date)

        # Priority.
        ctk.CTkLabel(
            edit_window,
            text="Priority"
        ).pack(pady=(10, 5))

        priority_input = ctk.CTkOptionMenu(
            edit_window,
            values=["Low", "Medium", "High"]
        )

        priority_input.pack(pady=5)
        priority_input.set(task.priority)

        # Save changes.
        def save_changes():

            success = self.view_model.edit_task(
                task_id=task.task_id,
                title=title_input.get(),
                description=description_input.get(
                    "1.0",
                    "end-1c"
                ),
                due_date=date_input.get().strip(),
                priority=priority_input.get()
            )

            if success:
                edit_window.destroy()

            else:
                messagebox.showerror(
                    "Invalid Task",
                    "Please enter a valid title and date."
                )

        save_button = ctk.CTkButton(
            edit_window,
            text="Save Changes",
            command=save_changes
        )

        save_button.pack(pady=20)

    def undo_delete(self):

        success = self.view_model.undo_delete()

        if not success:
            return

        self.undo_button.configure(
            state="normal" if self.view_model.can_undo() else "disabled"
        )

        self.refresh_tasks()

    def set_task_completed(self, task_id, completed):

        self.view_model.set_task_completed(
            task_id,
            completed
        )

    def show_description(self, task):

        description_window = ctk.CTkToplevel(self)

        description_window.title("Task Description")
        description_window.geometry("450x350")

        description_window.transient(self)

        title_label = ctk.CTkLabel(
            description_window,
            text=task.title,
            font=("Arial", 20, "bold")
        )

        title_label.pack(pady=15)

        description_text = ctk.CTkTextbox(
            description_window,
            wrap="word",
            width=400,
            height=220
        )

        description_text.pack(
            padx=15,
            pady=10,
            fill="both",
            expand=True
        )

        description_text.insert(
            "1.0",
            task.description or "No description provided."
        )

        description_text.configure(state="disabled")

        close_button = ctk.CTkButton(
            description_window,
            text="Close",
            command=description_window.destroy
        )

        close_button.pack(pady=10)

    def refresh_tasks(self):

        # Remove previous task widgets.
        for widget in self.task_frame.winfo_children():
            widget.destroy()

        tasks = self.view_model.get_filtered_tasks(
            search_text=self.search_input.get(),
            status_filter=self.status_filter.get(),
            priority_filter=self.priority_filter.get(),
            date_filter=self.date_filter.get(),
            sort_by=self.sort_filter.get()
        )

        for task in tasks:

            # Main task card.
            card = ctk.CTkFrame(
                self.task_frame,
                corner_radius=10
            )

            card.pack(
                fill="x",
                padx=5,
                pady=6
            )

            # -------------------------
            # Header: Checkbox and title
            # -------------------------

            header = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            header.pack(
                fill="x",
                padx=12,
                pady=(10, 5)
            )

            completed_var = tk.BooleanVar(
                value=task.completed
            )

            checkbox = ctk.CTkCheckBox(
                header,
                text="",
                variable=completed_var,
                width=25,
                command=lambda tid=task.task_id,
                               var=completed_var:
                self.set_task_completed(tid, var.get())
            )

            checkbox.pack(side="left", padx=(0, 8))

            title_label = ctk.CTkLabel(
                header,
                text=task.title,
                font=("Arial", 16, "bold"),
                anchor="w"
            )

            title_label.pack(
                side="left",
                fill="x",
                expand=True
            )

            status = "Completed" if task.completed else "Pending"

            status_label = ctk.CTkLabel(
                header,
                text=status,
                text_color="#4CAF50" if task.completed else "#E0A030"
            )

            self.status_label.configure(
                text=(
                    f"Showing {len(tasks)} of "
                    f"{self.view_model.get_task_count()} tasks"
                )
            )

            status_label.pack(side="right", padx=5)

            # -------------------------
            # Description preview
            # -------------------------

            description = task.description or "No description provided."

            description_label = ctk.CTkLabel(
                card,
                text=description,
                font=("Arial", 12),
                text_color="gray",
                anchor="w",
                justify="left",
                wraplength=650
            )

            description_label.pack(
                fill="x",
                padx=45,
                pady=5
            )

            # -------------------------
            # Date and priority categories
            # -------------------------

            details_frame = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            details_frame.pack(
                fill="x",
                padx=40,
                pady=8
            )

            # Due date category.
            date_frame = ctk.CTkFrame(details_frame)

            date_frame.pack(
                side="left",
                fill="x",
                expand=True,
                padx=(0, 5)
            )

            ctk.CTkLabel(
                date_frame,
                text="DUE DATE",
                font=("Arial", 10, "bold"),
                text_color="gray"
            ).pack(padx=10, pady=(5, 0), anchor="w")

            formatted_date = "No deadline"

            if task.due_date:
                try:
                    formatted_date = datetime.strptime(
                        task.due_date,
                        "%Y-%m-%d"
                    ).strftime("%B %d, %Y")
                except ValueError:
                    formatted_date = task.due_date

            ctk.CTkLabel(
                date_frame,
                text=formatted_date,
                font=("Arial", 12)
            ).pack(padx=10, pady=(0, 5), anchor="w")

            # Priority category.
            priority_frame = ctk.CTkFrame(details_frame)

            priority_frame.pack(
                side="left",
                fill="x",
                expand=True,
                padx=(5, 0)
            )

            ctk.CTkLabel(
                priority_frame,
                text="PRIORITY",
                font=("Arial", 10, "bold"),
                text_color="gray"
            ).pack(padx=10, pady=(5, 0), anchor="w")

            priority_colors = {
                "Low": "#4CAF50",
                "Medium": "#E0A030",
                "High": "#D9534F"
            }

            ctk.CTkLabel(
                priority_frame,
                text=task.priority,
                font=("Arial", 12, "bold"),
                text_color=priority_colors.get(
                    task.priority,
                    "gray"
                )
            ).pack(padx=10, pady=(0, 5), anchor="w")

            # -------------------------
            # Action buttons
            # -------------------------

            actions = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            actions.pack(
                fill="x",
                padx=12,
                pady=(5, 10)
            )

            description_button = ctk.CTkButton(
                actions,
                text="View Description",
                width=130,
                command=lambda t=task: self.show_description(t)
            )

            description_button.pack(side="left")

            edit_button = ctk.CTkButton(
                actions,
                text="Edit",
                width=80,
                command=lambda t=task: self.edit_task(t)
            )

            edit_button.pack(
                side="right",
                padx=5
            )

            delete_button = ctk.CTkButton(
                actions,
                text="Delete",
                width=80,
                fg_color="#B22222",
                hover_color="#8B0000",
                command=lambda tid=task.task_id:
                self.delete_task(tid)
            )

            delete_button.pack(side="right")

        # -------------------------
        # Task statistics
        # -------------------------

        completed_count = sum(
            1 for task in tasks if task.completed
        )

        pending_count = len(tasks) - completed_count

        self.status_label.configure(
            text=(
                f"Total: {len(tasks)} | "
                f"Completed: {completed_count} | "
                f"Pending: {pending_count}"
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

    def process_events(self):

        try:
            while True:

                event, message = self.view_model.events.get_nowait()

                if event in ("loaded", "updated"):
                    self.refresh_tasks()

                elif event == "deleted":

                    self.undo_button.configure(
                        state="normal"
                    )

                    self.status_label.configure(
                        text=f"Deleted: {message}"
                    )

                elif event == "restored":

                    self.undo_button.configure(
                        state=(
                            "normal"
                            if self.view_model.can_undo()
                            else "disabled"
                        )
                    )

                    self.refresh_tasks()

                    self.status_label.configure(
                        text=f"Restored: {message}"
                    )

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

            # Schedule exactly one future event check.

        self.after(100, self.process_events)
    # -------------------------
    # Application shutdown
    # -------------------------

    def on_close(self):

        self.view_model.stop()
        self.destroy()
