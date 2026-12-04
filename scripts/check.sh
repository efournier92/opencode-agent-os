#!/usr/bin/env bash
#
# Single plugin check for the plugin tree: skill budget, unit suite, markdown lint.
#
# Usage:
#   scripts/check.sh
#
# Exit code 0 = all checks passed. Wired into .githooks/pre-commit and CI.

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO"

echo "== doc budget =="
python3 scripts/test_doc_budget.py

echo "== maintain tasks =="
python3 scripts/check_maintain_tasks.py

echo "== generated agents =="
python3 scripts/apply-models.py --check

echo "== unit tests =="
python3 -m unittest discover -s scripts -p 'test_*.py'

echo "== usage check =="
python3 scripts/check_usage.py

echo "== markdown lint =="
python3 scripts/lint-markdown.py .

echo "== discovery index =="
python3 scripts/check_discovery.py

echo "== critique ledger =="
python3 scripts/check_critique.py

echo "== duplicate AGENTS.md =="
python3 scripts/check_duplicate_agents.py

echo "== install drift =="
python3 scripts/check_install_drift.py

echo
echo "all checks passed"
