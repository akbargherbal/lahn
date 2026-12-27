# Implementation Plan — v0.6.0: phrase-first material, scale-aware notes, and review outside the agent loop

**Date:** 2026-12-27
**Status:** implemented and released in v0.6.0
**Base:** `main` at `6dcdcf3`; version 0.6.0 (from 0.5.0)
**Source:** `local_workspace/v050/verification_of_claude_hypotheses.md`, `reports/v050_findings/`, and `docs/skill-philosophy.md` (owner discussion 2026-12-27)
**One sentence:** Make the bank's working passages (phrase cards) usable end-to-end, map bank notes into the target scale, and move musical warnings, copy checking, and cross-score variety out of the agent's work loop so the agent chooses and adapts instead of chasing numbers.

## 0. In plain words

The v0.5.0 investigation showed the agent made careful manual choices, but four things around it went wrong:

- The bank already has 9,204 full phrase cards (each with rhythm, notes, and words together), yet the plan path only accepts small fragments (rhythm template, contour, cadence). The agent built 44 lines from 61 different source tracks; no line had rhythm and contour from the same song. It also never tried a phrase card.
- Contour cards are raw semitone steps from songs in minor keys. Applied to a D-major poem they put 29% of notes outside the scale (references stay under 6.5%).
- Advisory warnings (duration vs prior, padding, repetition) became a zero-target. The agent compiled 6 times, checked 6 times, rewrote 19 rhythm cards and all entry rests, and moved tempo from 108 to 45 to clear numbers.
- Tool friction and forms cost time: `plan_worksheet --brief` omitted the card details so the agent ran the whole worksheet 3 times (135 s, 45% of tool time), required brief files are never read by the compiler, and a vague script ban pushed plan writing into ad-hoc scripts.

What this release does: adds phrase cards to the worksheet and compiler as the main unit (fragments stay as spare parts), adds scale-aware mapping for bank notes, splits the agent's structural gate from the post-write musical review (run by the production line/human), makes review and copy checking run on `work.abc` outside the agent, removes the in-song variety rule, and simplifies worksheet/plan writing.

What it does **not** do: add an automatic selector or melisma generator, add new thresholds or gates, tune existing thresholds, rebuild bank data, add instrumental material (`Ins` stays rests), add poetry-meter analysis, or judge musical beauty. The small listening experiment from philosophy §10 stays with the owner after the release.

## 1. Source review

| Claim | Verdict | What this plan does |
|---|---|---|
| v0.5.0 used 0 phrase cards, 43/44 lines full fragment bank, 61 source tracks across 127 uses, 0 lines with rhythm and contour from the same track | true (verification report, manifest/sidecar) | W1/W2 make phrase cards first-class in worksheet/compile/verify; fragments become spare parts; lift the 0–3 phrase cap |
| 43/44 contours were exact bank cards and 28.97% of notes fell outside D major (references max 6.5%); 11/44 starts outside the scale | true (verification report) | W1 adds scale-aware mapping for contour and phrase cards; new plans default to diatonic mapping with chromatic opt-out |
| The duration warning and other advisories drove BPM 108→45, 19 card swaps, all entry rests, and a "zero warnings" ending (seq 36/42/47) | true (SA2/SA3) | W3 removes advisory warnings from the default agent path; structural validity is the only gate; full metrics go to the post-write review |
| In-song variety rule produced 43 unique rhythm templates in 45 bars (95.6% vs reference median 49.1%) and cell repetition 34% vs 67.8% | true (verification + SA2) | W5 removes hard rule 3; in-song repetition and motif recurrence are allowed; cross-score variety belongs to the production line |
| Worksheet ran 3 times (134.8 s = 45% of tool time), `--brief` lacked card detail, briefs are required but compile never reads them | true (SA1/SA4) | W4 enriches `--brief`, makes briefs optional, adds a bounded summary path |
| The agent wrote plan versions with its own scripts; 44 entry rests were computed by a formula; "start with climax/calm" was not followed | true (SA2/SA3) | W4 adds `plan_assemble.py` (writes only the agent's manual choices) and puts anchor lines first in the displayed design order; replaces the vague script ban with one rule |
| `copy_guard` missed on `score.abc` (0 lines checked, native has no `w:`) but flags 2 near matches on `work.abc`; `copy_guard` and `usage_log --ledger` were never run | true (verification + SA1) | W3 adds a production-line `review.py` that runs full check + `copy_guard` on `work.abc` and records the ledger; W5 removes them from the agent quick path |
| One session cannot prove a general trend or musical quality | true (limits in all findings) | W6 records replay evidence only; blind listening stays out of scope |

## 2. Decisions to approve

1. **Phrase cards become the main bank unit; fragments remain spare parts.** A plan line can use a `phrase` block that carries notes, durations, and words from one card; a card's segments are used together and consecutively across the matching poem lines. The agent adapts words, register, notes, and melisma as needed and records it. Lift the 0–3 phrase cap in `retrieve.py`/cards/SKILL; require documented adaptation, and compare against sources after writing in the production review. Keep `rhythm_template`/`contour`/`cadence` for links, endings, and cases where no phrase fits.
2. **Scale-aware mapping for bank notes.** Add a shared scale helper that maps a contour or phrase card's notes from its source key to the plan header `key` by diatonic degree, with explicit `"chromatic"` opt-out. New plans get `"scale_map": "diatonic"` from `plan_scaffold.py`; existing plans without the field keep the old chromatic behavior for replay. Record mapped/snapped notes in manifest/provenance. Do not change bank files; read the source key from the phrase ABC `K:` header or `refs/ref_NNN.json`.
3. **Split structural validity from musical review.** Default `plan_compile.py` and `verify_provenance.py` no longer emit advisory warnings; `--review` adds them back for the production report. Add `check.py --gate` as the agent's only checker command (structural errors, exit codes, duration/bars; no warnings, `--by-line`, `--compare`, or maqam note). Full `check.py --by-line --compare` stays for the production line/human. Remove every "fix warnings/duration before export" instruction from `SKILL.md`; tempo, rests, and form remain the agent's musical decisions.
4. **Copy check and cross-score variety belong to the production line.** Add `scripts/review.py` (not installed into the skill allowlist) that runs on the finished `work.abc`/`score.abc`: full check report, comparisons, copy guard on `work.abc` with 1-based lyric line numbers, and optional usage-ledger recording. The production line gives each job different material using existing `exclude_refs`/`exclude_groups` or the ledger. The agent is not told to diversify across scores and is not asked to run copy guard during work.
5. **Mechanical helpers instead of forms and vague bans.** Brief files become optional (stored if passed, never required); `plan_worksheet --brief` keeps the compact fields needed to choose (ids, source, fit, lengths, compact steps/durations, legal register range); add `plan_assemble.py` that writes a numbered plan from the agent's explicit choices and validates it without choosing anything; put the climax/calm lines first in the design order shown by scaffold/worksheet. Replace the script ban with one line: no tool may choose a card or note for you; mechanical help is expected.
6. **No new rules, thresholds, or gates.** No automatic selector, melisma generator, or auto-fixer. Existing threshold values and structural rejection rules stay unchanged; they are reported by the post-write review, not chased by the agent. `Ins` stays rests-only. No bank rebuild.

## 3. Base state

Measured on 2026-12-27 on `main` at `6dcdcf3`: baseline subset `python3 -m unittest tests.test_skill_docs scripts.test_plan_compile scripts.test_plan_worksheet scripts.test_verify_provenance scripts.test_plan_scaffold scripts.test_copy_guard scripts.test_line_helper scripts.test_duration_prior` = **75 tests, OK** (34 s). The full 18 suites were green at the v0.5.0 release commit `1d3e1a5`; since then only docs/reports commits landed.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Plan compiler accepts only `rhythm`/`contour`/`cadence` or `free`; phrase cards exist in `bank/cards.jsonl` (9,204 A + 5,626 C) but have no plan path; `SKILL.md:94` caps phrases at 0–3 | `scripts/plan_compile.py:257`; `scripts/retrieve.py:65`; `SKILL.md:94`; `line_helper.py` `adapt-phrase` only | v0.5.0 used 0 phrases, 43/44 fragment lines, 61 source tracks, 0 coherent-source lines |
| 2 | Contour/phrase pitches are raw semitone steps; plan `key` never maps card pitches into the target scale | `scripts/plan_compile.py` contour build; bank card `key` absent on contours (readable from `refs/ref_NNN.json` / phrase ABC `K:`) | 29% of notes outside D major; refs max 6.5%; 11/44 starts outside scale |
| 3 | Advisory warnings and pre-export checklists put numbers in the agent loop | `scripts/plan_compile.py:857,880,908`; `scripts/verify_provenance.py` mirrors; `scripts/check.py:188`; `SKILL.md:30,95,224` | v0.5.0: 6 compiles, 6 checks, 19 card swaps, all entry rests + BPM changed, ending "Now zero warnings" (seq 47) |
| 4 | Hard rule 3 asks the agent to vary rhythm/entry/cadence/melisma inside one score; phrase cap also limits full-unit use | `SKILL.md:93`; `scripts/retrieve.py:65` | 43 unique rhythm templates in 45 bars (95.6% vs median 49.1%); cell repetition 34% vs 67.8% |
| 5 | Worksheet requires brief files that compile never reads; `--brief` drops card details needed to choose | `scripts/plan_worksheet.py:112,361`; `SKILL.md:24,35,67` | 3 worksheet runs (134.8 s, 45% of tool time), seq 9 script failure, 30,771-char print, seq 12 rerun |
| 6 | No mechanical plan writer; vague ban on scripts; design order not presented | `SKILL.md:25,39,126`; `scripts/plan_scaffold.py`; ad-hoc scripts in session seq 24/36/42/47 | 42,157-char thinking in seq 21; 44 entry rests computed by script; climax/calm order skipped |
| 7 | Copy guard and usage ledger are optional agent tools; no production review entry point; copy guard checks 0 lines on native `score.abc` | `SKILL.md:85`; `scripts/copy_guard.py`; `scripts/check.py`; `scripts/usage_log.py` | 2 near matches on `work.abc` (lines 38/42) went unnoticed; ledger never used |
| 8 | Docs rot: method doc says no automated originality check since v0.2.2 while `copy_guard.py` exists and SKILL describes it | `docs/منهج-التكييف-والبنك.md`; `docs/الفاحص-والعتبات.md`; `docs/المكتبي-والاسترجاع.md` | Contradictory instructions |

**Already works and stays:** four-stage plan path (`scaffold`→`worksheet`→`compile`→`verify`), manual choice model, provenance shares and `verify_provenance`, `exact_len`/fallback, `--lines`/`--summary`/`--schema`, `--bpm-table`, `yue2_export`/`yue2_check`, structural rejection in `check.py`, existing thresholds and ban on auto selection, example doc, optional `exclude_refs`/`usage_log`/`copy_guard`, all existing tests and bank data.

## 4. Workstreams

W0 is baseline and branch. The last one is release and merges the release branch into `main`.

### W0 — Baseline, plan, branch (P0)

**Files:** `docs/archive/PLAN-v0.6.0.md`, `docs/README.md`, `PROGRESS.md`
**Change:** Confirm push access; create branch `release/v0.6.0`; add the plan to the archive index and reset `PROGRESS.md` for v0.6.0; commit, tag `pre-v0.6.0`, push. Keep `local_workspace/` ignored and scratch in `/tmp/opencode`.
**Tests:** baseline subset above green; suite command documented in `PROGRESS.md`.
**Done when:** branch and baseline tag pushed.

### W1 — Scale-aware bank mapping (P1)

**Files:** `scripts/abclib.py` (or new `scripts/scale_map.py`), `scripts/plan_compile.py`, `scripts/plan_scaffold.py`, `scripts/plan_worksheet.py`, `scripts/test_plan_compile.py`, `scripts/test_plan_scaffold.py`, `scripts/test_plan_worksheet.py`
**Change:**
- Add key/scale parsing (major/minor, sharp/flat spellings, common maqam scale names already used by `check.py` if shared) and a degree-preserving map from source key to target key. Source key comes from phrase ABC `K:` or `refs/ref_NNN.json` `key` for contour cards; if unavailable, keep chromatic and record `scale_map: "none"`.
- `plan_scaffold.py` writes `"scale_map": "diatonic"` in new plan headers. `plan_compile.py` reads header default and per-line/per-card `contour.scale_map` / `phrase.scale_map` (`"diatonic"` or `"chromatic"`). Plans without the field keep chromatic for old replay.
- Mapping uses the line's `start_midi`/transposition/target mean as register anchor, preserves pitch order, maps scale degrees, snaps/handles out-of-source-scale notes explicitly, and records `scale_map` result in provenance/manifest (`source_key`, `target_key`, `mapped_notes`, `snapped_notes`). Explicit `contour.steps`/free notes are untouched.
- Worksheet preview rows include the mapped start/pitch feasibility and an `outside_target_scale` estimate; summary shows it compactly. No choice is made.
**Tests:** Fm minor contour on D major with `diatonic` uses only D-major pitch classes; same card with `chromatic` reproduces old notes; unknown source key falls back with recorded status; explicit steps untouched; new scaffold header sets diatonic; old plan without field replays identically; worksheet previews show mapped estimate; existing compile tests remain green (they omit header field and stay chromatic).
**Done when:** new plans default to in-scale mapping, old plans replay unchanged, tests green.

### W2 — Phrase cards as the primary plan unit (P1)

**Files:** `scripts/plan_compile.py`, `scripts/plan_worksheet.py`, `scripts/verify_provenance.py`, `scripts/retrieve.py`, `scripts/line_helper.py`, `scripts/test_plan_compile.py`, `scripts/test_plan_worksheet.py`, `scripts/test_verify_provenance.py`, `scripts/test_retrieve.py`, `scripts/test_line_helper.py`, `bank/README.md`
**Change:**
- Plan line accepts `phrase: {card, segment, start_midi, scale_map?, notes?/steps?, durs_16?, melisma?}`. The compiler parses the card's ABC from `cards.jsonl` (phrase `excerpt`), takes segment notes/durations/ties (`abclib.read_abc`), maps them through W1, applies the poem line's `lyrics`, explicit edits, and `melisma.positions`, and writes normal ABC blocks. Segments of one phrase card must be used together in consecutive order across matching poem lines; incomplete/scrambled segments are rejected with a clear error.
- Provenance marks phrase lines (`components.phrase: bank|bank_adapted|explicit`, `cards.phrase`, `source_ref`, bank shares = bank contribution, `scale_map` records); a card kept unchanged in melody with new words is `bank_adapted` when documented edits exist, otherwise a clearly labeled phrase source. `full_bank` means all notes from one phrase card, not unrelated fragments.
- `verify_provenance.py` recompiles and compares phrase lines; summary adds `phrase_line_share` and component details.
- `plan_worksheet.py` returns phrase candidates (card id, segment count, n_syllables/n_notes, source key, role/energy, feasibility per line) using existing `retrieve.py` phrase search; fragment lists stay as spare parts. The worksheet still chooses nothing.
- `retrieve.py`: lift `PHRASE_LIMIT_PER_SCORE = 3` / `phrase_budget` cap for phrase cards (remove budget or make unlimited); keep `usage_limit_per_score` cards readable; update docs note in `bank/README.md` (data files unchanged).
- `line_helper.py adapt-phrase` remains a mechanical formatter, documented as optional beside the plan path.
**Tests:** compile a 2-line phrase card with new lyrics exact and adapted; reject missing/wrong segment or non-consecutive use; provenance/verify pass 2/2 with phrase shares; worksheet returns phrase rows with feasibility and compact brief; retrieve no longer blocks a 4th phrase; existing fragment/free tests green; `cards.jsonl` phrase cards load from installed layout.
**Done when:** a 2–4 line phrase card can be chosen in worksheet, adapted, compiled, and verified end-to-end; tests green.

### W3 — Structural gate and production review split (P1)

**Files:** `scripts/plan_compile.py`, `scripts/verify_provenance.py`, `scripts/check.py`, `scripts/copy_guard.py`, new `scripts/review.py`, new `scripts/test_review.py`, `scripts/test_plan_compile.py`, `scripts/test_verify_provenance.py`, `scripts/test_check.py`, `scripts/test_copy_guard.py`
**Change:**
- `plan_compile.py` / `verify_provenance.py`: default manifest/verify output omits advisory `warnings` (`bulk_cycle_fit`, `duration_far_from_prior`, `trailing_padding_high`); add `--review` to include them (same codes/values). Keep mechanical summary metrics (`nominal_duration_s`, `rest_share_estimate`, `trailing_padding_share`, `fit_cycle_counts`) in summary for the report; exit codes unchanged; `--brief` mirrors only `--review` warnings.
- `check.py`: add `--gate` returning only structural validity (`status`, `blocking_errors`, `n_bars`, `duration_s`, `exit_code`) and keeping exit 0/1/2; gate omits warnings, `by_line`, `comparison`, `fingerprint`, and `maqam_note`. Default/full `check.py` unchanged for review use.
- `copy_guard.py`: add `line` (1-based lyric line number) to match records, keep `line_index`, accept `--lines-from` or read group order; works on work and native via sidecar-ordered groups? Minimum: report 1-based line numbers on `work.abc`.
- `review.py` (production-line tool, not added to `install.sh` allowlist): reads `--work`, optional `--score`/`--sidecar`, `--plan`, `--manifest`; runs full `check.py` report (warnings/metrics/by-line/compare/maqam plus duration-vs-prior if plan has it), copy guard on `work.abc`, optional `--ledger` append/summary via `usage_log.py`, and writes one JSON report. Deterministic, no agent decisions, exit nonzero only on unreadable input or copy match per flag (`--fail-on-copy` optional).
**Tests:** compile/verify default has no warnings key/list, `--review` has the three codes and old values; gate passes structurally on valid score and rejects broken score with same exit codes, no warnings in output; review on saved v0.5.0 artifacts in `/tmp` reports warnings + 2 copy matches (lines 38/42) + metrics; copy_guard line numbers 1-based; ledger record via review; existing full check tests green.
**Done when:** agent gate path contains no advisory musical warnings; production review produces the full report and catches the two work.abc copy matches; tests green.

### W4 — Worksheet and plan-writing mechanics (P1)

**Files:** `scripts/plan_worksheet.py`, new `scripts/plan_assemble.py`, `scripts/plan_scaffold.py`, `scripts/test_plan_worksheet.py`, new `scripts/test_plan_assemble.py`, `scripts/test_plan_scaffold.py`
**Change:**
- Briefs become optional: `plan_worksheet.py` accepts `--blueprint-brief`/`--motif-brief` and `header.briefs` when provided (records them as before), but no longer fails on missing/invalid briefs; remove `briefs_missing`/`briefs_invalid` gate or keep flags as deprecated no-ops; update schema. Brief files never gate the worksheet.
- `--brief` rows keep the fields needed to choose without a full rerun: id, type, source/ref/tier, fit mode, length/units, legal start range/end range, and compact `template`/`preview_durs_16`/`steps` preview (bounded); summary remains compact and has a documented size expectation; add `--out`/`--summary` behavior tests. No full preview lists.
- Add `plan_assemble.py`: input scaffold/plan + explicit agent choices JSON (per line: cards/phrase segments, start_midi, entries, melisma, cadence overrides, provenance/motif_returns); validates types/shape/cards (dry check via compiler helpers or trial compile), writes numbered plan atomically with `--out` or numbered `--out`, refuses to fill any missing musical value, accepts `--lines` subset for anchor-first work. No selection, no generated notes.
- `plan_scaffold.py`: accept `--climax-line`/`--calm-line` (or read existing plan metadata), write `plan.climax_line`/`plan.calm_line` and a header/plan `design_order` list starting with those two lines then the rest; `plan_worksheet.py` echoes `design_order` in summary. Mechanical presentation only.
**Tests:** worksheet runs without briefs and still records briefs when passed; brief rows contain needed fields and stay much smaller than full; full worksheet unchanged; assemble writes identical plan to hand-written choices, rejects unknown card/missing musical field/duplicate segments, preserves numbered plans and atomically replaces output; scaffold design_order starts with anchors and worksheet echoes it; old brief-missing tests updated; all worksheet tests green.
**Done when:** one worksheet run with `--brief` gives enough to choose, briefs are optional, plan assembly needs no hand-written Python, tests green.

### W5 — SKILL/docs alignment, rule removal, replay (P1)

**Files:** `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/الفاحص-والعتبات.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/مثال-كامل.md`, `docs/README.md`, `tests/test_skill_docs.py`
**Change:**
- Rewrite `SKILL.md` quick path as one clear instruction set aligned with `docs/skill-philosophy.md`: scaffold (tempo musical, prior informational; design order anchors first) → retrieve/worksheet (phrases first, fragments as spare parts; briefs optional; compact brief) → choose manually and assemble via `plan_assemble.py` → compile/verify → `check.py --gate` → export → `yue2_check` → final gate. Remove all warning-chasing steps, `--compare` pre-export loop, three-attempt repair mandate, optional copy_guard/ledger checklist from the agent path, mandatory brief files, and the 0–3 phrase cap. Replace the script ban with "no tool chooses a card or note for you; mechanical helpers are expected."
- Delete hard rule 3 (in-song diversification). State that repetition and motif returns inside a score are allowed; cross-score variety and copy checking are production-line work after the score is written. Keep Arabic lyrics immutability, bank-first, free last resort, soft maqam, `Ins` rests only.
- Document phrase fields, scale_map default/opt-out, gate vs review, `review.py` ownership, `plan_assemble.py`, optional briefs, and worksheet brief fields. Fix the false "no automated originality check since v0.2.2" sentence in `docs/منهج-التكييف-والبنك.md` to name the post-write copy guard.
- Update `docs/مثال-كامل.md` if commands/fields change (keep example music unchanged). Update `docs/README.md` links and test doc strings.
- `tests/test_skill_docs.py`: remove assertions for deleted rules (`0–3 مقتطفات`, mandatory briefs, duration-fix loop) and add assertions for phrase-first path, scale_map, `--gate`/`review.py`, `plan_assemble.py`, no in-song variety rule.
- Replay in `/tmp/opencode` from `local_workspace/v050/v050_session_pack.zip` outputs: old plan without scale_map compiles to identical `work.abc`, gate passes exit 0; `review.py` reports metrics and the 2 copy matches (lines 38/42; final work has no remaining advisories since the earlier v0.5 checks), and new scaffold+phrase path smoke test on a tiny poem. Do not commit scratch.
**Tests:** docs tests green; replay commands exit 0 with expected reports and unchanged old work ABC; fresh read of SKILL/docs finds no rot/contradiction/confusion.
**Done when:** SKILL reads as one instruction set matching the philosophy; docs consistent; replay recorded in CHANGELOG.

### W6 — Release v0.6.0 (P0)

**Files:** `CHANGELOG.md`, `PROGRESS.md`, `docs/DECISIONS.md`, `docs/README.md`, `README.md`, `SKILL.md` (frontmatter version), `docs/archive/PLAN-v0.6.0.md`
**Change:** Read every changed doc and `SKILL.md` top to bottom as a fresh reader; fix rot, contradiction, confusion. Add changelog entry, decision rows from §9, plan status `released`, docs README current version, root README status, SKILL frontmatter `version: "0.6.0"`. Run full suite. Tag `v0.6.0`, merge `release/v0.6.0` into `main` fast-forward, push `main` and tag, verify both point at the release commit.
**Tests:** all 18 suites green on release commit; replay evidence recorded.
**Done when:** release merged and pushed, `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.6.0`, target branch `main`, baseline tag `pre-v0.6.0`, release tag `v0.6.0`.
- **Start:** check push access; never print or save tokens. Branch from `main` at `6dcdcf3`; commit this plan + archive index + progress; tag `pre-v0.6.0`; push. Leave `local_workspace/` ignored.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when last workstream is green and tagged, merge `release/v0.6.0` into `main` (fast-forward when possible), push `main` and tag, verify both point at release commit. Owner always trials from `main`.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save `git bundle create <path> --all`.
- **Generated output:** do not commit scratch/replay files or production review reports; keep existing `reports/v050_handoff.zip` and `reports/v050_findings/` tracked; use `/tmp/opencode` for replay.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.6.0` |
| C1 material and scale | W1–W2 | none |
| C2 gates, mechanics, docs | W3–W5 | none |
| Release | W6 | `v0.6.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 scale-aware mapping | W0 |
| 3 | W2 phrase-unit path | W1 (uses scale mapping) |
| 4 | W3 structural gate and production review | W0 (independent of W2, but rebase on W2 before finalizing) |
| 5 | W4 worksheet and plan-writing mechanics | W0 (independent; coordinate worksheet files with W2) |
| 6 | W5 SKILL/docs alignment and replay | W1–W4 |
| 7 | W6 release | W1–W5 |

## 7. Out of scope

- **Automatic selector, melisma generator, auto-fixer, or new thresholds/gates.** The agent still chooses music; the production review reports, the human judges.
- **Bank rebuild or new bank data.** Phrase cards already exist in `cards.jsonl`; only their plan path and cap change. No `bank/phrases.jsonl` install change.
- **Instrumental accompaniment (`Ins`).** Remains rests only until a separate instrumental bank design.
- **Poetic-meter analysis.** Not added as a rule; phrase material and adaptation are the hypothesis to test first.
- **Blind listening pilot / quality judgment.** Owner runs after release; one session cannot establish a trend.
- **Model/harness settings (variant, compaction) and install allowlist changes for production tools.** `review.py` stays in the repo production line, not the deployed skill.
- **Changing existing threshold numbers or deleting checker warnings.** Warnings remain in the full review; only their audience/loop changes.

## 8. Definition of done

- [ ] New plans default to diatonic mapping; contour/phrase notes stay in the target scale unless `chromatic` or explicit; old plans without the field replay identically.
- [ ] Phrase cards work end-to-end in worksheet/compile/verify (segments consecutive, adaptation + provenance), phrase cap lifted in retrieve/SKILL, fragments remain spare parts.
- [ ] Default `plan_compile.py`/`verify_provenance.py` show no advisory warnings (`--review` restores them); `check.py --gate` is the agent gate; structural exit codes unchanged.
- [ ] `review.py` runs full check + comparisons + copy_guard on `work.abc` with 1-based lines + optional ledger; v0.5.0 replay catches 2 copy matches and reports warnings.
- [ ] Briefs optional; `plan_worksheet --brief` includes compact choice fields; `plan_assemble.py` writes plans from manual choices only; design order starts with climax/calm.
- [ ] `SKILL.md`/docs match `docs/skill-philosophy.md`, in-song variety rule removed, copy/ledger/variety moved to production line, false originality sentence fixed; docs tests green and fresh-read done.
- [ ] Full suite is green and changed docs are reread.
- [ ] Version and changelog updated, plan archived in `docs/archive/`, release tagged.
- [ ] `release/v0.6.0` merged into `main` and pushed; `main` and `v0.6.0` point at the release commit.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-27 | Phrase cards are the main plan unit (segments consecutive across lines, notes+durations together); fragments remain spare parts; lift the 0–3 phrase cap; adaptation documented and similarity checked after writing. | proposed |
| 2026-12-27 | Add diatonic scale mapping for contour/phrase cards from source key to plan key; new plans default diatonic from scaffold, old plans without the field stay chromatic for replay; per-card `chromatic` opt-out. | proposed |
| 2026-12-27 | Split structural gate from musical review: default compile/verify omit advisory warnings (`--review` restores); `check.py --gate` is the agent checker; full check/compare/copy_guard/ledger live in production-line `review.py` on `work.abc`. | proposed |
| 2026-12-27 | Remove in-song variety rule; inside-score repetition/motif returns allowed; cross-score variety and copy checking are production-line responsibilities (exclude_refs/ledger), not agent instructions. | proposed |
| 2026-12-27 | Make blueprint/motif briefs optional; include compact choice fields in worksheet `--brief`; add `plan_assemble.py` mechanical plan writer from manual choices; display design order with climax/calm first; no automatic selection. | proposed |
