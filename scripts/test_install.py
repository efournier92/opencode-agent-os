#!/usr/bin/env python3
"""Tests for scripts/install.sh. Run with:

    python3 -m unittest scripts/test_install.py
"""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
INSTALL = REPO / "scripts" / "install.sh"


def expected_agent_count():
    data = yaml.safe_load((REPO / "models.yaml").read_text())
    return sum(len(profile["roles"]) for profile in data["profiles"].values())


def run_install(cfg, *args):
    env = dict(os.environ, OPENCODE_CONFIG_DIR=str(cfg))
    return subprocess.run(
        ["bash", str(INSTALL), *args], env=env, capture_output=True, text=True
    )


class TestInstall(unittest.TestCase):
    def test_fresh_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = run_install(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                len(list((root / "agents").glob("*.md"))), expected_agent_count()
            )
            self.assertEqual(len(list((root / "skills").glob("*/SKILL.md"))), 14)
            self.assertTrue((root / "maintain-tasks.yaml").is_file())
            self.assertEqual(
                (root / "maintain-tasks.yaml").read_bytes(),
                (REPO / "templates" / "maintain-tasks.yaml").read_bytes(),
            )
            self.assertTrue((root / "scripts" / "check_maintain_tasks.py").is_file())
            for name in ("engineer-prompt.md", "fix-bug.md"):
                self.assertEqual(
                    (root / "commands" / name).read_bytes(),
                    (REPO / "commands" / name).read_bytes(),
                )
            self.assertTrue((root / "AGENTS.md").is_file())
            self.assertTrue((root / "docs" / "rulebook" / "roster.md").is_file())
            self.assertTrue((root / "opencode.jsonc").is_file())
            self.assertIn("default_profile", (root / "models.yaml").read_text())
            keybinds = json.loads((root / "tui.json").read_text())["keybinds"]
            self.assertEqual(keybinds["agent_cycle"], "shift+tab")
            self.assertEqual(keybinds["agent_cycle_reverse"], "none")

    def test_plugin_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = run_install(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            dest = root / "plugins" / "stale-session-guard.js"
            self.assertTrue(dest.is_file())
            self.assertEqual(
                dest.read_bytes(),
                (REPO / "plugins" / "stale-session-guard.js").read_bytes(),
            )

    def test_seat_count_covers_every_profile(self):
        data = yaml.safe_load((REPO / "models.yaml").read_text())
        self.assertEqual(expected_agent_count(), 14 * len(data["profiles"]))

    def test_reinstall_preserves(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tui.json").write_text(
                json.dumps(
                    {"keybinds": {"app_exit": "ctrl+q", "agent_cycle": "ctrl+g"}}
                )
            )
            (root / "opencode.jsonc").write_text('{"model": "custom/x"}')
            (root / "models.yaml").write_text("# custom\n")
            (root / "maintain-tasks.yaml").write_text("# custom tasks\n")
            (root / "commands").mkdir()
            (root / "commands" / "mine.md").write_text("# mine\n")

            result = run_install(root)
            self.assertEqual(result.returncode, 0, result.stderr)

            keybinds = json.loads((root / "tui.json").read_text())["keybinds"]
            self.assertEqual(keybinds["app_exit"], "ctrl+q")
            self.assertEqual(keybinds["agent_cycle"], "ctrl+g")
            self.assertEqual(keybinds["agent_cycle_reverse"], "none")
            self.assertIn("custom/x", (root / "opencode.jsonc").read_text())
            self.assertIn("# custom", (root / "models.yaml").read_text())
            self.assertIn("# custom tasks", (root / "maintain-tasks.yaml").read_text())
            self.assertIn("# mine", (root / "commands" / "mine.md").read_text())
            self.assertTrue((root / "commands" / "engineer-prompt.md").is_file())
            self.assertTrue((root / "commands" / "fix-bug.md").is_file())
            self.assertTrue(list(root.glob("backup-*")), "no backup dir written")

    def test_identical_agents_md_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(run_install(root).returncode, 0)
            result = run_install(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("AGENTS.md identical, skipped", result.stdout)
            self.assertEqual(
                (root / "AGENTS.md").read_bytes(),
                (REPO / "AGENTS.md").read_bytes(),
            )

    def test_merge_updates_managed_preserves_provider(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "opencode.jsonc").write_text(
                json.dumps(
                    {
                        "provider": {"foo": {"models": {"bar": {}}}},
                        "subagent_depth": 9,
                    }
                )
            )

            result = run_install(root)
            self.assertEqual(result.returncode, 0, result.stderr)

            cfg = json.loads((root / "opencode.jsonc").read_text())
            sample = json.loads((REPO / "opencode.json.sample").read_text())
            self.assertEqual(cfg["provider"], {"foo": {"models": {"bar": {}}}})
            self.assertEqual(cfg["subagent_depth"], sample["subagent_depth"])
            self.assertEqual(
                cfg["compaction"]["prune"], sample["compaction"]["prune"]
            )

    def test_prunes_old_backups_keep_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for day in ("01", "02", "03", "04"):
                (root / f"backup-2020-01-{day}_000000").mkdir()
            result = run_install(root, "--keep-backups", "2")
            self.assertEqual(result.returncode, 0, result.stderr)
            backups = sorted(p.name for p in root.glob("backup-*"))
            self.assertEqual(len(backups), 2, backups)
            self.assertTrue(
                backups[0].startswith("backup-2020-01-04"), backups
            )
            self.assertIn("pruned backup:", result.stdout)

    def test_refuses_root(self):
        env = dict(os.environ, OPENCODE_CONFIG_DIR="/")
        result = subprocess.run(
            ["bash", str(INSTALL)], env=env, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
