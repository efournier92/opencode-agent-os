#!/usr/bin/env python3
"""Validate a maintain-system task file against the known duty vocabulary.

Run with:
    python3 scripts/check_maintain_tasks.py [path]

Default path is the shipped template templates/maintain-tasks.yaml. Exit 0 when
every task name is known and every value is a boolean. Exit 1 and list the
offending names otherwise, so an unknown task fails loudly instead of silently
selecting nothing.
"""

import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
DEFAULT = REPO / "templates" / "maintain-tasks.yaml"

KNOWN = (
    "health_suite",
    "session_prune",
    "instruction_docs",
    "memory_index",
    "handoffs",
    "discovery_index",
    "repo_skills",
    "growth_flags",
    "fixer",
)


def validate(path):
    path = Path(path)
    if not path.is_file():
        return [f"{path}: file not found"]
    try:
        data = yaml.safe_load(path.read_text())
    except yaml.YAMLError as exc:
        return [f"{path}: not valid YAML: {exc}"]
    if not isinstance(data, dict) or not isinstance(data.get("tasks"), dict):
        return [f"{path}: missing a top-level 'tasks' mapping"]
    errors = []
    for name, value in data["tasks"].items():
        if name not in KNOWN:
            errors.append(f"{path}: unknown task name '{name}'")
        if not isinstance(value, bool):
            errors.append(f"{path}: task '{name}' must be true or false")
    if not data["tasks"]:
        errors.append(f"{path}: 'tasks' is empty")
    return errors


def main(argv):
    target = argv[0] if argv else DEFAULT
    errors = validate(target)
    for line in errors:
        print(line)
    if errors:
        return 1
    print(f"maintain tasks clean: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
