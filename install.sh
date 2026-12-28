#!/usr/bin/env bash
# Install the lahn skill into an OpenCode project.
#
# Usage:
#   bash install.sh --project DIR [--force]
#   bash install.sh --global  [--force]
#   bash install.sh --list
#
# --project DIR copies the runtime skill files into
# DIR/.opencode/skills/lahn/ and creates DIR when missing.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ID="lahn"

# Runtime files only: SKILL.md, the reference docs it points to, the runtime
# scripts, thresholds, the compact bank (cards + blueprints + instrument cards) and the tier-A
# reference corpus used by check.py and duration_prior.py (ABC + metadata).
# The ref_* patterns
# expand at install time (177 .abc + 177 .json).  Everything else in the
# checkout (tests, scores, reports, build tools, the rest of the bank such as
# phrases.jsonl/motifs.jsonl/contours.jsonl, and refs/excerpts.jsonl) stays out
# and is labeled repository-only/build-only in the installed docs.
ALLOWLIST=(
  SKILL.md
  docs/المكتبي-والاسترجاع.md
  docs/منهج-التكييف-والبنك.md
  docs/خطة-تصدير-YuE2-والتحقق.md
  docs/مثال-كامل.md
  docs/skill-philosophy.md
  docs/الفاحص-والعتبات.md
  scripts/abclib.py
  scripts/retrieve.py
  scripts/check.py
  scripts/yue2_abc.py
  scripts/yue2_check.py
  scripts/yue2_export.py
  scripts/line_helper.py
  scripts/plan_scaffold.py
  scripts/duration_prior.py
  scripts/plan_worksheet.py
  scripts/plan_assemble.py
  scripts/plan_compile.py
  scripts/verify_provenance.py
  scripts/tool_trace.py
  scripts/copy_guard.py
  scripts/review.py
  scripts/usage_log.py
  scripts/lines_pilot.py
  scripts/YUE2_ABC_LICENSE.txt
  thresholds.json
  bank/README.md
  bank/cards.jsonl
  bank/cards_c.jsonl
  bank/blueprints.jsonl
  bank/instrument_cards.jsonl
  refs/README.md
  'refs/ref_*.abc'
  'refs/ref_*.json'
)

usage() {
  cat <<'EOF'
Usage:
  bash install.sh --project DIR [--force]
  bash install.sh --global  [--force]
  bash install.sh --list

  --project DIR   Create DIR when missing, then install
                  DIR/.opencode/skills/lahn/
  --global        Install into ~/.config/opencode/skills/lahn/
  --force         Replace a non-empty destination
  --list          Print the skill files and copy nothing
EOF
}

project=""
global_mode=0
force=0
list_only=0

while [ "$#" -gt 0 ]; do
  case "$1" in
    --project)
      [ "$#" -ge 2 ] || { echo "install.sh: --project needs a directory" >&2; exit 2; }
      project="$2"
      shift 2
      ;;
    --global)
      global_mode=1
      shift
      ;;
    --force)
      force=1
      shift
      ;;
    --list)
      list_only=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "install.sh: unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [ "$list_only" -eq 1 ]; then
  printf '%s\n' "${ALLOWLIST[@]}"
  exit 0
fi

if [ -n "$project" ] && [ "$global_mode" -eq 1 ]; then
  echo "install.sh: choose --project or --global, not both" >&2
  exit 2
fi

if [ -n "$project" ]; then
  if [ -e "$project" ] && [ ! -d "$project" ]; then
    echo "install.sh: project is not a directory: $project" >&2
    exit 2
  fi
  if [ ! -d "$project" ]; then
    mkdir -p "$project"
    echo "Created $(cd "$project" && pwd)"
  fi
  project="$(cd "$project" && pwd)"
  if [ "$project" = "$SCRIPT_DIR" ]; then
    echo "install.sh: refusing to install into the source checkout: $project" >&2
    exit 2
  fi
  dest="$project/.opencode/skills/$SKILL_ID"
elif [ "$global_mode" -eq 1 ]; then
  dest="$HOME/.config/opencode/skills/$SKILL_ID"
else
  echo "install.sh: pass --project DIR or --global" >&2
  usage >&2
  exit 2
fi

if [ -d "$dest" ] && [ -n "$(ls -A "$dest" 2>/dev/null || true)" ]; then
  if [ "$force" -ne 1 ]; then
    echo "install.sh: destination is not empty: $dest" >&2
    echo "install.sh: pass --force to replace it" >&2
    exit 1
  fi
  rm -rf "$dest"
fi

mkdir -p "$dest"
for rel in "${ALLOWLIST[@]}"; do
  if [[ "$rel" == *"*"* ]]; then
    matches=()
    while IFS= read -r match; do
      [ -n "$match" ] && matches+=("$match")
    done < <(compgen -G "$SCRIPT_DIR/$rel" | LC_ALL=C sort)
    if [ "${#matches[@]}" -eq 0 ]; then
      echo "install.sh: missing source pattern: $rel" >&2
      exit 1
    fi
    for src in "${matches[@]}"; do
      sub="${src#"$SCRIPT_DIR"/}"
      mkdir -p "$dest/$(dirname "$sub")"
      cp -p "$src" "$dest/$sub"
    done
  else
    src="$SCRIPT_DIR/$rel"
    if [ ! -f "$src" ]; then
      echo "install.sh: missing source file: $rel" >&2
      exit 1
    fi
    mkdir -p "$dest/$(dirname "$rel")"
    cp -p "$src" "$dest/$rel"
  fi
done

count="$(find "$dest" -type f | wc -l | tr -d ' ')"
echo "Installed $SKILL_ID"
echo "  destination: $dest"
echo "  skill ID: $SKILL_ID"
echo "  files: $count"
