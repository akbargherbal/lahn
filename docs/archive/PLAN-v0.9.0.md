# Implementation Plan — v0.9.0: phrase reuse, opt-in line joining, cadence scale mapping, and a useful local trace

**Date:** 2026-12-28
**Status:** approved
**Base:** `main` at `3191a03`; version 0.8.0
**Source:** `reports/v080_findings/final_report.md`, `reports/v080_findings/v090_candidates.md`, `reports/v080_findings/verdicts.json`, and the owner's v0.9.0 housekeeping request about `.lahn/tool_trace.*` (2026-12-28)
**One sentence:** Fix the two confirmed structural causes of weak v0.8.0 scores (phrase cards cannot return; every line is forced into a closed bar), fix the cadence scale bug, clarify that motif/return fields document rather than create notes, and make the local `.lahn` trace answer quickly where a session spent time, failed, or skipped a tool — with no new musical rules and no change to the v0.6.0 checkpoint.

## 0. In plain words

The two v0.8.0 sessions were investigated in isolation (groups A and B). Two defects were confirmed in both sessions: the compiler forbids reusing a phrase card anywhere in a score, so a refrain cannot really return; and the compiler pads every line to a full bar, leaving dead tails at line ends (16 of 16 orphan tails per session). The investigation also confirmed that motif/return fields are documentation only, found a real cadence scale bug in one session (C natural in D major), and showed that forcing line closure is a mechanical cause, not an agent mistake.

This release does five things:
- Allows a phrase card to be used again as a complete unit (all segments in order, consecutive lines), with no obligation to repeat anything.
- Adds an opt-in plan option `join_lines` that lets a line continue inside a bar instead of always padding to a full bar. The default stays exactly as today.
- Clarifies in the skill text that `motif_returns`/`provenance` record facts after choosing and do not generate notes; a real return needs a reused phrase or chosen notes that repeat the motif.
- Makes cadence steps go through the same diatonic scale mapping used by contours/phrases, or refuse loudly when they cannot be mapped; `chromatic` remains the explicit raw-semitone opt-out.
- Improves the local `.lahn` trace so a quick read of one session shows tool counts, timings, failures with a short reason, option flags (`--review`, `--gate`, `--schema`), and which core scripts were never called — still automatic, local, and zero-token for the agent.

What this release does **not** do: change thresholds, gates, bank data, export contract, manual choice, or the v0.6.0 checkpoint; require a refrain or motif; add a return-counting check; turn critique numbers (8 bars, note names) into rules; remove the literal-return/H4 wording; add rules for H6/H7/H9; add `Ins` melody; or claim session token/time savings before a new owner trial.

## 1. Source review

| Claim | Verdict | What this plan does |
|---|---|---|
| H1: a phrase card cannot be used twice, so a refrain cannot reuse the primary unit | **true, confirmed in both sessions (`both`)**: `plan_compile.py:982-1011` groups all uses of a card across the plan and requires each segment once; A hit `plan_assemble.py exit 1` (seq 28) and said "cannot reuse phrase card" (seq 29); B chose 16 unique cards / 0 reused | W1 replaces global one-use validation with per-use complete ordered runs; no obligation to reuse |
| H5: every line is closed into full bars, creating dead tails | **true, confirmed/cause in both (`both`)**: `line_helper._render_items` pads partial bars (`line_helper.py:160-163`), `plan_compile.py:973` calls it per line; 16/16 orphan bars at line ends in both sessions, 0 mid-line, 0 cross-line ties | W2 adds opt-in `join_lines` to keep an open bar across lines; default output byte-identical |
| H2: song-level motif/return/provenance decisions are recorded but do not create notes or bind a line to a previous melody | **true, confirmed in both (`both`)**: A discovered empty `motif_card` and false `motif_returns` after compile (seq 48/50); B said `"The plan plan.motif_card is metadata"` (seq 33); no field binds line notes to line notes | W3 clarifies the text only; no new field/gate; a real return needs W1 reuse or chosen notes |
| A-M1: cadence steps bypass the scale map and can emit out-of-scale notes | **true (code + observed in A only)**: `plan_compile.py:752-779` subtracts raw semitones while contour maps through `map_steps_to_scale`; A saw C natural in D major (seq 59), switched cadence card (seq 60-61), then `bad_count 0` (seq 64) | W4 maps cadence through the scale or rejects with a clear error; explicit `chromatic` keeps raw steps |
| H3: the scaffold steers agents away from phrase cards | **refuted in both**: phrase line shares 0.9091 (A) and 1.0 (B) despite the no-`phrase` scaffold slots | No change; keep scaffold as is |
| H4: anti-sameness text causes weak returns | **refuted in A, undetermined/present only in B; not a proven cause**: neither ran full review (`--review`), A never edited to vary a return, B did not cite the equal-duration rule | Out of scope; no text cleanup or refrain sentence beyond W3 except the short return clarification |
| H6 melisma at line ends; H7 no whole-score read; H9 line-by-line register | **single-session only** (H6 A, H7 B, H9 B) and/or contradicted by the other session; H7 review separation is deliberate | Deferred; no new example/check/register rules and no metrics in the agent loop |
| H8: silent `Ins` is skill compliance, not agent failure | **true in both**: `SKILL.md` mandates `Ins` rests only; 0 notes in 98/98 (A) and 101/101 (B) bars; 0/177 refs have `Ins` notes | No change; `Ins` melody/intro stays a separate owner decision |
| R1/R3 open; R4 refuted | R1 competing model tendency; R3 needs listening; R4 both agents used cards (`phrase_line_share` 0.9091/1.0) | No code change; listening stays parked |
| `.lahn` trace is useful for a quick session read | **half**: it shows skill-script order/counts/time and one failure row, but stores no failure reason, misses A's final gate/`yue2_check` because the log sits in `work/.lahn`, and hides `--review` under 120-char arg truncation (14/15 rows vs 72/45 real session tool calls) | W5 fixes log location, failure snippet, flags/probes, and summary; it still cannot see inline Python/reads/reasoning (documented limit) |
| Critique fixed numbers / mandatory refrain or motif / return-counting check | rejected by philosophy §9/§12 | Keep out of scope; never add |

## 2. Decisions to approve

1. **Scope: evidence-backed C1–C4 + trace T1 only.** v0.9.0 implements phrase-card reuse, opt-in line joining, motif/return wording, the cadence scale fix, and `.lahn` trace improvements. Keep the v0.6.0 checkpoint (phrase first, diatonic mapping, structural gate, post-write review) and the philosophy tests. Do not touch `thresholds.json`, `bank/`, gates, export contract, or manual choice.
2. **Phrase reuse rule (C1).** Replace "each phrase card once per score" with "each use of a phrase card must contain all its segments, once, in order, on consecutive lines beginning at its first line." The same card may appear again in a later complete run; partial/reordered/interleaved uses still fail with a message naming the card, segments, and lines. No obligation, no cap, no counting check; `copy_guard` stays post-write.
3. **Opt-in line joining (C2).** Add an optional boolean plan-header field `join_lines` (default false/omitted), accepted by `plan_compile` directly and copied from choices by `plan_assemble`. When true, a line ending mid-bar does not get padding rests; the next line's items (including its own `entry_rest_16`, if any) continue that bar; a bar closes only when its meter is complete; the final line is still padded to close the score. Each line keeps its own `% provenance`, music fragment, `w:`, and manifest block. The default (absent/false) produces byte-identical `work.abc` and `manifest.json` as v0.8.0. No automatic ties and no note-duration changes.
4. **Motif/return wording (C3).** State plainly in `SKILL.md` and the method doc that `motif_returns`/`provenance` are records of compiled facts, not note generators; a real return requires reusing a phrase card (after C1) or choosing/adapting notes that repeat the motif. Optional, with one short refrain/return sentence. No new fields, no mandatory motif/refrain, no return-counting check.
5. **Cadence scale mapping (C4).** In `scale_map: "diatonic"`, map cadence steps through the same degree-preserving scale logic as contours/phrases when the cadence card's source key is available, preserving the chosen final pitch (`override_last_midi` or the current last pitch) as the anchor; record the mapping in transforms/provenance. If the source key is unavailable or the mapped/raw cadence is out of target scale, reject with an actionable error naming line, card, target key, out-of-scale pitch, and fixes (choose another cadence card, or set `cadence.scale_map: "chromatic"` / header `chromatic` explicitly). `chromatic` keeps today's raw semitone steps byte-for-byte. No silent out-of-scale notes.
6. **Local trace improvements (T1).** Keep `.lahn` automatic, local, and zero-token for the agent. Start it in the session run directory when the scaffold output is under that directory (so A-style `work/` layouts still log final root gates); add a bounded ≤300-char error snippet on nonzero exit; record complete option-name `flags` and mark `--schema`/`--help` as probes; extend `tool_trace.py summary` and strip with total span/gap, probes, failed calls with errors, flags used, and core scripts not seen. Keep counts scoped to skill scripts; do not log reasoning, full stdout, or non-skill tool calls.
7. **Validation before claims.** W6 replays saved v0.6.0/v0.8.0 workspace artifacts deterministically (no raw session commits) and records default-path equality and new fixtures in `reports/v090_validation.md`. No session token/time saving claims until an owner trial on another VM.
8. **Deferred items stay deferred.** H4 literal-return removal/text cleanup (not evidenced as a cause), H3 scaffold change, H6 melisma example, H7 full-score reading/metrics in the loop, H9 register rules, H8 `Ins` melody/intro, R3 refrain audition, mandatory refrain/motif, numeric critique rules, and counting checks. They may be revisited only with new evidence or an explicit owner decision.

## 3. Base state

Measured on 2026-12-28 on `main` at `3191a03` (v0.8.0): `python3 -m unittest discover -s tests -p 'test_*.py'` = **38 tests OK**; `python3 -m unittest discover -s scripts -p 'test_*.py'` = **114 tests OK**.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Phrase-card validation groups all card uses across the score and requires one complete run | `scripts/plan_compile.py:982-1011` | A refrain/card cannot return; A failed assemble exit 1; B avoided reuse and used 16 unique cards |
| 2 | Each line is rendered and padded to full bars independently; no option to continue a bar across lines | `scripts/line_helper.py:101-164`, `scripts/plan_compile.py:973`, `scripts/yue2_export.py:284-319` (per-line bar counting) | 16/16 dead tail bars at line ends in both sessions; export section scan must be aligned when a bar spans lines |
| 3 | Motif/return fields look like generators but only record facts | `scripts/plan_compile.py:1040-1090`, `SKILL.md` motif section | Agents recorded returns after choosing or claimed empty returns; A seq 48/50, B seq 33 |
| 4 | Cadence steps applied as raw semitones after diatonic contour mapping | `scripts/plan_compile.py:752-779` | A emitted C natural in D major and had to swap cards (seq 59-61) |
| 5 | `.lahn` trace misses errors, final root gates, and flags; summary lacks failures/missing tools/span | `scripts/tool_trace.py:84-151`, `:162-231`, `:234-298` | A trace 14 rows vs 72 session tool calls; final `check.py`/`yue2_check` absent; failed assemble has no reason; `--review` hidden by arg truncation |
| 6 | Docs and tests still describe the old one-use phrase rule and old trace behavior | `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/دليل-رصد-الجلسات.md`, `tests/test_skill_docs.py` | Would contradict W1/W5 unless updated together |

**Already works and stays:** v0.8.0 workflow and suites; v0.6.0 phrase-first/diatonic/design-order/gate/review checkpoint; `plan_assemble` manual-choice mechanics; `plan_worksheet` candidates/order; `yue2_export`/`yue2_check` contract; `check.py --gate` structural-only behavior; `review.py`/`copy_guard` post-write separation; bank/thresholds; `session_strip.py` and the monitoring guide; existing v0.6.0/v0.8.0 handoff evidence.

## 4. Workstreams

W0 is baseline and branch. The last one is release and merges the release branch into `main`.

### W0 — Baseline, plan, branch (P0)

**Files:** `docs/archive/PLAN-v0.9.0.md`, `docs/README.md` (archive entry), `PROGRESS.md`
**Change:** Confirm push access; never print or save tokens. From `main` at `3191a03`, create branch `release/v0.9.0`, add this plan to the archive index, set status approved per owner decision, reset `PROGRESS.md` (last/next/suite/open questions), commit W0, tag `pre-v0.9.0`, push branch and tag.
**Tests:** baseline suites green (`tests` 38 OK; `scripts` 114 OK); `tests/test_skill_docs.py` green.
**Done when:** branch, baseline tag, plan, archive entry, and `PROGRESS.md` are pushed.

### W1 — Allow phrase-card reuse per complete use (C1, P0)

**Files:** `scripts/plan_compile.py`, `scripts/plan_assemble.py` (only if shared error/schema text needs alignment), `scripts/test_plan_compile.py`, `scripts/test_plan_assemble.py`, `tests/test_checkpoint_v060.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `bank/README.md`, `tests/test_skill_docs.py`
**Change:**
- Replace the global one-run validation at `plan_compile.py:982-1011` with per-occurrence validation: partition each card's uses into maximal consecutive line runs (sorted by plan line number); every run must contain segments `0..total-1` once each, in ascending order, with consecutive line numbers; a card may appear in multiple complete runs; an incomplete, reordered, or interleaved run fails with a message naming the card, the offending run lines/segments, and "complete all segments in order".
- Keep every non-reuse validation unchanged (segment count, melisma note count, start_midi range, source mixing, bank_adapted shares, manifest shape). Do not add a reuse count/target or require reuse; same card may appear anywhere later including refrain.
- Update `SKILL.md` quick path/step/limits, method doc, and `bank/README.md` wording to say: all segments of a card are used in order per use, and the same complete card may be reused later (no obligation, no numeric cap); copy checking remains post-write.
**Tests:** a 2-segment card used once compiles identically to before; the same card used twice as two complete runs compiles, verifies `verified_share=1.0`, passes `--gate` and exports `yue2_check`; partial/reordered/interleaved/second-run-incomplete still raise `PlanError`; manifest per-line records unchanged for single use; assemble full-plan accepts reuse; checkpoint tests remain green; docs test asserts reuse wording and removal of one-use wording.
**Done when:** a returned refrain can use the same phrase card again, bad partial uses still fail clearly, and no default single-use output changes.

### W2 — Opt-in line joining inside the bar (C2, P0)

**Files:** `scripts/line_helper.py`, `scripts/plan_compile.py`, `scripts/plan_assemble.py`, `scripts/yue2_export.py` (section/bar alignment if bars span lines), `scripts/verify_provenance.py` (only parser/block checks if needed), `scripts/test_line_helper.py`, `scripts/test_plan_compile.py`, `scripts/test_plan_assemble.py`, `scripts/test_verify_provenance.py`, `scripts/test_yue2.py`, `tests/test_checkpoint_v060.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/مثال-كامل.md`, `tests/test_skill_docs.py`
**Change:**
- Add optional plan header field `join_lines` (boolean; absent/false = today's behavior). Accept it in `plan_compile` schema/header and copy it through `plan_assemble` `HEADER_FIELDS`/`choices_keys`. Reject non-boolean values clearly. Do not change `plan_scaffold` default output; document that the agent may set `"join_lines": true` in `choices.json` header.
- When true, compile lines in order with shared bar state: do not pad a non-final line's partial bar; carry the open bar into the next line, inserting that line's `entry_rest_16` and notes in sequence; close a bar only when full; pad only the final line to a full bar. Keep each line's provenance comment, its own music fragment, `w:` line, manifest entry, and hashes; allow a music fragment to have no trailing `|` (continue next line) and/or begin inside a bar. When false/absent, call the existing renderer path unchanged so `work.abc` and `manifest.json` are byte-identical.
- Ensure all consumers work with bars split across physical lines: `abclib.read_abc` parsing already keeps open bars across lines; verify/extract blocks, `check.py --gate`, `verify_provenance`, `review.py`, and `yue2_export._extract_sections_from_source`/bar labels (align labels to real bar starts instead of counting `|` fragments per line). Record `join_lines: true` in manifest plan block and a small `joined_line_boundaries` count when enabled (do not emit these keys when default, preserving default manifest bytes).
- Clarify in docs that this is opt-in, default remains closed one-bar lines, joining does not add ties or alter note durations, and final line still closes.
**Tests:** fixture with two short lines whose notes do not fill a bar: default absent/false gives current output bytes; with `join_lines: true` fewer/no line-end padding bars, all parsed bars are meter-complete, `abclib.read_abc` strict ok, `verify_provenance` pass, `check.py --gate` exit 0, `yue2_export` + `yue2_check` ok with correct section labels even when a bar crosses a section line; entry rest still inserts a breath; line ending on a barline unaffected; final line padded; non-boolean value rejected; old default plans (including checkpoint phrase plan) byte-identical; checkpoint tests green.
**Done when:** opt-in joining removes forced line-end padding with all gates/export valid, and default output is unchanged.

### W3 — Clarify motif/return fields as records, not generators (C3, P2)

**Files:** `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `tests/test_skill_docs.py`, `tests/test_checkpoint_v060.py`
**Change:** Add a short, concrete clarification where motif/return is introduced: `motif_returns` and generated provenance describe compiled facts after choices; they do not write notes, bind a line to another line, or enforce a return. A real return needs reusing a phrase card (now possible) or choosing/adapting notes that state the motif; optional. Add one short refrain sentence aligned with philosophy §8 ("اللازمة تعود عند إعادة استعمال المقتطف أو نوتاته، لا عند كتابة اسمه في الحقول"). Do not add a field, schema requirement, gate, or count; leave the H4 literal-return wording untouched as out-of-scope.
**Tests:** docs test asserts the clarification and a refrain-return sentence without adding new mandatory terms; existing `test_checkpoint_v060.py` motif provenance recording unchanged; no schema/exit-code changes.
**Done when:** a reader cannot mistake `motif_returns` for a note generator, and no new obligation was added.

### W4 — Route cadence steps through the scale map (C4, P1)

**Files:** `scripts/plan_compile.py` (shared helper in `scripts/abclib.py` only if needed), `scripts/test_plan_compile.py`, `scripts/test_checkpoint_v060.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/مثال-كامل.md`, `tests/test_skill_docs.py`
**Change:**
- In `_parse_line` cadence handling, honor diatonic scale mapping (header `scale_map` or optional `cadence.scale_map`; `chromatic` remains the raw-semitone path): map cadence steps with the same degree-preserving scale logic/helper used for contour/phrase when the cadence card source key is available, anchored so the chosen final pitch (`override_last_midi` or current last pitch) is preserved and all resulting pitches lie in the target scale. Record mapping details in `transforms` (e.g. `cadence_scale_map`) and provenance (mapped/snapped note) without changing rhythmic/duration/card accounting.
- If source key is unavailable or mapping would still leave a pitch outside the target scale, raise `PlanError` naming line, cadence card, target key, offending MIDI/pitch, and remedies: choose another cadence card, supply explicit `override_last_midi` in scale, or opt out with `cadence.scale_map: "chromatic"` / header `chromatic`. Never silently emit an out-of-scale note.
- Update `SCHEMA` (`cadence_keys`, top keys if needed), docs, and SKILL. Keep worksheet candidate sets/order unchanged; if its raw preview cannot be mapped cheaply, document that preview is raw and compile applies scale mapping (do not add new warnings/locks).
**Tests:** D-major fixture with a cadence whose raw steps would produce C natural (A-M1) either maps to target-scale pitches or raises the documented actionable error, and never returns C natural in diatonic mode; known-source-key cadence maps all notes to target scale while preserving the final anchor; header `chromatic` and card `cadence.scale_map: "chromatic"` reproduce the old raw pitches exactly; out-of-range/MIDI validation still works; check/verify/provenance record mapping; existing checkpoint phrase/contour tests green.
**Done when:** diatonic cadence can no longer silently add out-of-scale notes; chromatic opt-out preserves old behavior and clear errors guide the agent.

### W5 — Quick-defect `.lahn` trace (T1, P1)

**Files:** `scripts/tool_trace.py`, `scripts/plan_scaffold.py` (only creation hook if needed), `scripts/test_tool_trace.py`, `SKILL.md`, `docs/دليل-رصد-الجلسات.md`, `docs/README.md` (tools entry), `tests/test_skill_docs.py`
**Change:**
- **Log location:** when `plan_scaffold.py --out` is invoked with output under the current working directory, create `.lahn/` in the invocation cwd (project/session root), not beside `work/plan.json`; otherwise keep output-parent placement. Keep `LAHN_TRACE_LOG` override and path-argument/cwd-ancestor discovery. Result: final root commands (`check.py score.abc --gate --sidecar ...`, `yue2_check.py score.abc`) log in A-style layouts; `work/` logs still found from root.
- **Failure reason:** in `run_cli`, capture a bounded tail of script stdout/stderr without changing what is printed or exit codes; on `exit != 0`, write one `error` string ≤300 chars (prefer JSON `error.message`, else last meaningful error line) into the trace event. Do not store full stdout.
- **Flags and probes:** store `flags` (complete option names from argv, order-preserving dedup) so `--review`, `--gate`, `--sidecar`, `--schema` are visible even when `args` is truncated; mark `--schema`/`--help`/`-h` calls `probe: true` so they are shown but not counted as real stage runs; keep args truncation bounded.
- **Summary/strip:** keep existing `n_calls`, `failures`, `total_tool_s`, `scripts` keys; add `span_s`, `gap_s` (span minus script time), `probes`, `flags_used`, `failed_calls` (rel time, script, exit, short error), and `not_seen` from a small core-script list (`plan_scaffold`, `retrieve`, `plan_worksheet`, `plan_assemble`, `plan_compile`, `verify_provenance`, `check`, `yue2_export`, `yue2_check`) for scripts with zero non-probe calls. Update `.md` strip to show flags explicitly, a short failed-calls section with error snippets, and counts excluding/including probes. Document that this remains `skill script calls` only (not inline Python/reads/reasoning; use `session_strip.py` for those).
- Keep all `.lahn` behavior local (never sent to the model), automatic, and small; no new agent instructions to fill fields.
**Tests:** scaffold with `--out work/plan.json` run from root creates root `.lahn`, and subsequent root `check.py`/`yue2_check` calls are logged (A-style regression); scaffold with output outside cwd keeps existing path-argument behavior; failed `plan_assemble`-style JSON stdout error and stderr error each store ≤300-char `error`; flags capture `--review`/`--gate`; `--schema` marked probe and not counted as stage call; summary returns span/gap, failed_calls, flags_used, not_seen; no-log behavior writes nothing; no full stdout stored; exit codes/output unchanged; existing tool-trace tests updated and green.
**Done when:** reading only `.lahn/tool_trace.md` or `tool_trace.py summary` shows stage order/counts, timing gaps, failures with a short reason, flags used, and core scripts not called for a session like A/B without opening the session JSON.

### W6 — Preservation replay and deterministic validation (P1)

**Files:** `tests/test_checkpoint_v060.py` (extend only if a gap is found), new/updated tests as needed, `reports/v090_validation.md` (sanitized; no raw sessions), `scripts/test_plan_compile.py` / `scripts/test_plan_assemble.py` / `scripts/test_verify_provenance.py` / `scripts/test_tool_trace.py`
**Change:**
- In `/tmp/opencode`, extract only saved workspace outputs from committed `reports/v060_handoff_*.zip` and/or `reports/v080_handoff_*.zip` (no raw session JSON needed). Recompile saved plans with the new compiler and record: plans without cadence-bug/reuse/join option keep identical `work.abc`/manifest bytes; the A-style D-major cadence fixture now maps in scale or fails with the documented message; W1 reuse fixture and W2 join fixture pass verify/gate/export; W5 trace fixture captures a root final gate and a failure reason.
- Record commands, results, and tool-side observations in `reports/v090_validation.md`; explicitly note limits (no listening, no session token/time claim, two sessions only).
- Add/refresh preservation tests for default one-use phrase, default closed-bar output, checkpoint gate/review separation, worksheet candidate sets/order, and docs term checks; no changes to raw session exports.
**Tests:** full `tests` and `scripts` suites green; replay outputs match where required; report exists and has no raw session text.
**Done when:** `reports/v090_validation.md` records deterministic evidence and the full suites are green before release.

### W7 — Release v0.9.0 (P0)

**Files:** `CHANGELOG.md`, `PROGRESS.md`, `docs/DECISIONS.md`, `docs/README.md`, `README.md`, `SKILL.md` (frontmatter version), `docs/archive/PLAN-v0.9.0.md` (status), `tests/test_skill_docs.py` if index terms need update
**Change:** Reread every changed doc and `SKILL.md` from top to bottom as a fresh reader; fix rot, contradiction, and confusion (old one-use phrase wording, old trace location/description, stale cadence wording). Add changelog `## v0.9.0` entry, append decision rows from §9 to `docs/DECISIONS.md`, update docs index current version/archive plan list, root README status, and `SKILL.md` frontmatter to `version: "0.9.0"`. Run full suites. Set plan status released; tag `v0.9.0`; merge `release/v0.9.0` into `main` fast-forward when possible; push `main` and tag; verify both point at the release commit.
**Tests:** full `tests` and `scripts` suites green on release commit; docs/version/link checks green; `reports/v090_validation.md` present; no raw sessions, scratch, caches, or generated score artifacts committed.
**Done when:** `main` and `v0.9.0` point at the release commit and are pushed; `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.9.0`, target branch `main`, baseline tag `pre-v0.9.0`, release tag `v0.9.0`.
- **Start:** check push access; never print or save tokens. Start from `main` at `3191a03`; commit this plan/archive entry/`PROGRESS.md` as W0 on the release branch; tag `pre-v0.9.0`; push branch and tag.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suites, continue at `Next`.
- **Final merge:** when W7 is green and tagged, merge `release/v0.9.0` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash, or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit raw sessions, extracted handoff workspaces, scratch, caches, or generated score artifacts. Do commit `reports/v090_validation.md` (sanitized evidence) and source/tests/docs/plan/changelog.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suites, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.9.0` |
| C1 musical tool fixes | W1–W2 | none |
| C2 clarification and cadence | W3–W4 | none |
| C3 trace and replay | W5–W6 | none |
| Release | W7 | `v0.9.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline, plan, branch | none |
| 2 | W1 phrase-card reuse | W0 |
| 3 | W2 opt-in line joining | W1 |
| 4 | W3 motif/return wording | W1 |
| 5 | W4 cadence scale mapping | W0 (and W1/W2 compile edits merged) |
| 6 | W5 `.lahn` trace improvements | W0 |
| 7 | W6 preservation replay and validation | W1–W5 |
| 8 | W7 release v0.9.0 | W6 |

## 7. Out of scope

- **H4 text cleanup / removing the literal-return wording.** Not supported as a cause by the two sessions; keep as a possible later owner-requested text edit, not in v0.9.0.
- **H3 scaffold change, H6 melisma example/count change, H7 whole-score reading or metrics/warnings in the agent loop, H9 register rules.** Refuted in one session or single-session evidence only; keep v0.6.0 separation and the philosophy §9/§12 rules.
- **H8 `Ins` melody/intro.** Skill compliance in both sessions; a separate owner decision.
- **Mandatory refrain or motif, return-counting checks, numeric critique rules (8 bars, `A,`–`c`, `e`/`g`), `repeat_of`, refrain-candidate auditioning, listening tests.** Rejected by evidence owner decisions.
- **Bank rebuilds, threshold changes, gate/export contract changes, automatic selectors or melisma generators, blank-page composition.** Out of scope; preserve v0.6.0.
- **Non-skill tool logging, reasoning capture, full stdout/tool output copies, or making the agent fill forms.** `.lahn` stays skill-script-only; session JSON extraction remains `session_strip.py`/investigation work.
- **Token/time savings claims or a full new model trial in this plan.** W6 records deterministic tool-side evidence only; post-release owner trial on another VM is separate.
- **Automatic cross-line ties or note-duration changes as part of joining.** C2 joins bars only; note durations and ties remain the agent's explicit choices.

## 8. Definition of done

- [ ] W0: branch `release/v0.9.0`, baseline tag `pre-v0.9.0`, plan archived/approved, `PROGRESS.md` current, pushed.
- [ ] W1: same phrase card can reappear as a complete ordered run; partial/reordered uses still fail clearly; no reuse obligation/cap; verify/gate/export and checkpoint tests green.
- [ ] W2: `join_lines: true` lets lines share a bar without forced padding; final line closes; default absent/false `work.abc`/`manifest.json` byte-identical; export section labels correct; all gates/tests green.
- [ ] W3: SKILL/method doc state motif/return fields record facts and do not generate notes; one short optional refrain return sentence; no new field/gate/rule.
- [ ] W4: diatonic cadence maps through scale or fails with a clear message; chromatic opt-out keeps raw steps; no silent out-of-scale notes; tests green.
- [ ] W5: `.lahn` root placement, failure snippet, flags/probes, and summary failed/not-seen/span fields work on a synthetic A-style run; local/zero-token documented; tests green.
- [ ] W6: `reports/v090_validation.md` records deterministic replay/equality/error cases; full `tests` and `scripts` suites green; no raw session text committed.
- [ ] W7: all changed docs reread; version `0.9.0`, changelog, decision rows, README/docs index, plan status released; `release/v0.9.0` merged into `main`, `main` and `v0.9.0` tag point at release commit and are pushed; `PROGRESS.md` current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-28 | v0.9.0 implements evidence-backed C1–C4 plus local trace T1 from the v0.8.0 investigation; preserve v0.6.0 checkpoint, bank, thresholds, gates, export, and manual choice. | proposed |
| 2026-12-28 | Allow a phrase card to be reused when every use contains all segments in order on consecutive lines; no obligation, cap, or counting check; copy checking stays post-write. | proposed |
| 2026-12-28 | Add opt-in plan header `join_lines` (default false) so lines can continue inside a bar without forced padding; default outputs stay byte-identical; no automatic ties or duration changes. | proposed |
| 2026-12-28 | Clarify that `motif_returns`/`provenance` record compiled facts rather than generate notes; no mandatory motif/refrain and no return check; a real return uses reuse or chosen notes. | proposed |
| 2026-12-28 | Map cadence steps through the diatonic scale mapping when source key is available, else reject out-of-scale cadence clearly; explicit `chromatic` keeps raw semitone behavior unchanged. | proposed |
| 2026-12-28 | Improve local `.lahn` trace: root log discovery, ≤300-char failure snippet, flags/probes, and summary failed/not-seen/span; skill-script-only, local, no agent rule. | proposed |
| 2026-12-28 | Defer H4 text cleanup, H3/H6/H7/H9 changes, H8 `Ins` melody, R3 listening, mandatory refrain/motif, and numeric critique rules; validate with deterministic replay and claim no session savings before an owner trial. | proposed |
