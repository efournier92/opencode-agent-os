---
description: Run the invocation-only maintain-system cleanup sweep: a user-selected hygiene and repair task set over the installed OpenCode config.
---

# Maintain System

User-invoked. Runs the cleanup tasks enabled in the maintain-system task file. It is invocation-only: no scheduler ships and no cadence is stored, so you run it on whatever period you choose.

## Read The Task Set

1. Locate the task file at `$CFG/maintain-tasks.yaml`, where `$CFG` is `${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}`. A project may override with `<repo>/.opencode/maintain-tasks.yaml` when present.
2. Validate before dispatching anything:

   ```
   python3 "$CFG/scripts/check_maintain_tasks.py" "$task_file"
   ```

   If it exits non-zero, print its errors and stop. An unknown task name fails loudly rather than silently selecting nothing.
3. Build the enabled set from the `true` entries. Report every `false` entry as skipped.

## Run The Sweep

Dispatch `context-curator` with the enabled duties and the task file path. Its patrol contract is `agents/roles/context-curator.md`. Do not restate it. A duty omitted from the task set is skipped and reported as skipped.

## Route Repair

After the sweep, dispatch `system-fixer` only when the curator reports a confirmed mechanism fault, or a recurrence with 2 or more instances, backed by exact evidence. Its reactive contract is `agents/roles/system-fixer.md`. Pass the symptom and file pointers, never a vague request. With no confirmed fault, skip fixer and report `fixer: skipped (no confirmed fault)`.

## Report

Emit one manifest line per task: `ran`, `skipped (false in task file)`, or `proposed`. Then the curator and fixer one-line summaries. Done-check: the validator exited 0 and the manifest lists every task as ran or skipped.
