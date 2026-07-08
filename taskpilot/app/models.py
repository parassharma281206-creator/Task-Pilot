"""Domain models for tasks."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from sqlite3 import Row


class Priority(str, Enum):
    """Supported task priorities."""

    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    URGENT = "Urgent"


class TaskStatus(str, Enum):
    """Supported task statuses."""

    PENDING = "Pending"
    COMPLETE = "Complete"


@dataclass(slots=True)
class Task:
    """A user task managed by TaskPilot."""

    title: str
    description: str = ""
    priority: Priority = Priority.MEDIUM
    category: str = "General"
    due_date: str | None = None
    status: TaskStatus = TaskStatus.PENDING
    id: int | None = None
    created_at: str | None = None
    updated_at: str | None = None

    @classmethod
    def from_row(cls, row: Row) -> "Task":
        """Create a task from a sqlite row."""

        return cls(
            id=row["id"],
            title=row["title"],
            description=row["description"] or "",
            priority=Priority(row["priority"]),
            category=row["category"] or "General",
            due_date=row["due_date"],
            status=TaskStatus(row["status"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    @property
    def is_complete(self) -> bool:
        """Return whether this task is complete."""

        return self.status == TaskStatus.COMPLETE

    def mark_updated(self) -> None:
        """Refresh the updated timestamp for in-memory changes."""

        self.updated_at = datetime.now().isoformat(timespec="seconds")

