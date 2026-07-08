"""Configuration loading and persistence for TaskPilot."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class WindowConfig:
    """Window geometry settings."""

    width: int = 1180
    height: int = 760
    min_width: int = 980
    min_height: int = 640


@dataclass(slots=True)
class AppConfig:
    """Runtime configuration loaded from config.json."""

    app_name: str = "TaskPilot"
    database_path: str = "database/taskpilot.db"
    log_path: str = "logs/taskpilot.log"
    theme: str = "flatly"
    default_category: str = "General"
    date_format: str = "%Y-%m-%d"
    window: WindowConfig = field(default_factory=WindowConfig)

    @classmethod
    def load(cls, path: Path) -> "AppConfig":
        """Load configuration, creating a default file when missing."""

        if not path.exists():
            config = cls()
            config.save(path)
            return config

        with path.open("r", encoding="utf-8") as file:
            raw = json.load(file)

        window = WindowConfig(**raw.get("window", {}))
        return cls(
            app_name=raw.get("app_name", cls.app_name),
            database_path=raw.get("database_path", cls.database_path),
            log_path=raw.get("log_path", cls.log_path),
            theme=raw.get("theme", cls.theme),
            default_category=raw.get("default_category", cls.default_category),
            date_format=raw.get("date_format", cls.date_format),
            window=window,
        )

    def save(self, path: Path) -> None:
        """Persist configuration as formatted JSON."""

        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(asdict(self), file, indent=2)
            file.write("\n")

    def update(self, **changes: Any) -> None:
        """Apply validated shallow updates from the settings screen."""

        for key, value in changes.items():
            if not hasattr(self, key):
                raise AttributeError(f"Unknown configuration key: {key}")
            setattr(self, key, value)

