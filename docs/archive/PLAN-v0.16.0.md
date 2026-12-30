# Implementation Plan — v0.16.0 (working name): add a claude.ai export with a compressed runtime bank while keeping the OpenCode install unchanged

**Date:** 2026-12-30
**Status:** implemented on 2026-12-30 (owner approval pending for the release merge/tag and the live claude.ai upload/run check)
**Base:** `main` at `d6f639a` (tag `v0.15.0`) plus the uncommitted `AGENTS.md` export-boundary edit from this session; release branch `release/v0.16.0` after approval; version 0.15.0
**Source:** owner request of 2026-12-30 after claude.ai rejected `lahn.zip` for exceeding 30MB uncompressed, plus the owner rule to document the OpenCode/claude.ai export split in `AGENTS.md`.
**One sentence:** Add a separate `install.sh --claude` ZIP package whose runtime bank is compressed and read directly by the same tools, while keeping the source bank, OpenCode installs, music logic, data, and tool outputs unchanged.

## 0. In plain words

claude.ai does not accept the current skill package: its installed runtime tree is 382 files and 137.4MB uncompressed, while the upload limit is under 30MB uncompressed and at most 200 files. The package size is almost all in three bank files and the individual reference files.

This release adds two layouts for the same runtime skill:

- **OpenCode keeps today's layout:** `install.sh --project` and `--global` install the same plain 382-file layout as v0.15.0 (contents come from this release's source).
- **claude.ai gets a separate ZIP:** `install.sh --claude` builds a package with the three large bank files stored as `.gz`, and the runtime reference files collected into one gzip JSONL data file `refs.jsonl.gz`. Measured from the current allowlist, this is 29 files and about 9.5MB of uncompressed outer-ZIP entries, both safely under the limits.

The runtime scripts learn to read either layout through one shared reader: prefer a plain file or directory when it exists, otherwise read the compressed form without unpacking it. This is a packaging change only. The source bank stays plain, the musical workflow stays the same, and every tool must produce the same result from either layout.

One point cannot be proved locally: claude.ai must accept a ZIP that contains `.gz` data files (including `refs.jsonl.gz`, not a nested ZIP) and its sandbox must run the Python tools from the skill folder. The release therefore prepares the package and proves local parity first, then records the owner's real upload/run check before claiming claude.ai support. The first real upload rejected a nested `refs.zip`; the package was changed to the gzip JSONL bundle shown here.

## 1. Source review

Measured on 2026-12-30 from the current repository and the installed runtime allowlist.

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| The current installed skill is too large for claude.ai | **true** — 382 files, 137,379,112 bytes uncompressed; claude.ai rejects over 30MB uncompressed and over 200 files | W2 builds a compact claude.ai package; W4 checks the limits automatically |
| Compressing the three bank files and bundling refs removes the size problem | **true locally** — with `gzip -9 -n` the three bank files total about 6.4MB; the `refs.jsonl.gz` data bundle is about 1.0MB; the resulting outer ZIP has 29 files and about 9.5MB of uncompressed entries | W1 reads this layout; W2 builds it |
| The uploaded ZIP's contents must be changed in the source repository | **false** — only the claude.ai package needs the compressed layout; changing the source bank or OpenCode install would alter the working v0.15.0 export for no reason | W1–W2 preserve plain source files and plain OpenCode installs |
| `refs.jsonl.gz` should contain everything under `refs/` | **half** — runtime uses only `ref_*.abc` and `ref_*.json` (354 files); `README.md`, `excerpts.jsonl`, and `intake_report.json` are repository-only | W2 bundles only the 354 runtime reference files |
| Python standard-library support is enough | **true** — `gzip`, `zipfile`, and normal text I/O cover the compressed layout; no new dependency is needed | W1 uses standard-library readers only |
| A `.skill` file or plugin manifest is required | **false for this package** — the claude.ai upload screen accepts a `.skill` or `.zip` containing top-level `SKILL.md`; the current ZIP was recognised as `lahn` before the size error | W2 outputs a normal `lahn.zip` with `SKILL.md` at the root |
| The current frontmatter is fully portable | **half / spec risk** — `name` and `description` are standard, but top-level `version` is not one of the standard fields; `metadata` is the standard map for extra strings | W3 moves `version` under `metadata` and updates guards |
| Writing "`$SKILL` is the folder containing `SKILL.md`" is enough for claude.ai | **half / unverified** — the meaning is clear, but a shell variable may not persist between commands or be set by the host | W3 adds portable path-substitution wording; W4 records the real claude.ai smoke result |
| claude.ai has a sandbox with Python, so the runtime scripts can run | **likely true from owner information, still needs a live check** — the remaining questions are the skill folder path, read-only files, and compressed-file access in that sandbox | W1 avoids writes to the skill folder; W4 tests a read-only local copy and requests one live run |
| The compressed package needs different musical logic or data | **false** — only storage and packaging change | W4 compares plain and compressed outputs and file contents |

## 2. Decisions to approve

1. **Keep source and OpenCode plain; compress only the claude.ai package.** The source repository keeps plain `bank/*.jsonl` and individual `refs/ref_*` files. `--project` and `--global` stay as v0.15.0 (same 382 files, same behavior).
2. **Add `bash install.sh --claude [--out FILE] [--force]`.** Default output is `lahn.zip` in the current directory. The archive has `SKILL.md` at its root, uses the same runtime allowlist, has no `__pycache__` or repository-only files, stores `cards.jsonl`, `cards_c.jsonl`, and `instrument_cards.jsonl` as `.gz`, and stores only runtime refs inside the gzip JSONL data file `refs.jsonl.gz` (any nested `.zip` is rejected). Refuse to overwrite an existing output without `--force`. Print file count and uncompressed-entry size, and fail if the package exceeds 200 files or 30,000,000 uncompressed bytes. Use `.zip`; do not add a `.skill` variant in this release.
3. **Use one shared plain-or-compressed reader in `abclib.py`.** Plain files/directories win when present; otherwise read `.gz` or the sibling bundle `refs.jsonl.gz`. This applies to custom `--bank`/`--refs` paths too. Never unpack to disk and never write inside the skill directory. Preserve cache behavior, with fingerprints based on the actual source files.
4. **Move the skill version under standard `metadata`.** Keep `name: lahn` and `description` unchanged. Set `metadata.version: "0.16.0"` for the release and update tests that currently read a top-level `version`.
5. **Make the skill-folder command convention portable.** Keep the existing `$SKILL/...` commands, define `$SKILL` in `SKILL.md` as the folder containing `SKILL.md`, and tell the reader to substitute the actual folder path when the shell variable is not set.
6. **Do not claim live claude.ai support without a live check.** Local parity and the size/file limits must pass in tests. The owner then uploads the generated `lahn.zip` and runs one skill smoke test in claude.ai; if that has not happened, the report must say "local package verified; claude.ai upload/run unverified" rather than claiming support.

## 3. Base state

Measured on 2026-12-30 on `main` at `d6f639a` plus the uncommitted `AGENTS.md` edit:
- `python3 -m unittest discover -s tests -p 'test_*.py'` → **58 OK** (80.2 s).
- Last recorded v0.15.0 full scripts suite: `python3 -m unittest discover -s scripts -p 'test_*.py'` → **164 OK (1 skipped)** (360.9 s); W0 reruns it before edits.
- Current installed OpenCode tree from `install.sh --project`: **382 files**, 137,379,112 bytes.
- Measured compressed prototype from the same runtime files: **29 files**, about 8.7-9.5MB uncompressed in the outer ZIP (`cards.jsonl.gz` ≈ 2.9MB, `cards_c.jsonl.gz` ≈ 3.0MB, `instrument_cards.jsonl.gz` ≈ 514KB, `refs.jsonl.gz` ≈ 1.0MB, plus the remaining plain runtime files).

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | No claude.ai packaging mode exists | `install.sh` | claude.ai rejects the plain installed tree |
| 2 | Runtime readers require plain files and directories | `scripts/retrieve.py`, `plan_compile.py`, `line_helper.py`, `abclib.py`, `duration_prior.py`, `copy_guard.py` | A compressed package cannot run |
| 3 | Existing `version` frontmatter field is non-standard | `SKILL.md`, `tests/test_skill_docs.py` | Upload/spec risk; test pins the old field |
| 4 | Production docs name only plain bank files and do not define `$SKILL` in `SKILL.md` | `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, `docs/skill/بطاقات-البنك.md` | Claude/user may try to open or unpack files incorrectly, or fail to locate scripts |
| 5 | Tests cover only the plain install | `tests/test_install.py`, script tests | No proof of compressed-only, read-only, size-limit, or output parity |
| 6 | The export-split rule is written in `AGENTS.md` but not committed | `AGENTS.md` | Future sessions need it committed with the release |

**Already works and stays:** v0.15.0 quality checkpoint (including the v0.6.0 winning behavior); phrase-first material and scale mapping; manual choices; all bank/refs/thresholds; structural gate; post-write review separation; optional `Ins`; export contract; 12-TET disclosure; plain OpenCode install and its exact 382-file allowlist.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release and merges the release branch into `main`.

### W0 — Baseline, approval, branch (P0)

**Files:** `docs/PLAN-v0.16.0.md`, `AGENTS.md`, `PROGRESS.md`
**Change:** Obtain owner approval on §2. Check push access without printing or saving tokens. Create `release/v0.16.0` from `main` at `d6f639a`, tag that base commit as `pre-v0.16.0`, commit the approved plan and the existing `AGENTS.md` export-boundary section as W0, and update `PROGRESS.md`. Run both full suites before editing code and record exact counts in the plan/progress.
**Tests:** `python3 -m unittest discover -s tests -p 'test_*.py'` and `python3 -m unittest discover -s scripts -p 'test_*.py'` both green before implementation.
**Done when:** plan approved, branch/tag state is clear, baseline results are recorded, and `AGENTS.md` export rule is committed.

### W1 — Shared plain-or-compressed runtime readers (P0)

**Files:** `scripts/abclib.py`, `scripts/retrieve.py`, `scripts/plan_compile.py`, `scripts/line_helper.py`, `scripts/duration_prior.py`, `scripts/copy_guard.py`, relevant script tests (including a new focused compressed-layout test module)
**Change:**
- Add shared standard-library helpers in `abclib.py` for the two logical layouts: a data file resolves to the plain path when present, otherwise `.gz`; a refs location resolves to a plain directory when present, otherwise the sibling gzip JSONL bundle `refs.jsonl.gz` (also accept a direct bundle path). Provide text open/read, line iteration, glob/list names, existence, and cache-fingerprint support.
- Route every runtime bank/ref reader through the helpers: `cards.jsonl`, `cards_c.jsonl`, `blueprints.jsonl`, and `instrument_cards.jsonl` in `retrieve.py`, `plan_compile.py`, and `line_helper.py`; refs JSON in `abclib.card_source_key` and `duration_prior.py`; refs ABC in `copy_guard.py`; cache enablement and fingerprinting in `retrieve.py`. Keep custom `--bank`/`--refs` working with either layout.
- Read archives directly in memory/streaming. Do not extract to the skill folder or elsewhere. Keep the existing optional cache in the user cache directory, with safe fallback when writable cache storage is unavailable.
- Preserve precedence (plain wins when both exist), error types, exit codes, JSON shapes, selection/ranking, and every existing output.
**Tests:** New tests build a compressed-only copy of the runtime data from the same source and compare it with the plain copy: full card counts and IDs, instrument lazy loading, `retrieve.py` responses/ranking and cache on/off, `plan_compile` card loading, `line_helper adapt-phrase`, `duration_prior --compact`, and `copy_guard` exact/near results. Also test custom bank/refs paths, gzip content equals original bytes, refs ZIP root contains only runtime `ref_*` files, and reading from a read-only copy leaves the folder unchanged.
**Done when:** all existing script tests stay green, the new compressed-layout tests pass, and plain/compressed tool outputs match.

### W2 — `install.sh --claude` package builder and limits guard (P0)

**Files:** `install.sh`, new repository-only helper under `tools/` (for example `tools/package_claude.py`), `tests/test_install.py`
**Change:**
- Add `--claude` with optional `--out FILE`; default output is `lahn.zip` in the current directory. Reject combining it with `--project`/`--global`/`--list`, and reject an existing output unless `--force`. Leave `--list`, `--project`, and `--global` behavior unchanged.
- Build from the same single runtime allowlist into a temporary staging directory, with a trap that removes the staging directory. In staging, gzip `cards.jsonl`, `cards_c.jsonl`, and `instrument_cards.jsonl` as deterministic `.gz` files (remove the plain copies), write the 354 runtime `ref_*.abc`/`ref_*.json` files as JSON lines into the gzip data file `refs.jsonl.gz` (never a nested ZIP), and build the outer ZIP with `SKILL.md` at the root. Use Python standard-library `gzip`/`zipfile` for deterministic output; no `__pycache__`, repository docs, tests, reports, or repository-only files enter the archive.
- Verify the built archive before reporting success: root `SKILL.md`; no plain copies of the three gzipped bank files; no `refs/` directory; compressed-only refs; no forbidden paths; at most 200 files; total uncompressed entry size at most 30,000,000 bytes. Print destination, file count, uncompressed-entry size, and archive size; fail clearly if a limit is exceeded.
- Remove the generated ZIP from the source checkout after tests; generated archives are not committed.
**Tests:** Extend `test_install.py` to build into a temporary output, inspect the ZIP, verify root layout and only runtime refs, gzip contents equal source files byte-for-byte, file count and uncompressed-entry sum are under limits, no `__pycache__`/dev files, overwrite needs `--force`, and argument errors are clear. Confirm plain `--project`/`--global` trees still have the same 382 file paths as v0.15.0 and exact copies of the current source files.
**Done when:** `bash install.sh --claude --out /tmp/lahn.zip` produces a valid package under both limits and all existing install tests remain green.

### W3 — Frontmatter, invocation wording, and production docs (P1)

**Files:** `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, `docs/skill/بطاقات-البنك.md`, `tests/test_skill_docs.py`, `AGENTS.md` (already drafted; final check only)
**Change:**
- Move the version from top-level `version` to `metadata.version`; keep `name` and `description` unchanged. Update every test that locates the release version so it reads `metadata.version` and rejects a duplicate top-level version.
- Define `$SKILL` clearly in `SKILL.md` and the tool reference: it is the folder containing `SKILL.md`; when the shell does not already provide the variable, substitute the actual folder path in the command. Keep the existing commands usable in OpenCode.
- Update production docs that name `bank/cards.jsonl`, `bank/cards_c.jsonl`, `bank/instrument_cards.jsonl`, or refs so they describe logical runtime files and mention that a package may store them as `.gz` / `refs.jsonl.gz`, which the scripts read directly and must not be unpacked (no nested ZIP). Do not mention repository-only packaging history or release numbers in production docs.
- Keep the production docs readable as one current instruction set; replace old wording rather than adding a second version.
**Tests:** Update frontmatter/version guards; keep doc purity guards; verify all `$SKILL/...` paths still resolve in both plain and compressed package checks; verify docs contain no stale instruction to unzip the bank or refs.
**Done when:** metadata is standard, `$SKILL` meaning is explicit, production docs describe both layouts truthfully without clutter, and doc tests pass.

### W4 — Validation, live-check record, release prep, and merge (P0)

**Files:** `reports/v016_validation.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, `docs/archive/PLAN-v0.16.0.md`, `docs/README.md`, `README.md`, `PROGRESS.md`, `SKILL.md` metadata version, release docs
**Change:**
- Run the full `tests` and `scripts` suites. Build the claude.ai ZIP and extract it into a read-only temporary directory with no plain bank/refs present. Run the same fixed poem/plan inputs against a plain OpenCode install and the compressed-only tree through retrieval (vocal, tier C/split, and instrument), scaffold, worksheet, assemble, compile, verify provenance, structural gate, export, native check, score gate, review, copy guard, duration prior, and line helper. Compare cards, JSON/stdout outputs, and generated files; record exact commands/results. Confirm decompressed bank/ref contents equal source bytes.
- Confirm plain OpenCode install still matches the exact v0.15.0 allowlist/file layout (382 paths) and that every installed file matches the current source file. Confirm the claude.ai package has 29 runtime files (or record any deliberate change) and stays under limits. Confirm no script writes inside the skill folder.
- Present the generated `lahn.zip` to the owner for the real claude.ai upload and one skill run. Record the result if supplied; if not, mark that line explicitly as unverified and do not claim live claude.ai support.
- Read `SKILL.md` top to bottom as a fresh reader and reread every changed document top to bottom; fix rot, contradiction, or confusion by rewriting. Update changelog, decision rows, version metadata, README/docs index, archive the plan, tag `v0.16.0`, merge `release/v0.16.0` into `main`, and push only after owner approval.
**Tests:** Full suites green; focused install/doc/compressed parity tests green; validation report records archive size/file count, parity results, read-only test, and what was not tested.
**Done when:** changed docs reread, parity and limits verified, live-check status stated honestly, plan archived, release tagged/merged/pushed, `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.16.0`, target branch `main`, baseline tag `pre-v0.16.0`, release tag `v0.16.0`.
- **Start:** check push access; never print or save tokens. Create `release/v0.16.0` from `main` at `d6f639a` and tag `pre-v0.16.0` at that base commit. Then commit the approved plan and the existing `AGENTS.md` export-boundary edit as W0 and push the branch/tag.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/v0.16.0` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit generated `lahn.zip` or temporary extracted trees. Commit only source, tests, docs, and the named validation report.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, the owner's real claude.ai smoke result, or the release tag/merge approval.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.16.0` |
| C1 compressed readers | W1 | none |
| C2 claude.ai package | W2 | none |
| C3 docs and metadata | W3 | none |
| C4 release | W4 | `v0.16.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline/approval/branch | none |
| 2 | W1 shared compressed readers | W0 |
| 3 | W2 `install.sh --claude` package | W1 |
| 4 | W3 metadata, invocation, docs | W1, W2 |
| 5 | W4 validation/release | W2, W3 |

## 7. Out of scope

- **Compressing the source bank or changing the OpenCode install layout.** Source stays plain; only the claude.ai package is compressed.
- **Changing music logic, data content, selection, thresholds, gates, export contract, or tool outputs.** Compression is storage-only.
- **Unpacking the compressed bank/refs at runtime or on first use.** Tools read archives directly.
- **Creating a `.skill` package or `.claude-plugin/plugin.json` manifest.** Use one tested `.zip` package in this release.
- **Supporting other hosts or dependency changes.** Python standard library only; no new runtime package.
- **Claiming claude.ai upload/runtime support without the owner's real check.** The report must state the unverified status if the live check is unavailable.
- **Changing copy-guard policy, the start_midi documentation location, or other open v0.15.0 questions.**

## 8. Definition of done

- [ ] `AGENTS.md` export-boundary rule and this plan are committed on the release branch.
- [ ] Runtime tools read plain and compressed layouts through shared standard-library helpers, with plain precedence and no unpacking or writes inside the skill folder.
- [ ] Compressed-only tests match plain outputs for all affected readers and the full score pipeline.
- [ ] `install.sh --claude` produces a root-`SKILL.md` `lahn.zip` under both claude.ai limits, with no repository-only files or `__pycache__`; plain installs remain unchanged.
- [ ] `SKILL.md` uses standard `metadata.version`, keeps name/description, and defines `$SKILL` clearly; production docs describe compressed storage truthfully.
- [ ] Full suites are green; validation report records exact counts, parity results, read-only check, archive sizes, and what was not tested.
- [ ] Real claude.ai upload/run result is recorded, or the release states honestly that it is still unverified.
- [ ] Version/changelog/decisions/plan archive updated; release branch merged into `main`, tagged, and pushed only after owner approval.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-30 | Add a separate claude.ai ZIP export; keep the source bank and OpenCode installs plain as in v0.15.0. | proposed |
| 2026-12-30 | `install.sh --claude` builds `lahn.zip` with three `.gz` bank files and runtime-only gzip JSONL `refs.jsonl.gz`; fail if the package exceeds 200 files or 30,000,000 uncompressed bytes. | accepted by owner |
| 2026-12-30 | After claude.ai rejected a nested `refs.zip`, package runtime refs as one gzip JSONL data file `refs.jsonl.gz` instead of any nested ZIP. | accepted by owner |
| 2026-12-30 | Runtime scripts use shared standard-library plain-or-compressed readers, prefer plain files, never unpack to disk, and keep outputs identical. | proposed |
| 2026-12-30 | Move `version` into standard frontmatter `metadata`, keep `name`/`description`, and define `$SKILL` as the folder containing `SKILL.md` with path-substitution wording. | proposed |
| 2026-12-30 | Claim live claude.ai support only after a real upload and skill smoke run; otherwise report local verification and mark claude.ai as unverified. | proposed |
