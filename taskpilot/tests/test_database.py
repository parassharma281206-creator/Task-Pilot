"""Repository tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app.database import TaskRepository
from app.models import Priority, Task, TaskStatus


class TaskRepositoryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.repository = TaskRepository(Path(self.temp_dir.name) / "tasks.db")
        self.repository.initialize()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_list_filters_and_statistics(self) -> None:
        self.repository.create_task(
            Task(
                title="Design database",
                priority=Priority.HIGH,
                category="Engineering",
                due_date="2026-07-30",
            )
        )
        second = self.repository.create_task(
            Task(
                title="Archive notes",
                priority=Priority.LOW,
                category="Admin",
                status=TaskStatus.COMPLETE,
            )
        )

        high_tasks = self.repository.list_tasks(priority=Priority.HIGH)
        self.assertEqual(["Design database"], [task.title for task in high_tasks])

        self.repository.delete_task(second.id)
        stats = self.repository.statistics()
        self.assertEqual(1, stats["total"])
        self.assertEqual(1, stats["pending"])


if __name__ == "__main__":
    unittest.main()

