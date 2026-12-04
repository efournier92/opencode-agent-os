#!/usr/bin/env bash
#
# Install the opencode-agent-os plugin into an OpenCode config directory.
#
# Usage:
#   scripts/install.sh [--config-dir DIR] [--keep-backups N]
#
# Defaults to ~/.config/opencode, or $OPENCODE_CONFIG_DIR when set.
# Backs up anything it replaces and is safe to re-run.
#
# It installs generated agents, skills, commands, the rulebook, seeds models.yaml
# on a fresh machine, seeds the sample config only when none exists, and merges
# the TUI keybinds that move agent switching to shift+tab.

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CFG="${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}"

while [ $# -gt 0 ]; do
  case "$1" in
    --config-dir) CFG="${2:-}"; shift 2 ;;
    --keep-backups) KEEP_BACKUPS="${2:-}"; shift 2 ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
KEEP_BACKUPS="${KEEP_BACKUPS:-${OPENCODE_BACKUPS_KEEP:-3}}"

if [ -z "$CFG" ] || [ "$CFG" = "/" ]; then
  echo "refusing to install into '$CFG'" >&2
  exit 2
fi
if [ ! -d "$REPO/agents/generated" ]; then
  echo "missing $REPO/agents/generated; run 'python3 scripts/apply-models.py' first" >&2
  exit 2
fi

ts="$(date +%Y-%m-%d_%H%M%S)"
bak="$CFG/backup-$ts"
mkdir -p "$bak"

echo "repo:   $REPO"
echo "config: $CFG"
echo "backup: $bak"

# 1. Back up anything we replace.
for item in agents skills plugins commands AGENTS.md models.yaml maintain-tasks.yaml opencode.jsonc opencode.json tui.json; do
  if [ -e "$CFG/$item" ]; then
    cp -R "$CFG/$item" "$bak/$item"
  fi
done

# 2. Agents, skills, and plugins (clear stale entries, then copy fresh).
rm -rf "$CFG/agents" "$CFG/skills" "$CFG/plugins"
mkdir -p "$CFG/agents" "$CFG/skills" "$CFG/plugins"
cp -n "$REPO"/agents/generated/*.md "$CFG/agents/"
cp -Rn "$REPO"/skills/* "$CFG/skills/"
cp -R "$REPO"/plugins/. "$CFG/plugins/"

# 2b. Commands (overwrite the plugin's own files, preserve any user command
#     files). Commands are user-invoked and add no model context until run.
#     The directory is not cleared wholesale (user files live here), so drop
#     plugin commands renamed or removed in this version explicitly.
if [ -d "$REPO/commands" ]; then
  mkdir -p "$CFG/commands"
  for stale in grill.md; do
    rm -f "$CFG/commands/$stale"
  done
  cp -R "$REPO"/commands/. "$CFG/commands/"
fi

# 2d. Installed checker for the maintain-system command. A config tree has no
#     docs/discovery or docs/critique, so the source check.sh cannot run there;
#     install only the self-contained task validator the command needs. Skip a
#     self-copy when $CFG/scripts is a symlink to the repo, which would error.
mkdir -p "$CFG/scripts"
if ! cmp -s "$REPO/scripts/check_maintain_tasks.py" "$CFG/scripts/check_maintain_tasks.py"; then
  cp "$REPO/scripts/check_maintain_tasks.py" "$CFG/scripts/"
fi

# 2c. On-demand rulebook references linked from AGENTS.md.
if [ -e "$CFG/docs/rulebook" ]; then
  mkdir -p "$bak/docs"
  cp -R "$CFG/docs/rulebook" "$bak/docs/rulebook"
fi
rm -rf "$CFG/docs/rulebook"
mkdir -p "$CFG/docs"
cp -R "$REPO/docs/rulebook" "$CFG/docs/rulebook"

# 3. Shared rulebook. Skip a byte-identical copy so a global install plus a
#    matching project-root copy does not make OpenCode load the rulebook twice.
#    The backup above already ran, so a skipped copy is still recoverable.
if [ -f "$CFG/AGENTS.md" ] && cmp -s "$REPO/AGENTS.md" "$CFG/AGENTS.md"; then
  echo "AGENTS.md identical, skipped"
else
  cp "$REPO/AGENTS.md" "$CFG/AGENTS.md"
fi

# 4. models.yaml: seed a fresh install, never overwrite a customized copy.
if [ -f "$CFG/models.yaml" ]; then
  echo "kept existing models.yaml"
else
  cp "$REPO/models.yaml" "$CFG/models.yaml"
fi

# 4b. maintain-tasks.yaml: seed a fresh install from the template, never
#     overwrite a customized copy.
if [ -f "$CFG/maintain-tasks.yaml" ]; then
  echo "kept existing maintain-tasks.yaml"
else
  cp "$REPO/templates/maintain-tasks.yaml" "$CFG/maintain-tasks.yaml"
fi

# 5. Active config: seed only when absent. An existing config may hold providers,
#    MCP servers, or permissions we must not clobber; merge only plugin-managed
#    keys and never abort the install if that merge is unavailable.
if [ -f "$CFG/opencode.jsonc" ]; then
  cfgfile="$CFG/opencode.jsonc"
elif [ -f "$CFG/opencode.json" ]; then
  cfgfile="$CFG/opencode.json"
else
  cfgfile=""
fi
if [ -n "$cfgfile" ]; then
  if command -v python3 >/dev/null 2>&1 && \
     python3 "$REPO/scripts/merge-config.py" "$cfgfile" "$REPO/opencode.json.sample"; then
    :
  else
    echo "warning: could not merge plugin keys into $cfgfile; merge $REPO/opencode.json.sample by hand" >&2
  fi
else
  cp "$REPO/opencode.json.sample" "$CFG/opencode.jsonc"
fi

# 6. TUI keybinds: set agent switching to shift+tab only when the keys are
#    unset. A keybind a user chose is never overridden, and no other keybind is
#    touched (Tab is easy to hit and collides with input autocomplete).
if command -v python3 >/dev/null 2>&1; then
  CFG="$CFG" python3 - <<'PY'
import json, os
from pathlib import Path

path = Path(os.environ["CFG"]) / "tui.json"
try:
    data = json.loads(path.read_text()) if path.exists() and path.read_text().strip() else {}
    keybinds = data.setdefault("keybinds", {})
    before = dict(keybinds)
    keybinds.setdefault("agent_cycle", "shift+tab")
    keybinds.setdefault("agent_cycle_reverse", "none")
    if keybinds == before:
        print(f"keybinds already set; left {path} unchanged")
    else:
        path.write_text(json.dumps(data, indent=2) + "\n")
        print(f"keybinds -> {path}")
except Exception as exc:
    print(f"warning: could not update {path}: {exc}", file=os.sys.stderr)
PY
else
  echo "python3 not found; skipped tui.json keybind merge" >&2
fi

# 7. Prune old backups, keeping the newest N (default 3); N=0 disables pruning.
#    Timestamped names sort chronologically, so the glob yields oldest-first.
if [ "$KEEP_BACKUPS" -gt 0 ] 2>/dev/null; then
  backups=()
  for d in "$CFG"/backup-*; do
    [ -d "$d" ] || continue
    backups+=("$d")
  done
  excess=$((${#backups[@]} - KEEP_BACKUPS))
  for ((i = 0; i < excess; i++)); do
    rm -rf "${backups[$i]}"
    echo "pruned backup: ${backups[$i]}"
  done
fi

echo "agents: $(ls "$CFG/agents" | wc -l | tr -d ' ')"
echo "skills: $(ls "$CFG/skills" | wc -l | tr -d ' ')"
if [ -d "$CFG/commands" ]; then
  echo "commands: $(ls "$CFG/commands" | wc -l | tr -d ' ')"
fi
echo "done; restart OpenCode to load the new config"
