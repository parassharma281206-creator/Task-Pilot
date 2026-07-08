"""Task create/edit dialog."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from app.models import Priority, Task, TaskStatus
from app.validators import ValidationError, validate_due_date, validate_title


class TaskForm(tk.Toplevel):
    """Modal task form used for both create and edit workflows."""

    def __init__(
        self,
        master: tk.Misc,
        title: str,
        categories: list[str],
        task: Task | None = None,
    ) -> None:
        super().__init__(master)
        self.title(title)
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()
        self.result: dict[str, str] | None = None
        self.task = task

        self.title_var = tk.StringVar(value=task.title if task else "")
        self.priority_var = tk.StringVar(
            value=task.priority.value if task else Priority.MEDIUM.value
        )
        self.category_var = tk.StringVar(
            value=task.category if task else (categories[0] if categories else "General")
        )
        self.due_date_var = tk.StringVar(value=task.due_date if task else "")
        self.status_var = tk.StringVar(
            value=task.status.value if task else TaskStatus.PENDING.value
        )

        self._build(categories)
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.bind("<Return>", lambda _: self._save())
        self.bind("<Escape>", lambda _: self._cancel())
        self.wait_visibility()
        self.focus_force()
        self.title_entry.focus_set()

    def _build(self, categories: list[str]) -> None:
        frame = ttk.Frame(self, padding=24)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="Title").grid(row=0, column=0, sticky="w")
        self.title_entry = ttk.Entry(frame, textvariable=self.title_var, width=44)
        self.title_entry.grid(row=0, column=1, sticky="ew", pady=(0, 12))

        ttk.Label(frame, text="Description").grid(row=1, column=0, sticky="nw")
        self.description_text = tk.Text(frame, width=44, height=6, wrap="word")
        self.description_text.grid(row=1, column=1, sticky="ew", pady=(0, 12))
        if self.task:
            self.description_text.insert("1.0", self.task.description)

        ttk.Label(frame, text="Priority").grid(row=2, column=0, sticky="w")
        ttk.Combobox(
            frame,
            textvariable=self.priority_var,
            values=[priority.value for priority in Priority],
            state="readonly",
        ).grid(row=2, column=1, sticky="ew", pady=(0, 12))

        ttk.Label(frame, text="Category").grid(row=3, column=0, sticky="w")
        ttk.Combobox(
            frame,
            textvariable=self.category_var,
            values=categories or ["General"],
        ).grid(row=3, column=1, sticky="ew", pady=(0, 12))

        ttk.Label(frame, text="Due Date").grid(row=4, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.due_date_var).grid(
            row=4,
            column=1,
            sticky="ew",
            pady=(0, 12),
        )

        ttk.Label(frame, text="Status").grid(row=5, column=0, sticky="w")
        ttk.Combobox(
            frame,
            textvariable=self.status_var,
            values=[status.value for status in TaskStatus],
            state="readonly",
        ).grid(row=5, column=1, sticky="ew", pady=(0, 18))

        actions = ttk.Frame(frame)
        actions.grid(row=6, column=0, columnspan=2, sticky="e")
        ttk.Button(actions, text="Cancel", command=self._cancel).grid(
            row=0,
            column=0,
            padx=(0, 8),
        )
        ttk.Button(actions, text="Save", command=self._save).grid(row=0, column=1)

    def _save(self) -> None:
        try:
            validate_title(self.title_var.get())
            validate_due_date(self.due_date_var.get())
        except ValidationError as exc:
            messagebox.showerror("Invalid Task", str(exc), parent=self)
            return

        self.result = {
            "title": self.title_var.get(),
            "description": self.description_text.get("1.0", "end").strip(),
            "priority": self.priority_var.get(),
            "category": self.category_var.get(),
            "due_date": self.due_date_var.get(),
            "status": self.status_var.get(),
        }
        self.destroy()

    def _cancel(self) -> None:
        self.result = None
        self.destroy()

