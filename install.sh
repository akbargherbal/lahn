#!/usr/bin/env bash
# Install the lahn skill into an OpenCode project, or build the claude.ai package.
#
# Usage:
#   bash install.sh --project DIR [--force]
#   bash install.sh --global  [--force]
#   bash install.sh --claude [--out FILE] [--force]
#   bash install.sh --list
#
# --project DIR copies the runtime skill files into
# DIR/.opencode/skills/lahn/ and creates DIR when missing.
# --claude builds a compressed lahn.zip for claude.ai (default ./lahn.zip).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ID="lahn"

# Runtime files only: SKILL.md, the production docs bundle under docs/skill/,
# the runtime scripts, thresholds, the compact bank (cards + blueprints +
# instrument cards), and the tier-A reference corpus used by check.py and
# duration_prior.py (ABC + metadata).  The ref_* patterns and docs/skill/*.md
# expand at install time.  Development docs and READMEs (including the full
# docs/*.md development references, bank/README.md, refs/README.md), tests,
# scores, reports, build tools, the rest of the bank, and refs/excerpts.jsonl
# stay out of the installed skill and remain repository-only.
ALLOWLIST=(
  SKILL.md
  'docs/skill/*.md'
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
  scripts/YUE2_ABC_LICENSE.txt
  thresholds.json
  'bank/cards*.jsonl'
  bank/blueprints.jsonl
  bank/instrument_cards.jsonl
  'refs/ref_*.abc'
  'refs/ref_*.json'
)

usage() {
  cat <<'EOF'
Usage:
  bash install.sh --project DIR [--force]
  bash install.sh --global  [--force]
  bash install.sh --claude [--out FILE] [--force]
  bash install.sh --list

  --project DIR   Create DIR when missing, then install
                  DIR/.opencode/skills/lahn/
  --global        Install into ~/.config/opencode/skills/lahn/
  --claude        Build a compressed lahn.zip for claude.ai
                  (default ./lahn.zip; SKILL.md at the archive root)
  --out FILE      Output path for --claude
  --force         Replace a non-empty destination or existing package
  --list          Print the skill files and copy nothing

  Installs production docs under docs/skill/ only; development docs stay in the repository.
EOF
}

copy_runtime() {
  local dest="$1" rel src sub match
  local -a matches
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
}

project=""
global_mode=0
claude_mode=0
claude_out=""
out_seen=0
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
    --claude)
      claude_mode=1
      shift
      ;;
    --out)
      [ "$#" -ge 2 ] || { echo "install.sh: --out needs a file" >&2; exit 2; }
      claude_out="$2"
      out_seen=1
      shift 2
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

if [ "$claude_mode" -eq 0 ] && [ "$out_seen" -eq 1 ]; then
  echo "install.sh: --out is only valid with --claude" >&2
  exit 2
fi

if [ "$claude_mode" -eq 1 ] && [ "$list_only" -eq 1 ]; then
  echo "install.sh: choose --claude or --list, not both" >&2
  exit 2
fi

if [ "$list_only" -eq 1 ]; then
  printf '%s\n' "${ALLOWLIST[@]}"
  exit 0
fi

if [ "$claude_mode" -eq 1 ] && { [ -n "$project" ] || [ "$global_mode" -eq 1 ]; }; then
  echo "install.sh: choose --claude or an OpenCode install, not both" >&2
  exit 2
fi

if [ -n "$project" ] && [ "$global_mode" -eq 1 ]; then
  echo "install.sh: choose --project or --global, not both" >&2
  exit 2
fi

if [ "$claude_mode" -eq 1 ]; then
  out="${claude_out:-$PWD/lahn.zip}"
  if [ -d "$out" ]; then
    echo "install.sh: output is a directory: $out" >&2
    exit 2
  fi
  if [ -e "$out" ] && [ "$force" -ne 1 ]; then
    echo "install.sh: output exists: $out" >&2
    echo "install.sh: pass --force to replace it" >&2
    exit 1
  fi
  stage="$(mktemp -d "${TMPDIR:-/tmp}/lahn-claude.XXXXXX")"
  cleanup_stage() {
    [ -n "${stage:-}" ] && rm -rf "$stage"
  }
  trap cleanup_stage EXIT
  stage_runtime="$stage/runtime"
  mkdir -p "$stage_runtime"
  copy_runtime "$stage_runtime"
  package_args=(--stage "$stage_runtime" --out "$out")
  if [ "$force" -eq 1 ]; then
    package_args+=(--force)
  fi
  python3 "$SCRIPT_DIR/tools/package_claude.py" "${package_args[@]}"
  exit 0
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
  echo "install.sh: pass --project DIR, --global, or --claude" >&2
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
copy_runtime "$dest"

count="$(find "$dest" -type f | wc -l | tr -d ' ')"
echo "Installed $SKILL_ID"
echo "  destination: $dest"
echo "  skill ID: $SKILL_ID"
echo "  files: $count"
