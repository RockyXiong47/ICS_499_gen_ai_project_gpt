
# main.py

import customtkinter as ctk

from view.PlannerView import PlannerView
from view_model.PlannerViewModel import PlannerViewModel


def main():

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    # Create ViewModel.
    view_model = PlannerViewModel()

    # Load saved planner data and start background saving.
    view_model.start()

    # Create GUI.
    app = PlannerView(view_model)

    # Run application.
    app.mainloop()


if __name__ == "__main__":
    main()
