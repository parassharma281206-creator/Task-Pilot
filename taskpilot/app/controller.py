"""Application controller coordinating validation, persistence, and IO."""

from __future__ import annotations

import logging
from pathlib import Path

from app.database import TaskRepository
from app.exporters import export_tasks_to_csv, import_tasks_from_csv
from app.models import Priority, Task, TaskStatus
from app.validators import (
    normalize_category,
    normalize_optional_text,
    validate_due_date,
    validate_priority,
    validate_status,
    validate_title,
)


class TaskController:
    """High-level use cases consumed by the GUI and tests."""

    def __init__(
        self,
        repository: TaskRepository,
        default_category: str = "General",
        logger: logging.Logger | None = None,
    ) -> None:
        self.repository = repository
        self.default_category = default_category
        self.logger = logger or logging.getLogger("taskpilot")

    def add_task(
        self,
        title: str,
        description: str = "",
        priority: str | Priority = Priority.MEDIUM,
        category: str | None = None,
        due_date: str | None = None,
    ) -> Task:
        """Create a validated task."""

        task = Task(
            title=validate_title(title),
            description=normalize_optional_text(description),
            priority=validate_priority(priority),
            category=normalize_category(category, self.default_category),
            due_date=validate_due_date(due_date),
        )
        created = self.repository.create_task(task)
        self.logger.info("Created task %s: %s", created.id, created.title)
        return created

    def update_task(
        self,
        task_id: int,
        title: str,
        description: str,
        priority: str | Priority,
        category: str | None,
        due_date: str | None,
        status: str | TaskStatus,
    ) -> Task:
        """Update an existing task."""

        existing = self.repository.get_task(task_id)
        if existing is None:
            raise LookupError(f"Task not found: {task_id}")

        existing.title = validate_title(title)
        existing.description = normalize_optional_text(description)
        existing.priority = validate_priority(priority)
        existing.category = normalize_category(category, self.default_category)
        existing.due_date = validate_due_date(due_date)
        existing.status = validate_status(status)

        updated = self.repository.update_task(existing)
        self.logger.info("Updated task %s", updated.id)
        return updated

    def delete_task(self, task_id: int) -> None:
        """Delete a task."""

        self.repository.delete_task(task_id)
        self.logger.info("Deleted task %s", task_id)

    def toggle_task_status(self, task_id: int) -> Task:
        """Toggle a task between pending and complete."""

        existing = self.repository.get_task(task_id)
        if existing is None:
            raise LookupError(f"Task not found: {task_id}")
        next_status = (
            TaskStatus.PENDING if existing.is_complete else TaskStatus.COMPLETE
        )
        updated = self.repository.set_status(task_id, next_status)
        self.logger.info("Changed task %s status to %s", task_id, next_status.value)
        return updated

    def list_tasks(
        self,
        search: str = "",
        status: str | None = None,
        category: str | None = None,
        priority: str | None = None,
        sort_by: str = "created_at",
        sort_order: str = "DESC",
    ) -> list[Task]:
        """Return tasks using user-facing filter values."""

        status_filter = None if not status or status == "All" else validate_status(status)
        priority_filter = (
            None if not priority or priority == "All" else validate_priority(priority)
        )
        category_filter = None if not category or category == "All" else category
        return self.repository.list_tasks(
            search=search,
            status=status_filter,
            category=category_filter,
            priority=priority_filter,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    def get_task(self, task_id: int) -> Task | None:
        """Return a task by id."""

        return self.repository.get_task(task_id)

    def categories(self) -> list[str]:
        """Return categories including the configured default."""

        categories = self.repository.list_categories()
        if self.default_category not in categories:
            categories.insert(0, self.default_category)
        return categories

    def statistics(self) -> dict[str, int | dict[str, int]]:
        """Return progress statistics."""

        return self.repository.statistics()

    def export_csv(self, path: Path) -> int:
        """Export all tasks to CSV and return the number written."""

        tasks = self.repository.list_tasks(sort_by="created_at", sort_order="DESC")
        export_tasks_to_csv(path, tasks)
        self.logger.info("Exported %s tasks to %s", len(tasks), path)
        return len(tasks)

    def import_csv(self, path: Path) -> int:
        """Import tasks from CSV and return the number created."""

        tasks = import_tasks_from_csv(path, self.default_category)
        for task in tasks:
            self.repository.create_task(task)
        self.logger.info("Imported %s tasks from %s", len(tasks), path)
        return len(tasks)

