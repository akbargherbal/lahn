# Implementation Plan — v0.12.0: remove skill rot and fix the v0.11 truth defects

**Date:** 2026-12-28
**Status:** approved
**Base:** `main` at `2a8beee`; version 0.11.0
**Source:** `reports/v011_skill_audit.md`, `reports/v011_findings/final_report.md`, `reports/v011_findings/v012_candidates.md`, and the owner request on 2026-12-28
> **Approved by the owner on 2026-12-28** to implement and push. The file name and tag use `v0.12.0` as the working name.
**One sentence:** Remove dead/rotten installed content and fix the two truthful-tool defects found by v0.11 monitoring (`copy_guard` on two-voice files and the worksheet `scale_map` header), without adding any composing rule or changing the v0.6.0 checkpoint behavior.

## 0. In plain words

After the v0.11.0 investigation and the installed-skill audit, four kinds of mess remain:
1. A pilot script (`lines_pilot.py`) is installed for users but no agent instruction, document, or runtime script uses it.
2. `refs/README.md` is stale from 2026-12-25: it describes uninstalled files, says excerpts are limited to 1–3 per score (contradicting the no-cap rule), and points to `check.py` for a check that now lives in `review.py`/`copy_guard.py`.
3. `review.py`/`copy_guard.py` misread dual-voice scores with `Ins` notes because `copy_guard` does not select the `Vocal` voice; the late check misses copied vocal lines when an instrument line exists.
4. `plan_worksheet.py` silently prints `scale_map=chromatic` when `lines.json` has no `scale_map`, even when the plan is diatonic; and a few installed docs carry stale version labels and ambiguous 1-based melisma wording.

The worked example was already replaced with a real diatonic phrase-card example in the uncommitted working tree; its tests pass and W0 will commit that baseline. This release does **not** touch `thresholds.json`, the bank data, the structural gate, phrase-first selection, scale mapping, the optional `Ins` rule, the agent workflow, or `refs/` data. It removes rot and makes two post-write/worksheet reports tell the truth.

## 1. Source review

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| `scripts/lines_pilot.py` is installed but has no caller in SKILL, installed docs, or runtime scripts; only its own uninstalled test and repository README/CHANGELOG mention it | **true** (`reports/v011_skill_audit.md` R1; `install.sh:49`; `scripts/test_lines_pilot.py`) | W1 removes it from the installed package and repository, with its test |
| `refs/README.md` describes absent files (`excerpts.jsonl`, `intake_report.json`, `scripts/intake.py`) and still states a 1–3 phrase cap and a `check.py` copy check | **true** (`reports/v011_skill_audit.md` R2; file last changed in `133845c`, 2026-12-25) | W2 rewrites it for v0.11+/v0.12 truth and adds a test guard |
| `docs/منهج-التكييف-والبنك.md` and `docs/الفاحص-والعتبات.md` say “مختبَر حتى v0.10.0” while containing v0.11.0 `Ins` sections; `docs/خطة-تصدير-YuE2-والتحقق.md` carries an old date | **true** (audit R3) | W2 removes brittle “until vX” status wording or updates it; W5 brings all dates/status to release truth |
| `docs/مثال-كامل.md` was a labeled legacy/no-phrase plan; it must be updated or removed | **true**, already fixed in the working tree: now `scale_map: diatonic`, two phrase lines via `ref_037:e01`, compiled summary/ABC verified by `test_skill_docs` | W0 commits the updated example and test as baseline; W2/W5 reread it and keep it consistent |
| `copy_guard._line_signatures` reads ABC without `voice='Vocal'`, so on dual-voice `work.abc` it mixes `Ins` events and misses vocal matches | **true** (`reports/v011_findings/final_report.md` H2/C1; `reports/v011_findings/artifact_metrics.json`: 6 near matches and `scale_robust=0` on dual voice vs 15/41 and 19/44 on Vocal-only) | W3 passes the vocal voice explicitly and adds dual-voice regression tests; gates/thresholds unchanged |
| `plan_worksheet.py` defaults a missing `scale_map` to `chromatic` with no indication it was a default; `lines.json` lacked the key and agents could see a header that disagreed with a diatonic plan | **true** (`reports/v011_findings/final_report.md` H1/C2; `scripts/plan_worksheet.py:897`; `lines.json` input schema omitted `scale_map`) | W4 accepts/documents `scale_map` in worksheet input, labels legacy default explicitly, and updates SKILL/docs to pass it from the plan |
| A made two post-gate edits because melisma positions are 1-based and this was discovered after the first gate | **true** (`A seq 35` quote; `reports/v011_findings/final_report.md` C3) | W2 states “1-based on the final note list” explicitly in SKILL/المنهج/المثال; no code or schema change |
| Tool calls, inline Python, and the always-loaded 63.4MB `cards_c.jsonl` are high-cost | **true** (v0.11 findings; audit table) but **out of scope for a rot-cleanup release** | Recorded in §7; a behavior-preserving lazy-load/cost experiment is a separate candidate, not mixed with truth fixes |
| `review.py`, `copy_guard.py`, `usage_log.py`, and `refs/ref_*.abc` are not agent-loop files | **true by design** (v0.6.0 post-write separation; `SKILL.md:108`) | Keep them installed for production; do not delete or pull them into the agent loop |

## 2. Decisions to approve

1. **Delete `lines_pilot.py` instead of shipping it.** It has no caller in the installed skill and no documented role; keep its history in `CHANGELOG.md` only. Remove `scripts/lines_pilot.py`, `scripts/test_lines_pilot.py`, its `install.sh` allowlist entry, and the README mention. Do not delete other production/post-write tools (`review.py`, `copy_guard.py`, `usage_log.py`, `refs/ref_*.abc`).
2. **Repair `refs/README.md` and keep it installed.** It documents installed reference data, so it must be accurate: list only the shipped `ref_*.abc`/`ref_*.json` and README, mark `refs/excerpts.jsonl`, `refs/intake_report.json`, and `scripts/intake.py` as repository-only, state the no-cap phrase rule, and send copy checking to post-write `review.py`/`copy_guard.py`. Add a test guard that prevents the old stale cap text from returning to installed docs.
3. **Fix `copy_guard` for dual-voice scores.** Parse the vocal voice explicitly (`voice='Vocal'`) in `_line_signatures` (or equivalent single-voice parsing) so Vocal+Ins files produce the same copy results as Vocal-only files for the same vocal notes. Keep copy checking post-write; no change to the agent loop, gate exit codes, or thresholds.
4. **Make worksheet `scale_map` truthful without breaking legacy previews.** Add `scale_map` to the worksheet input header schema/help; when present use it; when absent keep the legacy chromatic preview but mark the header `scale_map_source: "default_legacy"` and show a short notice in the summary/header. Update SKILL/docs/example to include `scale_map` in `lines.json` (copy it from the plan). No change to plan/compile mapping or old plan replay.
5. **Clarify melisma indexing, no code change.** State explicitly in `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, and `docs/مثال-كامل.md` that `melisma.positions` uses 1-based indices on the final note list (after inserting `_`). Do not add a new validator or change accepted valid plans.
6. **Stability and scope.** No new composing rule, no threshold change, no change to phrase-first selection, scale mapping, structural gate, YuE2 export, `Ins` behavior, or bank data. Valid plans/score outputs keep their current behavior; only previously wrong dual-voice copy reports and unlabeled worksheet headers change. `review.py`/`copy_guard.py` stay production-side.

## 3. Base state

Measured on 2026-12-28 on `main` at `2a8beee` (v0.11.0) with the working-tree investigation/audit and updated worked example already present:
- `python3 -m unittest discover -s tests -p 'test_*.py'` = **50 tests OK** (160 s).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` = **150 tests OK, 1 skipped** (v0.11.0 record; rerun in W0).
- Focused checks after the example update: `tests/test_skill_docs.py` 20 OK, `tests/test_bank_text.py` 2 OK, `tests/test_install.py` 10 OK, `tests/test_checkpoint_v060.py` 7 OK.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Legacy pilot script is installed and maintained | `scripts/lines_pilot.py`; `install.sh:49`; `scripts/test_lines_pilot.py` | Dead weight in the installed skill; users/agents may wonder why it exists |
| 2 | Installed reference README is stale and contradicts current rules | `refs/README.md` (last updated 2026-12-25) | Says 1–3 cap, points to absent files and old copy-check location |
| 3 | Installed docs carry stale version/date status lines | `docs/منهج-التكييف-والبنك.md:3`, `docs/الفاحص-والعتبات.md:3`, `docs/خطة-تصدير-YuE2-والتحقق.md:3` | Readers cannot tell whether docs cover v0.11.0 |
| 4 | Dual-voice copy guard mixes `Ins` into vocal signatures | `scripts/copy_guard.py` (`_line_signatures` / `read_abc` call) | `review.py` copy report misses copied vocal lines on scores with `Ins` |
| 5 | Worksheet header defaults missing `scale_map` to chromatic silently; input schema omits it | `scripts/plan_worksheet.py:897` and `SCHEMA`; `SKILL.md`/docs lines.json guidance | Agents see a header that contradicts a diatonic plan |
| 6 | Melisma index base is not stated as 1-based explicitly | `SKILL.md`; `docs/منهج-التكييف-والبنك.md`; `docs/مثال-كامل.md` | A spent two post-gate edit cycles converting 0-based positions (seq 35) |

**Already works and stays:** v0.6.0 checkpoint (phrase-first, diatonic mapping, structural gate, post-write review separation, no forced final tonic); v0.11.0 optional `Ins` path, export, gate, bank and thresholds; updated worked example (real phrase line, compiled outputs tested); all production/post-write tools and reference data; all current agent instructions and workflow order.

## 4. Workstreams

W0 is baseline and branch. The last one is release and merges the release branch into `main`.

### W0 — Baseline, plan approval, branch (P0)

**Files:** `docs/PLAN-v0.12.0.md`, `docs/README.md`, `PROGRESS.md`, plus the current dirty baseline files (`reports/v011_findings/`, `reports/v011_skill_audit.md`, `docs/مثال-كامل.md`, `tests/test_skill_docs.py`)
**Change:** Confirm owner approval and push access; never print or save tokens. Commit the current working tree as `baseline` (or as the first baseline commit if clean), create branch `release/v0.12.0`, mark this plan approved, add its index entry, reset `PROGRESS.md` (last/next/suite/open questions), commit W0, tag `pre-v0.12.0`, push branch and tag.
**Tests:** Full baseline suites green (`tests` 50 OK; `scripts` 150 OK, 1 skipped) and `tests/test_skill_docs.py` green with the updated example.
**Done when:** branch, baseline tag, plan, index entry, and `PROGRESS.md` are pushed.

### W1 — Remove the legacy lines pilot from the skill and repository (P1)

**Files:** delete `scripts/lines_pilot.py` and `scripts/test_lines_pilot.py`; update `install.sh`, `README.md`, `tests/test_install.py`
**Change:** Remove `scripts/lines_pilot.py` from the `ALLOWLIST`, remove its root README entry, delete the script and its standalone test (leave historical `CHANGELOG.md` and archive docs unchanged). Keep all other scripts, especially `review.py`, `copy_guard.py`, `usage_log.py`, `tool_trace.py`, and `refs/ref_*.abc`. Update install-boundary tests to assert `lines_pilot.py` is neither listed nor copied.
**Tests:** `tests/test_install.py` green updated allowlist/file count; `python3 -m unittest discover -s scripts -p 'test_*.py'` green with the remaining tests (expected 5 fewer); grep installed tree has no `lines_pilot` reference outside historical CHANGELOG/archive/reports.
**Done when:** `install.sh --list` and a fresh install contain no `lines_pilot.py`, and no runtime/doc reference remains in the installed skill.

### W2 — Repair stale documentation and clarify melisma indexing (P1)

**Files:** `refs/README.md`, `docs/منهج-التكييف-والبنك.md`, `docs/الفاحص-والعتبات.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/مثال-كامل.md`, `SKILL.md`, `tests/test_bank_text.py`, `tests/test_skill_docs.py`
**Change:**
- Rewrite `refs/README.md` for the installed skill: describe shipped `ref_*.abc`/`ref_*.json` and README; label `refs/excerpts.jsonl`, `refs/intake_report.json`, `scripts/intake.py`, `data/...pkl` as repository-only/not installed; remove the stale “1–3 excerpts per score” rule (state phrase-unit no-cap rule) and point literal copy checking to post-write `review.py`/`copy_guard.py` rather than a later `check.py` step. Keep accurate data statistics/quality notes.
- Remove brittle “مختبَر حتى v0.10.0” status phrases from installed docs (replace with version-neutral status/update date that W5 refreshes for v0.12.0); update the export doc date at W5.
- Add one explicit sentence in `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, and `docs/مثال-كامل.md`: `melisma.positions` is 1-based on the final note list after inserting `_` (first note = position 1); keep existing examples valid.
- Reread the installed docs for any other contradiction with the current no-cap/post-write/no-forced-Ins rules; fix by replacing text, never stacking a second version.
**Tests:** Add `refs/README.md` to the installed-doc stale-pattern guard in `test_bank_text.py`; add doc assertions for the melisma 1-based wording and absence of the old “حتى v0.10.0”/1–3 cap statements in installed docs; `tests/test_skill_docs.py` and `tests/test_bank_text.py` green.
**Done when:** installed docs tell one current story, refs README matches the installed tree, and doc tests guard the repaired statements.

### W3 — Fix copy_guard to read the vocal voice on dual-voice scores (P1)

**Files:** `scripts/copy_guard.py`, `scripts/test_copy_guard.py`, `scripts/test_review.py`, `docs/الفاحص-والعتبات.md` (one clarifying sentence if needed), `SKILL.md` (only if it makes an inaccurate claim)
**Change:** Ensure `_line_signatures`/signature construction parses the `Vocal` voice explicitly (`abclib.read_abc(..., voice='Vocal')` or equivalent) for dual-voice `work.abc`, while single-voice behavior stays identical. Keep existing exact/near match thresholds, `ok` semantics, `scale_robust` advisory output, `review.py --fail-on-copy`, and `check.py --gate` untouched. Update the checker doc’s copy-guard description to say it reads the vocal line on dual-voice files.
**Tests:** Add a small synthetic Vocal+Ins fixture whose Vocal notes match a reference/A-like pattern plus an `Ins` line with notes; assert dual-voice `copy_guard` results (matches and scale-robust counts) equal Vocal-only results and that adding `Ins` does not shift/miss vocal matches; assert single-voice (`Vocal` only or no `Ins`) outputs are byte-identical to pre-fix; `scripts/test_copy_guard.py` and `scripts/test_review.py` green; `check.py --gate` exits unchanged on the fixture; `tests/test_checkpoint_v060.py` green.
**Done when:** a reviewer running `review.py` on a score with `Ins` sees the same vocal copy findings as on the Vocal-only version, and the agent gate/thresholds are unchanged.

### W4 — Make worksheet scale_map source truthful (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/مثال-كامل.md`, `tests/test_skill_docs.py`
**Change:**
- Add `scale_map` to the worksheet input header schema/help (`diatonic`/`chromatic` if provided; keep validation). When provided, use it and mark the output header with `scale_map_source: "input"`. When absent, preserve the legacy chromatic preview behavior but mark `scale_map_source: "default_legacy"` and print a short notice in the summary/header so it is never presented as a confirmed plan value; do not change candidate scores/selection.
- Update SKILL/docs/example to say the `lines.json` header should carry `scale_map` copied from the plan (new plans: `"diatonic"`); make clear a missing field is legacy fallback, not a plan decision.
- No change to `plan_compile` mapping, plan validation, bank data, thresholds, or existing plan outputs.
**Tests:** `test_plan_worksheet.py`: input with `scale_map: diatonic` reports diatonic and source input; missing field reports legacy source explicitly and remains otherwise compatible with legacy fixtures; summary/header wording tested; candidate IDs/scores unchanged for the same input except the added truthful metadata/notice; `tests/test_skill_docs.py` green for updated guidance.
**Done when:** a worksheet made from a diatonic plan and lines file shows `diatonic` with source `input`; a missing field is visibly labeled legacy default, and no preview silently claims chromatic as chosen.

### W5 — Validation record and release (P0)

**Files:** new `reports/v012_validation.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, `docs/archive/PLAN-v0.12.0.md`, `docs/README.md`, `README.md`, `PROGRESS.md`, `SKILL.md` (frontmatter version), docs dates/status lines updated above
**Change:** Run full suites and focused checks: (a) `tests/test_install.py` proves lines_pilot absent and the rest of the allowlist unchanged (except expected fix); (b) `test_copy_guard.py`/`test_review.py` dual-voice regression passes and a no-`Ins` fixture remains byte-identical; (c) `test_plan_worksheet.py` diatonic/missing scale_map cases pass; (d) doc tests prove refs/README stale text gone, melisma 1-based wording present, and updated worked example compiles/matches; (e) `tests/test_checkpoint_v060.py` green; (f) full `tests` and `scripts` suites green. Record commands/results in `reports/v012_validation.md`. Reread every changed doc top to bottom for rot/contradiction/confusion; fix by replacing old text. Update `CHANGELOG.md`, add §9 decision rows to `docs/DECISIONS.md`, bump SKILL frontmatter/version/changelog to v0.12.0, move plan to `docs/archive/`, update README/docs indexes, set `PROGRESS.md` done, tag `v0.12.0`, merge `release/v0.12.0` into `main` and push branch/tag/main, verify main and tag point at release commit.
**Tests:** full `python3 -m unittest discover -s tests -p 'test_*.py'` green; full `python3 -m unittest discover -s scripts -p 'test_*.py'` green; `tests/test_checkpoint_v060.py`, `tests/test_install.py`, `tests/test_skill_docs.py`, `tests/test_bank_text.py` green; validation report records dual-voice copy-guard parity and example compile equality.
**Done when:** all evidence recorded, docs reread and clean, release tagged and merged into `main` and pushed, `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.12.0`, target branch `main`, baseline tag `pre-v0.12.0`, release tag `v0.12.0`.
- **Start:** check push access; never print or save tokens. Commit the dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/v0.12.0` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit generated output, except: the already-tracked investigation baseline files under `reports/v011_findings/`, `reports/v011_skill_audit.md`, and the new `reports/v012_validation.md`. Do not commit temporary output, `local_workspace/`, or raw session exports.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.12.0` |
| C1 rot removed and docs repaired | W1–W2 | none |
| C2 truth fixes | W3–W4 | none |
| C3 release | W5 | `v0.12.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 remove lines pilot | W0 |
| 3 | W2 docs rot and melisma clarity | W0 |
| 4 | W3 copy guard dual-voice fix | W0 |
| 5 | W4 worksheet scale_map truth | W0, W2 |
| 6 | W5 validation and release | W1–W4 |

## 7. Out of scope

- **`cards_c.jsonl` lazy loading / bank load cost.** The 63.4MB file loads on retrieve/worksheet/compile; reducing it may change defaults or needs an experiment. Keep data and behavior; profile separately after release.
- **Tool-call/inline-Python cost reduction (C5).** Do not add workflow rules or rewrite summaries in this cleanup release; measure separately with byte-equality guards.
- **New advisory final-cadence/peak check (C4).** Not rot; a new product behavior needing owner decision/listening; keep deferred.
- **Any change to phrase-first selection, scale mapping, structural gate, YuE2 export, optional `Ins` behavior, `thresholds.json`, bank/ref data, or the v0.6.0 checkpoint.**
- **Removing production-only tools (`review.py`, `copy_guard.py`, `usage_log.py`) or `refs/ref_*.abc`.** They are intentionally outside the agent loop; keep post-write separation.
- **Rewriting repository-only build/archive scripts and historical plans/CHANGELOG.** Audit scope was the installed skill; leave repo-only history alone.
- **Listening/beauty judgment.**

## 8. Definition of done

- [ ] W1: `lines_pilot.py` and its test removed from source/install/README; install boundary test green; no installed reference remains.
- [ ] W2: `refs/README.md` matches installed data and current rules; stale version/date/cap text removed; melisma 1-based documented; doc tests guard these.
- [ ] W3: `copy_guard` on dual-voice scores matches Vocal-only results; synthetic regression and no-`Ins` stability tests pass; gate/thresholds unchanged.
- [ ] W4: worksheet accepts/reports `scale_map` with source; missing field clearly marked legacy default; docs/example pass `scale_map`; worksheet tests green.
- [ ] W5: validation report records suites and focused checks; changed docs reread; version/changelog/decisions updated; plan archived; release tagged and merged into `main` and pushed; `PROGRESS.md` current.
- [ ] Full suite is green and changed docs are reread.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-28 | Remove legacy `scripts/lines_pilot.py` and its test from the installed skill and repository; keep production/post-write tools and their data | proposed |
| 2026-12-28 | Repair `refs/README.md` in the installed skill (shipped vs repo-only files, no-cap rule, post-write copy check) and remove brittle version labels from installed docs | proposed |
| 2026-12-28 | Make copy_guard voice-aware on dual-voice scores (`Vocal` parsing) with regression tests; keep post-write review separation, gate, and thresholds unchanged | proposed |
| 2026-12-28 | Make worksheet `scale_map` truthful: accept/report input value, mark missing legacy default, and pass `scale_map` from plan in `lines.json` docs | proposed |
| 2026-12-28 | State melisma positions as 1-based on the final note list in SKILL/docs; no code behavior change | proposed |
| 2026-12-28 | Keep worked example updated to a real diatonic phrase-card plan (already in baseline) and tested against compiled outputs; no return to legacy/no-phrase example | proposed |
