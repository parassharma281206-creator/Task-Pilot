"""CSV import and export support."""

from __future__ import annotations

import csv
from pathlib import Path

from app.models import Priority, Task, TaskStatus
from app.validators import (
    normalize_category,
    normalize_optional_text,
    validate_due_date,
    validate_priority,
    validate_status,
    validate_title,
)


CSV_FIELDS = [
    "title",
    "description",
    "priority",
    "category",
    "due_date",
    "status",
]


def export_tasks_to_csv(path: Path, tasks: list[Task]) -> None:
    """Export tasks to a CSV file."""

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for task in tasks:
            writer.writerow(
                {
                    "title": task.title,
                    "description": task.description,
                    "priority": task.priority.value,
                    "category": task.category,
                    "due_date": task.due_date or "",
                    "status": task.status.value,
                }
            )


def import_tasks_from_csv(path: Path, default_category: str = "General") -> list[Task]:
    """Import and validate tasks from a CSV file."""

    with path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = sorted(set(CSV_FIELDS) - set(reader.fieldnames or []))
        if missing:
            raise ValueError(f"CSV file is missing columns: {', '.join(missing)}")

        tasks: list[Task] = []
        for row_number, row in enumerate(reader, start=2):
            try:
                tasks.append(
                    Task(
                        title=validate_title(row.get("title", "")),
                        description=normalize_optional_text(
                            row.get("description", "")
                        ),
                        priority=validate_priority(
                            row.get("priority") or Priority.MEDIUM.value
                        ),
                        category=normalize_category(
                            row.get("category"), default_category
                        ),
                        due_date=validate_due_date(row.get("due_date")),
                        status=validate_status(
                            row.get("status") or TaskStatus.PENDING.value
                        ),
                    )
                )
            except ValueError as exc:
                raise ValueError(f"Invalid CSV row {row_number}: {exc}") from exc
        return tasks

