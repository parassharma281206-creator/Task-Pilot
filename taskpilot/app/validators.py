"""Validation helpers for user-supplied task data."""

from __future__ import annotations

from datetime import datetime

from app.models import Priority, TaskStatus


class ValidationError(ValueError):
    """Raised when user input does not satisfy application rules."""


def validate_title(title: str) -> str:
    """Validate and normalize a task title."""

    normalized = title.strip()
    if not normalized:
        raise ValidationError("Task title is required.")
    if len(normalized) > 120:
        raise ValidationError("Task title must be 120 characters or fewer.")
    return normalized


def normalize_optional_text(value: str | None, max_length: int = 500) -> str:
    """Normalize optional text fields and enforce a length limit."""

    normalized = (value or "").strip()
    if len(normalized) > max_length:
        raise ValidationError(f"Text must be {max_length} characters or fewer.")
    return normalized


def normalize_category(category: str | None, fallback: str = "General") -> str:
    """Normalize a category value."""

    normalized = (category or "").strip() or fallback
    if len(normalized) > 60:
        raise ValidationError("Category must be 60 characters or fewer.")
    return normalized


def validate_due_date(value: str | None) -> str | None:
    """Validate an ISO due date string."""

    normalized = (value or "").strip()
    if not normalized:
        return None

    try:
        datetime.strptime(normalized, "%Y-%m-%d")
    except ValueError as exc:
        raise ValidationError("Due date must use YYYY-MM-DD format.") from exc
    return normalized


def validate_priority(value: str | Priority) -> Priority:
    """Validate priority enum input."""

    if isinstance(value, Priority):
        return value
    try:
        return Priority(value)
    except ValueError as exc:
        raise ValidationError(f"Unsupported priority: {value}") from exc


def validate_status(value: str | TaskStatus) -> TaskStatus:
    """Validate task status enum input."""

    if isinstance(value, TaskStatus):
        return value
    try:
        return TaskStatus(value)
    except ValueError as exc:
        raise ValidationError(f"Unsupported task status: {value}") from exc

