# Validation record — v0.16.0

**Date:** 2026-12-30 · **Branch:** `release/v0.16.0` · **Base:** `main` at `d6f639a` (post-v0.15.0), baseline tag `pre-v0.16.0`.

**Owner instruction:** asked to update the checkpoint wording from v0.6.0 to v0.15.0 in `AGENTS.md` and `docs/DECISIONS.md`, then execute the approved plan `docs/archive/PLAN-v0.16.0.md`.

## W0 — Baseline, checkpoint wording, branch

- Updated `AGENTS.md` and `docs/DECISIONS.md` (and the corresponding current-checkpoint line in `docs/skill-philosophy.md`) to record **v0.15.0** as the current project quality checkpoint (owner trial 8.5/10), preserving the v0.6.0 winning behavior and the export-boundary rule.
- Baseline before implementation: `python3 -m unittest discover -s tests -p 'test_*.py'` → **58 OK** (80.2 s); `python3 -m unittest discover -s scripts -p 'test_*.py'` → **164 OK (1 skipped)** (380.8 s).
- Branch `release/v0.16.0` and baseline tag `pre-v0.16.0` pushed; W0 plan and docs committed.

## W1 — Shared plain-or-compressed runtime readers

- `scripts/abclib.py`: added standard-library helpers `resolve_data_file`, `data_file_exists`, `open_data_text`, `read_data_text`, `data_file_fingerprint`, `data_file_size`, and `RefReader` (`names`, `read_text`, `fingerprint`) with plain precedence and sibling `.gz` / `refs.jsonl.gz` fallback (direct bundle path accepted). No extraction; no writes inside the skill folder.
- Routed runtime readers through them: `retrieve.py` (cards, cards C, blueprints, instrument cards, cache enable/fingerprint), `plan_compile.py` (cards/instrument cards), `line_helper.py` (card lookup), `abclib.card_source_key` (refs JSON with ZIP-aware cache fingerprint), `duration_prior.py` (refs JSON), `copy_guard.py` (refs ABC).
- New `scripts/test_compressed_layout.py` (11 tests) covers helper precedence, compressed-only fixture bytes, full bank counts/IDs and lazy instrument loading, `split=build`, compressed cache invalidation, retrieve CLI parity, plan compile with instrument, line helper, duration prior, card source key, copy guard, and no changes in the compressed tree.

## W2 — `install.sh --claude` package builder

- Added `--claude [--out FILE] [--force]` (default `./lahn.zip`), rejecting combinations with `--project`/`--global`/`--list` and existing outputs without `--force`; `--project`/`--global` keep the exact plain runtime allowlist.
- New repository-only `tools/package_claude.py` compresses the three bank files deterministically with gzip (`mtime=0`, level 9), stores only runtime refs as JSON lines in `refs.jsonl.gz` (never a nested ZIP), writes the outer ZIP with root `SKILL.md`, and refuses packages over 200 files, 30,000,000 uncompressed entry bytes, nested `.zip` files, plain bank copies, `refs/`, `__pycache__`, `.pyc`, or repository-only files.
- `python3 tests/test_install.py` → **13 OK** (88.5 s after the nested-ZIP fix): layout, byte equality after decompression, limits, deterministic rebuild, argument errors, plain-install tree unchanged at **382** paths, and extracting/running the compressed-only package.
- Built package: **29 files**, **9,245,836** uncompressed entry bytes, **7,797,907** archive bytes, **354** refs (177 `.abc` + 177 `.json`) in `refs.jsonl.gz`. Under both limits; no nested `.zip` file.

## W3 — Frontmatter, invocation, and production docs

- `SKILL.md` now uses `name: lahn` + `metadata.version: "0.16.0"` (no top-level version), keeps the description, and defines `$SKILL` as the folder containing `SKILL.md` with explicit path-substitution wording. `tests/test_skill_docs.py` guards were updated and extended.
- Production docs (`docs/skill/مرجع-الأدوات.md`, `docs/skill/بطاقات-البنك.md`) describe logical runtime paths, `.gz` storage, and `refs.jsonl.gz`, and say not to unpack them. `docs/skill-philosophy.md` records the current v0.15.0 checkpoint preserving v0.6.0.

## W4 — Read-only compressed-only parity and package checks

Harness: `/tmp/opencode/validate_v016.py` (run against a plain `install.sh --project` copy and the extracted `install.sh --claude` package; both trees set read-only; `PYTHONDONTWRITEBYTECODE=1`, `LAHN_BANK_CACHE=0`).

- Package checks: root `SKILL.md`; no plain bank files; no `refs/` directory; no nested `.zip`; `bank/cards.jsonl.gz`, `bank/cards_c.jsonl.gz`, `bank/instrument_cards.jsonl.gz`; `bank/blueprints.jsonl`; `refs.jsonl.gz` with 177 + 177 sorted runtime refs; all decompressed bank and ref bytes equal source bytes; all other package files equal source bytes.
- Plain OpenCode install: **382 files**, exact v0.15.0 allowlist paths, every installed file byte-equal to the current source file.
- **18 commands** produced identical return codes and stdout between plain and compressed-only read-only copies: retrieve (vocal line), retrieve (tier C), retrieve (`split=build`), retrieve (instrument), scaffold, worksheet, assemble, compile (with instrument), verify provenance, work structural gate, export, native YuE2 check, score structural gate, review, copy guard, duration prior, line helper `syllabify`, and line helper `adapt-phrase`.
- **11 generated work files** matched by name and byte content: `plan.json`, `plan_002.json`, `work.abc`, `manifest.json`, `score.abc`, `score.sidecar.json`, `worksheet.json` plus the fixed inputs (the time-varying `.lahn/` tool trace was excluded).
- Snapshots (bytes, sizes, mtimes) of both skill trees were unchanged before/after; no `__pycache__` was created. All real `$SKILL/scripts/...` paths in docs resolve in the compressed package; logical bank paths resolve through the `.gz` reader and refs through `refs.jsonl.gz`.
- Generated package copy for the owner's live check: `/tmp/opencode/lahn-v0.16.0.zip` (not committed; regenerate with `bash install.sh --claude --out lahn.zip`).

### Live claude.ai check

**Upload attempted; nested ZIP rejected; fixed package pending upload/run.** The owner uploaded the first `lahn.zip`; the claude.ai screen recognised `lahn` and its `SKILL.md`, but rejected the archive with: «There's another zip file inside this one: refs.zip. Remove it and try again.» The package was changed to store runtime refs in `refs.jsonl.gz` (gzip JSONL data, no nested ZIP) and re-validated locally; a real upload and skill smoke run of the new package are still pending. Support is not claimed as verified until the owner reports that result.

### W5 — Post-upload nested-ZIP fix

- Replaced nested `refs.zip` with the gzip JSONL bundle `refs.jsonl.gz` in `abclib.RefReader`, `tools/package_claude.py`, tests, docs, and package validation; added a package guard rejecting any `.zip` entry inside the outer package.
- OpenCode/source path unchanged: plain files and directories still win; `install.sh --project`/`--global` still install the exact plain 382-file layout; bank/ref data and tool outputs unchanged.
- Focused rerun after the fix: `scripts/test_compressed_layout.py` **11 OK** (100.4 s); `tests/test_install.py` **13 OK** (88.5 s); validation harness **18/18 commands** and **11/11 work files** byte-identical; plain install still 382 files matching the current source.

### Suites

- Final post-fix `python3 -m unittest discover -s tests -p 'test_*.py'` → **62 OK** (106.0 s).
- Final post-fix `python3 -m unittest discover -s scripts -p 'test_*.py'` → **175 OK (1 skipped)** (448.8 s; the new compressed-layout module has 11 tests).
- Focused post-fix: `tests/test_install.py` **13 OK** (88.5 s); `scripts/test_compressed_layout.py` **11 OK** (100.4 s).

### Changed-doc reread

- Reread `SKILL.md` top to bottom as a fresh reader; `$SKILL` definition, metadata frontmatter, six-step flow, and compressed-storage wording read as one instruction set. Reread changed production docs, `docs/skill-philosophy.md`, `README.md`, `docs/README.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, and the archived plan; no rot, contradiction, or duplicate-version wording left.

### Release state

- Version `0.16.0` in metadata, changelog, root README, and docs index; plan archived at `docs/archive/PLAN-v0.16.0.md`; decision rows added to `docs/DECISIONS.md`; source bank and refs unchanged (plain). Release branch commits are pushed; merge into `main`, tag `v0.16.0`, and the owner's live claude.ai check remain pending owner approval.
