"""Reusable Tkinter widgets for TaskPilot."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class StatCard(ttk.Frame):
    """Small dashboard card used for summary metrics."""

    def __init__(self, master: tk.Misc, title: str, value: str, accent: str) -> None:
        super().__init__(master, padding=16, style="Card.TFrame")
        self.columnconfigure(0, weight=1)

        self.value_label = ttk.Label(
            self,
            text=value,
            font=("Segoe UI", 22, "bold"),
            foreground=accent,
        )
        self.value_label.grid(row=0, column=0, sticky="w")

        ttk.Label(
            self,
            text=title,
            font=("Segoe UI", 10),
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

    def update_value(self, value: str) -> None:
        """Update the displayed metric."""

        self.value_label.configure(text=value)


class StatusBar(ttk.Frame):
    """Simple status bar displayed at the bottom of the app."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=(12, 6))
        self.columnconfigure(0, weight=1)
        self.message = tk.StringVar(value="Ready")
        ttk.Label(self, textvariable=self.message).grid(row=0, column=0, sticky="w")

    def set(self, message: str) -> None:
        """Set a short status message."""

        self.message.set(message)


def configure_treeview_columns(tree: ttk.Treeview) -> None:
    """Apply consistent table column sizing."""

    tree.heading("title", text="Task")
    tree.heading("status", text="Status")
    tree.heading("priority", text="Priority")
    tree.heading("category", text="Category")
    tree.heading("due_date", text="Due Date")

    tree.column("title", width=360, minwidth=220, stretch=True)
    tree.column("status", width=110, minwidth=90, stretch=False)
    tree.column("priority", width=100, minwidth=80, stretch=False)
    tree.column("category", width=150, minwidth=110, stretch=False)
    tree.column("due_date", width=120, minwidth=110, stretch=False)

