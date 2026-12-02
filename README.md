# Gen AI Planner

A desktop task-planning application built with **Python** and **CustomTkinter**. The application allows users to create, manage, search, filter, and organize tasks through a graphical user interface.

Task information is stored locally using JSON, allowing tasks to remain available when the application is closed and reopened.

## Features

### Task Management
- Create tasks with a title and description.
- Assign a due date using the `YYYY-MM-DD` format.
- Assign a priority level: Low, Medium, or High.
- Mark tasks as completed or pending.
- Edit existing tasks.
- Delete tasks.
- Undo the most recent deletion during the current application session.

### Search and Filtering
- Search tasks by title or description.
- Filter tasks by completion status:
  - All
  - Pending
  - Completed
- Filter tasks by priority:
  - All
  - Low
  - Medium
  - High
- Filter tasks by due date:
  - All
  - Overdue
  - Due Today
  - Upcoming
  - No Deadline

### Task Sorting

Tasks can be sorted using the following options:

- **Newest First:** Displays recently created tasks first.
- **Due Date:** Displays tasks with the earliest due dates first. Tasks without a valid due date appear last.
- **Name:** Sorts tasks alphabetically by title.
- **Priority:** Sorts tasks from High to Low priority.

### Data Persistence
- Stores task information in a local JSON file.
- Automatically saves changes using a background worker thread.
- Loads previously saved tasks when the application starts.
- Uses a final save during application shutdown to preserve changes.

## Technologies Used

- **Python** – Application logic and data management.
- **CustomTkinter** – Graphical user interface.
- **Tkinter** – GUI variables and event handling.
- **JSON** – Local data storage.
- **Threading** – Background saving.
- **Dataclasses** – Task data representation.
- **UUID** – Unique task identification.

## Project Structure

```text
Gen-AI-Project/
│
├── main.py
│
├── models/
│   ├── Task.py
│   └── Planner.py
│
├── parser_exporter/
│   ├── JsonParser.py
│   └── JsonExporter.py
│
├── storage/
│   └── PlannerStorage.py
│
├── view/
│   └── PlannerView.py
│
├── view_model/
│   └── PlannerViewModel.py
│
└── data/
    └── planner.json
```

### Architecture

The application follows the **Model-View-ViewModel (MVVM)** architectural pattern.

| Component | Responsibility |
|---|---|
| Model | Represents tasks and manages the planner's task collection. |
| View | Displays the graphical interface and handles user interactions. |
| ViewModel | Handles application logic, task operations, filtering, sorting, and communication between the View and Model. |
| Storage | Handles loading and saving planner information. |
| Parser/Exporter | Reads and writes JSON data. |

## Installation

### 1. Install Python

Install Python 3.10 or later.

### 2. Clone the Repository

```bash
git clone <repository-url>
cd Gen-AI-Project
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment.

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux/macOS:**
```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install customtkinter
```

## Running the Application

From the project's root directory, execute:

```bash
python main.py
```

The planner window should open, allowing you to create and manage tasks.

## Data Storage

Planner information is stored in:

```text
data/planner.json
```

The JSON file contains the saved tasks and their associated information, including:

- Task ID
- Title
- Description
- Due date
- Priority
- Completion status
- Creation timestamp

The application creates the data directory and initializes an empty planner file when no save file exists.

**Important:** Keep `data/planner.json` if you want to preserve your saved tasks. Deleting this file removes the locally stored planner data.

## Usage

1. Launch the application using `main.py`.
2. Enter a task title and optional description.
3. Enter a due date in `YYYY-MM-DD` format if needed.
4. Select a priority.
5. Select **Add Task**.
6. Use the search and filter controls to find tasks.
7. Use the Edit button to modify an existing task.
8. Use the checkbox to change a task's completion status.
9. Use Delete to remove a task.
10. Use Undo Last Delete to restore the most recently deleted task during the current session.

## Future Improvements

Potential future enhancements include:

- Task categories and tags.
- Recurring tasks.
- Calendar-based task views.
- Task reminders and notifications.
- Exporting and importing planner data.
- Persistent deletion history.
- Improved task statistics and progress tracking.
- Customizable application themes.

## License

This project was developed as part of a Gen AI project. Add a license here if the project is distributed publicly.