"""TaskPilot desktop application entry point."""

from __future__ import annotations

import logging
from pathlib import Path
import sys
import tkinter as tk
from tkinter import messagebox

from app.config import AppConfig
from app.controller import TaskController
from app.database import TaskRepository
from app.logger import configure_logging
from app.utils import ensure_runtime_directories, project_root, resolve_app_path
from gui.dashboard import TaskPilotApp


def create_window(config: AppConfig) -> tk.Tk:
    """Create a themed Tk root window."""

    try:
        import ttkbootstrap as tb

        root = tb.Window(themename=config.theme)
    except ImportError:
        root = tk.Tk()
        logging.getLogger("taskpilot").warning(
            "ttkbootstrap is not installed; falling back to Tk defaults."
        )

    root.title(config.app_name)
    root.geometry(f"{config.window.width}x{config.window.height}")
    root.minsize(config.window.min_width, config.window.min_height)
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    return root


def main() -> int:
    """Launch TaskPilot."""

    root_dir = project_root()
    config_path = root_dir / "config.json"
    config = AppConfig.load(config_path)
    ensure_runtime_directories(root_dir)
    logger = configure_logging(resolve_app_path(config.log_path))

    try:
        repository = TaskRepository(resolve_app_path(config.database_path))
        repository.initialize()
        controller = TaskController(
            repository,
            default_category=config.default_category,
            logger=logger,
        )
        root = create_window(config)
        TaskPilotApp(root, controller, config, config_path)
        logger.info("TaskPilot started")
        root.mainloop()
        return 0
    except Exception as exc:
        logger.exception("Fatal application error")
        messagebox.showerror("TaskPilot Error", str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())

