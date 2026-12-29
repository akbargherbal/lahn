# Implementation Plan — v0.13.0: a living worksheet (describe the material, show the natural start, attach the same-track answer)

**Date:** 2026-12-29
**Status:** released
**Base:** `main` at `6f5f31c`; version 0.12.0
**Source:** `reports/v012_findings/final_report.md` and its reproducible package `reports/v012_findings/` (experiments 1 and 2, `evaluate.py`, `build_menu.py`, `run1/`, `run2/`)
> **Approved by the owner on 2026-12-29** to implement and push. The file name and tag use `v0.13.0` as the working name.
**One sentence:** Make the existing read-only worksheet show complete phrase cards with plain musical descriptions, natural starting registers, attached same-track answers, and reading/repeat opportunities, so the live material in the bank is visible by default, without adding one musical rule to `SKILL.md`, changing the bank, or touching the gates.

## 0. In plain words

The v0.12.0 worksheets gave agents long per-line lists ordered mostly by syllable match. The rows had almost no musical description, did not show the natural starting pitch after scale mapping, and put the instrument answer in a separate optional section at the end. On the same poem, both old runs passed every structural gate but stayed far from the reference in sound: lower voice register, almost no neighbour ornaments, many very short notes, and very little instrument.

Two small experiments changed only that worksheet:
- Experiment 1 showed complete 2–4 line phrase cards with plain descriptions (spacious/dense, ornamentation, energy, shape, melisma), natural starts, and the answer attached to the card. The voice moved close to the reference and every line used its natural start, but the agent used the instrument in only 3 of 7 panels.
- Experiment 2 changed one thing: the answer stopped being a separate optional last line and became part of the card (still removable). The agent used 7 of 7 answers, raised instrument notes from 37 to 89, and kept the improved voice character.

The bank was not the problem. The experiments prove the effect of **presentation and defaults**, not that the agent chooses beautiful music on its own. This release therefore changes only what the worksheet shows and how it presents the natural default:
- full cards with readable descriptions and raw facts, not hidden scores;
- the natural start computed by the same scale mapping the compiler already uses;
- each card's same-track answer shown beside the card (delete is still allowed);
- a reading map and exact-repeat opportunities shown as options;
- remaining candidates reachable with "more", never hidden.

This release does **not** add a composing rule, threshold, warning, gate, or automatic choice. It does not change `bank/`, `refs/`, `thresholds.json`, the compiler's music rules, the structural gate, post-write review, or any v0.6.0 checkpoint behaviour. Existing plans keep their current behaviour and outputs. No new agent experiments are run; validation is deterministic tests on the worksheet and on real/replayed plans.

## 1. Source review

Measured on 2026-12-29 on `main` at `6f5f31c`. Re-running `python3 reports/v012_findings/experiment/evaluate.py` reproduces the report tables: voice median MIDI 74 / 62 / 58 / 74 / 72 (REF / dsl_03 / dsl_04 / exp1 / exp2), neighbour motif 21% / 12% / 9% / 19% / 18%, very short notes 6% / 46% / 44% / 8% / 5%, instrument notes 292 / 29 / 71 / 37 / 89, and instrument blocks 3 vs 7 in the two experiments.

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| The bank lacks live material (`H1`): spacious, ornamented phrases, hooks, and same-track answers | **false** (report package: 3028/9204 spacious, 2131 ornamented, 741 both, 911 hook-role cards, 9101/9204 with same-track answers; no bank rebuild needed) | No bank/ref changes; make that material visible in the worksheet (W1–W3) |
| The old worksheet is narrow and quietly directs choice by length match and a shortlist, with almost no musical description | **true** (`scripts/plan_worksheet.py:327-361` phrase rows carry counts/role/energy but no density, neighbour share, shape/melisma words or full segment notes; `:562-564` summary shows only one phrase row per line; `:990-1033` sorts/returns by fit/score) | W1 adds complete card options with plain descriptions, declared mixed ordering, full worksheet retention, and a real "more" path; no hidden `role_fit` thresholds |
| The natural starting register is absent, so agents picked a low register even when shown cards started higher (median start 62/57 while candidates were 69–71) | **true** (`_phrase_row` computes no mapped natural first pitch; only contour rows use mapping; compiler `scripts/plan_compile.py:924-953` maps and snaps at compile time) | W2 shows `natural_start_midi` per segment/answer from the same mapping function; explicit `start_midi` remains a manual choice and is recorded |
| Putting the instrument answer in a separate optional section makes omitting it the default; attaching it to the card fixes usage without a capacity change (`H3`) | **true** (run 1: 3/7 panels, 37 notes; run 2: 7/7, 89 notes; same agent ability, different presentation; `scripts/plan_worksheet.py:1087-1091` adds a separate `instrument` section only with `--instrument`) | W3 attaches same-track, same-meter answers to each phrase-card option as the presented default; omission stays valid and the tool never writes `instrument` |
| Literal role tags alone are enough; repeat/hook opportunity is lost | **half** (tags must stay literal for truthful provenance, but `_line_params` at `:432` uses role/section and the worksheet shows no repeated-lyrics opportunity or reading arc; both runs reused cards when shown) | W4 keeps literal tags/sections and adds reading/repeat opportunities as options; both reuse and new-card paths stay valid |
| The structural gates were sufficient for musical quality (`H4`) | **false** as a quality claim (both v0.12.0 runs passed the gates yet differed sharply from REF in sound) | Gates stay unchanged and keep doing structural checking; quality fix is in material/presentation, not another rule or check |
| The right fix is to add instructions, fields, or thresholds telling the agent to pick spacious cards / force instrument / raise register | **false** (the experiments improved results with zero changes to `SKILL.md`, rules, thresholds, or gates) | W5 rewrites existing worksheet text in equal or fewer words; adds no new rule, threshold, warning, or gate; no forced instrument/start/reuse |
| The agent will freely prefer good over ordinary cards when both are mixed in | **not proven / out of scope** (experimental menu was curated to spacious+ornamented cards; one poem, one model, one run per experiment, no listening) | W1 shows varied, labelled options and keeps dense/plain candidates reachable; makes no taste claim and imports no experimental `role_fit` cutoffs |
| Instrument share is still below REF (9% vs 26.5%) because attached answers are usually 2 bars | **true, out of scope for this release** (report identifies material shape/length, not agent compliance) | W3 attaches only existing same-track answers and never fabricates or lengthens them; no bank/answer generation change |
| Two small experiments justify a new worksheet presentation | **true for presentation/default effects only** (each run changed one variable; metrics are diagnostic, not beauty) | Treat this as interface evidence, not a beauty proof; validate with deterministic tests and preserve v0.6.0 behaviour |

## 2. Decisions to approve

1. **Make the worksheet a living card display, not a selector.** Add a complete phrase-card view (2–4 consecutive lines per panel) with full segment data, plain musical description (spacious/dense, neighbour ornament, energy, shape, melisma), raw values behind the words, and a transparent mixed shortlist with the reason each option is shown. Keep all candidates in the full worksheet and make the rest reachable with `--more`; do not filter by the experimental `role_fit` thresholds or by any hidden aesthetic score. The tool still writes no choice.
2. **Show the natural start from the existing scale mapping.** Compute `natural_start_midi` for every phrase segment and attached answer with the same mapping used by `plan_compile` (`abclib.map_pitches_to_scale` path). Label legacy missing `scale_map` honestly as today. The agent still chooses and writes `start_midi`; explicit other registers stay accepted and recorded; the worksheet never fills a plan value.
3. **Attach each phrase option's same-track answer as the presented default.** In the card option, show the existing `answer`-role instrument card from the same source track and same meter, with id, bars, notes, rests, shape, and mapped natural start; list other same-track answers if any. If none exists, say so honestly and never borrow from another track. Omission remains a valid choice; the agent writes `instrument` in `choices.json` (or leaves it out); no tool fills it.
4. **Show reading and repeat opportunities as options, not rules.** Detect exact repeated lyrics in the input and expose them with a suggested reuse opportunity using the earlier panel's cards, alongside a new-card path. Echo literal sections/roles and optional plan reading cues (`design_order`, climax/calm if present) without inventing sections in the plan/provenance and without forcing chorus or repetition.
5. **Keep the agent instruction load equal or lighter.** All new information is interface output and docs wording, backed by the two experiments. Rewrite the worksheet paragraph and affected docs by replacing old text (no stacked second version), keep worksheet instructions no longer than before, and add no new musical rule, threshold, warning, gate, bank change, or export change. Include a deterministic before/after worksheet comparison on a fixed poem (the same saved input lines, no new agent run) as part of validation, as required by the report's skill-change gate. The v0.6.0 checkpoint (phrase-first, scale mapping, structural gate, post-write separation) stays intact.
6. **Stability for plans and scores.** Existing plan/compile/check/verify/export behaviour and vocal-only byte outputs remain unchanged for the same plan. Worksheet JSON changes are additive where practical; existing candidate keys remain available to callers and tests. No new agent experiment or listening claim is made in this release.

## 3. Base state

Measured on 2026-12-29 on `main` at `6f5f31c`:
- `python3 -m unittest discover -s tests -p 'test_*.py'` = **51 tests OK** (~105 s).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` = **147 tests OK, 1 skipped** (~322 s).
- `python3 reports/v012_findings/experiment/evaluate.py` reproduces the five-column Voice/Ins/Timeline tables and choice summaries in the report.
- Repository tree clean after the v0.12.0 release commit and the committed findings package.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Phrase options in the worksheet are per-line rows without full segment payload or musical description | `scripts/plan_worksheet.py:327-361`, `_phrase_row`; summary formatter `:613-636` | Agent sees counts/role/energy, cannot read spacious vs dense or ornament character; full card is not presented as one unit |
| 2 | Shortlist/summary shows one phrase row per line and ordering is by fit/score; rest only as IDs | `scripts/plan_worksheet.py:562-564`, `:675-739`, `:990-1033` | Presentation narrows the visible menu; agents choose crowded cards; no explicit "more" view |
| 3 | No natural mapped starting pitch on phrase rows/options | `scripts/plan_worksheet.py:327-361`; compiler mapping at `scripts/plan_compile.py:924-953` | Agent must guess register; old runs chose median start 62/57; experiments used 28/28 natural starts when shown |
| 4 | Instrument answer lives in a separate opt-in section, not on the card | `_instrument_section`/`_instrument_row` (`scripts/plan_worksheet.py:764-830`); attached only via `--instrument` at `:1087-1091` | Omitting instrument is the visible default (3/7 vs 7/7 usage in experiments) |
| 5 | No repeated-lyrics opportunity or reading arc; literal role defaults straight from section | `_line_params` at `scripts/plan_worksheet.py:432`; no repeat detection anywhere in worksheet | Repeat/hook opportunities are invisible; both experiments reused cards once shown |
| 6 | Worksheet docs/SKILL describe the old small per-line summary without card defaults | `SKILL.md` step 2/3 and quick reference; `docs/منهج-التكييف-والبنك.md`/`docs/المكتبي-والاسترجاع.md`/`docs/مثال-كامل.md` | Updating code without replacing old wording would create rot/contradiction |
| 7 | Tests do not cover living-card fields, natural-start parity, attached answers, repeat opportunity, or "more" access | `scripts/test_plan_worksheet.py`, `scripts/test_plan_assemble.py`, `scripts/test_verify_provenance.py`, `tests/test_skill_docs.py` | New presentation could regress or hide candidates unnoticed |

**Already works and stays:** phrase-first selection with full phrases as the main unit; diatonic scale mapping; manual `choices.json` and `plan_assemble.py` (chooses nothing); optional instrument compile/gate/provenance/export path; structural `check.py --gate`; separate post-write `review.py`/`copy_guard.py`; `thresholds.json`, `bank/`, `refs/`; 24 KB choice-summary bound; existing valid plan outputs; v0.6.0 checkpoint tests; `reports/v012_findings/` as evidence.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release and merges the release branch into `main`.

### W0 — Baseline, plan approval, branch (P0)

**Files:** `docs/PLAN-v0.13.0.md`, `docs/README.md`, `PROGRESS.md`
**Change:** Confirm owner approval and push access; never print or save tokens. Verify the tree is clean at `6f5f31c` (otherwise commit the dirty baseline as `baseline`). Create branch `release/v0.13.0`, mark this plan approved, add its index entry, reset `PROGRESS.md` (last/next/suite/open questions), commit W0, tag `pre-v0.13.0`, push branch and tag.
**Tests:** Full baseline suites green (`tests` 51 OK; `scripts` 147 OK, 1 skipped).
**Done when:** branch, baseline tag, approved plan, index entry, and `PROGRESS.md` are pushed.

### W1 — Show complete phrase cards with musical descriptions and an honest "more" path (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`
**Change:**
- Add a complete phrase-card option view to the worksheet output (e.g. `phrase_cards`/panel entries, additive to existing keys) for windows of consecutive lines covered by one `phrase` card. Each option represents the whole card: all `n_lines` segments in order, each segment's full mapped/source note and duration lists, `n_notes`, tokens/syllables, required melisma-extra counts, role/shape/entry, and the panel's target line numbers. Keep existing per-line rows and fragment candidates working.
- Compute a plain musical profile for each card option from its mapped segments and existing features: density label (فسيح/مزدحم/mid), neighbour-ornament label, energy label and value, shape, melisma label and value, plus the raw numeric values behind the labels (`density`, `neighbour_share`, `energy`, `melisma_rate`, `shape`, `role`, `entry`, `source_track_id`). Document that labels are descriptive display text only, not filters or ranking, and expose their definitions in `SCHEMA`.
- Replace the one-row-per-line default presentation in the choice summary with a declared mixed shortlist per panel (up to 4 options) spanning distinct source tracks, roles, energy bands, shapes, and density bands; print `why_shown` reasons (e.g. different source/role/energy/shape/density) and include a true "more" request (`--more`, additive; and full IDs/rows in full worksheet). Do not use the experiment's `role_fit` weights or cutoffs to filter/rank; do not hide dense/plain candidates—they must appear in the full worksheet/more path. Keep the 24 KB summary bound and deterministic ordering.
- Keep the worksheet strictly read-only: no choice fields written, no `choices.json` created, no automatic card/pitch/melisma selection. Update `SCHEMA`/`--help` text for new fields and `--more`.
**Tests:** On a fixture with phrase cards from several tracks/roles/densities (including one dense/no-ornament card): every card option has complete segment counts/notes/durations; labels and raw metrics are present and consistent; the default shortlist has mixed tracks/roles/energies/shapes and `why_shown`; all candidates remain in the full worksheet and `--more` returns the rest without dropping any; repeated runs are deterministic; no output/field selects or writes a choice; summary stays under 24 KB. Existing worksheet tests and `tests/test_checkpoint_v060.py::worksheet` remain green.
**Done when:** a real/replayed lines file produces complete, described, varied card options with honest "more", while the tool still chooses nothing and old per-line data remains available.

### W2 — Show each segment's natural start from the compiler's scale mapping (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, `scripts/test_plan_compile.py` (parity test only if needed)
**Change:**
- For every phrase-card segment (and later every attached answer in W3), compute `natural_start_midi` using the same mapping path as `plan_compile`: `abclib.map_pitches_to_scale` with the card/segment source key and target header key under the worksheet's `scale_map` (`diatonic` input, or `chromatic` legacy default labeled as today). Include it in full rows, card options, views, and concise summary (`السجل الطبيعي` values). If mapping cannot produce a pitch, emit `null` with a short reason, never a guessed value.
- Explain in worksheet header/summary that the natural start is the card's first mapped pitch, a suggested register that keeps the card's shape; changing it is allowed. Do not fill `phrase.start_midi`, do not make it optional in the plan, and do not reject valid other registers in `plan_assemble`/`plan_compile`; their existing `requested_start_midi`/`mapped_start_midi` recording stays unchanged.
**Tests:** Worksheet `natural_start_midi` per segment equals the compiler's `mapped_start_midi` when a plan uses that value as `phrase.start_midi` (diatonic fixture and legacy missing-`scale_map` case labeled legacy); explicit higher/lower valid `start_midi` still assembles/compiles and records the difference; mapping-unavailable fixture yields `null` with reason; no compiler/reference mapping change; relevant suites green.
**Done when:** every phrase option shows a truthful natural start that matches the compiler's mapping, and manual register changes still work unchanged.

### W3 — Attach the same-track answer to each card option as the presented default (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, `scripts/test_plan_assemble.py`, `scripts/test_plan_compile.py`, `scripts/test_verify_provenance.py`, `scripts/test_check.py`
**Change:**
- For every phrase-card option, find existing `instrument_phrase` cards with `role: answer` from the **same source track** and compatible meter. Attach one as the option's presented `answer` (using the existing lazy instrument bank loader and a declared deterministic pick among multiple answers), and include: card id, `same_track: true`, `n_bars`, `n_notes`, `rest_share`, `shape`, mapped `natural_start_midi` (via the W2 mapping path), meter/key, and any other same-track answer IDs. If no same-track answer exists, return `answer: null` with `no_same_track_answer`; never substitute another track and never invent/lengthen an answer.
- Present the answer as part of the card in full output and concise summary, described as the natural extension placed after the panel's last line in `instrument`, removable for a musical reason; keep the existing separate `--instrument` section for intro/interlude/outro/answer candidates working. The worksheet does not write `instrument`, positions, or choices; `plan_assemble` must not add an `instrument` block when choices omit it.
- Keep compiler/gate/provenance promise: both a plan with vocal choices only (no instrument, single voice) and the same plan with an attached answer block after the panel pass `plan_assemble` → `plan_compile` → `check --gate`; `verify_provenance` reports/validates the answer block's card id and fails when it is tampered; adding instrument never changes vocal provenance/shares. No change to compiler/gate/threshold logic; no byte changes to vocal-only plans.
**Tests:** Fixture with same-track answer shows exact id/fields and mapped natural start on the card; a same-track card with no answer shows honest null; a different-track answer is never attached; sheet output contains no generated plan/choices/instrument injection and plan_assemble without instrument leaves plan without `instrument`; both no-instrument and attached-answer plans compile, pass `check --gate`, and verify via `verify_provenance` (tampered answer card reported); vocal-only fixture outputs remain byte-identical to pre-change; checkpoint and install-boundary tests unchanged.
**Done when:** a card option visibly carries its same-track answer as the default extension, deletion still works, and both paths pass all gates with no automatic fill.

### W4 — Show reading arc and exact-repeat opportunities without enforcing them (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, `scripts/test_plan_assemble.py`, `scripts/test_plan_compile.py`
**Change:**
- Add a read-only `reading` block to worksheet output/summary: echo optional plan cues (`design_order`, `climax_line`, `calm_line` if present in input/header) and literal section/role sequence; detect exact (normalized-whitespace) repeated lyric lines among input lines and list their line groups as "return/reuse opportunity". At a repeated panel, show the earlier panel's card options again as explicit reuse options alongside new-card options; explain that reusing the whole card in order is one way to make a hook/return and choosing another card is equally valid.
- Keep line `section` and `role` literal wherever plans/provenance use them; do not rename or invent sections, do not add `chorus`/`motif_returns` automatically, and do not force reuse. Both reuse (same card/segments on the later lines) and new-card paths must pass existing assemble/compile/provenance/gate unchanged.
**Tests:** Repeated-lines fixture shows explicit repeat group and reuse opportunity for the matching earlier options; literal sections/roles appear unchanged in worksheet/plan/provenance; a reuse plan and a new-card plan both assemble/compile/check and have no invented sections; no-repeat fixture adds no false opportunity; checkpoint/example docs unaffected except updated wording in W5.
**Done when:** repeat opportunities and reading cues are visible as choices, both paths pass the gates, and provenance remains literal.

### W5 — Rewrite worksheet docs and SKILL paragraph; guard against hidden taste and rule creep (P1)

**Files:** `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/مثال-كامل.md`, `docs/الفاحص-والعتبات.md` (only if it describes worksheet surface), `tests/test_skill_docs.py`, `tests/test_bank_text.py` (only if needed)
**Change:**
- Rewrite the worksheet description in `SKILL.md` step 2/3 and quick reference, and matching passages in the docs, to one current story: complete phrase-card options with plain musical descriptions, natural starts, same-track answers presented by default but optional, repeat/reading opportunities, and `--more`/full worksheet access. Replace old text; do not append a second version. Keep the worksheet paragraphs equal or shorter than before; no new mandatory step, command, field obligation, or musical rule for the agent.
- Update `docs/مثال-كامل.md` if its worksheet example references changed output keys/description, keeping its compiled plan still valid.
- Explicitly preserve old settled facts: phrase-first, scale mapping, manual choice, optional `Ins`, 24 KB summary, gates/review separation. Add doc guards that installed skill/docs contain no experimental `role_fit` thresholds or hidden-taste words, no forced-instrument/forced-reuse/forced-spacious instructions, and still say instrument and musical choices are optional.
**Tests:** Updated `tests/test_skill_docs.py`/`test_bank_text.py` pass; doc guard catches forbidden hidden-taste/forced phrases; worked example still compiles and matches its plan; `tests/test_checkpoint_v060.py` green; reread every changed doc top to bottom for rot/contradiction.
**Done when:** docs tell one current interface story in equal or fewer instructions, with no hidden thresholds or new rules, and doc tests lock that boundary.

### W6 — Validation record and release (P0)

**Files:** new `reports/v013_validation.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, `docs/archive/PLAN-v0.13.0.md`, `docs/README.md`, `README.md`, `PROGRESS.md`, `SKILL.md` (frontmatter version), docs dates/status lines
**Change:** Run full suites and focused checks: (a) W1 complete card descriptions/variety/full segments/more/read-only; (b) W2 natural-start parity with compile and explicit override accepted; (c) W3 attached same-track answer fields/no-answer/different-track/never-filled plus both no-instrument and attached-answer plans pass assemble/compile/gate/verify, and vocal-only byte stability; (d) W4 repeat opportunity and both reuse/new-card paths pass with literal provenance; (e) W5 doc guards and `test_checkpoint_v060.py` green; (f) full `tests` and `scripts` suites green; (g) deterministic before/after comparison of the worksheet on the same fixed poem input (new fields/options visible, choices still absent, no agent run) recorded in the validation report; (h) confirm `reports/v012_findings/` unchanged and no code/tests rely on generated temp files. Record commands/results in `reports/v013_validation.md`. Reread changed docs top to bottom. Update `CHANGELOG.md`, add §9 decision rows to `docs/DECISIONS.md`, bump `SKILL.md` frontmatter/version/changelog to v0.13.0, move plan to `docs/archive/`, update README/docs indexes, set `PROGRESS.md` done, tag `v0.13.0`, merge `release/v0.13.0` into `main` and push branch/tag/main, verify both point at release commit.
**Tests:** full `python3 -m unittest discover -s tests -p 'test_*.py'` and `python3 -m unittest discover -s scripts -p 'test_*.py'` green; focused worksheet/assemble/compile/verify/check/checkpoint/doc tests green; validation report records all listed checks.
**Done when:** all evidence recorded, docs reread and clean, release tagged and merged into `main` and pushed, `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.13.0`, target branch `main`, baseline tag `pre-v0.13.0`, release tag `v0.13.0`.
- **Start:** check push access; never print or save tokens. Commit a dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/v0.13.0` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit generated output, except: `reports/v013_validation.md`, and small deterministic test fixtures needed under `tests/`/`scripts/` if the test suite requires them. Do not commit temporary output, `local_workspace/`, raw session exports, or anything under `reports/v012_findings/` (leave the evidence package untouched).
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.13.0` |
| C1 living cards and natural start | W1–W2 | none |
| C2 attached answer, reading/repeat, docs | W3–W5 | none |
| C3 release | W6 | `v0.13.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 complete card presentation, descriptions, more | W0 |
| 3 | W2 natural-start display and parity | W0, W1 |
| 4 | W3 same-track answer attached to card | W0, W1, W2 |
| 5 | W4 reading arc and repeat opportunity | W0, W1, W2 |
| 6 | W5 worksheet docs, SKILL rewrite, doc guards | W1–W4 |
| 7 | W6 validation and release | W1–W5 |

## 7. Out of scope

- **Bank, refs, thresholds, gates, warnings, export contract.** No bank rebuild, no experimental `role_fit` weights/cutoffs as hidden ranking, no new warning code, no `thresholds.json` change, no `check.py --gate`/`review.py`/`copy_guard.py` behaviour change.
- **Automatic selection or filling.** No script chooses cards, notes, melisma, `start_midi`, `instrument` blocks, or sections; no auto-generated `choices.json`; no automatic placement of answers.
- **Longer/fabricated instrument answers.** Attached answers come only from existing same-track bank cards; fixing the 9% vs 26.5% instrument share and answer length is a material/shape issue, not this release.
- **New experiments, listening, beauty claims, cross-poem/model generalization.** The report says experiments already answered the hypotheses; validation here is deterministic and makes no aesthetic claim.
- **Changing word/section/provenance semantics or forcing repetition.** No invented sections in provenance, no mandatory hook/chorus, no banned new-card choice.
- **Performance/caching overhaul.** Reuse existing bank/instrument loaders; do not redesign cache/load behavior in this release.
- **Production post-write review and copy checking; historical archives/reports.** Keep `reports/v012_findings/` as-is and leave historical plans/CHANGELOG entries untouched apart from the new release entries.

## 8. Definition of done

- [ ] W1: worksheet shows complete described phrase-card options, varied default shortlist with reasons, all candidates retained with `--more`, and remains read-only; tests pass.
- [ ] W2: each phrase segment shows `natural_start_midi` from the compiler's mapping; explicit `start_midi` changes still work and are recorded; parity tests pass.
- [ ] W3: each card option shows its same-track answer with all fields by default; no-answer/different-track cases honest; no instrument auto-fill; no-instrument and attached-answer plans pass assemble/compile/gate/verify; vocal-only outputs unchanged.
- [ ] W4: reading/repeat opportunities appear as options; reuse and new-card plans pass with literal sections/provenance; no forced repetition.
- [ ] W5: SKILL/docs tell one current interface story in equal or fewer instructions, with tests guarding against hidden thresholds and forced rules.
- [ ] W6: validation report records suites, focused checks, and the deterministic before/after worksheet comparison on the fixed poem; changed docs reread; version/changelog/decisions updated; plan archived; release tagged and merged into `main` and pushed; `PROGRESS.md` current.
- [ ] Full suite is green and changed docs are reread.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-29 | Present phrase cards as complete per-panel options with plain musical descriptions, raw values, transparent mixed shortlist reasons, full worksheet retention, and `--more`; tool describes/offers only and imports no experimental `role_fit` thresholds | proposed |
| 2026-12-29 | Show `natural_start_midi` for every phrase segment and attached answer from the same scale mapping as `plan_compile`; keep manual `start_midi` required and do not auto-fill/reject registers | proposed |
| 2026-12-29 | Attach each phrase card's same-track, same-meter answer as the presented default in the worksheet; keep omission valid, never borrow another track, and never write `instrument` automatically | proposed |
| 2026-12-29 | Show exact-repeat/reading opportunities using literal metadata and repeated lyrics as options; keep sections/roles literal in plans/provenance and do not force reuse/chorus | proposed |
| 2026-12-29 | Keep SKILL/docs worksheet instruction load equal or lighter; validate with deterministic tests and a before/after comparison on a fixed poem (no new agent run); no new musical rule, threshold, gate, bank, or export change; preserve v0.6.0 checkpoint and make no listening claims | proposed |
