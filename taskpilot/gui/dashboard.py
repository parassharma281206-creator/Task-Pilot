"""Main desktop interface for TaskPilot."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from app.config import AppConfig
from app.controller import TaskController
from app.models import Priority, TaskStatus
from app.utils import format_display_date
from gui.settings import SettingsPage
from gui.statistics import StatisticsPage
from gui.task_form import TaskForm
from gui.widgets import StatCard, StatusBar, configure_treeview_columns


class TaskPilotApp(ttk.Frame):
    """Root application frame with navigation and feature pages."""

    def __init__(
        self,
        master: tk.Tk,
        controller: TaskController,
        config: AppConfig,
        config_path: Path,
    ) -> None:
        super().__init__(master)
        self.master = master
        self.controller = controller
        self.config = config
        self.config_path = config_path
        self.selected_task_id: int | None = None
        self.search_var = tk.StringVar()
        self.status_filter_var = tk.StringVar(value="All")
        self.priority_filter_var = tk.StringVar(value="All")
        self.category_filter_var = tk.StringVar(value="All")
        self.sort_var = tk.StringVar(value="created_at")
        self.sort_order_var = tk.StringVar(value="DESC")
        self.cards: dict[str, StatCard] = {}

        self.grid(row=0, column=0, sticky="nsew")
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._configure_styles()
        self._build_sidebar()
        self._build_content()
        self._build_status_bar()
        self.show_dashboard()

    def _configure_styles(self) -> None:
        style = ttk.Style()
        style.configure("Sidebar.TFrame", padding=0)
        style.configure("Card.TFrame", relief="solid", borderwidth=1)
        style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"))
        style.configure("Sidebar.TButton", anchor="w", padding=(14, 10))

    def _build_sidebar(self) -> None:
        sidebar = ttk.Frame(self, width=220, padding=(16, 20), style="Sidebar.TFrame")
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)
        sidebar.columnconfigure(0, weight=1)

        ttk.Label(
            sidebar,
            text="TaskPilot",
            font=("Segoe UI", 20, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 24))

        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Statistics", self.show_statistics),
            ("Settings", self.show_settings),
        ]
        for index, (label, command) in enumerate(buttons, start=1):
            ttk.Button(
                sidebar,
                text=label,
                command=command,
                style="Sidebar.TButton",
            ).grid(row=index, column=0, sticky="ew", pady=(0, 8))

    def _build_content(self) -> None:
        self.content = ttk.Frame(self)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)

    def _build_status_bar(self) -> None:
        self.status_bar = StatusBar(self.master)
        self.status_bar.grid(row=1, column=0, sticky="ew")

    def _clear_content(self) -> None:
        for child in self.content.winfo_children():
            child.destroy()

    def show_dashboard(self) -> None:
        """Show the main dashboard page."""

        self._clear_content()
        page = ttk.Frame(self.content, padding=24)
        page.grid(row=0, column=0, sticky="nsew")
        page.columnconfigure(0, weight=1)
        page.rowconfigure(3, weight=1)

        self._build_dashboard_header(page)
        self._build_cards(page)
        self._build_filters(page)
        self._build_table(page)
        self.refresh_tasks()

    def _build_dashboard_header(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Dashboard", style="Title.TLabel").grid(
            row=0,
            column=0,
            sticky="w",
        )
        ttk.Button(header, text="Import CSV", command=self.import_csv).grid(
            row=0,
            column=1,
            padx=(0, 8),
        )
        ttk.Button(header, text="Export CSV", command=self.export_csv).grid(
            row=0,
            column=2,
            padx=(0, 8),
        )
        ttk.Button(header, text="Add Task", command=self.add_task).grid(
            row=0,
            column=3,
        )

    def _build_cards(self, parent: ttk.Frame) -> None:
        cards = ttk.Frame(parent)
        cards.grid(row=1, column=0, sticky="ew", pady=(0, 18))
        cards.columnconfigure((0, 1, 2, 3), weight=1, uniform="cards")
        definitions = [
            ("total", "Total Tasks", "#0d6efd"),
            ("pending", "Pending", "#fd7e14"),
            ("complete", "Complete", "#198754"),
            ("overdue", "Overdue", "#dc3545"),
        ]
        for index, (key, title, color) in enumerate(definitions):
            card = StatCard(cards, title, "0", color)
            card.grid(row=0, column=index, sticky="ew", padx=(0 if index == 0 else 8, 0))
            self.cards[key] = card

    def _build_filters(self, parent: ttk.Frame) -> None:
        filters = ttk.Frame(parent)
        filters.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        filters.columnconfigure(0, weight=1)

        search = ttk.Entry(filters, textvariable=self.search_var)
        search.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        search.insert(0, "")
        search.bind("<KeyRelease>", lambda _: self.refresh_tasks())

        ttk.Combobox(
            filters,
            textvariable=self.status_filter_var,
            values=["All", *[status.value for status in TaskStatus]],
            state="readonly",
            width=12,
        ).grid(row=0, column=1, padx=(0, 8))
        ttk.Combobox(
            filters,
            textvariable=self.priority_filter_var,
            values=["All", *[priority.value for priority in Priority]],
            state="readonly",
            width=12,
        ).grid(row=0, column=2, padx=(0, 8))
        self.category_combo = ttk.Combobox(
            filters,
            textvariable=self.category_filter_var,
            values=["All", *self.controller.categories()],
            state="readonly",
            width=16,
        )
        self.category_combo.grid(row=0, column=3, padx=(0, 8))
        ttk.Combobox(
            filters,
            textvariable=self.sort_var,
            values=["created_at", "due_date", "title", "priority", "category", "status"],
            state="readonly",
            width=14,
        ).grid(row=0, column=4, padx=(0, 8))
        ttk.Combobox(
            filters,
            textvariable=self.sort_order_var,
            values=["DESC", "ASC"],
            state="readonly",
            width=8,
        ).grid(row=0, column=5)

        for variable in (
            self.status_filter_var,
            self.priority_filter_var,
            self.category_filter_var,
            self.sort_var,
            self.sort_order_var,
        ):
            variable.trace_add("write", lambda *_: self.refresh_tasks())

    def _build_table(self, parent: ttk.Frame) -> None:
        table_frame = ttk.Frame(parent)
        table_frame.grid(row=3, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            table_frame,
            columns=("title", "status", "priority", "category", "due_date"),
            show="headings",
            selectmode="browse",
        )
        configure_treeview_columns(self.tree)
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda _: self.edit_task())

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        actions = ttk.Frame(parent)
        actions.grid(row=4, column=0, sticky="e", pady=(12, 0))
        ttk.Button(actions, text="Edit", command=self.edit_task).grid(
            row=0,
            column=0,
            padx=(0, 8),
        )
        ttk.Button(actions, text="Complete / Pending", command=self.toggle_status).grid(
            row=0,
            column=1,
            padx=(0, 8),
        )
        ttk.Button(actions, text="Delete", command=self.delete_task).grid(row=0, column=2)

    def refresh_tasks(self) -> None:
        """Refresh dashboard cards and task table."""

        if not hasattr(self, "tree"):
            return
        for item in self.tree.get_children():
            self.tree.delete(item)

        tasks = self.controller.list_tasks(
            search=self.search_var.get(),
            status=self.status_filter_var.get(),
            priority=self.priority_filter_var.get(),
            category=self.category_filter_var.get(),
            sort_by=self.sort_var.get(),
            sort_order=self.sort_order_var.get(),
        )
        for task in tasks:
            self.tree.insert(
                "",
                "end",
                iid=str(task.id),
                values=(
                    task.title,
                    task.status.value,
                    task.priority.value,
                    task.category,
                    format_display_date(task.due_date),
                ),
            )

        stats = self.controller.statistics()
        for key in ("total", "pending", "complete", "overdue"):
            if key in self.cards:
                self.cards[key].update_value(str(stats[key]))

        self.category_combo.configure(values=["All", *self.controller.categories()])
        self.status_bar.set(f"Showing {len(tasks)} task(s)")

    def add_task(self) -> None:
        """Open the create task dialog."""

        form = TaskForm(self.master, "Add Task", self.controller.categories())
        self.master.wait_window(form)
        if form.result is None:
            return
        try:
            self.controller.add_task(
                title=form.result["title"],
                description=form.result["description"],
                priority=form.result["priority"],
                category=form.result["category"],
                due_date=form.result["due_date"],
            )
            self.refresh_tasks()
        except Exception as exc:
            messagebox.showerror("Add Task Failed", str(exc), parent=self.master)

    def edit_task(self) -> None:
        """Open the edit task dialog."""

        task_id = self._require_selection()
        if task_id is None:
            return
        task = self.controller.get_task(task_id)
        if task is None:
            messagebox.showerror("Task Missing", "The selected task no longer exists.")
            self.refresh_tasks()
            return

        form = TaskForm(self.master, "Edit Task", self.controller.categories(), task)
        self.master.wait_window(form)
        if form.result is None:
            return

        try:
            self.controller.update_task(
                task_id=task_id,
                title=form.result["title"],
                description=form.result["description"],
                priority=form.result["priority"],
                category=form.result["category"],
                due_date=form.result["due_date"],
                status=form.result["status"],
            )
            self.refresh_tasks()
        except Exception as exc:
            messagebox.showerror("Edit Task Failed", str(exc), parent=self.master)

    def delete_task(self) -> None:
        """Delete the selected task after confirmation."""

        task_id = self._require_selection()
        if task_id is None:
            return
        if not messagebox.askyesno(
            "Delete Task",
            "Delete the selected task?",
            parent=self.master,
        ):
            return
        try:
            self.controller.delete_task(task_id)
            self.refresh_tasks()
        except Exception as exc:
            messagebox.showerror("Delete Failed", str(exc), parent=self.master)

    def toggle_status(self) -> None:
        """Toggle the selected task status."""

        task_id = self._require_selection()
        if task_id is None:
            return
        try:
            self.controller.toggle_task_status(task_id)
            self.refresh_tasks()
        except Exception as exc:
            messagebox.showerror("Status Update Failed", str(exc), parent=self.master)

    def export_csv(self) -> None:
        """Export tasks to a user-selected CSV path."""

        path = filedialog.asksaveasfilename(
            parent=self.master,
            title="Export Tasks",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
        )
        if not path:
            return
        try:
            count = self.controller.export_csv(Path(path))
            messagebox.showinfo("Export Complete", f"Exported {count} task(s).")
        except Exception as exc:
            messagebox.showerror("Export Failed", str(exc), parent=self.master)

    def import_csv(self) -> None:
        """Import tasks from a user-selected CSV path."""

        path = filedialog.askopenfilename(
            parent=self.master,
            title="Import Tasks",
            filetypes=[("CSV files", "*.csv")],
        )
        if not path:
            return
        try:
            count = self.controller.import_csv(Path(path))
            self.refresh_tasks()
            messagebox.showinfo("Import Complete", f"Imported {count} task(s).")
        except Exception as exc:
            messagebox.showerror("Import Failed", str(exc), parent=self.master)

    def show_statistics(self) -> None:
        """Show statistics page."""

        self._clear_content()
        page = StatisticsPage(self.content, self.controller)
        page.grid(row=0, column=0, sticky="nsew")
        page.refresh()
        self.status_bar.set("Viewing statistics")

    def show_settings(self) -> None:
        """Show settings page."""

        self._clear_content()
        page = SettingsPage(
            self.content,
            self.config,
            self.config_path,
            self._change_theme,
        )
        page.grid(row=0, column=0, sticky="nsew")
        self.status_bar.set("Viewing settings")

    def _change_theme(self, theme: str) -> None:
        try:
            self.master.style.theme_use(theme)  # type: ignore[attr-defined]
        except Exception:
            try:
                ttk.Style().theme_use(theme)
            except tk.TclError:
                self.status_bar.set(
                    "Install ttkbootstrap to use TaskPilot themes."
                )
                return
        self.status_bar.set(f"Theme changed to {theme}")

    def _on_select(self, _: tk.Event) -> None:
        selection = self.tree.selection()
        self.selected_task_id = int(selection[0]) if selection else None

    def _require_selection(self) -> int | None:
        if self.selected_task_id is None:
            messagebox.showinfo("No Task Selected", "Select a task first.")
            return None
        return self.selected_task_id
