#!/usr/bin/env python3
"""Tests for scripts/check_maintain_tasks.py. Run with:

    python3 -m unittest scripts/test_check_maintain_tasks.py
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_maintain_tasks as ct
import yaml

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = REPO / "templates" / "maintain-tasks.yaml"


class TestCheckMaintainTasks(unittest.TestCase):
    def test_template_is_valid(self):
        self.assertEqual(ct.validate(TEMPLATE), [])

    def test_unknown_name_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tasks.yaml"
            path.write_text("tasks:\n  health_suite: true\n  bogus: true\n")
            errors = ct.validate(path)
            self.assertTrue(any("bogus" in e for e in errors), errors)

    def test_non_bool_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tasks.yaml"
            path.write_text("tasks:\n  health_suite: notabool\n")
            errors = ct.validate(path)
            self.assertTrue(any("true or false" in e for e in errors), errors)

    def test_missing_tasks_mapping_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tasks.yaml"
            path.write_text("health_suite: true\n")
            errors = ct.validate(path)
            self.assertTrue(any("tasks" in e for e in errors), errors)

    def test_every_known_name_present_in_template(self):
        data = yaml.safe_load(TEMPLATE.read_text())
        self.assertEqual(set(data["tasks"]), set(ct.KNOWN))


if __name__ == "__main__":
    unittest.main()
