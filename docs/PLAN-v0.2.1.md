# Implementation Plan — v0.2.1: make the middle layer fast, deliberate, and locally repairable

**Date:** 2026-12-25
**Status:** approved
**Base:** `main` at `1834f61`; version 0.2.0
**Source:** owner review of v0.2.0 and `local_workspace/v020_LLM_FEEDBACK.md`, checked against the code and the previous `v011_LLM_FEEDBACK.md`
**One sentence:** Add a one-load planning worksheet and truthful adaptation, diagnostics, and provenance between the librarian and the compiler, so the bank-based path is fast and musical without changing any gate or letting a tool choose the melody.

## 0. In plain words

The v0.2.0 plan fixed provenance and added a mechanical compiler, but the hard middle step stayed on the agent: turning 44 lyric lines into compatible rhythm/contour/cadence choices with register and melisma lengths that all fit. The librarian returns bar-level rhythm templates and contours whose note counts do not match a line's note count; the compiler then requires exact lengths or forces `fit: "cycle"`. The agent therefore searched for compatible candidates, wrote ad-hoc analysis and optimization scripts, bulk-cycled every line, and rewrote almost the score to clear one warning.

This release does not go back to v0.1.1 and does not add an automatic composer. It puts a deterministic helper between the librarian and the compiler: build a compact worksheet of compatible options and numeric trade-offs, load the bank once per batch, let the agent record explicit adaptations with truthful provenance, make checker diagnostics point to the contributing lines, and keep repair local. The agent still chooses every musical card and pitch; the owner's ears remain the final judge.

## 1. Source review

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| All 44 lines ended with `fit: "cycle"`; the compiler's exact-length rule and the librarian's returned lengths conflict. | true (verified: rhythm templates are bar-level, and a `line` query for 11 syllables returned contours of 19 and 15 notes) | Add a read-only worksheet that shows actual length fit and legal starts; allow explicit adapted durations/steps beside the source card; record the real fit effect. Do not silently stretch. |
| `retrieve.py` reloads the 49 MB bank on every CLI call; iterative candidate expansion made the session slow. | true (verified: `Bank` is built per CLI run at `retrieve.py:1840`; measured here 0.70 s warm per query, agent reported 3.50 s) | Add one-load `--needs-file` batch and an opt-in planner-pool size; worksheet loads the bank once for all lines; document the in-process API. |
| The compiler requires absolute `contour.start_midi` and gives no register/arc help. | true (`plan_compile.py:286-289`) | Worksheet computes legal start ranges inside 40–96, starts near the previous line end, and the resulting end pitch for each contour; the agent still chooses. |
| Provenance is binary `bank/free`, so a line with bank rhythm/cadence and explicit contour is reported as full bank. | true (`plan_compile.py:356`; verified against lines 32/42 case in the review) | Report `full_bank`, `partial_bank`, `free` with per-component sources; update the verifier and tests. |
| `fit: "cycle"` records the requested mode but not whether it changed the template length. | true (manifest stores only `rhythm_fit`/`contour_fit`) | Record `source_len`, `target_len`, and the actual effect for every fit and explicit adaptation. |
| Top-level motif provenance was hand-written and became stale after repair. | true (report; compiler accepts free-text score provenance) | Support structured `motif_returns`; generate the motif provenance line from compiled facts; mark manual score notes as unverified. |
| `check.py --by-line` does not show leaps; the leap warning is global and truncated. | true (`check.py:477`, `check.py:819-823`) | Add per-line leap counts, boundary vs intra-line counts, grouped warning locations, and blocking/advisory labels without changing thresholds. |
| "Acceptable to deliver with an explained warning"; warnings are advisory, not targets. | half | Keep warnings visible and keep the existing warning-as-signal rule. Local cause-based repair stays the rule; an explained remaining warning is allowed only after local inspection, never as a shortcut. Remove the global rewrite incentive. |
| Do not make a warning-minimizing autonomous planner. | true as stated; a read-only worksheet is different | Worksheet presents options and trade-offs only; it has no beauty/warning cost function, chooses nothing, and writes no plan. |
| The agent built an ad hoc `/tmp` metadata pipeline that failed serialization and rebuilt it. | true (agent report, agent-side mistake amplified by missing scaffold) | Add a plan scaffold from the poem's lines/sections and atomic file writes. |
| One 7/10 rating proves v0.2.0 is musically worse than v0.1.1. | out of scope / uncertain (different session, key, tempo, and no controlled A/B) | Do not code a causal quality claim. Record before/after speed metrics; a small owner listening A/B is the quality gate using the existing kit. |

## 2. Decisions to approve

1. **The middle layer is a read-only worksheet, not a composer.** It loads the bank once for all lines and presents compatible cards, length effects, legal registers, and cadence outcomes. It never picks a card, pitch, or melisma position, and never ranks by warning counts. **Agent keeps every musical choice.**
2. **Explicit adaptation replaces forced cycling.** A plan line may keep its source `rhythm.card` or `contour.card` while supplying an explicit adapted `template`/`durs_16` or `steps`; the compiler records the card as source and the adaptation as actual work. Strict length remains the default when no explicit list is given; `fit: "cycle"` remains accepted for compatibility but is recorded with its real effect and is no longer the documented default.
3. **Provenance is granular and truthful.** Per-line source becomes `full_bank` (every present melodic component traces to a bank card, including recorded explicit adaptations), `partial_bank` (at least one component is explicit without a source card), or `free` (no card components/free line), with per-component sources (`bank`, `bank_adapted`, `explicit`, `none`); summary counts all three; fit effects are recorded. Structured `motif_returns` generate the motif provenance from compiled facts; manual score-level text is marked unverified in the verifier.
4. **Retrieval is batched and cached per call, not per query.** `retrieve.py --needs-file` processes many needs in one process/bank load, keeps the default 3–5 result policy, and offers a separate opt-in planner pool up to a small cap for compatibility searches. No full-bank dump into context.
5. **Diagnostics guide local repair; thresholds do not move.** The checker reports per-line/boundary/intra-line contributions and labels advisory warnings distinctly from blocking errors. Repair guidance and retrieval target only affected lines; no global rewrite to clear a global metric. No automatic note edits and no warning suppression.
6. **Mechanical scaffolding and atomic writes remove bookkeeping failures.** A scaffold creates the plan skeleton from the poem lines/sections; generated outputs are written atomically and checkpointed plan versions are recommended.
7. **Keep all existing guards, tools, and the human listening gate.** Phrase cap 1–3, 12-event copy guard, hard structural gates, warning thresholds, three-attempt local repair, deterministic export, `verify_provenance`, `line_helper`, and the manual path all stay. Release as v0.2.1 with changelog, decision rows, archived plan, and tag.

## 3. Base state

Measured on 2026-12-25: `python3 scripts/test_check.py`, `python3 scripts/test_retrieve.py`, `python3 scripts/test_phase4b.py`, `python3 scripts/test_yue2.py`, `python3 scripts/test_line_helper.py`, `python3 scripts/test_plan_compile.py`, `python3 scripts/test_verify_provenance.py`, `python3 tests/test_install.py`, and `python3 tests/test_skill_docs.py` all pass. Results: check PASS, retrieve 52/52 + 17/17 CLI, phase4b 108/108, yue2 52/52, line_helper 7/7, plan_compile 5/5, verify_provenance 4/4, install 9/9, docs 4/4. `thresholds.json` is clean and unchanged.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Rhythm templates are bar-level, but `plan_compile.py` applies them as the whole line's duration list with strict length matching. | `scripts/plan_compile.py:126-138, 268-304` | Exact fits are accidental; the agent falls back to `fit: "cycle"` for long lines and melismas. |
| 2 | A `line` request returns contour cards without matching the line's needed note count; the scorer uses syllable-length proximity, not required steps. | `scripts/retrieve.py` contour scorer (around lines 900–930); sample 11 syllables returned 19- and 15-note contours | Strict compilation fails; the agent has to expand and manually filter candidates. |
| 3 | No helper computes line compatibility or register ranges; the compiler only requires absolute `start_midi`. | `scripts/plan_compile.py:286-289`; no worksheet script exists | The agent eyeballs 44 coupled pitch/length/melisma decisions and writes custom sweeps/DP scripts. |
| 4 | Every retrieval CLI call builds a new `Bank` from the 49 MB bank. | `scripts/retrieve.py:594, 1840` | Many multi-candidate iteration calls pay repeated load cost (0.70 s warm here, agent reported 3.50 s). |
| 5 | No explicit adapted-list path beside a card; forced `cycle` changes are not described. | `scripts/plan_compile.py:271-283, 291-305`; manifest transform fields | The exact musical edit is hidden, and provenance cannot distinguish exact match from truncation/repetition. |
| 6 | Provenance collapses partial bank lines to `bank`, and fit effects are missing. | `scripts/plan_compile.py:356, 501-512`; `scripts/verify_provenance.py:104-112` | Aggregate "44/44 bank-backed" overstates explicit components; training data can carry imprecise provenance. |
| 7 | Top-level motif provenance is free text and can become stale after a repair. | `scripts/plan_compile.py:420-433, 472-473` | A false cadence-difference claim can pass all checks. |
| 8 | `--by-line` lacks leap counts and boundary/intra-line split; warning details truncate positions. | `scripts/check.py:477, 814-872` | The agent writes custom analysis to find affected lines, then may rewrite the whole plan. |
| 9 | No plan scaffold or atomic write path for iterative plan files. | no scaffold; `plan_compile.py:537-543` and `verify_provenance.py:138-139` write directly | Ad hoc metadata and a failed save cost turns and force rebuilding. |

**Already works and stays:** structural ABC checks and exit codes, native key tracking/agreement with authoring checks, whitespace-safe line tokenization, `--brief` and full librarian payloads, mechanical-only `plan_compile.py`, deterministic `verify_provenance.py` recompile check, `line_helper.py`, range gate 40–96, long-copy guard ≥12 events, nuance/maqam soft note, phrase cap 1–3, warning thresholds and warning-as-signal wording, three-attempt local repair, strict YuE2 export/validation with sidecar line groups, and the rule that passing checks does not prove beauty.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release.

### W0 — Baseline and branch (P0)

**Files:** none new; `PROGRESS.md` updated here
**Change:** Confirm push access without printing tokens. Create branch `release/v0.2.1`, tag `pre-v0.2.1`, push both. Set `PROGRESS.md` for v0.2.1 with `Next: W1`.
**Tests:** Run the nine commands in §3; all green.
**Done when:** `release/v0.2.1` and `pre-v0.2.1` are pushed and `PROGRESS.md` says `Next: W1`.

### W1 — One-load retrieval batch and opt-in planner pool (P0)

**Files:** `scripts/retrieve.py`; `scripts/test_retrieve.py`; `docs/المكتبي-والاسترجاع.md`; `SKILL.md`
**Change:** Add `--needs-file FILE` (JSON array or JSONL of need objects) that loads thresholds and `Bank` once per process, runs all needs deterministically in order with the existing `seen`/`used` accumulation rules (plus an `--independent` switch to keep needs isolated), prints compact brief rows to stdout when `--brief` is set, and writes full responses to `--out`. Add an opt-in `--pool-top N` (6–12) allowed only with `--brief`, separate from the default 3–5 policy, so a compatibility search does not need many round trips; cap/reject out-of-range values with exit 2. Keep `--need`, `--need-file`, `--out`, `batch`, and existing defaults unchanged. Document the one-load path and a short in-process snippet for custom loops. Add CLI tests for needs-file JSON/JSONL, one bank construction (instrumented in-process), brief/full output separation, pool cap and rejection, `--out` matching, independent vs accumulated seen, and missing/empty/invalid needs; all existing 52+17 tests stay green.
**Tests:** A multi-need file runs in one process/bank load; output preserves order and IDs; default candidate counts remain 3–5; --pool-top 6–12 works only with --brief; no full bank payload prints in brief mode.
**Done when:** Routine planning retrieval needs one bank load instead of one per query, with compact output and unchanged default retrieval semantics.

### W2 — Read-only line compatibility worksheet (P0)

**Files:** new `scripts/plan_worksheet.py`; new `scripts/test_plan_worksheet.py`; `docs/المكتبي-والاسترجاع.md`; `docs/منهج-التكييف-والبنك.md`; `SKILL.md`
**Change:** Add `plan_worksheet.py --input needs.json [--bank ...] [--thresholds ...] [--out worksheet.json] [--compact] [--top 3-5]`. Input is a plan-like header (`meter`, `key`, `bpm`, optional `min_midi`/`max_midi`, `used`) and `lines` with `line`, `section`, `lyrics`, `role`, `energy`, optional `prev_end_midi`, optional `melisma.positions` or `melisma_count`, and `top`. The tool loads the bank once, reuses the same syllable/melisma token logic as the compiler, and for each line prints a compact worksheet: syllable and required note counts; rhythm candidates with card ID, bar template, source length, required length, and exact/trim/tile effect preview (preview only, never auto-applied); contour candidates with steps length, required steps, fit effect, legal `start_midi` range inside 40–96, starts near `prev_end_midi` when given, and resulting end pitch for those starts; cadence candidates with resulting final pitch/segment for the contour end or an explicit override target; and `already_used` flags. The worksheet never selects a card/pitch/melisma position, never ranks by warning counts or a beauty score, and writes no plan except `--out` report data. Keep output token-small (no full `features`, long `why`, or full adaptation handles; reuse `--brief` row style). Document the worksheet as the primary line-option path before `plan_compile.py`.
**Tests:** Exact-length candidates sort ahead of nearest; a line with melisma raises required notes consistently with the compiler; legal start ranges never produce out-of-range pitches; near-previous starts are shown only when present and legal; used cards are flagged; no card/pitch choice fields or plan file are produced; output is deterministic; input is not modified; `--out` matches stdout; CLI exits 0/1/2 for good/bad input/unreadable bank.
**Done when:** An agent can get compatible options and numeric trade-offs for all 44 lines in one bank load without writing analysis code, and still chooses every musical value itself.

### W3 — Explicit adaptation, fit effects, and granular provenance (P0)

**Files:** `scripts/plan_compile.py`; `scripts/verify_provenance.py`; `scripts/test_plan_compile.py`; `scripts/test_verify_provenance.py`; `docs/منهج-التكييف-والبنك.md`; `SKILL.md`
**Change:** In `plan_compile.py`, let a bank-backed line provide explicit adapted `rhythm.template`/`durs_16` alongside `rhythm.card`, and explicit adapted `contour.steps` alongside `contour.card`; treat these as manual adaptation of the named source card, not as a different free line. Keep strict length as the default when no explicit list exists; keep `fit: "cycle"` accepted but record the actual effect for both rhythm and contour: `source_len`, `target_len`, whether changed, added/removed counts, and mode (`exact`/`cycle`/`manual`). Replace binary line `source` with `full_bank`, `partial_bank`, or `free`: `full_bank` when every present melodic component traces to a bank card (including recorded explicit adaptations), `partial_bank` when at least one component is explicit without a source card, and `free` when no card component/free line. Store per-component sources (`bank`, `bank_adapted`, `explicit`, `none`) for rhythm/contour/cadence and list explicit components; summary reports all three counts and shares. Bump manifest format to a new version if needed and update verifier/docs/tests. Add optional header `motif_returns: [{lines: [32, 42], ...}]`; the compiler generates the motif-return provenance line from actual compiled facts (start/end, cadence card/final pitch, rhythm card) instead of trusting hand-written claims; manual score-level provenance strings remain allowed but are reported as `manual_provenance_unverified` in verify output. Update `verify_provenance.py` to report granular counts and fit effects and keep exit 0/1/2 semantics.
**Tests:** Card + explicit adapted template/steps compiles as `full_bank` with component `bank_adapted` and source card retained; bank rhythm + bank cadence + explicit contour without a contour card reports `partial_bank`; explicit rhythm/contour without any card reports `partial_bank` or `free` per the rule; free line reports `free`; cycle that changes length records the effect while an exact match records `exact`; motif_returns text updates automatically when a line changes and cannot become stale; verifier flags edited files and reports manual provenance as unverified; deterministic compile and strict default mismatch errors remain.
**Done when:** A compiled plan states exactly which components came from bank cards and what was changed, with no silent implicit cycling or overstated aggregate provenance.

### W4 — Actionable checker diagnostics and local-repair workflow (P0)

**Files:** `scripts/check.py`; `scripts/test_check.py`; `scripts/retrieve.py`; `scripts/test_retrieve.py`; `docs/الفاحص-والعتبات.md`; `docs/منهج-التكييف-والبنك.md`; `SKILL.md`
**Change:** Extend `_by_line_report` with leap counts per line: total, intra-line, and boundary outgoing to the next line; include `leap_gt4_high` (and any other global warning with positions) in per-line warning codes when the warning applies. For leap and other global warnings, add grouped details by line and transition type (line start, internal, cadence, line boundary), affected-line count, and a concise top-lines list, computed from all positions before truncation. Add explicit `severity: "advisory"` on warnings and a report summary separating `blocking_errors` from `advisory_warnings` without changing status, exit codes, warning codes, metric names, or thresholds. Keep raw position lists available but compact. Update repair documentation/retrieval context so the agent sends one local repair need per affected line (batchable via W1's `--needs-file`), replaces only those lines, and records the local reason; no global metric rewrite. Add tests with synthetic intra-line and line-boundary leaps (including a case where the raw list is truncated) asserting per-line counts, grouping, severity, and unchanged threshold/exit behavior; existing check/retrieve tests stay green.
**Tests:** `--by-line` reports boundary vs intra-line leaps and contributing lines; grouped warning detail matches hand counts; blocked vs advisory output is unambiguous; thresholds.json diff is empty; repair response targets local locations.
**Done when:** From the first checker output alone an agent can name the contributing lines and transition types without writing custom analysis, and repair stays local.

### W5 — Plan scaffold, checkpoint guidance, and atomic writes (P1)

**Files:** new `scripts/plan_scaffold.py`; new `scripts/test_plan_scaffold.py`; `scripts/abclib.py`; `scripts/plan_compile.py`; `scripts/verify_provenance.py`; `scripts/plan_worksheet.py`; `scripts/retrieve.py`; `SKILL.md`; `docs/منهج-التكييف-والبنك.md`
**Change:** Add `plan_scaffold.py --source poem.txt --meter M --key K --bpm N [--title T] [--min-midi] [--max-midi] --out plan.json`. It parses the song text/prompt format: skips the style-prompt line and `Lyrics:`/`---`, reads bracketed English section tags as section names mapped to roles, preserves every Arabic lyric line verbatim in order including duplicates, syllabifies via the shared tokenizer to verify non-empty lines, and writes a schema-shaped plan skeleton with `line`, `section`, `role`, `lyrics`, empty `rhythm`/`contour`/`melisma` placeholders, and header fields. Add `abclib.atomic_write_text(path, text)` (temp file in same directory + `os.replace`) and use it for plan/worksheet/verify/retrieve `--out` writes so a failed write never leaves a partial file; document checkpointed plan versions (`plan.v1.json`, `plan.v2.json`) instead of ad hoc `/tmp` metadata. Scaffold does not choose cards, pitches, or melisma positions.
**Tests:** Scaffold on the 44-line sample yields all 44 lines in order with repeated lines preserved and correct section/role mapping; style prompt and separators are ignored; bad/missing input exits cleanly; skeleton fields validate as JSON and missing card/pitch placeholders produce clear compiler errors; atomic writer preserves an existing target if replace fails and leaves no temp file; CLI exit codes 0/1/2.
**Done when:** A first-time agent can create the valid 44-line plan skeleton from the poem without hand-writing schema/lyrics/sections, and a failed write cannot lose a saved plan.

### W6 — Skill fast path, docs, and install integration (P1)

**Files:** `SKILL.md`; `docs/المكتبي-والاسترجاع.md`; `docs/منهج-التكييف-والبنك.md`; `docs/الفاحص-والعتبات.md`; `README.md`; `install.sh`; `tests/test_install.py`; `tests/test_skill_docs.py`
**Change:** Update `SKILL.md` as one clear instruction set: put a short executable fast path near the top (scaffold → one-load retrieval/worksheet → record choices → compile → verify → check → export), keep the full methodology below, and add a short common-failure box (do not call retrieval CLI in a loop; do not bulk-set `fit: "cycle"` without checking each mismatch; do not optimize advisory warnings or rewrite unrelated lines; checkpoint before long work). Document explicit adapted lists, granular provenance, `motif_returns`, worksheet and scaffold commands, and the one-load retrieval path. Update the check/repair section with blocking vs advisory and per-line local repair, and replace the unverifiable "does it feel copied?" self-review with concrete reported checks (climax mean pitch vs other sections, motif interval/register differences, repeated phrase openings, section register contrast) plus the statement that aesthetic quality waits for owner listening. Add `plan_worksheet.py` and `plan_scaffold.py` to the `install.sh` allowlist; update install and docs tests; update README file table/status and sync the three docs.
**Tests:** `test_install.py` copies/runs the new scripts from a temp project; `test_skill_docs.py` checks new terms and no old contradictory wording; existing tests stay green; reread every changed doc top to bottom and remove rot, contradiction, and confusion.
**Done when:** The installed skill exposes the full fast path, docs match the tools, and `SKILL.md` reads as one clear instruction set.

### W7 — Release v0.2.1 (P0)

**Files:** `README.md`; `CHANGELOG.md`; `docs/DECISIONS.md`; `PROGRESS.md`; `docs/PLAN-v0.2.1.md` → `docs/archive/PLAN-v0.2.1.md`; affected docs
**Change:** Reread every changed doc top to bottom as a fresh reader; fix rot/contradictions. Update README status and changelog. Add §9 decision rows to `docs/DECISIONS.md`. Record a mechanical before/after benchmark on a fixed 44-line needs run (wall-clock, bank loads, tool-call/rough output size); do not claim musical improvement without owner listening A/B (use the existing A/B kit). Update `PROGRESS.md` to done, move plan to `docs/archive/`, run full suite, verify installed skill from a temp project, tag `v0.2.1`, push commits and tags. Do not force-push.
**Tests:** Full suite: `test_check.py`, `test_retrieve.py`, `test_phase4b.py`, `test_yue2.py`, `test_line_helper.py`, `test_plan_compile.py`, `test_verify_provenance.py`, `test_plan_worksheet.py`, `test_plan_scaffold.py`, `tests/test_install.py`, `tests/test_skill_docs.py`. All green. Confirm `thresholds.json` diff is empty and no warning code was removed/weakened.
**Done when:** `v0.2.1` tag is pushed, changelog and decision rows exist, plan is archived, README/doc links are valid, `PROGRESS.md` is current, and the benchmark is recorded.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.2.1`, baseline tag `pre-v0.2.1`, release tag `v0.2.1`.
- **Start:** check push access; never print or save tokens. Commit the plan/decision docs as `plan: v0.2.1 ...`, branch from there, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit generated files, except the tracked report files `check_test_report.json`, `retrieve_test_report.json`, and `phase4b_test_report.json` when the suite intentionally changes them; test temp dirs stay under `/tmp/opencode`.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.2.1` |
| C1 speed and options | W1–W2 | none |
| C2 truthful compiler and repair | W3–W4 | none |
| C3 friction and docs | W5–W6 | none |
| C4 release | W7 | `v0.2.1` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 one-load retrieval batch and pool | W0 |
| 3 | W2 read-only line compatibility worksheet | W1 (uses one-load retrieval API) |
| 4 | W3 explicit adaptation, fit effects, and granular provenance | W2 (worksheet previews match compiler) |
| 5 | W4 checker diagnostics and local-repair workflow | W0 (independent of W2/W3, can run in parallel if needed) |
| 6 | W5 plan scaffold, atomic writes, checkpoint guidance | W3 (atomic writing paths) |
| 7 | W6 skill fast path, docs, install integration | W1–W5 |
| 8 | W7 release | W1–W6 |

## 7. Out of scope

- **Automatic melody/card/contour/melisma choice or a warning-minimizing planner/cost function.** The worksheet is read-only; the agent chooses and the owner's ears arbitrate. Revisit only after an external quality baseline exists, and never as a warning-minimizing default.
- **Relaxing hard gates, warning thresholds, the 12-event copy guard, the phrase cap 1–3, or the three-attempt repair limit.** Kept unchanged; any threshold change is a separate owner decision with listening evidence.
- **Automatic note edits or warning hiding to make a score pass.** Warnings remain visible; diagnostics only explain them.
- **New beauty/stress/syllable-weight quality metrics.** Could become new targets to game; needs corpus and listening evidence.
- **Bank expansion or re-indexing into line-level templates.** The worksheet works with existing bar/contour/cadence cards and explicit adaptations; changing the bank is separate.
- **Full-bank dump into agent context.** Keep the librarian policy and compact rows; pool size stays small and opt-in.
- **A/B kit redesign or instrumental layer.** Existing A/B kit remains the human quality gate; instrumental work is separate.
- **Going back to v0.1.1's hand-authored generator path.** Keep the manual/line_helper path available, but fix the supported plan path instead.

## 8. Definition of done

- [ ] W1: `retrieve.py --needs-file` runs multiple needs in one bank load with compact output; opt-in `--pool-top` is bounded; defaults unchanged.
- [ ] W2: `plan_worksheet.py` returns read-only compatible options, real length effects, legal start ranges, and cadence outcomes for all lines in one load; no choice made.
- [ ] W3: compiler supports explicit adaptation beside source cards (full_bank with bank_adapted), reports `full_bank`/`partial_bank`/`free` with per-component sources, records true fit effects, and generates truthful `motif_returns` provenance; verifier matches.
- [ ] W4: checker reports per-line/boundary/intra-line diagnostics with blocking/advisory labels; no threshold or warning removed; local repair path documented.
- [ ] W5: scaffold builds the 44-line skeleton from the poem; atomic writes prevent partial outputs; checkpoint guidance is documented.
- [ ] W6: installed skill includes the new scripts; SKILL.md has the short fast path and concrete self-checks; changed docs reread.
- [ ] W7: full suite green; `thresholds.json` diff empty; speed benchmark recorded; version/changelog/decisions/progress updated; plan archived; tag pushed.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-25 | Add one-load `retrieve.py --needs-file` and opt-in bounded `--pool-top`; keep default 3–5 policy and never dump the bank. | accepted by owner |
| 2026-12-25 | Add a read-only line compatibility worksheet; it presents options/trade-offs and chooses nothing, with no warning-derived score. | accepted by owner |
| 2026-12-25 | Allow explicit adapted templates/steps beside source cards; keep strict default and record actual fit effects; stop treating bulk `cycle` as the default path. | accepted by owner |
| 2026-12-25 | Report `full_bank`/`partial_bank`/`free` per line and `bank`/`bank_adapted`/`explicit`/`none` per component, with structured `motif_returns` provenance and unverified manual notes. | accepted by owner |
| 2026-12-25 | Add per-line/boundary/intra-line checker diagnostics and blocking/advisory labels; keep thresholds, warnings, and local repair limits unchanged. | accepted by owner |
| 2026-12-25 | Add plan scaffold and atomic writes; keep manual plan path and all existing tools working. | accepted by owner |
| 2026-12-25 | Keep autonomous planner, threshold changes, warning hiding, phrase-cap changes, and new beauty metrics out of scope for v0.2.1. | accepted by owner |
