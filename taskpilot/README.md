# TaskPilot - Desktop Productivity Manager

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter%20%2B%20ttkbootstrap-7952B3)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

TaskPilot is a modern Python desktop productivity manager for planning,
tracking, filtering, and exporting daily work. It was developed for
**DevAlpha Technologies Internship - Task 3: Application Development**.

The application demonstrates modular desktop architecture, local data
management, clean separation of concerns, type-hinted Python, SQLite
persistence, logging, and a polished Tkinter user interface.

## Features

- Modern responsive Tkinter interface with ttkbootstrap theme support
- Sidebar navigation with Dashboard, Statistics, and Settings pages
- Create, edit, delete, complete, and reopen tasks
- Priorities, categories, due dates, and status tracking
- Search, filter, and sort task lists
- Dashboard cards and progress statistics
- Local SQLite database with indexed task queries
- CSV export and import
- JSON-based application configuration
- Rotating file logging
- Cross-platform Python 3.11+ support
- Unit tests for controller, repository, and CSV workflows

## Screenshots

Screenshots can be added to the `screenshots/` directory after running the
desktop application.

## Folder Structure

```text
taskpilot/
├── app/
│   ├── config.py
│   ├── controller.py
│   ├── database.py
│   ├── exporters.py
│   ├── logger.py
│   ├── models.py
│   ├── utils.py
│   └── validators.py
├── assets/
├── database/
├── gui/
│   ├── dashboard.py
│   ├── settings.py
│   ├── statistics.py
│   ├── task_form.py
│   └── widgets.py
├── logs/
├── screenshots/
├── tests/
├── config.json
├── main.py
├── requirements.txt
└── README.md
```

## Technologies Used

- Python 3.11+
- Tkinter
- ttkbootstrap
- SQLite
- unittest
- CSV and JSON standard-library modules
- Rotating file logging

## Installation

```bash
git clone https://github.com/your-username/taskpilot.git
cd taskpilot
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run the desktop application:

```bash
python main.py
```

Run the test suite:

```bash
python -m unittest discover -s tests
```

## Database Structure

TaskPilot stores data in `database/taskpilot.db`.

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    priority TEXT NOT NULL,
    category TEXT NOT NULL,
    due_date TEXT,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
```

Indexes:

- `idx_tasks_status_due_date` for dashboard and due-date workflows
- `idx_tasks_category` for category filtering

## Configuration

Application behavior is controlled through `config.json`:

- `database_path`: SQLite database location
- `log_path`: rotating log file path
- `theme`: ttkbootstrap theme name
- `default_category`: fallback category for new tasks
- `window`: default and minimum window dimensions

## Future Improvements

- Recurring tasks and reminders
- Calendar view
- Drag-and-drop task ordering
- Tag support
- Encrypted backups
- Packaging with PyInstaller
- Optional sync backend

## Contributing

Contributions are welcome. Please keep changes focused, add tests for behavior
changes, and verify the application manually before opening a pull request.

1. Fork the repository.
2. Create a feature branch.
3. Make your change with tests.
4. Run `python -m unittest discover -s tests`.
5. Open a pull request with a clear description.

## License

This project is licensed under the MIT License.

## Author

Developed for **DevAlpha Technologies Internship**  
**Task 3 - Application Development**

