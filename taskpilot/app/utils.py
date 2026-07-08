"""General utility helpers."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path


def project_root() -> Path:
    """Return the repository root directory."""

    return Path(__file__).resolve().parents[1]


def resolve_app_path(path_value: str) -> Path:
    """Resolve a config path relative to the repository root."""

    path = Path(path_value).expanduser()
    if path.is_absolute():
        return path
    return project_root() / path


def ensure_runtime_directories(root: Path) -> None:
    """Create runtime directories expected by the desktop app."""

    for folder in ("database", "logs", "screenshots"):
        (root / folder).mkdir(parents=True, exist_ok=True)


def today_iso() -> str:
    """Return today's date in ISO format."""

    return date.today().isoformat()


def format_display_date(value: str | None) -> str:
    """Format dates for table display."""

    if not value:
        return "-"
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%d %b %Y")
    except ValueError:
        return value

