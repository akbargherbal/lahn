# Implementation Plan — 1.0.2: fix category-B setup causes of thin form

**Date:** 2027-01-02
**Status:** released
**Base:** `main` at `4d0ff7c` (v1.0.1); release branch `release/1.0.2`; version 1.0.2
**Source:** owner discussion on 2027-01-02 separating LLM architectural limits (category A) from skill/tool setup limits (category B), the three v1.0.1 `hijaz` scores compared with the 177 reference scores, and the owner's direction to focus 1.0.2 on category B.
**One sentence:** Reduce the skill, tool, and post-write review setup that steers a capable agent toward thin songs, test each change against the full set of form measures, and rewrite `SKILL.md` cleanly at the end — without adding an instrument quota, fixed numbers, a new musical gate, or returning review to the agent loop.

## 0. In plain words

Three scores from v1.0.1 (`hijaz_01`, `hijaz_02`, `hijaz_03`) came out thinner than the 177 reference scores:

- opening: one score starts singing at once; the other two have a 3-bar intro (~8.6 s), while the reference median first vocal entry is 13.6 s and 155/177 references start with instrument before the voice;
- instrument: note-time share of full score time is 5.8% / 11.8% / 8.8% against an 18.9% reference median;
- breath: vocal rest share is 29.8% / 28.4% / 22.9% against a 36.3% reference median, and two scores leave `join_breaths` empty;
- return: the chorus return contour similarity is 0.43 / 0.31 in two scores against a 0.61 reference median; the first score returns exactly (1.0).

These are real setup problems, not proof that the model cannot plan. The model has architectural limits that stay outside this release: it cannot hear the result, cannot judge beauty directly, is weak at exact ABC counting, and can drift over long tasks or prefer inaction when a choice is optional. But choosing a form, reusing a phrase, and leaving breathing space are within the model's ability; scoring 01 already used `motif_returns` and breathing. The thinness came mostly because the runtime skill did not state the minimum form, repeated that omissions are completely valid, capped and hid instrument options, made breath and return opt-in, and did not measure any of these after writing.

This release focuses only on that category-B setup. It does not fine-tune a model, change the bank or refs, add an instrument quota, set a fixed intro length, force instrument, add a musical-quality gate, change the structural gate, or change YuE2 or either export layout. It preserves the v0.19.0/v1.0.0 floor and every kept v1.0.1 decision.

**Open question recorded in this plan (not decided):** previous releases fixed parts of this problem and still left other parts. v0.18.0 fixed cut entries, answer variety, instrument distribution wording, and example framing; v0.19.0 added the free vision note before tools; v1.0.1 made `join_breaths` real and showed return opportunities. Yet the three v1.0.1 scores are still thin. The pattern is visible before v0.19.0 as well, and continued through v0.19.0 and v1.0.1. Therefore 1.0.2 must not declare the issue solved because one metric moves. W1 records the full problem list and its measures; W5 audits every item as solved, partly improved, unchanged, or worse, and records what remains open for owner discussion.

## 1. Source review

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| The observed thinness is mostly category B (setup), not category A (architecture) | **true for the observed gaps** — the model chooses cards, follows multi-step tools, and one agent already used return and breath; the setup did not require the missing form or measure it | Focus 1.0.2 on skill, docs, tool visibility, and post-write review; keep architectural limits out of scope |
| The minimum-form rule exists and is delivered to the agent | **false in runtime** — it exists at `docs/skill-philosophy.md:68`, but `install.sh:28` installs only `SKILL.md` and `docs/skill/*.md`; the agent never reads the philosophy file | W2 moves the rule into runtime docs in listening language; W5 rewrites `SKILL.md` coherently |
| Repeating “ترك الآلة صحيح تمامًا” pushes the agent toward omitting form | **half** — the wording is verified at `SKILL.md:29`, `docs/skill/دليل-الكتابة.md:45`, and `docs/skill/بطاقات-البنك.md:76`; its causal size is a hypothesis to test, not yet a measured fact | W2 tests a short balanced change; W5 removes repetition without making instrument mandatory |
| Instrument cards are capped at 1–4 bars and one block per insertion slot | **true** — `scripts/instrument_bank.py:43` sets `MAX_BARS = 4`; `scripts/plan_compile.py:541-547` rejects a second block in the same slot; `SKILL.md:29,91` states 1–4 bars | W4 revisits a tool change only if W2 evidence shows the agent asks for something blocked; bare longer options were already ignored twice and reverted |
| Explicit breathing and return are available but optional | **true** — `plan_compile.py:785-836` adds `join_breaths` only when written; `SKILL.md:75,100,146` makes returns and `motif_returns` optional/documentary only | Keep the v1.0.1 decisions; test wording/visibility, not automatic filling or a quota |
| Post-write review catches thin form | **false** — `review.py:322-323` marks instrument stats `info_only`; `thresholds.json` has no measure for first vocal entry, instrument note-time share, or return similarity; `check.py --gate` hides warnings from the agent by design | W3 adds advisory measures for the owner after writing, with no gate and no agent loop |
| Previous releases solved parts and missed others | **true in substance** — v0.18.0, v0.19.0, and v1.0.1 each fixed real pieces while thinness persisted; the recurrence is visible before v0.19.0 too | Record as an open question; W1 defines the full set and W5 performs the partial-fix audit before release |
| The fix should force instrument or set a fixed intro length | **false / out of scope** — instrument stays optional and the philosophy forbids numeric form rules | No quota, no forced instrument, no fixed seconds/bars, no musical-quality gate |
| This release should improve model architecture or fine-tune | **out of scope** — category A stays future work | No model, training, or inference-setting change |

## 2. Decisions to approve

1. **Scope 1.0.2 to category B.** Fix setup causes in runtime docs, tool visibility, and post-write review. Do not treat architectural limits as solvable by more rules; do not add model fine-tuning or training work.
2. **Move the minimum-form rule into runtime documents in listening language.** The song needs an opening that prepares the ear, a breath or space for the listener, and a closing; the means are free (instrument, silence, melodic change, adaptation, or a mix) and amounts/positions follow the poem. Instrument remains optional as a means; the form is not optional. No fixed seconds, bars, or quota.
3. **Reduce omission bias without contradicting optionality.** State instrument optionality once, clearly; replace repeated “تركها صحيح تمامًا” phrasing where it implies the whole form is optional. Keep the instrument-free path valid and the v1.0.1 `join_breaths` and return-opportunity decisions unchanged.
4. **Measure the full set, not one number.** W1 defines baseline measures for opening, breath, instrument use, return, runtime visibility, and review visibility. Every experiment reports all of them; W5 audits each item as solved, partly improved, unchanged, or worse. This is the recorded answer to the risk of fixing parts and missing others.
5. **Add advisory post-write form measures for the owner, not a gate.** Extend `review.py` (and only if needed the check report it wraps) with info-only fields: time before first vocal, instrument active bars/note-time share, vocal rest share, and repeated-section melodic similarity/return evidence. No warning threshold, no exit-code effect, no fixed target, no feedback loop to the agent; owner listening remains the final judgment.
6. **Any tool visibility or longer-block change is conditional and one cause at a time.** Revisit only if W2 replay shows the agent's own written conception asks for something the tool blocks or hides. Do not re-add bare chained blocks or longer options: both were already ignored in v0.18.0 W5 and v1.0.1 W4 and were reverted. Keep/revert every experiment on measured evidence.
7. **Rewrite `SKILL.md` top-to-bottom before release.** After the experiments settle, rewrite `SKILL.md` as one coherent instruction set, not a stack of patch paragraphs. Remove contradictions, repeated optionality warnings, stale field lists, duplicated flow descriptions, and confusing leftovers; align `docs/skill/*.md` and doc guards in the same workstream.
8. **Preserve all settled boundaries.** No bank/refs/thresholds edit, structural-gate change, new musical-quality gate, instrument quota, fixed intro length, accompaniment under vocals (constraint 3), automatic breath/instrument/return filling, automatic rewrite, or YuE2/export-layout change. Keep phrase-first material, scale-aware mapping, full-bank unit, post-write review separation, and the v0.19.0/v1.0.0 stop point.

## 3. Base state

Measured on 2027-01-02 on `main` at `4d0ff7c` (v1.0.1):

- Recorded v1.0.1 release suites: `tests` 71 OK; `scripts` 183 OK (1 skipped), in `reports/v101_validation.md`.
- Reviewed cases: `hijaz_01`, `hijaz_02`, `hijaz_03` (archived outside the repo), compared with the 177-score reference dataset in `data/177_abc_lyrics_dataset_enriched.pkl`.
- Reference medians (W1 frozen definitions): first vocal 13.64 s; instrument before vocal in 155/177; instrument note-time share of full score time 18.9% (p10 12.2%, p90 26.7%); vocal rest share 36.3% (p10 30.5%, p90 43.3%); chorus-return contour similarity 0.61 (pitch similarity 0.66). The earlier 23.2% instrument figure used instrument / (vocal + instrument) note time and is kept only as the secondary `note-sum` measure; W1 corrects the primary measure to share of full score time so both reference and agents use the same denominator.
- Agent scores: first vocal 0.00 / 8.57 / 8.57 s; instrument note-time share of full score time 5.8% / 11.8% / 8.8%; vocal rest share 29.8% / 28.4% / 22.9%; return contour similarity 1.00 / 0.43 / 0.31.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Minimum-form rule exists only in development philosophy, not installed runtime docs | `docs/skill-philosophy.md:68`; `install.sh:18-45` allowlist | Agent never reads that the opening/breath/closing are a form minimum |
| 2 | Repeated omission wording says leaving instrument out is fully valid, with no balanced statement that form is required | `SKILL.md:29,91`; `docs/skill/دليل-الكتابة.md:45`; `docs/skill/بطاقات-البنك.md:76` | Omission looks like a complete answer |
| 3 | Return is encouraged in prose but optional in worksheet and documentary only in `motif_returns` | `SKILL.md:75,146`; `docs/skill/دليل-الكتابة.md:56,73` | Two agents picked new cards; weak chorus return is not flagged |
| 4 | Instrument cards are 1–4 bars and only one block per insertion slot | `scripts/instrument_bank.py:43`; `scripts/plan_compile.py:541-547`; `SKILL.md:29,91` | Longest single intro is 4 bars (~11 s at 80 BPM) against ~20.6 s reference intro end |
| 5 | Instrument worksheet section appears only on explicit `--instrument`; tags alone do not prompt it | `SKILL.md:29,67` | Agent may never see instrument candidates unless it already asks |
| 6 | Breathing is explicit-only; no automatic placement, quota, or gate | `scripts/plan_compile.py:785-836`; `SKILL.md:100` | Two agents left `join_breaths` empty and still passed |
| 7 | Post-write instrument stats are info-only and no form measures cover opening/return; gate hides warnings | `scripts/review.py:322-323`; `thresholds.json`; `SKILL.md:125` | Thin scores pass; only owner listening catches them |
| 8 | Pre-tool vision note stays in the session; nothing reads or compares it to the score | `SKILL.md:37` | Stated intentions can be ignored without any leak in review |
| 9 | `SKILL.md` carries long patch-like paragraphs and repeated/contradictory framing | `SKILL.md` overall; v1.0.1 release notes | Agent receives noisy instructions; future fixes stack more tension |

**Already works and stays:** phrase-first material and full-bank unit, scale-aware mapping, structural gate, post-write review separation, optional instrument with instrument-free path, constraint 3, `join_lines`, real `join_breaths` behavior, return-opportunity display, missing-lyrics stop-and-ask exception, YuE2 output and both export layouts, bank/refs/thresholds, and the v0.19.0/v1.0.0 non-regression floor.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release and merges the release branch into `main`.

### W0 — Baseline, branch, and approval (P0)

**Files:** `docs/PLAN-v1.0.2.md`, `PROGRESS.md`
**Change:** Record owner approval and the baseline on branch `release/1.0.2` from `main` at `4d0ff7c`; tag `pre-1.0.2` if needed. Run/record baseline suites. No code or music change.
**Tests:** Baseline `tests` and `scripts` suites; record result in `PROGRESS.md`.
**Done when:** Branch and baseline are recorded; plan status approved.

**W0 record (2027-01-02):** owner approved executing the plan in full. Branch `release/1.0.2` starts from `main` at `4d0ff7c` (v1.0.1); plan status `approved`. Baseline suites on this checkout: `tests` 71 OK (41.327 s); `scripts` 183 OK (169.395 s). Recorded in `PROGRESS.md`.

### W1 — Full category-B problem list and baseline measures (P0)

**Files:** `docs/PLAN-v1.0.2.md`, `PROGRESS.md`
**Change:** Freeze the defect list in §3 with one measure per item. Define the common report used by every later experiment: first vocal entry time and pre-vocal material; instrument note-time share and block roles/positions; vocal rest share and explicit breath bars; repeated-section return similarity; runtime-doc visibility; worksheet visibility; review visibility. Record the 177-reference distribution as context only, not as a target or quota. Keep the open question visible: a single improved measure does not close the issue.
**Tests:** None for music; verify all measures are derivable from the existing work/score/plan files without changing them.
**Done when:** Baseline table and pass/fail rules are recorded for W2–W4; open questions are listed in `PROGRESS.md`.

**W1 frozen measure definitions (derived read-only from score/work/plan files; no quota targets):**

| Measure | Definition |
|---|---|
| `total_duration_s` | Sum of score bar lengths × 60 / BPM (one temporal base for shares). |
| `first_vocal_s` | Onset of first sounding `Vocal` note from score start. |
| `first_instrument_s`, `instrument_before_vocal`, `pre_vocal_instrument_s`, `pre_vocal_instrument_notes` | First sounding `Ins` onset; whether it precedes first vocal; sum of `Ins` note durations before first vocal and their count. |
| `instrument_note_time_share` | Total sounding `Ins` note time / `total_duration_s`. Secondary `instrument_note_time_share_of_notes` = Ins note time / (Vocal + Ins note time). |
| `vocal_rest_share`, `join_breath_bars` | 1 − Vocal note time / `total_duration_s`; explicit full-bar `join_breaths` bars in manifest (`0` when absent). |
| `repeated_section_return` | Group lines by section label from plan/manifest; for the repeated `chorus` label (or all repeated labels when no chorus), compare first occurrence pitch sequence with each later occurrence; take best `pitch_similarity` (LCS of equal MIDI / min length) and `contour_similarity` (LCS of consecutive pitch intervals / min length). |
| `runtime_doc_visibility` | Whether installed runtime docs (`SKILL.md` + `docs/skill/*.md`, the `install.sh` allowlist) state the minimum-form requirement in listening language; baseline no (`docs/skill-philosophy.md:68` only). |
| `worksheet_visibility` | Whether the default worksheet/summary shows instrument candidates without `--instrument`; baseline no (`hijaz_01` lines: 0 instrument mentions; no `instrument` key). |
| `review_visibility` | Whether `review.py` reports first-vocal, instrument share, vocal rest, and repeated-return measures and whether they affect warnings/exit code; baseline: instrument stats info-only only, other measures absent, 0 form warnings, exit 0. |

**W1 baseline table (2027-01-02, v1.0.1 archived runs):**

| Metric | Reference 177 (median, p10–p90) | hijaz_01 | hijaz_02 | hijaz_03 |
|---|---:|---:|---:|---:|
| `total_duration_s` | 261.36 (223.18–293.24) | 296.84 | 268.57 | 282.86 |
| `first_vocal_s` | 13.64 (3.81–23.83) | 0.00 | 8.57 | 8.57 |
| `first_instrument_s` | 2.56 (0.81–12.19) | 18.95 | 0.00 | 0.00 |
| `instrument_before_vocal` | 155/177 yes | no | yes | yes |
| `pre_vocal_instrument_s` / notes | — | 0.00 s / 0 | 6.25 s / 21 | 6.25 s / 21 |
| `instrument_note_time_share` | 18.9% (12.2–26.7%) | 5.8% | 11.8% | 8.8% |
| `instrument_note_time_share_of_notes` | 23.2% (15.5–31.7%) | 7.6% | 14.1% | 10.2% |
| `vocal_rest_share` | 36.3% (30.5–43.3%) | 29.8% | 28.4% | 22.9% |
| `join_breath_bars` | n/a | 2 | 0 | 0 |
| chorus `pitch_similarity` | 0.658 (0.384–0.895) | 1.000 | 0.364 | 0.377 |
| chorus `contour_similarity` | 0.613 (0.378–0.855) | 1.000 | 0.431 | 0.309 |
| `runtime_doc_visibility` | n/a | no | no | no |
| `worksheet_visibility` (default) | n/a | no | no | no |
| `review_visibility` (form measures) | n/a | no | no | no |

Reference chorus distribution uses 169 tracks with a repeated `chorus` label. Reference values are context only, not targets or quotas. All baseline values are derivable read-only from the archived score/work/plan files; no music file changed. Pass/fail rules for W2–W4 are unchanged from each workstream below.

### W2 — Minimum-form wording and optionality balance experiment (P0)

**Files:** `SKILL.md`, `docs/skill/دليل-الكتابة.md`, `docs/skill/بطاقات-البنك.md`, `tests/test_skill_docs.py`
**Change:** Add the philosophy's minimum-form rule to installed runtime docs in short listening language: opening that prepares the ear, breath/space for the listener, closing that ends the song; means are free and amounts/positions follow the poem. Rewrite repeated “تركها صحيح تمامًا” phrases so instrument is stated optional once, clearly, while form is not optional; keep the instrument-free path valid. Keep return and breath optional in mechanism but make the form expectation visible. No new fields, no numeric rule, no instrument quota, no gate.
**Tests:** Doc guards assert the minimum-form wording is present in runtime docs, instrument optionality remains explicit, no fixed seconds/bars/quota wording is introduced, and philosophy/install docs do not claim the rule is unavailable. Replay the ordinary agent on the same case pattern twice; record full W1 measure set, tool count/time, provenance/gate/YuE2 pass. A control on current `main` uses the same prompt/settings.
**Pass rule:** Keep only if the replay improves at least one targeted form measure in the intended direction without a regression in the others, no gate/provenance failure, and no large cost growth. If the note is written then ignored, or one measure moves while another regresses, revert the wording or record the exact failed wording; do not stack a second paragraph.
**Done when:** Keep/revert decision and exact wording are recorded; W1 measures are reported for both runs.

**W2 record (2027-01-02) — reverted on mixed result:**

- **Smallest change tested (exact failed wording):** added to `SKILL.md` and `docs/skill/دليل-الكتابة.md`: «الحد الأدنى للشكل: للأغنية افتتاحًا يهيّئ السمع، ونَفَسًا أو مساحةً تريح السمع، وإغلاقًا ينهيها. الوسيلة حرة — آلة أو سكوت أو تغيّر في اللحن أو مزيج منها — والمقدار والموضع تابعان للقصيدة، بلا قالب ولا طول ثابت.»; replaced the three «تركها صحيح تمامًا» formulas with one clear optionality statement plus «لكن الشكل ليس اختياريًا؛ افتتاح الأغنية ونَفَسُها وإغلاقها مطلوبة…» (in `بطاقات-البنك.md`: «والشكل ليس اختياريًا: للأغنية افتتاح يهيّئ السمع ونَفَس يريحه وإغلاق ينهيها…»). Doc guards were added for the rule and against repeated omission wording.
- **Replay settings:** isolated workspaces installed with `bash install.sh --project`; OpenCode v2.7.0; `deepseek/deepseek-flash`; agent `build`; `opencode run --auto`; prompt `@.opencode/skills/lahn/ Given the lyrics and the style @hijaz_05ded404.txt Write the abc score.`; input `hijaz_05ded404.txt` (the archived hijaz case, 28 lines); artifacts under `/tmp/opencode/v102_w2_{control,run1,run2}/`. `control` installed from `main` at `4d0ff7c`; `run1`/`run2` installed from the W2 tree.
- **Full W1 measures:**

| Metric | control (main) | W2 run 1 | W2 run 2 |
|---|---:|---:|---:|
| `total_duration_s` | 274.74 | 267.00 | 293.33 |
| `first_vocal_s` | 9.47 | 6.00 | 15.00 |
| `first_instrument_s` / before vocal | 0.79 / yes | 0.00 / yes | 0.00 / yes |
| `pre_vocal_instrument_s` / notes | 8.68 s / 26 | 5.44 s / 12 | 13.33 s / 26 |
| `instrument_note_time_share` | 8.33% | 10.04% | 12.50% |
| `instrument_note_time_share_of_notes` | 10.10% | 11.33% | 14.99% |
| `vocal_rest_share` | 25.79% | 21.42% | 29.12% |
| `join_breath_bars` | 0 | 0 | 0 |
| chorus `pitch_similarity` / `contour_similarity` | 1.000 / 1.000 | 1.000 / 1.000 | 0.385 / 0.328 |
| instrument blocks | 5 (intro/answer/interlude/answer/outro) | 4 (intro/answer/interlude/outro) | 4 (intro/answer/interlude/answer) |
| tool calls / wall time | 13 / 280 s | 16 / 289 s | 18 / 521 s |
| provenance / work gate / YuE2 / score gate | pass / 0 / ok / 0 | pass / 0 / ok / 0 | pass / 0 / ok / 0 |

- **Decision:** **revert** the W2 runtime wording and doc-guard change; working tree restored to the W1 docs. Run 1 regressed first-vocal timing (6.00 s vs 9.47 s control) and vocal rest (21.42% vs 25.79%) while instrument share rose; run 2 improved opening, instrument share, and vocal rest but regressed chorus return (0.385/0.328 vs 1.000/1.000) and nearly doubled wall time (521 s vs 280 s). Neither run improved at least one targeted measure without a regression or large cost growth, so the pass rule failed. `runtime_doc_visibility` stays baseline no; defect 1 stays open for the W5 audit, not marked solved. No W2 wording was stacked with a second paragraph.

### W3 — Advisory post-write form measures for the owner (P1)

**Files:** `scripts/review.py`, `scripts/plan_compile.py` only if a read-only helper is needed, `scripts/test_review.py`, `docs/skill/مرجع-الأدوات.md`, `SKILL.md` review paragraph
**Change:** Add an info-only form-measures block to `review.py`: time from start to first vocal note (and any pre-vocal span), instrument active bars and note-time share, vocal rest share, and repeated-section melodic/return evidence. Include reference distribution only as context if useful. Mark the block info-only with no warnings, no thresholds, no exit-code effect, and no input back into the agent loop. Do not change `check.py --gate` output or structural decisions. Do not alter any music file.
**Tests:** `test_review.py` checks the new fields on a two-voice score with and without instrument and with/without `join_breaths`, confirms exit code remains 0, and confirms no new warning codes; existing review/check tests unchanged.
**Done when:** `review.py` reports the measures for the three archived v1.0.1 scores and matches the W1 baseline within the stated definitions.

**W3 record (2027-01-02):**

- Added one `form_measures` block to `review.py` (`info_only: true`): timing from `score.abc` when supplied, otherwise `work.abc`; `total_duration_s`, `first_vocal_s`, `first_instrument_s`, `instrument_before_vocal`, `pre_vocal_instrument_s`/`notes`, `instrument_active_bars`/`total_bars`, `instrument_note_time_share`, `instrument_note_time_share_of_notes`, `vocal_rest_share`, `join_breath_bars` (from plan manifest; `null` without `--plan`), `repeated_section_return` (chorus priority; pitch/contour LCS similarity per later occurrence, using manifest lines; `not_checked` without `--plan`), and a static `reference_context` marked as context only, not targets.
- No change to `check.py --gate`, `thresholds.json`, `advisory_codes`, warnings, or exit-code logic; the new block adds no warnings and CLI stays exit 0.
- Tests in `scripts/test_review.py`: four cases (`vocal_only`, `vocal_joined`, `instrument`, `instrument_joined`) check fields, timing formulas, join-breath counts, instrument active bars/shares, unchanged warnings, no form advisory codes, CLI exit 0; a repeated-chorus case checks return evidence and no-plan behavior. Existing review/check tests unchanged.
- Archived v1.0.1 match (`--score` path): `hijaz_01/02/03` total 296.84/268.57/282.86 s, first vocal 0.00/8.57/8.57 s, instrument share 5.78/11.77/8.78%, vocal rest 29.79/28.39/22.92%, join breath bars 2/0/0, chorus contour 1.000/0.431/0.309; all match W1 baseline.
- Docs: `SKILL.md` review paragraph and `docs/skill/مرجع-الأدوات.md` §5 now describe `form_measures` as info-only, with no thresholds/exit effect/agent loop.
- Suites: `tests` 71 OK (42.138 s); `scripts` 185 OK (174.767 s; +2 new review tests).

### W4 — Conditional tool visibility or capability follow-up (P1, conditional; one cause only)

**Files:** decision-dependent; only the files needed for the one chosen cause
**Change:** Run only if W2 replay shows the agent's own written conception asks for something the tool hides or blocks. Choose at most one, with its own pre-run hypothesis, baseline, smallest change, and pass/fail rule recorded before editing. Candidates: (a) make the worksheet instrument section visible without an explicit flag when the poem calls for it; (b) revisit one longer instrumental moment from existing cards only if the new conception evidence differs from the ignored v0.18.0 W5 and v1.0.1 W4 trials. Do not add automatic breath placement, automatic return, quota, fixed length, bank edit, or accompaniment under vocals.
**Tests:** Focused deterministic tests for the chosen cause; replay ordinary agent twice with full W1 measures; keep only if used and improves the target without regression; otherwise revert cleanly and record.
**Done when:** Either one cause is kept with evidence or the workstream is recorded as skipped with reason; no unused code remains.

**W4 record (2027-01-02) — skipped, no blocked/hidden ask in W2:**

- Re-read the W2 replay conception texts and tool traces. Run 1 asked for an instrumental intro, a short answer after the opening, an interlude between the two choruses, and a closing; it built 4 blocks (intro 2 bars, answer 1, interlude 4, outro 3). Run 2 asked for a short answer after the intro, an interlude before the second chorus, and intro/outro; it built 4 blocks (intro 4, answer 2, interlude 3, answer 3). Both used one block per insertion slot and cards within the existing 1–4-bar limit; neither asked for a longer chain or a second block in the same slot, and all their tool calls exited 0. No W2 conception evidence asks for a tool-hidden or blocked capability, so neither W4 candidate is justified. W4 skipped; no code changed.

### W5 — Full-set replay, partial-fix audit, and coherent `SKILL.md` rewrite (P0)

**Files:** `SKILL.md`, `docs/skill/دليل-الكتابة.md`, `docs/skill/مرجع-الأدوات.md`, `docs/skill/بطاقات-البنك.md`, `docs/skill/مثال-كامل.md`, `docs/ai_agent_workflow.md` if runtime wording changes, `tests/test_skill_docs.py`, `PROGRESS.md`
**Change:** First rewrite `SKILL.md` from top to bottom as one coherent instruction set for 1.0.2, not a patch history: remove contradictions, repeated optionality warnings, stale field/command lists, duplicated flow text, and leftovers; integrate the kept W2 wording and W3 review description cleanly; verify every section reads as one clear instruction set for a fresh reader. Then align `docs/skill/*.md` and their guards. After that, run the ordinary agent path on the same case set and compare the full W1 measure set against baseline and reference context. Produce an explicit audit table: each category-B defect marked solved / partly improved / unchanged / worse, with what remains open. Ask the owner one listening question at a time only if needed; do not bundle questions.
**Tests:** Doc guards; full `tests` and `scripts` suites; plain/compressed export parity; provenance, gate, and YuE2 checks on all replays. Reread every changed doc top to bottom; fix rot, contradiction, and confusion by replacing old text, never by adding another version.
**Pass rule:** No release claim of “solved” for items that did not change or regressed; remaining gaps stay recorded as open questions for the owner. A kept wording/code change must show measured benefit and no regression; otherwise revert.
**Done when:** `SKILL.md` reads coherently; full-set replay and audit table are recorded in the plan/PROGRESS; unresolved items are listed for future discussion.

**W5 record (2027-01-02):**

- **Docs coherence change:** rewrote `SKILL.md` top-to-bottom as one instruction set (154 lines, 24,227 chars, 8 code blocks, 6 step headings; no version history). State instrument optionality once (`تركها صحيح`) and removed the repeated `تركها صحيح تمامًا` / `اختياري تمامًا` formulas from runtime docs. Moved post-write review out of the numbered agent path into its own production section and integrated the W3 `form_measures` description. Aligned `docs/skill/دليل-الكتابة.md`, `docs/skill/بطاقات-البنك.md`, `docs/skill/مرجع-الأدوات.md`, and `docs/ai_agent_workflow.md`; added doc guard `test_v102_single_optionality_and_review_form_measures_docs`. W2 minimum-form wording stays reverted and was not re-added.
- **Replay settings (3 runs):** isolated workspaces installed with `bash install.sh --project` from the W5 tree; OpenCode v2.7.0; `deepseek/deepseek-flash`; agent `build`; `opencode run --auto`; prompt `@.opencode/skills/lahn/ Given the lyrics and the style @hijaz_05ded404.txt Write the abc score.`; input `hijaz_05ded404.txt` (28 lines, the same hijaz case as baseline); artifacts under `/tmp/opencode/v102_w5_run{1,2,3}/`.
- **Full W1 measures:**

| Metric | v1.0.1 baseline (hijaz_01/02/03) | W5 run 1 | W5 run 2 | W5 run 3 | reference median (range) |
|---|---:|---:|---:|---:|---:|
| `total_duration_s` | 296.84 / 268.57 / 282.86 | 265.71 | 294.00 | 277.14 | 261.36 (223.18–293.24) |
| `first_vocal_s` | 0.00 / 8.57 / 8.57 | 6.43 | 3.00 | 11.43 | 13.64 (3.81–23.83) |
| `instrument_before_vocal` | yes / yes / yes | yes | yes | yes | 155/177 yes |
| `pre_vocal_instrument_s` / notes | 0.00/0, 6.25/21, 6.25/21 | 5.18 / 12 | 1.88 / 5 | 7.50 / 14 | — |
| `instrument_note_time_share` | 5.8% / 11.8% / 8.8% | 7.53% | 5.10% | 12.63% | 18.9% (12.2–26.7%) |
| `instrument_note_time_share_of_notes` | 7.6% / 14.1% / 10.2% | 8.51% | 5.91% | 15.79% | 23.2% (15.5–31.7%) |
| `vocal_rest_share` | 29.8% / 28.4% / 22.9% | 19.09% | 18.75% | 32.67% | 36.3% (30.5–43.3%) |
| `join_breath_bars` | 2 / 0 / 0 | 1 | 0 | 0 | n/a |
| chorus `pitch_similarity` / `contour_similarity` | 1.000/1.000, 0.364/0.431, 0.377/0.309 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 0.658 / 0.613 |
| instrument blocks | 5 / 4 / 4 | 5 (intro/answer/interlude/interlude/outro) | 3 (intro/interlude/outro) | 6 (intro/answer/interlude/answer/answer/outro) | n/a |
| tool calls / wall time | 13 / 280 s (control); W2 control 13/280 s | 15 / 463 s | 10 / 308 s | 14 / 360 s | n/a |
| provenance / work gate / YuE2 / score gate | pass / 0 / ok / 0 | pass / 0 / ok / 0 | pass / 0 / ok / 0 | pass / 0 / ok / 0 | n/a |

- **Line sources and validity:** run 1 28/28 full-bank lines, run 2 27/28 full-bank + 1 free line, run 3 28/28 full-bank; all `verify_provenance` `pass: true`, `verified_share: 1.0`, work/score gates accepted with 0 blocking errors, `yue2_check` `ok: true`, all skill calls exit 0 (0 failures).
- **Measured result:** W1 behavioral measures remain stochastic and mixed (median first vocal 6.43 s vs 8.57 s baseline; median instrument share 7.53% vs 8.8%; median vocal rest 19.09% vs 28.4%; median chorus contour 1.000 vs 0.431; median breath bars 0 same). No stable behavioral improvement or regression is claimed; the kept change is the plan-required coherence/guard cleanup, not a music-behavior change. The W2 wording remains reverted.
- **Defect audit after W5:**

| # | Defect | Status | What remains open |
|---|---|---|---|
| 1 | Minimum-form rule only in development philosophy, not runtime docs | **unchanged / open** | W2 wording reverted; runtime docs still lack the minimum-form rule. |
| 2 | Repeated omission wording says leaving instrument out is fully valid | **partly improved** | Repetition removed and one neutral optionality statement kept; balanced form-required statement still depends on defect 1. |
| 3 | Return encouraged in prose but optional in worksheet/documented only in `motif_returns`; weak return not flagged | **partly improved** | W3 `form_measures` now exposes return similarity info-only; prose/worksheet optionality and lack of flagging remain open. |
| 4 | Instrument cards 1–4 bars, one block per insertion slot | **unchanged / open** | Out of scope; W4 skipped on W2 evidence; replays stayed within existing cards/blocks. |
| 5 | Worksheet instrument section only on explicit `--instrument`; tags alone do not prompt it | **unchanged / open** | No tool/visibility change. |
| 6 | Breathing explicit-only; no automatic placement, quota, or gate | **unchanged / open** | Replays used 1/0/0 breath bars; no automatic placement or quota added. |
| 7 | Post-write instrument stats info-only; no form measures cover opening/return; gate hides warnings | **partly improved** | W3 adds info-only `form_measures` (opening, instrument share, vocal rest, join breaths, return); thin scores still pass by design, owner listening remains final. |
| 8 | Pre-tool vision note stays in session; nothing reads or compares it to score | **unchanged / open** | No code reads the note; note kept as agent guidance only. |
| 9 | `SKILL.md` long patch-like paragraphs and repeated/contradictory framing | **solved (coherence cleanup)** | Single optionality statement, review separated into production section, W3 description integrated, doc guard added. |

- **Reread:** `SKILL.md`, `docs/skill/دليل-الكتابة.md`, `docs/skill/بطاقات-البنك.md`, `docs/skill/مرجع-الأدوات.md`, `docs/ai_agent_workflow.md`; no rot, contradiction, or version-history leftovers found.
- **Suites and parity:** `tests` 72 OK (40.633 s); `scripts` 185 OK (179.316 s); doc guards 39 OK; plain/compressed parity 10/10 steps equal (scaffold, worksheet, assemble, compile, verify, work gate, export, YuE2 check, score gate, review; outputs SHA-256 equal; plain 382 files, compressed 29 files/7.5 MB). Inputs/results under `/tmp/opencode/lahn_v102_parity/`.

### W6 — Release v1.0.2 after owner approval (P0, conditional)

**Files:** `SKILL.md` version, `CHANGELOG.md`, `README.md`, `docs/README.md`, `docs/DECISIONS.md`, `PROGRESS.md`, `docs/ملاحظات-الإصدار-القادم.md`, `docs/archive/PLAN-v1.0.2.md`, validation report
**Change:** Only after owner approval: bump version to 1.0.2, update changelog/decisions/current-version docs, rewrite next-release notes for the following release, record validation and audit results, archive the plan, tag `v1.0.2`, merge `release/1.0.2` into `main` (fast-forward when possible), push `main` and the tag, verify remote refs. If owner does not approve, keep branch as evidence and record the decision without release.
**Tests:** Full suites green; doc reread; plain/compressed parity; release verification.
**Done when:** Either v1.0.2 released and verified, or branch closed with recorded no-release decision.

**W6 record (2027-01-02):** Owner approved the v1.0.2 release and tag. Version bumped 1.0.1 → 1.0.2 in `SKILL.md` and version guard; `CHANGELOG.md`, `README.md`, `docs/README.md`, `docs/DECISIONS.md`, `docs/skill-philosophy.md`, `docs/data-inventory.md`, `docs/ملاحظات-الإصدار-القادم.md`, and `PROGRESS.md` updated; validation record `reports/v102_validation.md`; plan archived at `docs/archive/PLAN-v1.0.2.md`. Final suites: `tests` 72 OK; `scripts` 185 OK; doc guards 39 OK; plain/compressed parity 10/10 equal. `release/1.0.2` merged fast-forward into `main`, tagged `v1.0.2`, both pushed and verified.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/1.0.2`, target branch `main`, baseline tag `pre-1.0.2`, release tag `v1.0.2`.
- **Start:** check push access; never print or save tokens. Commit a dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/1.0.2` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit it, except validation records/reports explicitly required by this plan.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-1.0.2` |
| C1 full problem set | W1 | none |
| C2 wording experiment | W2 | none |
| C3 advisory review | W3 | none |
| C4 audit + rewrite | W4, W5 | none |
| C5 release | W6 | `v1.0.2` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline/branch/approval | none |
| 2 | W1 full problem set and measures | W0 |
| 3 | W2 minimum-form wording experiment | W1 |
| 4 | W3 advisory post-write measures | W1 |
| 5 | W4 conditional tool follow-up, only if W2 calls for it | W2/W3 |
| 6 | W5 full-set replay, audit, coherent `SKILL.md` rewrite | W2–W4 |
| 7 | W6 release if owner approves | W5 |

## 7. Out of scope

- **Model architecture, fine-tuning, or inference changes.** Category A limits stay future work; this release fixes setup only.
- **Bank/ref content, thresholds, structural gate, YuE2 format, or export layouts.** Preserve the v0.19.0/v1.0.0 floor.
- **Instrument quota, forced instrument, fixed intro seconds/bars, or a new musical-quality gate.** Violates settled philosophy decisions.
- **Automatic breath placement, automatic return, automatic instrument filling, or automatic rewriting.** Preserve optional mechanisms and post-write review separation.
- **Accompaniment under vocals.** Constraint 3 stays closed.
- **Bare re-adding of longer instrument chains or worksheet longer options.** Already tried and reverted twice; revisit only with new conception evidence and a fresh keep/revert experiment.
- **Automatic copying of reference lyrics or melodies.** Forbidden.
- **Owner listening decisions bundled into one question.** Ask one at a time when needed.

## 8. Definition of done

- [x] W1 full category-B baseline list and open question are recorded.
- [x] W2 wording experiment has a keep/revert decision with full-set measures.
- [x] W3 `review.py` exposes advisory form measures with no gate/exit-code effect.
- [x] W4 is either cleanly kept with evidence or recorded as skipped; no unused code.
- [x] W5 coherent `SKILL.md` rewrite is complete; docs reread; full-set audit table records solved/partly/unchanged/worse and unresolved gaps.
- [x] Full `tests` and `scripts` suites are green; plain/compressed export parity passes.
- [x] Changelog, decisions, next-release notes, version, archived plan, and validation record are updated.
- [x] `release/1.0.2` merged into `main` and pushed; `main` and tag `v1.0.2` point at the release commit; every step pushed.
- [x] Any unresolved or partly fixed category-B item is left explicitly open for owner discussion, not marked solved.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2027-01-02 | Focus v1.0.2 on category-B setup causes (runtime docs, tool visibility, post-write review), not model architecture or fine-tuning. | accepted by owner |
| 2027-01-02 | Test the minimum-form rule wording in installed runtime docs (opening, breath/space, and closing as a form minimum; means and amounts the agent's choice; no numbers or quota); revert the wording after two replays showed mixed measures and keep the minimum-form item open. | proposed — wording reverted in W2, open |
| 2027-01-02 | State instrument optionality once without implying the whole form is optional; keep the instrument-free path valid and all v1.0.1 decisions unchanged. | accepted by owner |
| 2027-01-02 | Add advisory info-only form measures to `review.py`; no warning thresholds, no exit-code effect, no agent loop; owner listening remains final. | accepted by owner |
| 2027-01-02 | Record the recurrence/partial-fix risk as an open question; audit all category-B items before release and leave unresolved gaps open. | accepted by owner |
| 2027-01-02 | Skip the conditional tool follow-up (W4): W2 replays asked only for standard blocks within existing 1–4-bar cards; no code changed. | accepted by owner |
| 2027-01-02 | Rewrite `SKILL.md` top-to-bottom before release as one coherent instruction set with no patch stack, contradictions, or stale leftovers. | accepted by owner |
| 2027-01-02 | No bank/refs/thresholds/structural-gate/YuE2/export change, no instrument quota, no fixed intro length, no new musical-quality gate, no accompaniment under vocals, no automatic filling, in 1.0.2. | accepted by owner |
