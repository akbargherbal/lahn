# Implementation Plan — v0.8.0: readable choice material, faster tools, and clearer mechanical contracts

**Date:** 2026-12-27
**Status:** approved
**Base:** `main` at `5f8d5a8`; version 0.7.0
**Source:** `docs/skill-philosophy.md`, `docs/قائمة-فحص-الفلسفة.md`, `reports/v060_findings/philosophy_checklist_review.md`, `reports/v060_findings/v080_candidates.md`, `reports/v060_findings/final_report.md`
**One sentence:** Reduce wasted session cost by making the bank material readable without arithmetic, speeding up the mechanical bank tools, and clarifying their contracts — while keeping the v0.6.0 musical workflow, manual choice, gates, and export contract unchanged.

## 0. In plain words

The two v0.6.0 sessions passed their gates and behaved well: they chose from complete phrase cards (A: 44/44, B: 34 phrase + 10 spare parts), wrote no free-composition lines, and did not blindly repeat one template across the poem. The checklist review found the real shared defect is **the material interface, not the agent's musical habits**: the worksheet summary was either too thin (A inspected the bank/code for 25 calls, 112KB, 40.9 s) or a 50KB single-line JSON that was truncated (B then scanned the worksheet with scripts). That violates the philosophy rule that the card must be readable and understandable without calculation.

This release does five things:
- Gives the worksheet a bounded, structured choice summary with the fields needed to choose, while keeping the full worksheet on disk unchanged and choosing nothing.
- Caches and reuses the bank index and repeated source-key reads so worksheet/retrieve runs do less repeated work; outputs stay the same.
- Gives `plan_compile.py` a short readable summary when it writes files and accepts `--compact`, without changing `work.abc` or `manifest.json`.
- Makes `plan_assemble.py` / `plan_compile.py` errors actionable and aligns the `fit` contract with the worksheet preview labels, without relaxing validation.
- Makes `SKILL.md`, `bank/README.md`, and `--schema` sufficient for the common field/command/script-boundary questions so the agent does not need to read whole long docs. It does this by simplifying and documenting tools, not by adding a new prohibition.

What it does **not** do: change thresholds, gates, bank data, export contract, phrase-first workflow, diatonic scale mapping, design order, manual choice, or the after-writing review split; add an automatic selector, melisma generator, copy guard inside the loop, or a `full_bank`/44-line coverage target. Single-session candidates C7–C9 are deferred. No token/time savings are claimed until measured after a new trial.

## 1. Source review

| Claim | Verdict | What this plan does |
|---|---|---|
| Both v0.6.0 sessions used complete phrase cards and wrote no free lines; gates passed in order | true (`final_report.md`, `outputs_check.md`: A 44/44 phrase, B 34 phrase + 10 parts, 0 free; all gates exit 0) | Preserve; add preservation checks in W1/W4/W6 |
| The shared structural defect is the choice interface, not the agent composing from bolts | true (`philosophy_checklist_review.md` ف3: A thin summary → 25 inspection calls/112,692 chars/40.96 s; B 50,631-char summary/truncated → 51,243-char scan + scripts) | W1 bounded choice summary; no new agent rule |
| Both lost most tool time reloading the bank/worksheet | true (A worksheet 80.6 s, retrieve 66.5 s; B worksheet 75.5 s = 53.1% of tool time, retrieve 19.45 s) | W2 fingerprint cache and in-process caches with output equality |
| `plan_compile` rejected `--compact` and printed no useful summary when writing files | true (A seq45 exit 2, seq46 blank stdout; B seq27 7 chars, seq28 read 8KB manifest summary) | W3 accepts `--compact` and prints a short summary only when writing files |
| `plan_assemble` failed at least once per session due unclear rules/messages (MIDI range, segments, `fit:"trim"`) | true (A seq39/41 then seq44; B seq24/26) | W4 actionable errors and explicit fit contract; validation values unchanged |
| Long docs were read fully in S0; script boundary/bank field names were unclear | true (A seq2 23KB; B seq2/6 48KB; A seq33 “no script that automatically selects…”, seq8 `KeyError: 'type'`; B seq23) | W5 quick reference, bank fields table, schema fixes, short allowed/forbidden examples; no “do not read docs” or blanket script ban |
| C7–C9 are single-session candidates | true (`single` in merged report; A extra retrieve, B duplicate scaffold, A delivery wording) | Out of scope; revisit only with repeated evidence |
| A's 14/44 copy-guard lines and B's post-write warnings are in-loop failures | false; they are after-writing production-review signals (A/B never ran `copy_guard` in loop) | Keep outside agent loop; W6 records them for owner listening review |
| Estimated token/time savings from v0.8.0 are measured facts | false; estimates only (`open_questions.md`, checklist review §4) | W6 deterministic replay records tool-side numbers; full trial after release on another VM |

## 2. Decisions to approve

1. **Quality first, cost second.** v0.8.0 changes only tool interfaces, tool performance, and documentation clarity. Preserve v0.6.0 checkpoint behavior: phrase-first material, diatonic `scale_map`, `design_order`, one worksheet, manual choice, mechanical `plan_assemble`, structural `--gate`, and review/copy checking outside the agent loop. No bank/threshold/gate/export/choice changes without a separate decision and owner evidence.
2. **Choice summary contract (C1).** Make `plan_worksheet.py --summary --brief` print a bounded, structured choice view: top choice rows with the decision fields and short bounded previews, compact IDs for the remaining returned candidates, no `why` prose/score arrays/long previews; full worksheet remains on disk and `worksheet.json` candidate sets/order are unchanged. Hard cap ~24KB (target ≤~20KB for a 44-line poem); trim previews first, never drop candidate IDs or required choice fields. No hidden ranking or automatic choice.
3. **Bank index cache (C2).** Add an optional shared on-disk cache for the parsed bank index and in-process caches for repeated source-key/ref reads, keyed by a fingerprint of the bank/threshold files + loader version; atomic write outside the bank folder, corrupt/stale fallback, `LAHN_BANK_CACHE=0` disable switch. Same candidate set/order and response bytes; no bank writes.
4. **Compile summary (C4).** Accept `--compact`; when `--out` writes `work.abc` (with or without `--manifest`), print a short summary (≤~2KB) with counts/shares/bpm/nominal duration/rest/padding and default-empty `warnings`; no default duration-range alert (protect the no-warning-chase separation; advisory warnings stay under `--review`). Without `--out`, stdout remains pure ABC; `work.abc`/`manifest.json` bytes unchanged.
5. **`fit` contract (C5).** Keep plan/compile validation at strict default + explicit `cycle` only; `trim`/`tile` remain worksheet preview labels requiring explicit steps/template (no silent trimming, no new fit modes). Make assemble/compile errors actionable (line, card id/type, required vs actual length, legal `start_midi` range, required phrase segments, accepted fit options). No validation relaxation.
6. **Simplification without new rules (C3/C6).** Do not add “do not read docs”, a blanket Python/script ban, or a hard agent print limit. Make `SKILL.md` quick path, `bank/README.md` field table (including `unit_type`), `--schema`, and tool summaries sufficient; clarify the existing mechanical-helper boundary with short examples (allowed: format/count/check with bounded output written to file; forbidden: script choosing cards/pitches or generating choices/plan/melisma). Keep detailed docs available.
7. **Defer single-session fixes and goals.** C7 (extra phrase retrieve in A), C8 (B scaffold repeat), C9 (A delivery wording) are out of scope until repeated evidence. Do not turn 44/44 phrase coverage or `full_bank` into a target; copy checking and cross-score variety stay post-write. Keep B's advisory warnings and A's 14/44 copy-guard signal for owner listening, not in-loop fixes.
8. **Evidence before claims.** W6 deterministic replay compares old vs new outputs and records tool-side changes; any session cost claim waits for an owner two-session trial on another VM with the updated checklist. Raw sessions stay out of git.

## 3. Base state

Measured on 2026-12-27 on `main` at `5f8d5a8` (v0.7.0): last release suite reported `tests` 30 OK; `scripts` 106 OK (1 skipped). The working tree carries the owner-discussion docs updates (`docs/قائمة-فحص-الفلسفة.md`, `reports/v060_findings/philosophy_checklist_review.md`, and related index/guide edits); W0 commits them in the baseline.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | `--summary` prints only compact ID arrays without choice fields; `--brief` still returns full-sized rows (50KB in B) | `scripts/plan_worksheet.py:517` `_summary_report`, `:462` `_brief_row`, `:938-944` output selection | A: 25 inspection calls/112,692 chars; B: 50,631-char truncated summary then 51,243-char scan + scripts |
| 2 | Each retrieve/worksheet process reloads and parses the full bank; `card_source_key` rereads ref JSON without cache; worksheet runs 4 retrieves per line | `scripts/retrieve.py:623` `Bank.__init__`, `scripts/retrieve.py:678-695`; `scripts/abclib.py:338` `card_source_key`; `scripts/plan_worksheet.py:682-685` | Worksheet 80.6 s (A) / 75.5 s (B); retrieve extra 66.5 s (A) / 19.45 s (B) |
| 3 | `plan_compile.py` has no `--compact`; writing `--out`/`--manifest` prints nothing useful | `scripts/plan_compile.py:1278-1327` (`--compact` missing; writes files then returns) | A seq45 exit 2, seq46/48/49 extra calls; B seq27 7 chars, seq28 7,961-char manifest read |
| 4 | Assemble/compile reject worksheet `fit:"trim"` with bare length error; MIDI/segment errors lack ranges/required segments; `fit` preview vs plan contract not explicit | `scripts/plan_assemble.py:240` via `PC._parse_line`; `scripts/plan_compile.py:131` `_fit_list`, `:397-398`, `:600-602`; `scripts/plan_worksheet.py:244,311` `fit` preview | A seq39/41 failures, B seq24 failure + edit; extra 9.75 s / 4.94 s and unclear next step |
| 5 | Common field/command answers are scattered across long docs; S0 read 23KB (A) and 48KB (B) of docs | `SKILL.md:18-25`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md` | S0 cost and long-lived context; agent reads full docs instead of a quick reference |
| 6 | `bank/README.md` lacks a complete `cards.jsonl` field table (`unit_type`, phrase fields); worksheet `--schema` `line_keys` omits `phrase`; script boundary wording ambiguous | `bank/README.md`; `scripts/plan_worksheet.py:821`; `SKILL.md:30` | A seq8 `KeyError: 'type'`, A seq33 and B seq23 hesitation; 34/14 inline Python scripts |

**Already works and stays:** v0.6.0 phrase-first plans, `scale_map` diatonic, `design_order` anchors, optional briefs, one worksheet, manual choices, `plan_assemble` mechanical writes, compile/verify default warning-free, `check.py --gate` vs `review.py`, `yue2_export`/`yue2_check`, 177 refs and bank data, thresholds, tool trace, session strip, docs/checkpoint tests, existing examples.

## 4. Workstreams

W0 is baseline and branch. The last one is release and merges the release branch into `main`.

### W0 — Baseline, plan, branch (P0)

**Files:** `docs/archive/PLAN-v0.8.0.md`, `docs/README.md`, `PROGRESS.md` (plus committing the pending owner-discussion docs baseline)
**Change:** Confirm push access; never print/save tokens. From `main` at `5f8d5a8`, commit the pending docs/checklist/review/guide updates as the baseline docs commit; add this plan to the archive index and reset `PROGRESS.md` for v0.8.0; create branch `release/v0.8.0`; commit, tag `pre-v0.8.0`, push. Keep scratch in `/tmp/opencode` and raw sessions out of git.
**Tests:** Baseline suite green (`python3 -m unittest discover -s tests -p 'test_*.py'` and `python3 -m unittest discover -s scripts -p 'test_*.py'`, matching v0.7.0 release result: 30 tests OK; 106 scripts OK, 1 skipped).
**Done when:** baseline docs/plan committed on `main`, branch and `pre-v0.8.0` tag pushed, `PROGRESS.md` current.

### W1 — Bounded, choice-ready worksheet summary (C1, P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `tests/test_skill_docs.py`
**Change:**
- Implement a structured choice summary for `--summary --brief` (combined; keep `--summary` alone and `--brief` alone compatible). Print one compact block per line with header (`meter`, `key`, `scale_map`, `bpm`, `design_order`), line facts (`line`, `section`, `role`, `syllable_count`, `n_notes`, `melisma_positions`, `exact_preference`), and per type (`phrase`, `rhythm`, `contour`, `cadence`) a small shortlist of full choice rows plus compact IDs of the remaining returned candidates so the candidate set is not hidden.
- Choice rows carry only decision fields: common `id`/`tier`/`already_used`; phrase `ref`/`role`/`energy`/`source_key`/`segments` (`segment`, `n_notes`, `n_syllables`, `feasible_for_current_line`)/`feasible_for_line_segments` plus a short melody preview per segment (first ≤6 `(midi, dur_16)` pairs derived from the card without changing `worksheet.json`); rhythm `fit.mode`, `source_len`/`required_len`, `total_note_units_16`, short template preview; contour `fit.mode`, `steps_len`/`required_steps`, `mapped_preview_steps` (or preview) ≤6 steps, `legal_start_range`, `nearest_to_prev`, `end_pitch_range`, `outside_target_scale_estimate`; cadence `covers_notes`, `valid_for_line`, `final_pitch`, `segment_in_range`. Omit `why`, score arrays, `near_prev_starts`, and long previews.
- Bound size: hard cap 24,000 chars (target ≤~20KB for a 44-line poem); when over, shorten previews first, then omit previews, never drop candidate IDs or required choice fields. Keep the full worksheet on disk via `--out`; do not alter `worksheet.json` candidate sets/order/fields or choose/rank anything.
- Update `SCHEMA`/`--help` and SKILL quick path to use `--out worksheet.json --summary --brief`; document that full worksheet is the fallback for details.
**Tests:** candidate set/order and full `worksheet.json` equality before/after on fixtures; `--summary` alone and `--brief` alone unchanged; combined choice summary contains required decision fields and short previews, omits `why`/long arrays; synthetic 44-line report under cap and cap trimming preserves IDs/fields; legacy `--lines`/`--compact` still work; no selection/ranking change.
**Done when:** one worksheet call with `--out ... --summary --brief` is sufficient to choose every line without opening `worksheet.json`, bank, or code; full file and candidate sets unchanged; tests green.

### W2 — Bank and source-key caching with output equality (C2, P1)

**Files:** `scripts/retrieve.py`, `scripts/abclib.py`, `scripts/plan_worksheet.py` (cache integration only if needed), `scripts/test_retrieve.py`, `scripts/test_plan_worksheet.py`, `docs/المكتبي-والاسترجاع.md`, `docs/منهج-التكييف-والبنك.md`
**Change:**
- Add a shared on-disk cache for the parsed `Bank` index (cards/blueprints, type grouping, ref groups, tier counts, pattern cache seed if applicable) under an OS cache dir or `LAHN_CACHE_DIR`, never inside `bank/`; key by a fingerprint of `cards.jsonl`/`cards_c.jsonl`/`blueprints.jsonl`/`thresholds.json` (size + mtime/content hash) plus loader version. Write atomically; ignore stale/corrupt cache and rebuild; `LAHN_BANK_CACHE=0` disables; failures fall back silently to the current loader.
- Add in-process caching for `abclib.card_source_key` ref metadata and any repeated feature/pitch/pattern computations found hot during profiling; keep `Bank` public data and retrieval ranking identical. Profile worksheet/retrieve with and without cache and record findings; do not change query order or `seen`/`used` accumulation.
**Tests:** cache hit/miss and invalidation when a bank or threshold file changes; corrupt cache rebuilds; disabled cache writes/reads nothing; `Bank` counts/ids and retrieval reports (candidate ids/order/fields) identical on fixtures; worksheet full output identical; existing retrieve/worksheet suite green (tests use temp bank dirs, no writes to real bank).
**Done when:** warm-cache retrieve/worksheet outputs are identical to no-cache outputs; measured bank/worksheet times drop on the real bank; tests green.

### W3 — `plan_compile` readable summary and `--compact` (C4, P1)

**Files:** `scripts/plan_compile.py`, `scripts/test_plan_compile.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `tests/test_skill_docs.py`
**Change:**
- Add `--compact` to CLI/schema. When `--out` writes `work.abc` (with or without `--manifest`), print a short summary object/text to stdout (≤~2KB) with `status`, output paths when known, `n_lines`, `full_bank_lines`, `partial_bank_lines`, `free_lines`, `phrase_lines`, `phrase_line_share`, `bpm`, `nominal_duration_s`, `total_ticks_32`, `rest_share_estimate`, `trailing_padding_share`, `warnings` (empty by default; advisory only with `--review`). `--compact` selects compact one-line output; default is readable.
- Do **not** add a default duration-range warning/alert; keep `duration_prior` advisory surfaces unchanged and warnings under `--review` only. When `--out` is absent, stdout remains pure ABC exactly as before and no summary text is mixed in; `--compact` is still accepted. `work.abc` and `manifest.json` bytes remain unchanged.
**Tests:** `--out`/`--manifest` prints summary with expected keys/counts and ≤2KB; `--compact` accepted; `work.abc` and `manifest.json` identical with/without summary/compact; no `--out` stdout parses as unchanged ABC; `--review` summary carries warnings while default is empty; exit codes unchanged; schema/help/docs updated.
**Done when:** one compile call reports what it wrote, and the agent no longer needs to parse a large manifest; files and gates unchanged.

### W4 — `plan_assemble` actionable errors and `fit` contract alignment (C5, P1)

**Files:** `scripts/plan_assemble.py`, `scripts/plan_compile.py`, `scripts/plan_worksheet.py` (help/labels only if needed without candidate changes), `scripts/test_plan_assemble.py`, `scripts/test_plan_compile.py`, `scripts/test_plan_worksheet.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `tests/test_checkpoint_v060.py`
**Change:**
- Document and enforce one contract: plan/compile accept strict default and explicit `cycle`; `trim`/`tile` are worksheet preview labels only and require explicit `steps`/`template` (or another compatible card). Do not add `trim`/`tile` acceptance to compile/assemble.
- Make `plan_assemble` pre-validation and compile errors actionable: include line, card id/type, actual vs required length, legal `start_midi` range (`min_midi`–`max_midi` and requested value), required/used phrase segments and consecutive-line rule, accepted `fit` values, and a concrete correction hint. Use shared helper constants/messages where possible so assemble/compile agree; do not change validation pass/fail outcomes for valid plans.
- Clarify worksheet help/summary/notes that preview fit labels are display-only and what the plan `fit` values mean; keep candidate sets/order unchanged.
**Tests:** out-of-range `start_midi` error shows requested and legal range; wrong `contour.steps` length error shows required vs actual, card id, accepted options; missing phrase segment error lists segments/required lines; `fit:"trim"` rejected with actionable message; valid strict/cycle plans compile and verify identically (`verified_share=1.0`, gate 0); checkpoint tests green; no message-only change alters exit codes.
**Done when:** both observed failure classes give a clear next step without opening code, and validation rules are not weakened.

### W5 — Quick reference, schema, bank fields, and script-boundary wording (C3/C6, P2)

**Files:** `SKILL.md`, `bank/README.md`, `docs/المكتبي-والاسترجاع.md`, `docs/منهج-التكييف-والبنك.md`, `docs/مثال-كامل.md`, `scripts/plan_worksheet.py` (`SCHEMA`), `scripts/plan_assemble.py` (`SCHEMA` if gaps), `scripts/line_helper.py` (help/schema only if gaps), `tests/test_skill_docs.py`
**Change:**
- Make `SKILL.md` quick path self-sufficient for common commands/fields: update worksheet command to `--summary --brief`, compile summary behavior, assemble error hints/fit contract, exact field names (`unit_type` in bank cards), phrase segment/plan fields, and what `full_bank` means. Remove duplicated long explanations from SKILL where the same detail lives in a doc; keep detailed docs intact and linked. No “do not read docs” rule.
- Add a concise `cards.jsonl` field table to `bank/README.md` (at least `id`, `unit_type`, `tier`, `ref`, `features`, `excerpt`, phrase/segment fields) and fix worksheet `SCHEMA.line_keys` to include `phrase` and current plan field names; ensure `--help`/`--schema` for worksheet/assemble/compile expose the exact keys.
- Rewrite the script-boundary bullet in `SKILL.md` as short examples: allowed mechanical helper (format/count/check, small bounded output written to a file when long), forbidden helper that chooses cards/pitches or generates `choices.json`/plan/melisma; point to `plan_assemble.py` for plan writing. No blanket Python ban and no new hard print cap on the agent; bounded outputs come from W1/W3 tools.
**Tests:** docs test asserts `unit_type` and bank field table exist; worksheet schema includes `phrase` and current keys; SKILL names the choice-summary command, compile summary/`--compact`, fit contract, and mechanical-helper examples; stale instructions (old single-line sheet reliance, `--compact` absence) removed; fresh read of SKILL/docs finds no rot/contradiction/confusion.
**Done when:** common field/command/script answers are available in SKILL/bank README/schema without reading a long doc or code; no new mandatory rule/form added.

### W6 — Preservation replay and deterministic validation (P1)

**Files:** `tests/test_checkpoint_v060.py`, new/updated tests as needed, `reports/v080_validation.md` (sanitized; no raw sessions), `CHANGELOG.md` (replay note)
**Change:**
- Replay in `/tmp/opencode` from saved v0.6.0 artifacts inside `reports/v060_handoff_A.zip`/`reports/v060_handoff_B.zip` (or owner-approved copies): run old/new `plan_worksheet --summary --brief` on the saved lines input and verify candidate sets/order and `worksheet.json` equality, measure choice-summary size/time; compile saved plans with new compiler and compare `work.abc`/manifest bytes; run assemble with deliberate bad inputs (trim, MIDI 38, missing segment) to confirm error text; run retrieve/worksheet with cache cold/warm and compare outputs/times.
- Extend preservation tests if gaps found: v0.6.0 checkpoint behavior, compile/verify/gate outputs equal, review separation, no selection/ranking change. Record commands/results and tool-side measurements; do not commit raw session exports, scratch, or generated score artifacts.
**Tests:** deterministic replay exits 0 with equal outputs where required; error cases return expected nonzero codes/messages; cache invalidation tests pass; full tests/scripts suites green.
**Done when:** `reports/v080_validation.md` records before/after equality and measured tool-side effects; no raw sessions committed; findings ready for owner review.

### W7 — Release v0.8.0 (P0)

**Files:** `CHANGELOG.md`, `PROGRESS.md`, `docs/DECISIONS.md`, `docs/README.md`, `README.md`, `SKILL.md` (frontmatter version), `docs/archive/PLAN-v0.8.0.md`
**Change:** Read every changed doc and `SKILL.md` top to bottom as a fresh reader; fix rot/contradiction/confusion. Add changelog entry, decision rows from §9, plan status `released`, docs README current version/archive entry, root README status, SKILL frontmatter `version: "0.8.0"`. Run full suite. Tag `v0.8.0`, merge `release/v0.8.0` into `main` fast-forward, push `main` and tag, verify both point at the release commit.
**Tests:** all tests/scripts suites green on release commit; replay evidence recorded; no raw sessions or scratch committed.
**Done when:** release merged and pushed, `main` and `v0.8.0` point at release commit, `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.8.0`, target branch `main`, baseline tag `pre-v0.8.0`, release tag `v0.8.0`.
- **Start:** check push access; never print or save tokens. Start from `main` at `5f8d5a8`; commit pending docs/checklist/review work + plan + progress as baseline; create branch `release/v0.8.0`; tag `pre-v0.8.0`; push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/v0.8.0` into `main` (fast-forward when possible), push `main` and tag, verify both point at release commit. Owner always trials from `main`.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save `git bundle create <path> --all`.
- **Generated output:** do not commit raw sessions, scratch, cache files, or generated score artifacts; keep `reports/v060_findings/` and `reports/v080_validation.md` tracked as sanitized documentation.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.8.0` |
| C1 choice interface and speed | W1–W2 | none |
| C2 tool feedback and contracts | W3–W4 | none |
| C3 docs and validation | W5–W6 | none |
| Release | W7 | `v0.8.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 bounded choice summary | W0 |
| 3 | W2 bank/source cache | W0 |
| 4 | W3 compile summary/`--compact` | W1–W2 |
| 5 | W4 assemble errors/fit contract | W1–W3 |
| 6 | W5 quick reference/schema/bank fields | W1–W4 |
| 7 | W6 preservation replay and validation | W1–W5 |
| 8 | W7 release | W6 |

## 7. Out of scope

- **C7–C9 single-session candidates.** No new retrieve batching rule, scaffold warning, or delivery template without repeated evidence.
- **Musical workflow, bank, thresholds, gates, export contract, manual choice, `scale_map`, `design_order`, `plan_assemble` mechanics.** Unchanged from v0.6.0.
- **Automatic selector, `trim`/`tile` plan modes, melisma generator, copy guard/variety inside the agent loop, warning chasing, `full_bank`/44-line coverage target.** Rejected by the philosophy/checklist review.
- **New agent prohibitions or forms.** No “do not read docs”, blanket Python ban, or agent-side hard print cap; fix material/tools/docs instead.
- **Full new agent trial on this machine or raw session collection.** A post-release owner trial on another VM can measure session tokens/time with the updated checklist; raw sessions stay out of git.
- **Musical quality judgment or blind listening.** Owner ears only; A's 14/44 copy-guard signal and B's post-write warnings stay for human/production review.
- **Speed guarantees across machines.** C2 is a tool-side improvement measured on the same machine; hardware/model differences remain.

## 8. Definition of done

- [ ] W1: `plan_worksheet.py --out ... --summary --brief` yields a bounded choice summary sufficient to choose without opening the full worksheet/bank/code; `worksheet.json` candidate sets/order unchanged.
- [ ] W2: bank/source-key cache returns identical outputs on hit/miss/invalidation, with measured lower worksheet/retrieve time.
- [ ] W3: `plan_compile.py` accepts `--compact`, prints a short summary when writing files, leaves `work.abc`/`manifest.json` unchanged, and keeps stdout pure ABC without `--out`.
- [ ] W4: `plan_assemble`/`plan_compile` error cases show actionable line/range/length/segment/fit details; strict/cycle validation unchanged; checkpoint tests green.
- [ ] W5: SKILL/bank README/schema answer common field/command/script-boundary questions; no new prohibition/form; docs tests green.
- [ ] W6: deterministic replay recorded in `reports/v080_validation.md`; output equality and error cases verified; no raw sessions committed.
- [ ] Full tests/scripts suites are green and changed docs are reread; version, changelog, decisions, README, plan archive updated.
- [ ] `release/v0.8.0` merged into `main` and pushed; `main` and `v0.8.0` tag point at release commit; `PROGRESS.md` current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-27 | v0.8.0 is quality-first cost reduction: change only tool interfaces, tool speed, and documentation clarity; preserve v0.6.0 workflow/checkpoint, bank, thresholds, gates, export, and manual choice. | proposed |
| 2026-12-27 | Add a bounded structured `--summary --brief` worksheet choice view; full worksheet and candidate sets/order unchanged; no hidden ranking or automatic choice. | proposed |
| 2026-12-27 | Cache the parsed bank index and source-key metadata by file fingerprint with atomic fallback and opt-out; outputs must remain identical. | proposed |
| 2026-12-27 | `plan_compile` accepts `--compact` and prints a short summary when writing files; stdout ABC remains pure without `--out`; default warnings stay empty. | proposed |
| 2026-12-27 | Keep plan/compile `fit` at strict/cycle only; `trim`/`tile` remain worksheet preview labels; improve assemble/compile error messages without relaxing validation. | proposed |
| 2026-12-27 | Clarify script boundary/bank fields/schema and shorten SKILL quick path without adding “do not read docs”, blanket script ban, or agent print cap. | proposed |
| 2026-12-27 | Defer C7–C9 single-session candidates; keep copy checking, cross-score variety, and advisory warnings outside the agent loop; do not make `full_bank`/44 coverage a target. | proposed |
| 2026-12-27 | Validate with deterministic replay and preservation tests; do not claim session token/time savings until an owner trial on another VM with the updated checklist. | proposed |
