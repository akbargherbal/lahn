# Implementation Plan — v0.3.1: faster, honest, exact-length plans

**Date:** 2026-12-26
**Status:** implemented and released in v0.3.1
**Base:** `main` at `19cfbc9`; version 0.3.1 (from 0.3.0)
**Source:** owner review of `local_workspace/v030_output.zip` and `llm_feedback.md` (one 44-line Ajam trial)
**One sentence:** Make the worksheet prefer cards that already match the line length, remove a proven slowness bug, and report bank use honestly; no new gate and no automatic melody choice.

## 0. In plain words

The v0.3.0 trial showed why the result felt flat and slow. The worksheet mostly returned rhythm cards of the wrong length, so the agent rewrote nearly every line by hand. The report still called every line `partial_bank` because each line ended with a tiny bank cadence card. One worksheet pass in the trial took minutes, and the third pass finished after the score was already exported.

This release fixes those three things:

- Ask for cards that match the required note count, falling back to near lengths only when none exists.
- Stop rebuilding the same lookup set for every candidate when the `used` list is long.
- Report how many notes really come from bank cards, and mark a cycled card as adapted, not untouched.
- Fix the misleading line numbers in `--compare` prosody positions.
- Clarify the short rules in `SKILL.md` and the docs.

What this release does **not** do: add a melody selector, reward metric chasing, change warning thresholds, add new gates, or build a motif inserter.

## 1. Source review

| Claim from the agent report | Verdict | What this plan does |
|---|---|---|
| Rhythm candidates ignore the required note count; only 3/44 lines had an exact rhythm card in round 1 | true (checked: 15/220 rows exact; exact cards exist in hundreds) | W1 adds exact-length preference with fallback |
| Long `used` lists make the worksheet very slow (round 3 finished after export) | true (checked: `_reuse_penalty` rebuilds a set of all used cards for every candidate) | W2 precomputes sets once per request |
| 43/44 rhythm and 41/44 contour components were `explicit`, yet all 44 lines were `partial_bank` because of a 3-note cadence | true | W3 adds note-based bank shares; does not flatter the label |
| `fit: "cycle"` on a different length is still labelled `bank` | true (provenance overstates bank use) | W3 labels length-changed cycle as `bank_adapted` |
| `--compare` prosody `line` showed 52 and 64 in a 44-line poem | true (sidecar stores ABC source line, not lyric index) | W4 reports lyric line 1..N and keeps source line separately |
| Card length must match; units/bar, melisma positions, adaptation labels are hard to find | half (already in docs, but buried or spread out) | W5 brings the operative one-liners into `SKILL.md` |
| Agent chased one advisory warning by rerunning all 44 lines and attached cadence cards to keep `partial_bank` | true, and it is rule bending | No tool change to enable it; W3 makes the label honest, W5 keeps the rule clear |
| Automatic scoring selector would save work | out of scope as a product feature | Rejected: it optimizes numbers and produced a generic melody by the agent's own account |
| Motif return was only prose, never in the melody | true | Out of scope for this release; recorded as a real gap for the next release |
| Energy/register numeric guide, playback, maqam-idiom guide | out of scope | Do not add fixed style numbers; keep musical judgment with the agent |

## 2. Decisions to approve

1. **Exact length first, then fallback.** `retrieve.py` gets an optional `exact_len` flag plus `line_notes` for rhythm templates; `plan_worksheet.py` uses it by default and retries without it when a line has no exact card, recording which path was used. No card is chosen automatically.
2. **No behavior change from speed work.** The `used`/`seen`/exclude caches must return identical results; only lookup construction changes.
3. **Honest provenance, not a friendlier label.** Keep `full_bank`/`partial_bank`/`free` for compatibility, but add per-line and summary note shares: rhythm from bank, pitch from bank, and notes where both come from bank. A length-changed cycle becomes `bank_adapted` because it is derived, not untouched.
4. **Lyric line numbers in `--compare`.** `line` means the 1-based lyric line everywhere in the comparison report; keep the original source line as `source_line` where available.
5. **Mechanical-only stays.** No automatic selector, no full-score re-selection tool, no warning threshold change, no new blocking gate.

## 3. Base state

Measured on 2026-12-26: all 18 test suites run individually (15 `scripts/test_*.py` + `tests/test_install.py` + `tests/test_skill_docs.py`), result green. Re-running the real 44-line worksheet input showed 3/44 lines with any exact rhythm candidate in top 5 and 21/44 for contour.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Rhythm search ignores line note count | `scripts/retrieve.py:930-980,1341-1360`; `scripts/plan_worksheet.py:345-350` | Mismatched cards force explicit rewrites and extra worksheet rounds |
| 2 | `used` list lookup rebuilt per candidate | `scripts/retrieve.py:713-731,1369-1405` | Long runs take minutes; late runs waste tokens and time |
| 3 | Cycle on a changed length stays `bank` | `scripts/plan_compile.py:391-400,451-460` | Provenance overstates bank use |
| 4 | No note-based bank share; 3-note cadence makes 44/44 `partial_bank` | `scripts/plan_compile.py:542-550,809-835`; `scripts/verify_provenance.py:100-130` | Hides that most melody was explicit |
| 5 | `--compare` line number is ABC source line | `scripts/check.py:938-945,1119-1140`; sidecar export | Prosody/opening locations point at lines like 52 in a 44-line poem |
| 6 | Length/units/flag wording scattered | `SKILL.md:20-75,190-220`; docs | Agent guesses and reads source |

**Already works and stays:** scaffold, worksheet read-only policy, compiler strict mode and local repair path, warnings thresholds and advisory rule, phrase cap, tier policy, all existing workbook/retrieve options, export and native check.

## 4. Workstreams

### W0 — Baseline, plan, branch (P0)

**Files:** `docs/archive/PLAN-v0.3.1.md`, `PROGRESS.md`
**Change:** Confirm push access; branch `release/v0.3.1`; commit this plan and progress; tag `pre-v0.3.1`; push.
**Tests:** baseline suite already green.
**Done when:** branch and baseline tag pushed.

### W1 — Exact-length card preference (P1)

**Files:** `scripts/retrieve.py`, `scripts/plan_worksheet.py`, `scripts/test_retrieve.py`, `scripts/test_plan_worksheet.py`, `docs/المكتبي-والاسترجاع.md`
**Change:**
- `retrieve.py`: accept `exact_len: true`; for `rhythm_template` compare `features.n_notes` with new `line_notes`; for `contour` compare `features.n_notes` with `n_notes`; reject only when `exact_len` is true. Include the fields in `query`, document them.
- `plan_worksheet.py`: ask for exact candidates first using each line's required note count; if no candidates return, retry that type without `exact_len` and mark the line (`exact_preference.rhythm/contour = exact|fallback`). Add optional header `exact_len: false` and CLI `--no-exact-preference` to disable. No automatic choice.
**Tests:** `exact_len` returns only matching lengths on the real bank; worksheet on the two-line fixture has `exact` rows for both rhythm and contour; fallback works on a tiny synthetic bank with no exact card; default retrieve results unchanged.
**Done when:** new tests pass, real-bank sample has exact rhythm candidates for a line that previously only had tiles/trims.

### W2 — Cache used/seen/exclude lookups (P1)

**Files:** `scripts/retrieve.py`, `scripts/test_retrieve.py`
**Change:** In `used_info` precompute `card_ids` (and `template_ids` tuple keys if needed); in `_reuse_penalty` use the cached sets instead of building comprehensions per candidate; normalize `exclude_refs`/`exclude_groups` to sets once per need and use them in `_excluded`. Content and scores must be byte-for-byte equivalent.
**Tests:** existing retrieve tests unchanged; add a check that a request with a 1,000-id `used` list returns the same top ids/penalties as before the cache (compute expected penalty flags on a few known cards) and completes well under a generous limit; worksheet with large `used` still deterministic.
**Done when:** tests pass and a local timing note in `PROGRESS.md`/changelog shows the improvement.

### W3 — Honest bank shares and cycle labeling (P1)

**Files:** `scripts/plan_compile.py`, `scripts/verify_provenance.py`, `scripts/test_plan_compile.py`, `scripts/test_verify_provenance.py`, `docs/منهج-التكييف-والبنك.md`
**Change:**
- If `fit: "cycle"` changes the length, set that component to `bank_adapted` (same length/exact remains `bank`); update provenance text/tests. `bank_adapted` still counts as bank-card-derived, but not untouched.
- Add per line: `bank_rhythm_share` (1 if rhythm component is `bank`/`bank_adapted`), `bank_pitch_share` (fraction of final pitches from bank/bank_adapted contour or cadence; cadence contributes its covered notes), `bank_note_share` (notes whose duration and pitch are both bank-derived = rhythm share × pitch share). Free lines get 0.
- Summary: weighted `bank_note_share` across all notes and `mean_line_bank_note_share`; verify report mirrors them and keeps old fields.
- Docs define the three shares in one short paragraph and state that `partial_bank` alone can come from a tiny cadence card.
**Tests:** exact bank line has share 1.0; explicit rhythm + bank cadence has 0.0; bank rhythm + explicit contour with bank cadence has cadence-only pitch share; cycle length change is `bank_adapted`; verifier passes and reports shares; old fixture expectations updated.
**Done when:** full compile/verify suites green and docs match field names.

### W4 — Lyric line numbers in comparison report (P1)

**Files:** `scripts/check.py`, `scripts/test_check.py` (or `scripts/test_plan_compile.py` comparison test)
**Change:** In `_comparison_report`, set `line` to the 1-based lyric group index (`gi + 1`) for every row and location; preserve the original label as `source_line` when present. Update prosody, adjacent openings, and repeated-window locations to use the same lyric line. No metric definition or threshold changes.
**Tests:** native `--sidecar --compare` on a multi-line exported file has all `prosody.positions[].line`, `adjacent_openings.pairs` line values, and motif locations within 1..n_lines; authoring `--compare` still matches lyric lines.
**Done when:** tests green and the v030 export checked in `/tmp` shows no line above 44.

### W5 — Docs and worked example alignment (P1)

**Files:** `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/مثال-كامل.md`, `tests/test_skill_docs.py`
**Change:** Make `SKILL.md` clear as one instruction set:
- worksheet prefers exact length and one pass is enough; rerun only affected lines, never loop all 44 for extra candidates;
- card without explicit list must match length; 16 sixteenth-units = one 4/4 bar; `melisma.positions` on final note list; cadence covers last `len(steps)+1`; provenance is logged in `plan.provenance`;
- phrases are 0–3; peak/calm order is design order; `--compare` is reviewed, not a gate; warnings stay advisory and global re-selection is not local repair;
- `manual_provenance_unverified` means only header prose is unchecked; cycle length change is adapted; shares explain real bank use.
- Update `docs/مثال-كامل.md` to show the new worksheet fields/share names where its JSON appears and keep its compiled music unchanged.
**Tests:** `tests/test_skill_docs.py` checks the new phrases; rerun example commands from docs to confirm they still work.
**Done when:** all doc tests pass and changed docs are reread for rot/contradiction.

### W6 — Release v0.3.1 (P0)

**Files:** `CHANGELOG.md`, `PROGRESS.md`, `docs/DECISIONS.md`, `docs/README.md`, `README.md`, `docs/archive/PLAN-v0.3.1.md`
**Change:** Reread every changed doc and `SKILL.md` top to bottom. Add changelog entry, decision rows, archive plan status `released`. Run full suite. Tag `v0.3.1`, merge `release/v0.3.1` into `main` (fast-forward), push `main` and tag; verify both point at release commit.
**Tests:** full suite green on release commit.
**Done when:** release merged and pushed, `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.3.1`, target branch `main`, baseline tag `pre-v0.3.1`, release tag `v0.3.1`.
- **Start:** check push access; never print or save tokens. Commit a dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/v0.3.1` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit it, except: none (local timing/verification scratch files stay in `/tmp/opencode`).
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.3.1` |
| C1 fixes | W1–W5 | none |
| Release | W6 | `v0.3.1` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 exact-length preference | W0 |
| 3 | W2 used/seen cache | W0 |
| 4 | W3 honest bank shares and cycle label | W1? (uses real exact rows in docs/tests optional) |
| 5 | W4 comparison line numbers | W0 |
| 6 | W5 docs and example alignment | W1–W4 |
| 7 | W6 release and merge | W1–W5 |

## 7. Out of scope

- **Automatic candidate selector / auto plan builder.** Rejected: optimizes metrics and produced a generic melody in the trial.
- **Global re-selection to clear a warning.** Rules already forbid it; no helper added.
- **Motif insertion/verification helper.** Real gap, separate design; revisit in next release.
- **Style-to-register/energy tables, playback loop, maqam idiom guide.** Musical judgment stays with the agent; no fixed recipe.
- **New thresholds, gates, phrase cap changes, or bank growth.** No evidence they fix the trial's quality issue.

## 8. Definition of done

- [ ] Worksheet prefers exact-length rhythm and contour cards and records fallback.
- [ ] Large `used` lists no longer rebuild sets per candidate; results identical.
- [ ] Manifest/verifier report honest bank shares; length-changed cycle is `bank_adapted`.
- [ ] `--compare` line numbers are lyric lines 1..N with source line kept separately.
- [ ] `SKILL.md` and docs updated and reread; doc tests pass.
- [ ] Full suite is green and changed docs are reread.
- [ ] Version and changelog updated, plan archived in `docs/archive/`, release tagged.
- [ ] `release/v0.3.1` merged into `main` and pushed; `main` and the release tag point at the release commit.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-26 | Worksheet asks for exact-length rhythm/contour cards first with automatic per-type fallback; opt-out available; no automatic choice. | accepted by owner |
| 2026-12-26 | Cache used/seen/exclude lookups in retrieve without changing scores or results. | accepted by owner |
| 2026-12-26 | Report note-based bank shares; length-changed cycle is `bank_adapted`; keep old source labels for compatibility. | accepted by owner |
| 2026-12-26 | `--compare` locations use 1-based lyric line numbers; keep `source_line`. | accepted by owner |
| 2026-12-26 | Do not add auto selector, metric-chasing helpers, motif inserter or fixed style tables in v0.3.1. | accepted by owner |
