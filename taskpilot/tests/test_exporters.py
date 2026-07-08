"""CSV import/export tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app.exporters import export_tasks_to_csv, import_tasks_from_csv
from app.models import Priority, Task


class ExporterTest(unittest.TestCase):
    def test_export_and_import_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "tasks.csv"
            export_tasks_to_csv(
                csv_path,
                [
                    Task(
                        title="Write docs",
                        description="README and setup instructions",
                        priority=Priority.HIGH,
                        category="Docs",
                        due_date="2026-07-15",
                    )
                ],
            )

            imported = import_tasks_from_csv(csv_path)
            self.assertEqual(1, len(imported))
            self.assertEqual("Write docs", imported[0].title)
            self.assertEqual(Priority.HIGH, imported[0].priority)


if __name__ == "__main__":
    unittest.main()

