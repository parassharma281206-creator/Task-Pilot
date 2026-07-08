"""Settings page for TaskPilot."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

from app.config import AppConfig


THEMES = [
    "flatly",
    "darkly",
    "cosmo",
    "litera",
    "superhero",
    "cyborg",
]


class SettingsPage(ttk.Frame):
    """Application settings view."""

    def __init__(
        self,
        master: tk.Misc,
        config: AppConfig,
        config_path: Path,
        on_theme_change,
    ) -> None:
        super().__init__(master, padding=24)
        self.config = config
        self.config_path = config_path
        self.on_theme_change = on_theme_change
        self.theme_var = tk.StringVar(value=config.theme)
        self.category_var = tk.StringVar(value=config.default_category)
        self._build()

    def _build(self) -> None:
        self.columnconfigure(1, weight=1)
        ttk.Label(
            self,
            text="Settings",
            font=("Segoe UI", 20, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 22))

        ttk.Label(self, text="Theme").grid(row=1, column=0, sticky="w")
        ttk.Combobox(
            self,
            textvariable=self.theme_var,
            values=THEMES,
            state="readonly",
        ).grid(row=1, column=1, sticky="ew", pady=(0, 14))

        ttk.Label(self, text="Default Category").grid(row=2, column=0, sticky="w")
        ttk.Entry(self, textvariable=self.category_var).grid(
            row=2,
            column=1,
            sticky="ew",
            pady=(0, 14),
        )

        ttk.Label(self, text="Database").grid(row=3, column=0, sticky="w")
        ttk.Label(self, text=self.config.database_path).grid(
            row=3,
            column=1,
            sticky="w",
            pady=(0, 14),
        )

        ttk.Button(self, text="Save Settings", command=self._save).grid(
            row=4,
            column=1,
            sticky="e",
            pady=(12, 0),
        )

    def _save(self) -> None:
        category = self.category_var.get().strip() or "General"
        self.config.theme = self.theme_var.get()
        self.config.default_category = category
        self.config.save(self.config_path)
        self.on_theme_change(self.config.theme)
        messagebox.showinfo("Settings Saved", "Settings have been saved.", parent=self)

