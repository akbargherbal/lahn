# Implementation Plan — v0.5.0: catch short/empty scores before export

**Date:** 2026-12-27
**Status:** implemented and released in v0.5.0
**Base:** `main` at `5dc4044`; version 0.5.0 (from 0.4.0)
**Source:** owner request after comparing v0.4.0 with v0.3.1 (`local_workspace/v040_output.zip`, `session_v040.json` analysis reported in chat)
**One sentence:** Add advisory duration-vs-prior and trailing-padding warnings to the compiler/checker, surface candidate lengths in the worksheet summary, and make SKILL state that `full_bank` is not a goal — so a 2:53 score against a 4:50 prior is caught before export without adding a blocking gate or an automatic selector.

## 0. In plain words

The v0.4.0 trial was fast (5.1 min vs 9.3 min) but produced a 2:53 score instead of ~4:50 and it sounded repetitive. The session showed why:

- The agent committed to only 17 melisma positions before measuring anything (v0.3.1 had 336), so every line got roughly one note per syllable.
- `exact_len` then forced every rhythm template to a one-bar card (11–16 units), and the agent picked the top one or two ranked candidates for every line and rejected non-exact cards just to keep the `full_bank` label.
- Adding entry rests of 4–14 units on top of one-bar templates pushed each line over 16 units, so the compiler padded 26% of the score with empty trailing rests.
- The compiler reported `nominal_duration_s: 170.77` but nothing compared it with the `duration_prior` broad range (262.8–328.8s / 4:23–5:29); `rest_share` was 44%, under the 50% warning ceiling; the agent saw 2:51 and rationalised it as "Fine".
- The worksheet summary printed only top ids/scores/fit modes, hiding candidate total units; the agent saw preview durations in the full file but never added them up.

What this release does: adds two **advisory** signals (duration far from prior; high trailing padding), shows rhythm candidate total units in the worksheet `--summary`, and adds plain workflow rules in `SKILL.md`: react to the duration warning before export by local edits (BPM or melisma/rests), do not chase `full_bank` at the cost of length, and avoid entry-rest overflow.

What it does **not** do: add a blocking gate, auto-select cards/melisma, generate melismas, change bank data, change existing warning thresholds, change maqam/prosody treatment, or judge musical beauty.

## 1. Source review

| Claim from the v0.4.0 investigation | Verdict | What this plan does |
|---|---|---|
| BPM was identical (104) in v0.3.1 and v0.4.0; duration fell because total ticks fell 43% (2368 vs 4160) | true (`manifest.json` both) | W1/W2 surface duration vs prior and padding; W4 states the local-edit rule |
| Melisma fell from 336 to 17 positions over 16 of 44 lines, leaving 433 notes vs 752 | true (`plan.json`/`lines.json` both) | No auto generator; W4 keeps the decision manual but adds the missing warning after measurement |
| All 44 rhythm cards were exact matches, 11–16 units, top-1/top-2 rank only; `fit:cycle` was 0 | true (`plan.json`, `worksheet.json`) | W3 shows candidate units in `--summary`; W4 says `full_bank` is provenance, not a target |
| 44% rest share decomposed into ~17.9% entry rests + ~26% trailing bar padding | true (616 of 2368 ticks = 26.01% trailing; verified on v0.4.0 work.abc) | W2 adds `trailing_padding_share` metric and advisory warning in compiler/verifier/checker |
| Agent saw 2:51 after compile and accepted it; no duration warning existed | true (session seq 15–16, 19) | W1 adds `duration_far_from_prior` advisory with needed beats/BPM |
| Worksheet `--summary` hides candidate total units | true (`plan_worksheet._type_summary`) | W3 adds candidate unit values to the summary; full file unchanged |
| 39–41% of notes outside Ajam and 22% long syllables on short notes | true (`work_check.json`) | Out of scope for v0.5.0; separate later review because maqam is intentionally soft and mixes causes |

## 2. Decisions to approve

1. **Advisory duration check in `plan_compile` and `verify_provenance`.** When the plan carries `duration_prior.broad_range_seconds` and the compiled `nominal_duration_s` falls outside that range, add advisory warning `duration_far_from_prior` with actual duration, prior estimate, broad range, beats needed at current BPM, and the BPM range that would match the same notes. Exit codes stay 0/1/2 unchanged. No new gate. `SKILL.md` tells the agent: if this warning appears before export, make one local correction (BPM or melisma/entry rests) and recompile; do not rebuild all lines just to change BPM.
2. **Trailing-padding metric and advisory warning.** Add `trailing_padding_ticks_32` and `trailing_padding_share` to `abclib.liveliness_metrics` (line trailing rest after last note to the end of its bar, summed over lyric lines, divided by total ticks). Add threshold `trailing_padding_share.warn_high = 0.15` in `thresholds.json` documented as a v0.5.0 diagnostic threshold (not derived from the build split), and emit advisory `trailing_padding_high` in `check.py`; `plan_compile.py` and `verify_provenance.py` report the same metric and warning. Exit codes unchanged. Definition example: v0.4.0 = 616/2368 = 26.0%, v0.3.1 = 602/4160 = 14.5%.
3. **Worksheet summary shows lengths.** In `plan_worksheet.py --summary`, include `top_total_note_units_16` and `candidate_total_note_units_16` for rhythm rows (when present) so rank and length are visible together; keep the full worksheet JSON unchanged and still choose nothing.
4. **`full_bank` is provenance, not a target.** `SKILL.md` and `docs/منهج-التكييف-والبنك.md` state plainly that light adaptation (`bank_adapted`, trim/tile/cycle after review) and extra melisma are allowed when they serve the music; do not reject non-exact candidates only to preserve `full_bank`. Keep the existing ban on automatic selectors/global scripts.
5. **No other thresholds or gates change.** Existing warning thresholds, structural rejection rules, repair limits, bank data, export contract, and maqam softness stay as in v0.4.0 unless explicitly above (new padding threshold is additive and advisory).

## 3. Base state

Measured on 2026-12-27 on `main` at `5dc4044`: all 18 suites were green at v0.4.0 release; spot baseline re-run before branching: `test_plan_compile.py` 17/17, `test_plan_worksheet.py` 16/16, `test_verify_provenance.py` 7/7, `tests/test_skill_docs.py` 9/9 all green.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | No comparison of compiled duration with `duration_prior.broad_range_seconds` | `scripts/plan_compile.py` summary; `scripts/verify_provenance.py` warnings | 2:51 vs 4:50 prior produced no warning and was accepted |
| 2 | No trailing-padding metric or warning | `scripts/abclib.py::liveliness_metrics`, `scripts/check.py::evaluate_warnings`, `thresholds.json` | 26% empty-bar padding invisible; rest_share 44% stayed under 50% |
| 3 | Worksheet `--summary` omits candidate rhythm total units | `scripts/plan_worksheet.py::_type_summary/_summary_report` | Agent chose top-ranked one-bar cards without seeing lengths |
| 4 | SKILL/docs do not warn that `full_bank` is a provenance label, not a goal | `SKILL.md`, `docs/منهج-التكييف-والبنك.md` | Agent rejected non-exact longer candidates to keep `full_bank` |
| 5 | Duration warning reaction rule absent | `SKILL.md` duration paragraph | Agent saw short duration after compile and did nothing before export |

**Already works and stays:** all v0.4.0 order gates, one-pass worksheet, briefs validation, exact-preference/fallback, provenance shares, `verify --brief`, `--schema`, rest_share estimate, `--bpm-table`, `bulk_cycle_fit`, pre-export checklist, checker structural gates, export/YuE2 checks, all existing tests and example music.

## 4. Workstreams

### W0 — Baseline, plan, branch (P0)

**Files:** `docs/archive/PLAN-v0.5.0.md`, `docs/README.md`, `PROGRESS.md`
**Change:** Confirm push access; create branch `release/v0.5.0`; commit this plan, archive index entry and progress; tag `pre-v0.5.0`; push. Leave `local_workspace/` untracked/ignored.
**Tests:** baseline suites as in §3 green.
**Done when:** branch and baseline tag pushed.

### W1 — Advisory duration-vs-prior warning (P1)

**Files:** `scripts/plan_compile.py`, `scripts/verify_provenance.py`, `scripts/test_plan_compile.py`, `scripts/test_verify_provenance.py`
**Change:**
- In `compile_plan`, read optional `plan['duration_prior']`; accept `broad_range_seconds` as a 2-number list [lo, hi] > 0 (ignore malformed silently or record? Use only valid pairs; do not fail plan). If `nominal_duration_s` is outside [lo, hi], append warning `{code: 'duration_far_from_prior', severity: 'advisory', message: Arabic explanation, value: nominal, threshold/detail: {prior_estimate_s, broad_range_seconds, current_bpm, needs_beats_quarters: [lo*bpm/60, hi*bpm/60], beats_quarters, suggested_bpm_range: [round(ticks/8*60/hi,1), round(ticks/8*60/lo,1)]}}`. Exit codes unchanged. Add summary keys `duration_prior_estimate_s`? Not needed; keep warning carries detail. Update `SCHEMA['warnings']` and `manifest_summary_keys` no new summary keys required. Message should be plain Arabic with actual 2:51 and range 4:23–5:29 style or seconds.
- `verify_provenance.py`: reuse manifest warnings (or mirror) so `duration_far_from_prior` appears in full and `--brief` warnings; keep exit codes unchanged. Include `nominal_duration_s` in verify summary (and optionally brief? add to summary and brief as `duration_s`? Keep clear: add `nominal_duration_s` to verify `summary` only; existing brief keys plus warnings already show it). Update verify SCHEMA summary_keys if added.
**Tests:** plan with broad range containing duration → no warning; range far above/below → warning with expected beats/BPM values and exit 0; plan without `duration_prior`/malformed → no warning and no error; verify mirrors warning and still passes; existing tests updated for new warning on base_plan if any.
**Done when:** compiling the saved v0.4.0 plan (with its `duration_prior`) emits `duration_far_from_prior` while returning exit 0; all compile/verify tests green.

### W2 — Trailing-padding metric and advisory warning (P1)

**Files:** `scripts/abclib.py`, `scripts/check.py`, `scripts/plan_compile.py`, `scripts/verify_provenance.py`, `thresholds.json`, `scripts/test_check.py`, `scripts/test_plan_compile.py`, `scripts/test_verify_provenance.py`, `docs/الفاحص-والعتبات.md`
**Change:**
- `abclib.liveliness_metrics`: add `trailing_padding_ticks_32` and `trailing_padding_share`: for every lyric group with events, take last event end and end of the bar containing that last event; sum `max(0, bar_end - last_end)`; divide by `total_ticks` if > 0. Round share like other metrics. No change to existing metrics.
- `thresholds.json`: add `thresholds.trailing_padding_share = {warn_high: 0.15, basis: 'حد تشخيصي استشاري أضيف في v0.5.0 لالتقاط حشو آخر المازورات؛ ليس من توزيع البناء'}` and metric definition; update note that this one threshold is diagnostic, not from build-derived distributions.
- `check.py evaluate_warnings`: if `trailing_padding_share > warn_high`, add advisory warning `trailing_padding_high` with value/threshold/detail (padding ticks, total ticks). Positions optional. `plan_compile.py`: add same summary fields `trailing_padding_ticks_32`, `trailing_padding_share` and append same warning using threshold from thresholds.json (or shared constant reading ROOT/thresholds.json; keep exits unchanged). `verify_provenance.py` mirrors via manifest warnings and includes fields in summary.
- Docs update count/definition in `docs/الفاحص-والعتبات.md` table and metrics section.
**Tests:** synthetic `work.abc` with entry rest causing trailing padding gives expected share (e.g. line1 padding 6/32 ticks etc); v0.4.0-like plan gets `trailing_padding_high` advisory while exit 0; plan with no padding has no warning; verify mirrors; update existing base_plan tests where padding warning appears (or adjust base_plan to remove padding? Prefer tests assert new warning intentionally and add a no-padding fixture). Check no existing phase4b reference newly warns (new scores padding ≤5%).
**Done when:** metrics reported consistently in check/manifest/verify, tests green, existing threshold values untouched except additive key.

### W3 — Worksheet summary candidate lengths (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`
**Change:** Extend `_type_summary` to include `top_total_note_units_16` and `candidate_total_note_units_16` (list in candidate order) when rows have `total_note_units_16`; for contour/cadence absent values stay omitted or null. Ensure `--summary` output still compact and does not include full previews; full worksheet unchanged. Update SCHEMA if summary keys documented (add note in SCHEMA output? optional; add `summary_line_keys` maybe safe).
**Tests:** summary rhythm rows contain `candidate_total_note_units_16` matching full rows' `total_note_units_16` order, top matches first, total units visible; summary size remains far smaller than full file; no choice fields added; existing tests pass.
**Done when:** `plan_worksheet --summary` shows lengths alongside ids/scores, tests green.

### W4 — SKILL/docs alignment and v0.4.0 replay (P1)

**Files:** `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/مثال-كامل.md`, `tests/test_skill_docs.py`
**Change:**
- `SKILL.md`: in duration paragraph add `duration_far_from_prior` warning and local reaction rule (one local correction before export: BPM or melisma/entry rests; don't rebuild all lines). Add `trailing_padding_share`/`trailing_padding_high` meaning and entry-rest overflow note (entry_rest + template units > 16 creates trailing padding; keep sum near full bars). In step 3/worksheet text mention candidate total units in `--summary`; add `full_bank` is provenance not a goal sentence and allow reviewed adaptation/melisma for length/variety. Keep one clear instruction set, no duplicate versions.
- `docs/منهج-التكييف-والبنك.md`: document new manifest fields/warnings, worksheet summary units, and source-label-not-goal wording; update tools section where summary/compile described.
- `docs/مثال-كامل.md`: if summary example output includes rhythm keys, update excerpt to show `candidate_total_note_units_16`; mention new warnings only if relevant (do not change example music).
- `tests/test_skill_docs.py`: add assertions for new terms.
- Replay saved v0.4.0 `plan.json` from `/tmp/opencode/v040_output` (or unpack zip into `/tmp/opencode` if missing) through new `plan_compile` and `verify_provenance`: confirm `duration_far_from_prior` and `trailing_padding_high` appear as advisory, exit 0, verify pass; record numbers in CHANGELOG. Do not commit scratch.
**Tests:** docs tests green; replay commands exit 0 with expected warning codes and no structural change to work.abc.
**Done when:** SKILL reads clearly with rules, docs consistent, replay confirms both warnings on v0.4.0 plan.

### W5 — Release v0.5.0 (P0)

**Files:** `CHANGELOG.md`, `PROGRESS.md`, `docs/DECISIONS.md`, `docs/README.md`, `README.md`, `SKILL.md` (frontmatter version), `docs/archive/PLAN-v0.5.0.md`
**Change:** Read every changed doc and `SKILL.md` top to bottom as a fresh reader; fix rot/contradiction/confusion. Add changelog entry, decision rows from §9, plan status `released`, docs README current version/archive entry, root README status line, SKILL frontmatter `version: "0.5.0"`. Run full suite. Tag `v0.5.0`, merge `release/v0.5.0` into `main` fast-forward, push `main` and tag, verify both point at release commit.
**Tests:** all 18 suites green on release commit; replay evidence recorded.
**Done when:** release merged and pushed, `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.5.0`, target branch `main`, baseline tag `pre-v0.5.0`, release tag `v0.5.0`.
- **Start:** check push access; never print or save tokens. Keep `local_workspace/` ignored. Branch from `main` at baseline commit; commit this plan + index + progress; tag `pre-v0.5.0`; push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run suite, continue at `Next`.
- **Final merge:** when last workstream is green and tagged, merge `release/v0.5.0` into `main` (fast-forward when possible), push `main` and tag, verify both point at release commit. Owner trials from `main`.
- **History:** no force-push, squash or rebase of a shared branch. Fix with a new commit.
- **Push fails:** say so, keep committing, save `git bundle create <path> --all` after each step.
- **Generated output:** do not commit scratch/replay files; keep `reports/v031_handoff.zip` tracked; `/tmp/opencode` scratch only.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, conflict with §2, push you cannot fix, or release tag.
- **Low context:** finish commit, run suite, push, write next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.5.0` |
| C1 diagnostics and docs | W1–W4 | none |
| Release | W5 | `v0.5.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 duration warning | W0 |
| 3 | W2 padding metric and warning | W1 (shared warning/report files) |
| 4 | W3 worksheet summary lengths | W0 |
| 5 | W4 SKILL/docs and replay | W1–W3 |
| 6 | W5 release | W1–W4 |

## 7. Out of scope

- **Automatic selector, melisma generator, or automatic duration fixer.** The agent still chooses music; warnings only inform.
- **New blocking gate or change to existing thresholds.** Duration/padding warnings are advisory; existing thresholds untouched except additive diagnostic padding threshold.
- **Maqam/prosody handling.** 39–41% out-of-scale notes and 22% long-on-short are real quality signals but touch the deliberate soft-maqam policy; review later separately.
- **Harness/model-level settings (variant low, compaction).** Not a skill release change; note in observations only.
- **Bank data, phrase cap, export contract, listening/quality judgement.** Unchanged.

## 8. Definition of done

- [ ] `plan_compile` emits `duration_far_from_prior` advisory (with needed beats/BPM) when outside `duration_prior.broad_range_seconds`; exit codes unchanged.
- [ ] `trailing_padding_share` metric exists in `abclib`/`plan_compile`/`verify`/`check`, `thresholds.json` has diagnostic warn_high 0.15, and `trailing_padding_high` fires on v0.4.0-like padding.
- [ ] `verify_provenance` mirrors both warnings and summary fields; full and brief keep pass/exit semantics.
- [ ] `plan_worksheet --summary` shows rhythm candidate total units; full file unchanged.
- [ ] `SKILL.md`/docs state duration reaction rule, padding/entry-rest note, candidate lengths, and `full_bank` is not a goal; fresh-read cleanup done.
- [ ] Replay of v0.4.0 plan shows both warnings with exit 0 and verify pass.
- [ ] Full suite green; version/changelog/decisions/README/plan archive updated; release branch merged into `main`, pushed, `v0.5.0` tag points at release commit; `PROGRESS.md` current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-27 | Add advisory `duration_far_from_prior` warning comparing compiled duration to `duration_prior.broad_range_seconds` with needed beats/BPM; no gate, exit codes unchanged. | proposed |
| 2026-12-27 | Add `trailing_padding_share` metric and diagnostic advisory threshold 0.15 (`trailing_padding_high`) in check/compile/verify; 15% is a v0.5.0 diagnostic limit, not build-derived. | proposed |
| 2026-12-27 | Show rhythm candidate total units in `plan_worksheet --summary`; keep full worksheet unchanged and choose nothing. | proposed |
| 2026-12-27 | State in SKILL/docs that `full_bank` is provenance not a goal, and allow one local correction on duration warning before export; no auto selector/melisma generator. | proposed |
