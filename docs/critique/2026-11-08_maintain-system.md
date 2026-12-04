# Critique Ledger: maintain-system

- Goal: one callable maintain-system entry point combining context-curator hygiene and system-fixer repair, running a user-selected cleanup task set
- Started: 2026-11-08
- Branch: main
- Lens set: correctness, maintainability, cost, product

## Findings

- C-20261108-01 | 2026-11-08 | correctness | high | high | addressed | Config sweep can't drive fixer: it rejects symptomless dispatches and needs 2+ instances | agents/roles/system-fixer.md:25
  - rebuttal | addressed | agents/roles/system-fixer.md:25 | Gate fixer dispatch on a confirmed fault or 2+ instances, satisfying its exact-symptom and recurrence contract.
- C-20261108-02 | 2026-11-08 | correctness | high | high | addressed | Task toggles contradict curator: every sweep already runs health suite and 7-day prune | agents/roles/context-curator.md:31
  - rebuttal | addressed | agents/roles/context-curator.md:31 | User accepted: task file governs all duties, curator.md gets one clause so an omitted duty is skipped and reported.
- C-20261108-03 | 2026-11-08 | correctness | high | high | addressed | Merge forces one effort/model: curator low, fixer high, glm fixer glm-5.3 vs curator flash | models.yaml:67
  - rebuttal | addressed | models.yaml:64 | No merge, curator stays low and fixer high on separate seats, so no single effort or model is forced.
- C-20261108-04 | 2026-11-08 | correctness | medium | high | addressed | Commands only inject a prompt. Frontmatter has no skill, agent, or config field | commands/redteam.md:1
  - rebuttal | addressed | commands/redteam.md:7 | A command is a prompt that loads a skill or dispatches agents, and needs no frontmatter field.
- C-20261108-05 | 2026-11-08 | correctness | medium | high | addressed | No runtime loader parses a task-set config. Install.sh copies no configs/ | scripts/install.sh:58
  - rebuttal | addressed | scripts/install.sh:91 | Checklist at the config root is read by the command and seeded like models.yaml, so no configs/ tree is needed.
- C-20261108-06 | 2026-11-08 | maintainability | high | high | addressed | Task config has no install-safe home: skills/ is wiped and drift-checked, configs/ never installed | scripts/install.sh:58
  - rebuttal | addressed | scripts/install.sh:55 | Root-level checklist sits outside the wiped dirs, so reinstall preserves it.
- C-20261108-07 | 2026-11-08 | maintainability | high | medium | addressed | No loader or schema. Check.sh validates no task names, so a typo silently selects nothing | scripts/check.sh:16
  - rebuttal | addressed | scripts/check.sh:16 | User accepted: a unit-suite validator plus a runtime refusal listing unknown names before any dispatch.
- C-20261108-08 | 2026-11-08 | maintainability | medium | high | addressed | A command restating sweep+repair is a third copy of both contracts, outside budget and gates | scripts/test_doc_budget.py:45
  - rebuttal | addressed | scripts/test_doc_budget.py:45 | Command-only chosen: the command POINTS to the agent contracts and carries no restatement, so no third copy.
- C-20261108-09 | 2026-11-08 | maintainability | medium | high | addressed | Merging collapses the cheap-hygiene vs strong-repair split across four profiles | models.yaml:64
  - rebuttal | addressed | models.yaml:141 | Separate agents keep the cheap-hygiene and strong-repair split in every profile.
- C-20261108-10 | 2026-11-08 | maintainability | low | high | addressed | No duplicate-agent gate for merged roles. Checker only warns on byte-identical AGENTS.md | scripts/check_duplicate_agents.py:20
  - rebuttal | addressed | scripts/check_duplicate_agents.py:22 | No merged role is created, so the missing duplicate-agent gate has nothing to guard.
- C-20261108-11 | 2026-11-08 | maintainability | low | high | addressed | roster/README hardcode counts. Nothing validates, so a new command leaves tables stale | docs/rulebook/roster.md:13
  - rebuttal | addressed | scripts/test_install.py:41 | Update roster row, README/INSTALL command counts, and derive the count in test_install.py in the same diff.
- C-20261108-12 | 2026-11-08 | cost | high | high | addressed | Merge loses low effort: glm fixer glm-5.3 vs flash is an 8.9x seat delta, go/ds pay high reasoning | models.yaml:67
  - rebuttal | addressed | models.yaml:67 | No merge, separate model and effort seats, so the glm 8.9x and high-reasoning deltas are not collapsed.
- C-20261108-13 | 2026-11-08 | cost | high | high | addressed | Running fixer every sweep burns high-effort tokens on a reactive-only role | agents/roles/system-fixer.md:26
  - rebuttal | addressed | agents/roles/system-fixer.md:26 | Fixer is dispatched only on a fault or recurrence and otherwise skipped.
- C-20261108-14 | 2026-11-08 | cost | medium | high | addressed | Curator patrols all docs and full suite each sweep. Ungated skips still pay reads/output | agents/roles/context-curator.md:31
  - rebuttal | addressed | agents/roles/context-curator.md:31 | The user-editable task set disables tasks before dispatch and the manifest names skips.
- C-20261108-15 | 2026-11-08 | cost | medium | high | rejected | Config can skip tasks but not re-tier them. Model and effort are fixed in generated frontmatter | docs/rulebook/model-profiles.md:15
  - rebuttal | rejected | docs/rulebook/model-profiles.md:15 | Per-task re-tiering would duplicate models.yaml pinning, and the user chose task set only, not model control.
- C-20261108-16 | 2026-11-08 | cost | low | high | addressed | A skill description loads every session. A command costs nothing until run, so command-only is cheaper | docs/rulebook/roster.md:9
  - rebuttal | addressed | docs/rulebook/roster.md:9 | Command-only accepted, so no always-loaded description is paid.
- C-20261108-17 | 2026-11-08 | product | high | high | addressed | No scheduler ships, and a prior decision rejected auto-prune for racing a live session. Cadence is unowned | docs/critique/2026-11-01_TeamPrivacyTokenReview.md:18
  - rebuttal | addressed | docs/critique/2026-11-01_TeamPrivacyTokenReview.md:19 | User confirmed: invocation-only, no scheduler artifact, no cadence field, consistent with the manual-prune decision.
- C-20261108-18 | 2026-11-08 | product | high | high | addressed | Repair half can't run periodically: fixer rejects vague or periodic dispatches with NEED-INPUT | agents/roles/system-fixer.md:26
  - rebuttal | addressed | agents/roles/system-fixer.md:26 | Periodic runs never dispatch a vague fixer request, only a concrete fault or recurrence.
- C-20261108-19 | 2026-11-08 | product | high | medium | addressed | Task config has no discoverable home: installer seeds none, so a fresh user has nothing to edit | INSTALL.md:5
  - rebuttal | addressed | scripts/install.sh:91 | User accepted: seed-if-absent at the config root from a repo template, mirroring models.yaml.
- C-20261108-20 | 2026-11-08 | product | medium | high | rejected | 'Chosen by me' covers tasks only. No artifact accepts or stores a cadence | docs/critique/2026-11-08_maintain-system.md:3
  - rebuttal | rejected | docs/critique/2026-11-08_maintain-system.md:3 | User explicitly chose task set only, with cadence left to invocation, so no cadence artifact is wanted.
- C-20261108-21 | 2026-11-08 | product | medium | high | addressed | No ran-vs-skipped contract. A skipped task is indistinguishable from a clean sweep | agents/roles/context-curator.md:38
  - rebuttal | addressed | agents/roles/context-curator.md:38 | The manifest reports ran, skipped, and proposed.
- C-20261108-22 | 2026-11-08 | product | medium | high | addressed | No done-check for the combined sweep, which the loop-readiness gate requires | docs/rulebook/operator-detail.md:10
  - rebuttal | addressed | scripts/check.sh:8 | The installed check.sh is the named done-check.
- C-20261108-23 | 2026-11-08 | maintainability | high | high | addressed | Checklist duplicates curator's task list with no schema or validator. No config-root checklist is ever installed | agents/roles/context-curator.md:26
  - rebuttal | addressed | agents/roles/context-curator.md:26 | User accepted: the task file becomes the single vocabulary and curator defers to it, no duplicate list.
- C-20261108-24 | 2026-11-08 | maintainability | high | high | addressed | Unearned skill: explicit-only workflows belong in a command, and the flow is a short dispatch sequence not a loop | docs/rulebook/roster.md:9
  - rebuttal | addressed | docs/rulebook/roster.md:9 | User accepted: command-only, the flow rides a pointer command with no always-loaded skill.
- C-20261108-25 | 2026-11-08 | maintainability | medium | high | addressed | Skill restates both agents' contracts. Reference them by pointer, because duplicated gates drift | agents/roles/system-fixer.md:25
  - rebuttal | addressed | agents/roles/system-fixer.md:25 | Command points to the agent contracts instead of restating gates.
- C-20261108-26 | 2026-11-08 | maintainability | medium | high | addressed | scripts/check.sh is not installed, so the named done-check is dead outside the source tree | scripts/install.sh:57
  - rebuttal | addressed | scripts/install.sh:57 | User accepted: install check.sh plus its validators into the config scripts dir and track it in drift checks.

## Resolution

User accepted all six walkthrough recommendations on 2026-11-08: command-only, task file governs all duties, fail loudly on unknown names, install the checker, seed-if-absent plus drift note, invocation-only. Every finding is now addressed or rejected with no open high or medium finding. Verdict: CONVERGED.
