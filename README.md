# Multi-Agent Operating System For OpenCode

## Purpose

- A suite of agents and skills built for [OpenCode](https://opencode.ai/) TUI.

## Features

- Centralized per-role model config: each profile pins a concrete model per seat
  - *See `models.yaml`.*
- Progressive Discovery: an opt-in, per-repo `docs/discovery/` index of ID-tagged entries so a future agent finds relevant findings cheaply and ignores the rest.

## Installation

### Overview

- See [`INSTALL.md`](INSTALL.md) for step-by-step instructions, meant for an agent to execute.
- For the common case, run `scripts/install.sh`.
- **Supports:**
  - Global install *(recommended for personal use)*.
  - Per-project install *(team-shared, in a repo).*

### Quick Global Install

From the plugin checkout:

```bash
scripts/install.sh
```

It backs up what it replaces, installs the generated agents, skills, commands, and rulebook, seeds `models.yaml` and the config on a fresh machine, and sets the TUI keybinds so agent switching is on `shift+tab` (only when those keys are unset).
See [`INSTALL.md`](INSTALL.md) for the manual steps and the per-project install.

### Verify

1. **Run `/agents` in the OpenCode TUI**
    - Expect all primaries and their crews: `chief-go` (the default), `chief-ds`, `chief-glm`, `chief-local`, and each `<role>-<profile>` subagent *(`builder-ds`, `verifier-glm`, etc).*
2. The `skill` tool description should list all 14 skills *(`create-spec`, `implement-spec`, etc).*
3. Typing `/engineer-prompt` in the TUI autocompletes the command.

## Privacy and Data Handling

- **OpenCode Go (default profile):** the [Go privacy table](https://opencode.ai/docs/go) lists the models as not used for training with 0-day retention. Re-check the linked table for current terms.
- Go defaults to Europe and US regions and blocks paid training endpoints. The shipped `models.yaml` needs `Region=Global` in the Console privacy settings to unblock DeepSeek V4.1 Flash, and Global is the China-served path. Pick between the region default and that model deliberately instead of assuming one option keeps every seat in Europe or the US.
- **Z.ai (review and language seats):** the [Z.ai privacy policy](https://docs.z.ai/legal-agreement/privacy-policy) states API inputs are not used for training by default, and data is generally processed and stored in Singapore. See [z.ai/subscribe](https://z.ai/subscribe).
- **Local profile:** `chief-local` keeps every seat on-device through ollama and `qwen3.6:35b-a3b`.
- **Sharing:** keep it disabled (`share: disabled`) so no session is uploaded.
- **Retention:** the 7-day session prune is manual via `prune-sessions`, never automatic.
- **On disk:** raw tool output and session diffs persist on disk until pruned or [burned](skills/burn-session/SKILL.md).

## Contents

### `AGENTS.md`

- Always-loaded core rulebook *(cross-cutting contracts: delegation, decisions, verify, markdown, shell)*.
- Operator-only detail lives in `agents/roles/chief.md`; phase and reference detail lives in `docs/rulebook/`, read on demand.
- Install to either:
  - `~/.config/opencode/AGENTS.md` *(global)*.
  - `<project-root>/AGENTS.md` *(per-project)*.

### `INSTALL.md`

- Agent-oriented install guide for global and per-project setups.

### `docs/discovery/`

- Opt-in per repository: a repo enables discovery by containing this directory, and only inside a git working tree.
- The index `docs/discovery/DISCOVERY.md` holds one line per finding, decision, assumption, trap, question, or outcome, each with a stable `D-YYYYMMDD-NN` ID and external evidence.
- Evidence must resolve outside `docs/discovery/` for a typed entry; a self-citation is permitted detail, never the only proof.
- Overflow and settled detail live in `docs/discovery/archive/<id>.md`, one file per entry, exempt from the caps.
- Grep the directory by scope token or `[type]` when scoping a task; open an archive file only when an entry is load-bearing.
- The operator appends at checkpoints; the ship-changes skill reconciles, regenerates the `Scope tokens:` header, deletes superseded lines, and moves overflow to the archive before committing.
- A repo with specs or handoffs but no index gets a one-time opt-in proposal at handoff; the directory is never auto-created.
- Vendored enforcement: `scripts/vendor-discovery-check.sh <repo>` writes a byte-identical `scripts/check_discovery.py` plus its sha256, and `--check <repo>` detects drift; run the vendored `python3 scripts/check_discovery.py` in CI.

### `docs/rulebook/`

- On-demand reference split out of `AGENTS.md` and `chief.md` to keep the always-loaded pair under the context budget.
- `roster.md` is the full agent and skill catalog; `model-profiles.md` is the profile and generator contract; `markdown-style.md` is the full Markdown style rules; `stash-discipline.md` is the procedure for destructive git operations; `operator-detail.md` is the operator memory format and loop triage; `photo-generator.md` is the explicit-only image pipeline.
- `scripts/install.sh` ships this directory beside the installed `AGENTS.md`.

### `models.yaml`

- Single source of truth for profiles and the concrete model each one pins per role.
  - *One `roles:` map per profile; each role maps directly to a concrete model id.*

### `scripts/apply-models.py`

- Resolves `models.yaml` into one generated agent per profile under `agents/generated/`, named `<role>-<prefix>` (for example `builder-ds`).
- Renders `opencode.json.sample` and strips any stray `model:` line from role frontmatter; fails loud if a skill file ever grows one.
- `--check` reports any drift between `models.yaml` plus `agents/roles/` and the generated files without writing; `scripts/check.sh` runs it.

### `scripts/install.sh`

- Installs generated agents, skills, commands, the rulebook, and the TUI keybinds into the OpenCode config dir, with a timestamped backup.
- Overwrites plugin-owned agents, skills, commands, and rulebook; keeps an existing `models.yaml` and any user command files.
- Merges only the plugin-managed config keys into an existing `opencode.json`/`opencode.jsonc`, overriding those and preserving every other key; seeds the sample on a fresh install; sets keybinds only when unset.

### `scripts/release.sh`

- Tags a release with today's date (`YYYY-MM-DD`) and pushes the branch and tag.
- Re-running the same day moves that day's tag to the new `HEAD`; other dates are never touched.

### `scripts/check.sh`

- Single plugin check: context size budget, generated-agent freshness, the unit suite, and the markdown linter.
- Wired into `.githooks/pre-commit` *(enable with `git config core.hooksPath .githooks`)* and `.github/workflows/check.yml`.

### `scripts/test_doc_budget.py`

- Enforces the Context Size Budget in `AGENTS.md`: a 200-line and 16 KB cap on `agents/roles/*.md`, `agents/generated/*.md`, and `skills/*/SKILL.md`, a tighter 120-line and 10 KB cap on the always-loaded `AGENTS.md` and `agents/roles/chief.md`, plus skill sibling-reference and relative-link checks.

### `opencode.json.sample`

- Sample global config: `chief-go` as default agent, the default model, the built-in `build` and `scout` agents disabled, `subagent_depth: 2`, `compaction.prune: true`, and `/tmp/*` allowed without an approval prompt.
- The installer merges the plugin-managed keys from this sample into an existing config; see Managed Config Keys in `INSTALL.md`.

### `agents/`

- Role sources live in `agents/roles/` *(markdown + YAML frontmatter)*.
- `scripts/apply-models.py` renders each role into one generated agent per profile under `agents/generated/`, named `<role>-<prefix>` (for example `builder-ds`).

| Role | Mode | Description |
|---|---|---|
| `chief` | primary | Operator agent that decides, decomposes, routes work to specialists, verifies output, and writes handoffs. |
| `builder` | subagent | Bounded implementation worker for a well-specified task with a clear done-check. |
| `verifier` | subagent | PASS/FAIL verification agent that proves claims by executing commands; read-only on code. |
| `claim-critic` | subagent | Red-team reviewer that attacks handoffs, plans, diffs, and claims for fake progress before they are trusted. |
| `redteamer` | subagent | Attacks one candidate solution through one assigned lens; evidence only, no fixes. |
| `referee` | subagent | Convergence gate: classifies ledger findings settled or human-only, emits the walkthrough agenda. |
| `system-fixer` | subagent | Repairs the agent system itself (configs, hooks, instruction docs) and runs improvement mode for recurring failures. |
| `context-curator` | subagent | Hygiene agent for instruction docs, memory index, handoffs, and the discovery index; keeps context lean and claims true. |
| `external-researcher` | subagent | Cheap external-research agent for docs, versions, APIs, and changelogs outside the codebase. |
| `code-locator` | subagent | Cheap read-only in-repo code locator that finds where symbols are defined and what calls them, with compressed deterministic output. |
| `wordsmith` | subagent | Communicative-language specialist: formal writing, messages, speeches, talking points in an American Millennial voice. |
| `phraser` | subagent | Riffing partner: returns distinct, ranked ways to say a phrase, sentiment, or sentence, with the top pick flagged. |
| `visual-critic` | subagent | Holistic visual design sweep of print, PDF, and HTML deliverables. |
| `visual-builder` | subagent | Applies visual fixes from `visual-critic` findings. |

*Mode ships with each role. Each profile injects a concrete model per role from `models.yaml` (see Model Profiles). The primaries are `chief-ds`, `chief-glm`, `chief-local`, and `chief-go` (the default). `ds+glm` was retired on 2026-11-01. See `configs/archive/2026-11_ds+glm.yaml`.*

### `skills/` (14 Skills)

- 1 directory per skill, each with a `SKILL.md` inside, capped at 200 lines; detail moves to sibling files.

| Skill | Description |
|---|---|
| `create-spec` | Turn a rough design sketch into an implementation-ready spec document. |
| `implement-spec` | Build exactly what a finished design spec says and iterate to a green test suite. |
| `ship-changes` | Chunk unstaged work into logical commits and push; per-commit review by default, one pre-flight approval then unattended on an explicit autonomy cue. |
| `write-handoff` | Write a structured session handoff so a fresh session resumes without re-exploring. |
| `capture-session` | Distill session learnings into a terse, standalone knowledge file for a human or future agent. |
| `log-discoveries` | Maintain the opted-in `docs/discovery/DISCOVERY.md` index of ID-tagged durable findings, decisions, traps, and outcomes. |
| `redteam` | Operator-run adversarial loop over a committed critique ledger, converging on evidence. |
| `verify-in-browser` | Prove a feature works end-to-end in a real browser against the local dev stack only. |
| `manage-worktrees` | Create, list, or remove grouped git worktrees across repos, each with isolated ports and its own database. |
| `tighten-prose` | Toggle terse, high-signal output (loads on "terse"): cut filler while keeping technical facts exact. |
| `simplify-code` | Force the laziest, minimal solution that works: cut over-engineering, reuse existing code, ship the smallest diff. |
| `polish-ui` | Sleek, distinctive frontend design guidance: typography, palette, layout, and anti-AI-slop checks. |
| `burn-session` | Delete the current session from local history once you quit, after confirming. Session-only. |
| `prune-sessions` | Delete session families idle past 7 days, revoke their shares, and vacuum the database once OpenCode exits. |

### `commands/` (5 Commands)

- User-invoked slash commands. Unlike a skill, a command adds no model context until you type it.

| Command | Description |
|---|---|
| `/engineer-prompt` | Turn a messy idea into a destination-shaped, grounded, verifiable prompt. |
| `/fix-bug` | Reproduce a bug, fix it red-green, and prove the fix. |
| `/redteam` | Pressure-test a goal through adversarial lenses, converge on evidence, walk through only human-only decisions. |
| `/maintain-system` | Run the user-selected hygiene and repair sweep over the installed config. |
| `/photo-generator` | Set up and run AI image generation (local ComfyUI/SDXL or hosted API) for identity-consistent images. |

## Releases

Releases are marked with a date tag, `YYYY-MM-DD` (for example `2026-10-01`).

- Cut one with `scripts/release.sh`.
- It tags the current `HEAD` and pushes the branch and the tag.
- One release per day: running it again the same day moves that day's tag to the new `HEAD`, replacing the earlier tag locally and on `origin`. Tags for other dates are never touched.

## Model Profiles

### Configure

All model assignments are driven by `models.yaml`.
The file holds `profiles:` (each with a `roles:` map of role name to concrete model id) and `default_profile:`.
The generator renders that file into one agent per profile under `agents/generated/` and into `opencode.json.sample`, which is the JSON config OpenCode actually reads at runtime.
Role sources under `agents/roles/` and skill `.md` files never declare a `model:` line; doing so would shadow the generated config and break this single-source-of-truth architecture.
Retire a profile with `scripts/archive-profile.py`: it moves the profile to `configs/archive/<stamp>_<profile>.yaml` and removes it from generation and install.

```yaml
default_profile: go

profiles:
  ds:
    label: DeepSeek
    roles:
      chief: deepseek/deepseek-flash
      verifier: deepseek/deepseek-flash
      claim-critic: deepseek/deepseek-flash
      ...
  # ds+glm was retired on 2026-11-01; see configs/archive/2026-11_ds+glm.yaml.
  go:
    label: OpenCode Go
    roles:
      chief: opencode-go/deepseek-v4.1-flash
      verifier: opencode-go/deepseek-v4.1-flash
      builder: opencode-go/deepseek-v4.1-flash
      system-fixer: opencode-go/deepseek-v4.1-flash
      external-researcher: opencode-go/deepseek-v4.1-flash
      redteamer: opencode-go/deepseek-v4.1-flash
      visual-builder: opencode-go/deepseek-v4.1-flash
      claim-critic: opencode-go/glm-5.3-flash
      referee: opencode-go/glm-5.3-flash
      wordsmith: opencode-go/glm-5.3-flash
      phraser: opencode-go/glm-5.3-flash
      visual-critic: opencode-go/glm-5.3-flash
      code-locator: opencode-go/deepseek-v4.1-flash
      context-curator: opencode-go/deepseek-v4.1-flash
```

*The shipped default profile is `go` (chief agent `chief-go`, prettified to Chief-Go in the TUI): every seat runs on the OpenCode Go plan, with deepseek-v4.1-flash on the many-turn and high-stakes seats and glm-5.3-flash on the review layer and the low-turn multimodal and language seats. The `local` profile stays available and opt-in, running every seat on-device.*

### Update

To change model IDs, add a profile, or move a role to a different model, edit `models.yaml` and run:

```bash
python3 scripts/apply-models.py
```

The script regenerates `agents/generated/*.md` and `opencode.json.sample`; reinstall the generated agents and re-run the installer, which merges the plugin-managed keys into your existing `opencode.json` or `opencode.jsonc`.
Role sources are touched only to strip a stray `model:` line from frontmatter; no other modification.

## Remote Voice Dictation Over SSH

This is the case where the OpenCode TUI runs on a different machine than the one holding the microphone, reached over an SSH session. It is distinct from local dictation, where one machine owns the mic, the recorder, and the TUI.

- Topology: the microphone, `ffmpeg`, and `whisper` stay on the local machine. The OpenCode TUI and its HTTP server run on the remote host. Only the transcript text crosses SSH.
- The remote host needs no voice pipeline at all, only OpenCode listening on a pinned port.
- The keypress is captured locally, because `ctrl+alt+d` typed in the SSH session would go to the remote shell. The local terminal is the interceptor, and since Ghostty has no run-a-command keybind action, tmux provides it.
- Injection is out of band: a fresh, short-lived `ssh` call from the local machine POSTs to the remote server, so the interactive SSH session and its pane are never typed into.
- The POST targets `http://127.0.0.1:$port` as seen on the remote host, so it reaches the remote OpenCode server and nothing local.
- `POST /tui/append-prompt` appends the transcript and `POST /tui/show-toast` shows listening, transcribing, and injected feedback, both on the remote TUI.
- Pin the remote TUI port at launch with `opencode --port 4096`. A `server.port` config value applies only to `opencode serve` and `opencode web`, not the TUI.
- Multiplex the SSH connection with `ControlMaster` and `ConnectTimeout=5` so repeated toasts and the injection stay sub-second and a stalled connect fails fast.
- Implemented in the shell profile as `voice_remote` and `voice_toast`, both calling `_voice_ssh`, which builds the target from the host user, domain, and port variables.

The tmux binding sits in the root table and is guarded so a local OpenCode pane keeps its own `ctrl+alt+d`:

```
bind -n C-M-d if-shell -F '#{==:#{pane_current_command},ssh}' 'run-shell -b "zsh -lic voice_remote >/dev/null 2>>/tmp/voice_remote.log"' 'send-keys C-M-d'
```

The recorder is local, so these local-side traps apply:

- Background jobs ignore `SIGINT`, so `kill -INT voice.sh` does nothing. The stop targets the ffmpeg child instead.
- ffmpeg also ignores `SIGINT` but finalizes the WAV on `SIGTERM`, which ends the capture loop and lets the local recorder transcribe.
- A bare `pkill -P` also kills the capture loop sleep and trips the recorder's `set -e` with rc 143. Filter to ffmpeg with `pkill -TERM -P "$vpid" -x ffmpeg`.
- Send `printf '%s '` for no newline and one trailing space, and add `-o /dev/null` so the remote API `true` reply does not leak to the pane.

