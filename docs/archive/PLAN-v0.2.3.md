# Implementation Plan — v0.2.3: duration/BPM guidance, comparison report, and clarity from v0.2.2 review

**Date:** 2026-12-26
**Status:** released
**Base:** `main` at `9b87100`; version 0.2.2
**Source:** owner review of agent feedback from the v0.2.2 run (2026-12-26), plus owner decisions on duration/BPM guidance
**One sentence:** Add an advisory duration and BPM estimate from the 177 references (raw Arabic letters with harakat, not syllables), a built-in comparison report in `check.py`, a small complete worked example, and clear text for the ambiguous skill steps, while keeping every hard gate, warning threshold, and the mechanical-only rule unchanged.

## 0. In plain words

The v0.2.2 run worked and the agent's feedback was useful, but it exposed friction and one quality gap. The agent invented its own script to adapt cards, guessed how to read several fields, changed BPM after a full pass because it did not know the duration, and wrote custom scripts for comparisons that `SKILL.md` asks for but `check.py` does not print. The score also spanned 30 semitones for one singer and had no prosody check.

This release adds small mechanical aids and clearer wording:

- An estimated duration from the fixed Arabic text (count Arabic letters **with harakat**), plus a wide range and the reference BPM distribution. All of it is advice, not a gate. After the plan is written, the exact duration is computed from beats and BPM.
- An optional `check.py --compare` report with named definitions for the comparisons the skill already asks for.
- A short complete worked example in `docs` (3–4 lines from worksheet to plan to export).
- Plain clarifications: melisma position indexing, cadence composition, breath cards versus `entry_rest_16`, approximate syllable weight in the worksheet, practical vocal range guidance, and "start with the peak" as a design order.

What this release does not do: no automatic melody choice, no automatic rhythm scaling or scale snapping, no new blocking gate, no warning threshold change, no relaxation of the warning-as-signal rule, no change to phrase cap or provenance rules, no change to tier A records or bank data.

## 1. Source review

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| Exact-length `rhythm.template`/`contour.steps` is the hardest step and needs a helper/builder. | half: the step is mechanical and error-prone, but the agent's `build_plan.py` also made musical choices (duration scaling, scale snapping, target means). | Add only advisory/validation aids and a worked example; do not add an automatic melody/adaptation builder. |
| Duration was discovered late because BPM was changed from 108 to 115 after a full pass. | true: 588 quarters gave 5:27 at 108 and 5:07 at 115. | Add duration prior to `plan_scaffold.py`, exact duration to `plan_compile.py`/`check.py`, and written guidance; advisory only. |
| Counting Arabic characters (including harakat) predicts duration from the 177 references. | true: on 177 refs r≈0.71, MAPE≈6.3%; poem 1192 chars predicts ~4:40 (middle range ~4:34–5:07, broad ~4:22–5:29). | Use fixed raw Arabic letters+harakat count, recommend a range, never a gate; keep syllables out of the estimator because agents syllabify differently. |
| BPM should be derived from duration. | false: BPM is a musical choice; refs span 58–130 with modes near 65–75 and 105–115. | Report reference BPM distribution as loose advice; exact beat/BPM relation only after the plan exists. |
| `SKILL.md` forbids custom analysis scripts but line 232 asks for comparisons `check.py` does not output. | true. | Add `check.py --compare` with explicit definitions and point skill line 232 to it. |
| Cadence previews are disconnected, `range_semitones` is misleading, melisma indexing is ambiguous, breath cards have no plan field, and peak-first conflicts with batch building. | true (verified in code/skill). | Clarify in `SKILL.md` and docs; add cadence basis note, `pitch_span_semitones` and `--compare` vocal range, syllable weights in worksheet, small examples. |
| Warnings barely over threshold should be left alone. | false / gate management: the skill says warnings are signals, not zero targets. | Do not add a leave-it rule; keep warning thresholds and repair limits unchanged. |
| A practical vocal range and prosody check would improve quality. | true; output spanned 30 semitones and had no syllable-stress audit. | Add advisory range guidance in `--compare`, approximate syllable weights to the worksheet, and a prosody heuristic in `--compare`; no new gate. |

## 2. Decisions to approve

1. **Duration prior uses raw Arabic letters with harakat only.** Count Arabic letters and harakat from the lyric lines; ignore spaces, punctuation, tags, and the style prompt. Do not use syllables for the prior. Report median and wide range from the 177 refs as advice, not a gate.
2. **BPM guidance is advisory and independent of the lyric count.** Show reference BPM spread; after a plan, show exact duration and the BPM/beat trade-off, never a required BPM.
3. **No automatic musical choices.** Tools remain mechanical: no auto rhythm scaling, no auto scale snapping, no automatic duration-driven rewriting.
4. **Warnings stay signals, not zero targets.** No threshold, repair limit, phrase cap, or blocking gate changes.
5. **Comparison report is opt-in via `check.py --compare`.** Definitions are fixed in the report so peak/adjacent openings/motif repeats are not guessed. No new warnings or gate codes.
6. **Clarifications replace ambiguity without adding redundant configuration.** Breath cards map to `entry_rest_16`/rests; cadence cards overwrite the last notes backward from the chosen end; melisma positions index the final note list; peak-first is a design order, not a ban on batch compilation.
7. **Practical range and prosody are advisory report/worksheet information only.** No new blocking rule; heuristic weight labels are clearly marked approximate.

## 3. Base state

Measured on 2026-12-26: the v0.2.2 suite on `main` at `9b87100` is green: `test_check`, `test_retrieve`, `test_phase4b`, `test_yue2`, `test_line_helper`, `test_plan_compile`, `test_verify_provenance`, `test_plan_worksheet`, `test_plan_scaffold`, `test_intake_c`, `test_bank_c`, `test_yt500_lyrics`, `tests/test_install`, `tests/test_skill_docs`.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | No duration estimate from lyrics or reference distribution. | no `scripts/duration_prior.py`; `plan_scaffold.py` | Agent chooses BPM blind and may repeat export after discovering duration. |
| 2 | Plan compile/check do not expose exact nominal duration or full pitch span clearly. | `scripts/plan_compile.py`, `scripts/check.py` | Late duration discovery; `range_semitones` (p95−p05) is mistaken for full span. |
| 3 | `SKILL.md:232` asks for comparisons that `check.py` does not output, while `SKILL.md:33` discourages custom analysis scripts. | `SKILL.md`, `scripts/check.py` | Agent writes custom scripts and guesses definitions. |
| 4 | Ambiguous wording: melisma positions, cadence composition/preview, breath cards without a plan field, peak-first vs batch, `template` field collision. | `SKILL.md:70,105,121,147,154,192`; `scripts/plan_worksheet.py` | Guessing and avoidable repair loops. |
| 5 | Worksheet shows only a 6-token preview and no syllable-weight cue. | `scripts/plan_worksheet.py` | Agent cannot audit long syllables against short notes. |
| 6 | No small complete worked example from worksheet to plan to export. | docs missing | Agent invents its own plan builder and repeats format mistakes. |
| 7 | Practical vocal range guidance is absent; hard limit 40–96 is very wide. | `SKILL.md:148`; no report field | Score can span 30 semitones without a visible cue. |

**Already works and stays:** all v0.2.2 tools, tier C loading, plan compiler/verifier, checker gates and thresholds, exporter, retrieval, line helper, install allowlist pattern, and all existing tests.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release.

### W0 — Baseline and branch (P0)

**Files:** none new; `PROGRESS.md` updated here
**Change:** Create branch `release/v0.2.3`, tag `pre-v0.2.3`, push both. Set `PROGRESS.md` for v0.2.3 with `Next: W1`. Run the baseline suite.
**Tests:** All v0.2.2 suites green.
**Done when:** `release/v0.2.3` and `pre-v0.2.3` are pushed and `PROGRESS.md` says `Next: W1`.

### W1 — Advisory duration prior and exact duration (P0)

**Files:** new `scripts/duration_prior.py`; new `scripts/test_duration_prior.py`; `scripts/plan_scaffold.py`; `scripts/plan_compile.py`; `scripts/check.py`; `scripts/test_plan_scaffold.py`; `scripts/test_plan_compile.py`; `scripts/test_check.py`; `install.sh`; `tests/test_install.py`
**Change:** Add `duration_prior.py` that counts Arabic letters + harakat (documented ranges), reads `refs/ref_*.json` keeping useful refs, and returns median duration estimate, middle and broad ranges, plus BPM distribution (min/p10/p25/median/p75/p90/max and slow/fast band shares). No syllables in the estimate. `plan_scaffold.py` attaches an advisory `duration_prior` object to the plan header and prints it in JSON (no gate). `plan_compile.py` adds exact nominal duration and total beats to manifest summary. `check.py` adds `duration_s` and `pitch_span_semitones` to metrics (keep `range_semitones` unchanged for compatibility and document what it means in `--help`). Install includes the new script.
**Tests:** `test_duration_prior.py`: counting excludes tags/prompt/punctuation, includes harakat, poem 1192 chars estimates ~4:40 with range; stale/missing refs handled gracefully; deterministic. Scaffold test asserts `duration_prior` present and advisory. Compile test asserts manifest duration matches `durs_16`/BPM arithmetic. Check test asserts `duration_s`/`pitch_span_semitones` values. Install test updated.
**Done when:** scaffold/compile/check expose duration guidance/values and all touched tests pass.

### W2 — Built-in comparison report in check (P1)

**Files:** `scripts/check.py`; `scripts/test_check.py`
**Change:** Add `--compare` (report key `comparison` only when requested) with fixed definitions: `section_blocks` and `section_means` (note-weighted mean, note count, range; blocks map authoring `% section:` comments or native section labels/spans); `peak_vs_rest` (chorus/peak sections vs rest, plus highest-mean section vs all other notes); `adjacent_openings` (first up to 4 pitches' interval signature per line, defined explicitly); `motif_repeats` (existing exact3/4/5 maxima plus repeated length-4 signatures with line numbers); `cadence_distribution`; `duration` (nominal seconds, BPM); `vocal_range` (min/max/full span/p95-p05 and practical-range advisory text when >24 semitones); `prosody` (approximate long-syllable on below-line-median note count/positions using `abclib.syllable_weight`). No warnings or gates added.
**Tests:** on a compiled work file and exported native score: report has all comparison fields with consistent numbers; sections from `% section:` match; adjacent opening definition yields known pair; peak/highest section sensible; deterministic; `--compare` absent by default; no new warning codes; existing test suite green.
**Done when:** `check.py --compare` produces the named comparison report and all tests pass.

### W3 — Clarity aids and worksheet improvements (P1)

**Files:** `scripts/abclib.py`; `scripts/plan_worksheet.py`; `scripts/test_plan_worksheet.py`; `scripts/test_line_helper.py`; `scripts/test_check.py`; `SKILL.md` (minimal targeted clarifications in this step; full coherence pass in W5)
**Change:** Add `abclib.syllable_weight(token)` (approximate `long`/`short`, documented heuristic) and line-level `syllable_weights` + full `tokens` to worksheet rows (keep existing fields). Worksheet cadence rows add explicit `basis`/note that preview uses `preview_reference_last_pitch` (or `target_last_midi` when supplied). Clarify in `SKILL.md`: melisma positions index the final note list with a 6-syllable plus `[3,8]` example; cadence card replaces last `len(steps)+1` notes backward from `override_last_midi` or current last pitch; breath cards guide `entry_rest_16`/rests and have no separate plan field; peak-first is a design order and batch compilation after it is allowed; practical vocal range guidance ~18–24 semitones for one singer while hard range stays 40–96; `range_semitones` is p95−p05.
**Tests:** `syllable_weight` cases; worksheet rows carry tokens and weights; cadence basis clear; skill text tests updated; existing worksheet/line helper tests green.
**Done when:** worksheet and skill remove these ambiguities without changing musical behavior.

### W4 — Small complete worked example (P1)

**Files:** new `docs/مثال-كامل.md`; `install.sh`; `tests/test_install.py`; `tests/test_skill_docs.py`
**Change:** Build a real 3–4-line example by running the tools: poem snippet, worksheet summary, complete `plan.json`, `work.abc`, exported `score.abc`/sidecar commands and outputs, and `check.py --compare` result. Keep it small and deterministic; add the doc to install allowlist and reference it from `SKILL.md` later.
**Tests:** `test_skill_docs.py` asserts the doc exists and contains plan/work/export markers; regenerate example commands reproduce key files; install test updated.
**Done when:** the worked example is accurate, installed with the skill, and referenced clearly.

### W5 — Skill, docs, and install coherence (P1)

**Files:** `SKILL.md`; `docs/منهج-التكييف-والبنك.md`; `docs/الفاحص-والعتبات.md`; `docs/المكتبي-والاسترجاع.md`; `docs/خطة-تصدير-YuE2-والتحقق.md`; `README.md`; `tests/test_skill_docs.py`
**Change:** Read `SKILL.md` top to bottom and rewrite overlapping/ambiguous text in one voice: fast path includes duration prior and `check.py --compare`; final comparison paragraph points to the tool instead of vague manual comparisons; add examples/notes from W3/W4; remove contradictions. Update docs with duration prior/BPM advice, `--compare` definitions, metric names, vocal range/prosody advisory notes, and worked example link. No new gates.
**Tests:** `tests/test_skill_docs.py` updated with required new terms; docs mention `--compare`, duration prior, worked example, and advisory wording; no old contradictions remain.
**Done when:** skill and docs read as one current instruction set and tests pass.

### W6 — End-to-end smoke and v0.2.3 release (P0)

**Files:** `CHANGELOG.md`; `docs/DECISIONS.md`; `PROGRESS.md`; plan archived to `docs/archive/PLAN-v0.2.3.md`; smoke artifacts local only
**Change:** Run a full smoke on a small poem: scaffold (duration prior shown), worksheet, compile with real cards, verify provenance, `check.py --by-line --compare`, export, native check; confirm all exit 0 and no gates changed. Record smoke numbers. Write changelog and decision rows from §9, reread changed docs top to bottom, archive plan, tag `v0.2.3` and push. Run full suite.
**Tests:** Full suite green: check, retrieve, phase4b, yue2, line_helper, plan_compile, verify_provenance, plan_worksheet, plan_scaffold, duration_prior, intake_c, bank_c, yt500_lyrics, install, skill docs.
**Done when:** v0.2.3 is tagged and pushed, full suite green, docs reread, plan archived.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.2.3`, baseline tag `pre-v0.2.3`, release tag `v0.2.3`.
- **Start:** check push access; never print or save tokens. Commit a dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit it, except: `docs/مثال-كامل.md` (small source example) and ordinary source/doc/test files.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.2.3` |
| C1 tooling | W1–W2 | `v0.2.3-c1` |
| C2 clarity and example | W3–W4 | `v0.2.3-c2` |
| C3 release | W5–W6 | `v0.2.3` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline, branch, push | none |
| 2 | W1 duration prior and exact duration | W0 |
| 3 | W2 `check.py --compare` report | W1 |
| 4 | W3 clarity aids and worksheet | W2 |
| 5 | W4 worked example | W3 |
| 6 | W5 skill, docs, install coherence | W4 |
| 7 | W6 smoke, full suite, release | W5 |

## 7. Out of scope

- **Automatic plan builder / rhythm scaling / scale snapping.** The agent must keep every musical choice; revisit only as explicit mechanical edit operations with a new decision.
- **Changing warning thresholds, gates, phrase cap, repair limit, or provenance rules.** No gate changes in this release.
- **Making duration or BPM a gate.** They stay advisory.
- **Full Arabic prosody analysis.** Only approximate syllable weight and an advisory report; no blocking prosody gate.
- **Renaming `range_semitones` breaking output.** Keep it and add `pitch_span_semitones` plus docs.
- **Re-running tier C builds or changing refs/bank data.** Unchanged.

## 8. Definition of done

- [ ] W1–W6 done: duration prior/BPM advice, exact duration, `--compare`, worksheet weights/clarities, worked example, skill/docs coherent, smoke and release.
- [ ] No warning threshold, blocking gate, phrase cap, or mechanical-only rule changed.
- [ ] Full suite is green and changed docs are reread top to bottom.
- [ ] Version and changelog updated, plan archived in `docs/archive/`, release tagged.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-26 | Estimate duration from raw Arabic letters + harakat (not syllables), with an advisory range from the 177 refs and no gate. | accepted by owner |
| 2026-12-26 | Keep BPM a musical choice; show reference distribution and exact post-plan BPM/beat trade-off only as advice. | accepted by owner |
| 2026-12-26 | Add opt-in `check.py --compare` with fixed definitions for section/peak/adjacent/motif/cadence/duration/range/prosody; no new warnings. | accepted by owner |
| 2026-12-26 | Keep warnings as signals, keep tools mechanical-only, add no auto plan builder or scale snapping. | accepted by owner |
| 2026-12-26 | Add approximate syllable weights and advisory vocal-range/prosody info; no blocking gate. | accepted by owner |
| 2026-12-26 | Add a small complete worked example and clarify melisma/cadence/breath/peak-first wording. | accepted by owner |
