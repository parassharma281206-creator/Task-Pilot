"""SQLite persistence for TaskPilot."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime
import sqlite3
from pathlib import Path
from typing import Iterator

from app.models import Priority, Task, TaskStatus
from app.utils import today_iso


SORT_COLUMNS = {
    "title": "LOWER(title)",
    "priority": "priority",
    "category": "LOWER(category)",
    "due_date": "due_date",
    "created_at": "created_at",
    "updated_at": "updated_at",
    "status": "status",
}


class TaskRepository:
    """Repository that owns all SQLite access for tasks."""

    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Yield a configured SQLite connection."""

        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON;")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        """Create database tables and indexes."""

        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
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
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_tasks_status_due_date
                ON tasks(status, due_date);
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_tasks_category
                ON tasks(category);
                """
            )

    def create_task(self, task: Task) -> Task:
        """Insert a task and return it with generated metadata."""

        now = datetime.now().isoformat(timespec="seconds")
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO tasks (
                    title, description, priority, category, due_date,
                    status, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    task.title,
                    task.description,
                    task.priority.value,
                    task.category,
                    task.due_date,
                    task.status.value,
                    now,
                    now,
                ),
            )
            task.id = int(cursor.lastrowid)
            task.created_at = now
            task.updated_at = now
            return task

    def update_task(self, task: Task) -> Task:
        """Update an existing task."""

        if task.id is None:
            raise ValueError("Task id is required for updates.")

        now = datetime.now().isoformat(timespec="seconds")
        with self.connect() as connection:
            cursor = connection.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, priority = ?, category = ?,
                    due_date = ?, status = ?, updated_at = ?
                WHERE id = ?;
                """,
                (
                    task.title,
                    task.description,
                    task.priority.value,
                    task.category,
                    task.due_date,
                    task.status.value,
                    now,
                    task.id,
                ),
            )
            if cursor.rowcount == 0:
                raise LookupError(f"Task not found: {task.id}")
            task.updated_at = now
            return task

    def delete_task(self, task_id: int) -> None:
        """Delete a task by id."""

        with self.connect() as connection:
            cursor = connection.execute("DELETE FROM tasks WHERE id = ?;", (task_id,))
            if cursor.rowcount == 0:
                raise LookupError(f"Task not found: {task_id}")

    def get_task(self, task_id: int) -> Task | None:
        """Return a task by id, or None when missing."""

        with self.connect() as connection:
            row = connection.execute(
                "SELECT * FROM tasks WHERE id = ?;",
                (task_id,),
            ).fetchone()
            return Task.from_row(row) if row else None

    def list_tasks(
        self,
        search: str = "",
        status: TaskStatus | None = None,
        category: str | None = None,
        priority: Priority | None = None,
        sort_by: str = "created_at",
        sort_order: str = "DESC",
    ) -> list[Task]:
        """List tasks using optional filters and safe sort clauses."""

        conditions: list[str] = []
        params: list[str] = []

        if search.strip():
            token = f"%{search.strip()}%"
            conditions.append(
                "(title LIKE ? OR description LIKE ? OR category LIKE ?)"
            )
            params.extend([token, token, token])

        if status is not None:
            conditions.append("status = ?")
            params.append(status.value)

        if category:
            conditions.append("category = ?")
            params.append(category)

        if priority is not None:
            conditions.append("priority = ?")
            params.append(priority.value)

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        sort_column = SORT_COLUMNS.get(sort_by, SORT_COLUMNS["created_at"])
        direction = "ASC" if sort_order.upper() == "ASC" else "DESC"

        query = f"""
            SELECT * FROM tasks
            {where_clause}
            ORDER BY {sort_column} {direction}, id DESC;
        """

        with self.connect() as connection:
            rows = connection.execute(query, params).fetchall()
            return [Task.from_row(row) for row in rows]

    def set_status(self, task_id: int, status: TaskStatus) -> Task:
        """Change the status of a task and return the updated record."""

        existing = self.get_task(task_id)
        if existing is None:
            raise LookupError(f"Task not found: {task_id}")
        existing.status = status
        return self.update_task(existing)

    def list_categories(self) -> list[str]:
        """Return unique task categories."""

        with self.connect() as connection:
            rows = connection.execute(
                "SELECT DISTINCT category FROM tasks ORDER BY LOWER(category);"
            ).fetchall()
            return [row["category"] for row in rows if row["category"]]

    def statistics(self) -> dict[str, int | dict[str, int]]:
        """Return dashboard statistics."""

        today = today_iso()
        with self.connect() as connection:
            total = connection.execute("SELECT COUNT(*) AS count FROM tasks;").fetchone()
            complete = connection.execute(
                "SELECT COUNT(*) AS count FROM tasks WHERE status = ?;",
                (TaskStatus.COMPLETE.value,),
            ).fetchone()
            overdue = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM tasks
                WHERE status = ? AND due_date IS NOT NULL AND due_date < ?;
                """,
                (TaskStatus.PENDING.value, today),
            ).fetchone()
            due_today = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM tasks
                WHERE status = ? AND due_date = ?;
                """,
                (TaskStatus.PENDING.value, today),
            ).fetchone()
            priority_rows = connection.execute(
                """
                SELECT priority, COUNT(*) AS count
                FROM tasks
                GROUP BY priority;
                """
            ).fetchall()

        total_count = int(total["count"])
        complete_count = int(complete["count"])
        return {
            "total": total_count,
            "complete": complete_count,
            "pending": total_count - complete_count,
            "overdue": int(overdue["count"]),
            "due_today": int(due_today["count"]),
            "by_priority": {
                row["priority"]: int(row["count"]) for row in priority_rows
            },
        }

