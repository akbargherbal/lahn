# Implementation Plan — 1.0.0: record the v0.19.0 stop point and clean private paths

**Date:** 2027-01-01
**Status:** released on 2027-01-01
**Base:** `main` at `616eaa5` (v0.19.0); version 1.0.0
**Source:** owner request to record v0.19.0 as the non-regression stop point, promote the version to 1.0.0, clean stale docs, and remove personal/sensitive details from tracked files.
**One sentence:** This release changes no music logic; it marks v0.19.0 as the frozen baseline, sets the version to 1.0.0, records the next goals without implementing them, and removes the personal email, GCS bucket name, and absolute local paths from tracked files.

## 0. In plain words

The project reached a stable, owner-reviewed point at v0.19.0. We want that behavior to stay as the floor: future changes may add to it, but no later release may roll it back or return to 0.x versions. So this release only records that milestone in the docs, moves the version number to 1.0.0, and cleans the repository so no private details (an email address, the real storage bucket name, or local machine paths) remain in tracked files. It does not touch the bank, thresholds, checks, music logic, scripts' music behavior, or either export layout. The next goals — lifting quality past 9/10 by finetuning, and cutting the ~25k–40k tokens spent per generated score — are written down only.

## 1. Source review

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| v0.19.0 is the stable stop point | true | Record it as the non-regression floor in philosophy, changelog, decisions, progress, README, and next-release notes. |
| Promote the version to 1.0.0 | true | Update `SKILL.md` `metadata.version`, `CHANGELOG.md`, and current-version lines in docs. |
| Remove personal email, GCS bucket names, absolute local paths | true | Replace them with generic references or relative paths and add a guard test. |
| Next goals are finetuning quality past 9/10 and lowering cost from ~25k–40k tokens per score | true | Record them as next goals only; do not implement. |
| Behavior, bank, thresholds, gate, or exports should change | false | Unchanged. |

## 2. Decisions to approve

1. **v0.19.0 is the non-regression stop point.** Future releases start from it, may not roll back its kept behavior, and never return to 0.x versions. v0.15.0 and v0.6.0 remain recorded checkpoints inside that floor.
2. **Version 1.0.0 is a record-and-cleanup release.** No music logic, bank, thresholds, structural gate, phrase-first material, optional instrument, constraint 3, `join_lines`, YuE2 output, or export layout change.
3. **Private details leave tracked files.** Replace the owner email with “ask the owner”; replace the real bucket name with generic `gs://<bucket>` references and an “ask the owner for the bucket” note; replace absolute home and notebook-root path prefixes with relative paths or generic placeholders.
4. **Next goals are recorded, not started.** Finetuning quality past 9/10 and reducing ~25k–40k tokens per generated score stay as next-release notes.

## 3. Base state

Measured on 2027-01-01: test command `python3 -m unittest discover -s tests -p 'test_*.py'`, result 66 OK (baseline recorded in `PROGRESS.md`).

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Owner email exposed in tracked docs | `README.md`, `docs/data-inventory.md`, `docs/data-tiers.md` | Private detail in the repository. |
| 2 | Real GCS bucket name in 183 tracked files | `README.md`, docs, snapshot index, 177 `refs/ref_*.json` | Private infrastructure name in the repository. |
| 3 | Absolute local home and notebook-root paths | docs, reports, studies, scripts, data metadata | Machine-specific paths and private layout in tracked files. |
| 4 | Version still 0.19.0 and current-status lines point at older checkpoints (v0.15.0/v0.17.0) | `SKILL.md`, `CHANGELOG.md`, `README.md`, `docs/README.md`, `docs/data-inventory.md`, `docs/skill-philosophy.md` | Stale status; no recorded 1.0.0 stop point. |
| 5 | Next-release notes still target “الإصدار 20” | `docs/ملاحظات-الإصدار-القادم.md` | Misleading target after 1.0.0. |

**Already works and stays:** all v0.19.0 behavior (free vision note, docs coherence), v0.15.0/v0.6.0 checkpoints, phrase-first material, scale-aware mapping, structural gate, post-write review separation, optional instrument and instrument-free path, constraint 3, `join_lines`, YuE2 output, plain OpenCode and compressed claude.ai exports, bank/refs/thresholds.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release and merges the release branch into `main`.

### W0 — Baseline, branch, plan (P0)

**Files:** `docs/PLAN-v1.0.0.md`, `PROGRESS.md`
**Change:** Create branch `release/1.0.0` from `main` at `616eaa5` (tag `pre-1.0.0`), write this plan, record baseline progress.
**Tests:** None for docs; baseline doc suite passes.
**Done when:** Branch and baseline tag exist; plan committed.

### W1 — Scrub private details and absolute paths (P0)

**Files:** `README.md`, `docs/data-inventory.md`, `docs/data-tiers.md`, `docs/archive/PLAN-master.md`, `docs/archive/PLAN-v0.18.0.md`, `docs/archive/PLAN-v0.19.0.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `data/snapshots/v3_arabmaqamrock_index.json`, `refs/ref_*.json`, `refs/intake_report.json`, `bank/*report.json`, `track/meta.json`, `db/out/*.json`, `analysis/*.py`, `scripts/test_yue2.py`, `reports/*`, `studies/**`, `CHANGELOG.md`, `PROGRESS.md`
**Change:** Replace the owner email with “ask the owner”; replace the real GCS bucket name with `gs://<bucket>` plus an ask-the-owner note in docs; replace absolute home and notebook-root paths with relative paths, repo-relative paths, or generic placeholders. Keep script behavior unchanged; paths used only as optional external helpers become relative.
**Tests:** New guard in `tests/test_skill_docs.py` checks tracked text files for the owner email, real bucket name, and absolute local path prefixes; `tests/test_skill_docs.py` and `scripts/test_yue2.py` still pass.
**Done when:** Guard passes and no tracked text file matches those private patterns.

### W2 — Record v0.19.0 stop point and version 1.0.0 (P0)

**Files:** `SKILL.md`, `CHANGELOG.md`, `README.md`, `docs/README.md`, `docs/skill-philosophy.md`, `docs/data-inventory.md`, `docs/DECISIONS.md`, `PROGRESS.md`, `docs/ملاحظات-الإصدار-القادم.md`, `reports/v100_validation.md`, `tests/test_skill_docs.py`
**Change:** Bump `metadata.version` to `1.0.0`; add `CHANGELOG` v1.0.0 section; update current-status and next-step lines; update philosophy section 13 to v0.19.0 stop point preserving v0.15.0/v0.6.0 and record next goals (finetuning past 9/10, lower token cost from ~25k–40k); clean stale v0.15/v0.17 current-version text in data inventory; append decision rows; rewrite next-release notes per its rule; add validation record; update doc guards for the new status and stop point.
**Tests:** `tests/test_skill_docs.py` passes including new v1.0.0 and privacy guards; full `tests` suite green.
**Done when:** Version 1.0.0 matches across `SKILL.md`, `CHANGELOG.md`, `README.md`, `docs/README.md`; docs reread clean; guards pass.

### W3 — Validate, archive plan, merge, tag, push (P0)

**Files:** `docs/archive/PLAN-v1.0.0.md`, `reports/v100_validation.md`, `PROGRESS.md`
**Change:** Move plan to archive; record final suite results and release state; merge `release/1.0.0` into `main` (fast-forward); tag `v1.0.0`; push `main` and tag (or save bundle if push fails); verify both point at release commit.
**Tests:** Full `tests` and `scripts` suites green; `tests/test_skill_docs.py` green after archive move.
**Done when:** `main` and `v1.0.0` point at release commit; `PROGRESS.md` current; no stray processes.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/1.0.0`, target branch `main`, baseline tag `pre-1.0.0`, release tag `v1.0.0`.
- **Start:** baseline clean at `616eaa5`; branch created; tag `pre-1.0.0` created.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after commits when network is available; if push fails, save a bundle and say so.
- **Tests:** each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **History:** no force-push, squash, or rebase of a shared branch.
- **Generated output:** do not commit temporary output; validation record `reports/v100_validation.md` is committed.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-1.0.0` |
| C1 private details removed | W1 | none |
| C2 version 1.0.0 recorded | W2 | none |
| C3 release | W3 | `v1.0.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline/plan | none |
| 2 | W1 privacy scrub + guard | W0 |
| 3 | W2 version and milestone docs | W1 |
| 4 | W3 full suites, archive, merge, tag, push | W2 |

## 7. Out of scope

- **Music logic, bank, thresholds, gates, exports, optional instrument, constraint 3, `join_lines`, YuE2 output.** No behavior change in this release.
- **Finetuning or token-cost work.** Recorded as next goals only.
- **Changing the GitHub repository URLs or model identifiers.** They are repository/model references, not the owner email, bucket name, or local absolute paths.

## 8. Definition of done

- [x] No tracked text file contains the owner email, real bucket name, or absolute local home/notebook paths.
- [x] Version 1.0.0 in `SKILL.md`, `CHANGELOG.md`, `README.md`, `docs/README.md`, and current docs agree.
- [x] v0.19.0 recorded as the non-regression stop point (preserving v0.15.0/v0.6.0), with future releases barred from rolling it back or returning to 0.x.
- [x] Next goals recorded only: quality past 9/10 via finetuning, and reducing ~25k–40k tokens per generated score.
- [x] Full `tests` and `scripts` suites green and changed docs reread.
- [x] Plan archived in `docs/archive/`; `reports/v100_validation.md` written.
- [x] `release/1.0.0` merged into `main`, `main` and `v1.0.0` tagged/pushed, `PROGRESS.md` current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2027-01-01 | Record v0.19.0 as the non-regression stop point; future releases may not roll it back or return to 0.x versions; v0.15.0 and v0.6.0 remain recorded checkpoints inside it. | accepted by owner |
| 2027-01-01 | Promote the version to 1.0.0 as a record-and-cleanup release with no change to code behavior, bank, thresholds, gate, music logic, or exports. | accepted by owner |
| 2027-01-01 | Remove the owner email, real GCS bucket name, and absolute local paths from tracked files; use generic references, relative paths, and an ask-the-owner note. | accepted by owner |
| 2027-01-01 | Record next goals only: quality past 9/10 via finetuning, and reducing cost from ~25k–40k tokens per generated score; do not implement them in 1.0.0. | accepted by owner |
