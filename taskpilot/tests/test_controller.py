"""Controller workflow tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app.controller import TaskController
from app.database import TaskRepository
from app.models import TaskStatus


class TaskControllerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.temp_dir.name) / "taskpilot.db"
        self.repository = TaskRepository(db_path)
        self.repository.initialize()
        self.controller = TaskController(self.repository)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_crud_and_status_toggle(self) -> None:
        task = self.controller.add_task(
            "Prepare report",
            priority="High",
            category="Work",
            due_date="2026-07-31",
        )

        self.assertIsNotNone(task.id)
        self.assertEqual(1, len(self.controller.list_tasks(search="report")))

        updated = self.controller.update_task(
            task.id,
            "Prepare final report",
            "",
            "Urgent",
            "Work",
            "2026-08-01",
            "Pending",
        )
        self.assertEqual("Urgent", updated.priority.value)

        toggled = self.controller.toggle_task_status(task.id)
        self.assertEqual(TaskStatus.COMPLETE, toggled.status)

        self.controller.delete_task(task.id)
        self.assertEqual([], self.controller.list_tasks())


if __name__ == "__main__":
    unittest.main()

