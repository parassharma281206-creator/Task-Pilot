"""Statistics page for TaskPilot."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from app.controller import TaskController
from gui.widgets import StatCard


class StatisticsPage(ttk.Frame):
    """Progress and workload statistics view."""

    def __init__(self, master: tk.Misc, controller: TaskController) -> None:
        super().__init__(master, padding=24)
        self.controller = controller
        self.columnconfigure((0, 1, 2), weight=1, uniform="cards")
        self.rowconfigure(2, weight=1)
        self.cards: dict[str, StatCard] = {}
        self.progress_var = tk.DoubleVar(value=0)
        self._build()

    def _build(self) -> None:
        ttk.Label(
            self,
            text="Progress Statistics",
            font=("Segoe UI", 20, "bold"),
        ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 18))

        for index, (key, label, color) in enumerate(
            [
                ("total", "Total Tasks", "#0d6efd"),
                ("complete", "Completed", "#198754"),
                ("overdue", "Overdue", "#dc3545"),
            ]
        ):
            card = StatCard(self, label, "0", color)
            card.grid(row=1, column=index, sticky="ew", padx=(0 if index == 0 else 8, 0))
            self.cards[key] = card

        progress_frame = ttk.Frame(self, padding=(0, 24, 0, 0))
        progress_frame.grid(row=2, column=0, columnspan=3, sticky="new")
        progress_frame.columnconfigure(0, weight=1)

        ttk.Label(
            progress_frame,
            text="Completion Rate",
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w")
        ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
        ).grid(row=1, column=0, sticky="ew", pady=(8, 18))

        self.priority_summary = ttk.Label(progress_frame, text="")
        self.priority_summary.grid(row=2, column=0, sticky="w")

    def refresh(self) -> None:
        """Refresh statistics from the controller."""

        stats = self.controller.statistics()
        total = int(stats["total"])
        complete = int(stats["complete"])
        for key in ("total", "complete", "overdue"):
            self.cards[key].update_value(str(stats[key]))

        completion_rate = (complete / total * 100) if total else 0
        self.progress_var.set(completion_rate)
        by_priority = stats.get("by_priority", {})
        priority_text = " | ".join(
            f"{priority}: {count}" for priority, count in sorted(by_priority.items())
        )
        self.priority_summary.configure(text=priority_text or "No priority data yet.")

