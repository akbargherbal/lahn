# Implementation Plan — v0.11.0: optional instrumental line from the bank

**Date:** 2026-12-28
**Status:** released
**Base:** `main` at `b9d8b1f`; version 0.10.0
**Source:** `docs/مشكلة-مفتوحة-Ins-الآلة.md`, owner decisions on 2026-12-28 (optional `Ins` from A and C, independent blocks first, bank-only), and the measured corpus checks below
> **Approved by the owner on 2026-12-28** to implement and push. The file name and tag use `v0.11.0` as the working name.

**One sentence:** Add an optional monophonic instrumental line chosen from new bank cards (tiers A and C) for intros, interludes, outros, and short answers, without changing the default vocal-only score or any existing threshold, gate, or v0.6.0 behavior.

## 0. In plain words

The skill currently forces `Ins` to rests. The raw data already has instrumental notes (177 tracks in tier A and 491 tracks in tier C), but they were never extracted into the bank or passed through the plan/compiler/exporter.

This release adds a **visible optional branch**:
- New instrumental phrase cards from tiers A and C in separate bank files.
- An optional top-level `instrument` block in the plan for independent instrumental phrases placed between lyric lines (intro, interlude, outro, answer).
- The compiler writes an `Ins` voice only when the plan has that block; the exporter carries those notes instead of `Z`; the structural gate checks both voices.
- The vocal path without `instrument` stays byte-identical to v0.10.0. No card, no note, no rest quota, and no new warning forces the agent to use it.

What this release does **not** do: add simultaneous accompaniment under singing, chords, multi-instrument arrangement, free instrumental composition, new instrumental thresholds or warnings, mandatory intros/interludes, or any change to the vocal bank, `refs/`, `thresholds.json`, `review.py`, or the v0.6.0 checkpoint.

## 1. Source review

| Claim | Verdict | What this plan does |
|---|---|---|
| The bank and tools force `Ins` to rests even though instrumental notes exist | **true**: `SKILL.md:52`; `scripts/yue2_export.py:517-553` writes `Z`; `scripts/plan_compile.py` has no instrument field; 0/177 `refs/*.abc` and no instrument cards in `bank/` | W1–W5 add the separate instrument bank and optional path |
| Tier A has complete instrumental source data | **true**: `data/177_abc_lyrics_dataset_enriched.pkl` has 177/177 tracks with `Ins` notes; 28,959 notes total; all 177 tracks have at least one `Ins` note | W1 extracts A cards from the local pkl |
| Tier C has human instrumental source data | **true per `docs/data-inventory.md`**: 491 tracks, 127,839 `Ins` notes; raw `shard-*.json` are now local at `data/yt_abc/` (gitignored, 25 files, 4.7 MB) | W1 audits and extracts C cards with tier tags; A is guaranteed if C parse/quality fails |
| `REF.abc` has instrumental notes and v0.10.0 outputs have none | **true**: parsed `REF.abc` has 185 `Ins` notes, 44 active `Ins` bars (32 solo + 12 shared); `dsl_01`/`dsl_02` have 0 `Ins` notes | W4 validates a score with `Ins` notes through `yue2_check` and `check.py --gate` |
| The raw instrumental line is a full simultaneous accompaniment | **half**: across 177 tier-A tracks there are 6,038 `Ins`-active bars vs 18,465 vocal-active bars, but only 11 simultaneous note events; median active run is 2 bars | W1 builds complete short phrases; W3 inserts independent blocks between lyric lines only; simultaneous accompaniment stays out of scope |
| The old revisit condition was met | **true**: v0.1.1 required revisiting when the downstream target asks for instrumental notes; `REF.abc` does | This plan is that revisit, limited to the measured roles |

## 2. Decisions to approve

1. **Optional and visible, not forced and not hidden.** The skill states when instrumental material may be considered: an explicit request for intro/interlude/outro/instrumental answer, or section tags/long-form breaks may invite an instrumental block; a general style word ("guitar", "orchestra") still changes mood/energy only and creates no notes. `retrieve` and `plan_worksheet` show instrument candidates only when requested; no quota, warning, gate, or `full_bank` target punishes leaving `Ins` as rests.
2. **Independent blocks first.** Instrument phrases sit between lyric lines (before line 1, between two lines, or after the last line). During that block `Vocal` rests; no simultaneous instrumental notes under sung syllables. No change to lyric text, line count, or line order.
3. **Bank only, with rests allowed.** Instrument material comes from `instrument_phrase` cards (complete 1–4 bar phrases, no lyrics). The agent may adapt the card's register/scale and minor details like vocal cards, or leave rests. No free instrumental composition in this release; no short fill invented outside the bank.
4. **Separate provenance.** Existing vocal fields (`full_bank`/`partial_bank`/`free`, bank shares, note shares, line provenance) keep their current meaning and counting. Instrument blocks get their own provenance section and note counts; instrument notes never enter vocal shares.
5. **Structural gate on both voices; warnings/thresholds on vocal only.** `check.py --gate` and `yue2_check` must reject broken bar counts, bad durations, a missing final `Z` in either voice, chords in `Ins`, or a `Vocal`/`Ins` bar mismatch. Existing musical warnings, `thresholds.json`, `check.py --review`, and `review.py` stay on the vocal line. `review.py` may show instrument counts/range/rest share as information only, with no threshold or pass/fail.
6. **Build tiers A and C in the same release, separately tagged.** Use one repo-only extractor and two source loops. Instrument cards carry `tier: "A"` or `tier: "C"` in a new installed file (`bank/instrument_cards.jsonl`); detailed payload stays repo-only. Retrieval can filter by tier; provenance records the tier. If C extraction fails validation, stop and report it rather than silently pretending C shipped; do not weaken validation to include it.
7. **Stability guards.** Any plan without `instrument` must produce byte-identical `work.abc`, `manifest.json`, `score.abc`, and sidecar as v0.10.0. `refs/`, vocal bank files (`cards.jsonl`, `cards_c.jsonl`, `blueprints.jsonl`, etc.), `thresholds.json`, `review.py`, `copy_guard.py`, and the v0.6.0 checkpoint behavior do not change. New files and fields are additive. Removing the optional `instrument` block reverts to the old path.
8. **Evidence limits.** This release proves structural support and material availability, not beauty. Owner listening (with and without instrument) happens after release before any promotion to wider roles, new instrumental thresholds, or C-specific expansion.

## 3. Base state

Measured on 2026-12-28 on `main` at `b9d8b1f` (v0.10.0): `python3 -m unittest discover -s tests -p 'test_*.py'` = **48 tests OK**; `python3 -m unittest discover -s scripts -p 'test_*.py'` recorded in `PROGRESS.md` as **129 tests OK (1 skipped)** (rerun in W0).

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | No instrument cards in the bank | `bank/`; `docs/data-inventory.md`; raw A pkl and C `data/yt_abc/shard-*.json` | Agent has no instrumental material to choose |
| 2 | Plan/worksheet/assembly know only vocal lines | `scripts/plan_scaffold.py`, `scripts/plan_worksheet.py`, `scripts/plan_assemble.py`, `scripts/plan_compile.py` | No place to request or place an instrumental phrase |
| 3 | Exporter always writes full-bar rests for `Ins` | `scripts/yue2_export.py:517-553` (`ins = '|'.join('Z' for _ in g) + '|'`) | `score.abc` cannot carry instrumental notes |
| 4 | Checker/reviewer treat `Ins` as opaque rest block | `scripts/check.py:642-643`; `scripts/yue2_export.py:549` | No structural validation of the second voice and no truthful sidecar state for instrument notes |
| 5 | Skill and doc tests enforce "`Ins` rests only" | `SKILL.md:52`; `tests/test_skill_docs.py:34,361`; `docs/خطة-تصدير-YuE2-والتحقق.md:32,34,122` | Rule must be replaced (not duplicated) when the feature lands |
| 6 | Installed package boundary and docs do not mention instrument cards | `install.sh`, `bank/README.md`, `tests/test_install.py` | New runtime bank file must be shipped and documented without shipping build scripts |

**Already works and stays:** v0.10.0 workflow and suites; v0.6.0 checkpoint (phrase-first, diatonic mapping, structural gate, post-write review separation, no forced final tonic); `plan_assemble` manual-choice mechanics; worksheet candidate presentation (default output unchanged); vocal bank/refs/thresholds; `review.py`/`copy_guard.py`; YuE2 strict validation; `yue2_abc` already parses and reports `Ins` notes (used to parse `REF.abc` during this review).

## 4. Workstreams

W0 is baseline and branch. The last one is release and merges into `main`.

### W0 — Baseline, plan approval, branch (P0)

**Files:** `docs/PLAN-v0.11.0.md` (or `docs/archive/PLAN-v0.11.0.md` if archived at start), `docs/README.md`, `PROGRESS.md`
**Change:** Confirm owner approval and push access; never print or save tokens. From `main` at `b9d8b1f`, create branch `release/v0.11.0`, mark this plan approved, add its index entry, and reset `PROGRESS.md` (last/next/suite/open questions). Commit W0, tag `pre-v0.11.0`, push branch and tag.
**Tests:** Baseline suites green (`tests` 48 OK; `scripts` 129 OK, 1 skipped); `tests/test_skill_docs.py` green.
**Done when:** branch, baseline tag, plan, index entry, and `PROGRESS.md` are pushed.

### W1 — Instrument material audit and bank from A and C (P1)

**Files:** new repo-only `scripts/instrument_bank.py` (build-only; not installed); new `bank/instrument_cards.jsonl` (installed runtime cards); new repo-only `bank/instrument_phrases.jsonl` and `bank/instrument_bank_report.json`; new repo-only `scripts/test_instrument_bank.py`; `bank/README.md`
**Change:**
- Read tier A from `data/177_abc_lyrics_dataset_enriched.pkl` (`ABC_SCORE` with `Vocal` and `Ins`) and tier C from `data/yt_abc/shard-*.json` (`abc`/`abc_melody` with `Vocal` and `Ins`). Do not edit `refs/`, vocal bank files, or any existing card.
- Parse voices with the existing strict native parser (`yue2_abc`) after stripping chord symbols from C; ignore `Vocal` when building instrument material. Extract **complete contiguous instrumental phrases**: contiguous active `Ins` bars plus their surrounding/padding rests to whole-bar boundaries, 1–4 bars (prefer 2–4 when available), at the source meter/key/BPM, with at least one note and no chord symbols. Split only at bar boundaries, never mid-bar. Derive role from the source section label/position and vocal activity: `intro` (before singing), `interlude` (between sections, vocal resting), `outro` (after singing), `answer`/`fill` (short response in a vocal gap); mark role as indexing guidance, not absolute truth.
- Card schema matches the existing card conventions: `id` (`ip:ref_NNN:...` for A / `ip:yt_...` for C), `unit_type: "instrument_phrase"`, `tier`, `ref`, `source_track_id`, source row/video id, `features` (role, `n_bars`, meter, key, bpm, `n_notes`, start/end/min/max MIDI, range, rest share, shape, entry, energy, tier), `adaptation_handles` (register/octave, key/scale map, entry rest, ending note, minor note edits), and `excerpt` (self-contained ABC with header `M/L/Q/K`, rests and notes, no `w:`, no chords). Detailed file keeps the same payload plus source bar/line indices and validation metadata.
- Validate every card excerpt by re-reading it strictly with `abclib.read_abc(..., require_lyrics=False)` (no `w:` required) and confirming bar sums/meter, exact note count/pitches/durations, and no chords. Reject/drop invalid excerpts and record counts and reasons in the bank report. Deduplicate exact duplicate pitch+duration phrases while keeping source examples. Do not add thresholds or filters that hide a whole tier.
- Produce a small tracked audition sample (`reports/v011_instrument_sample.md`, e.g. 6 A + 6 C phrases with role/tier/source and ABC text) so the owner can listen/read; no audio files committed. Report per-tier counts, roles, bar lengths, and rejected reasons. If C has zero valid cards or fails parsing, stop and report rather than shipping an unvalidated C claim.
- Update `bank/README.md` with the new files, schema, build command, installed-vs-repo boundary, and rule that instrument cards are complete phrases, not fragments or a continuous accompaniment.
**Tests:** `scripts/test_instrument_bank.py` covers: pkl + shard fixture yields cards for both tiers; identical input is deterministic (`sort_keys`/stable ordering); every excerpt rereads strictly with no lyrics and no chords; bar lengths and note counts match; no card is rest-only; roles are valid; exact duplicates are collapsed with sources kept; tier tags and ids are stable; C with chord symbols is stripped safely; invalid/empty snippet is rejected; existing vocal bank files have zero diff.
**Done when:** A and C instrument cards exist in separate files with tier tags, all excerpts validate, audition sample exists, and no existing bank/ref file changed.

### W2 — Retrieval and worksheet: opt-in instrument options (P1)

**Files:** `scripts/retrieve.py`, `scripts/plan_worksheet.py`, `scripts/test_retrieve.py`, `scripts/test_plan_worksheet.py`, `SKILL.md` (tool section only), `docs/المكتبي-والاسترجاع.md`, `bank/README.md`
**Change:**
- Add an explicit need type `"type": "instrument"` to retrieval, backed by a lazy loader for `bank/instrument_cards.jsonl`; default requests do not load this file and existing response keys, order, scores, and counts for vocal types remain unchanged. Fields: `role` (`intro`/`interlude`/`outro`/`answer`), optional `n_bars`/`max_bars`, `tier`/`--tiers` (A/C), optionally `key`/`register`/`energy`. Return 3–5 cards (same policy) with `why`, `adjust`, `adaptation_handles`, and compact `excerpt` preview via `--brief`; no automatic selection and no hidden ranking by beauty.
- Add opt-in `plan_worksheet.py --instrument <roles>` (comma-separated, e.g. `intro,interlude,outro,answer`) that appends a separate compact `instrument` candidates section to the worksheet/summary using the same retriever. When the flag is absent, worksheet stdout/file is byte-identical to v0.10.0. The section shows options only; it chooses nothing.
- Document the optional trigger sentence in `SKILL.md` tool/input sections (full role wording lands in W5): explicit request/section tags may invite instrument blocks; general style words do not create notes; no quota or penalty.
**Tests:** default `retrieve.py` requests and worksheet without `--instrument` are byte-identical (fixtures); `instrument` need returns A/C candidates filtered by role/tier with stable order and compact brief; `--instrument intro` adds only the separate section; no instrument cards leak into `line`/`blueprint`/`motif` results; invalid role/tier exits 2 clearly; card excerpt shown is valid and contains no chords.
**Done when:** instrument options can be retrieved/read only when asked, with default retrieval/worksheet output unchanged.

### W3 — Optional instrument blocks in plan, assembly, compiler, and provenance (P1)

**Files:** `scripts/plan_scaffold.py` (only schema help if shared constants), `scripts/plan_assemble.py`, `scripts/plan_compile.py`, `scripts/abclib.py` (only if two-voice work parsing needs it), `scripts/verify_provenance.py`, `scripts/line_helper.py` (only if rendering helper is shared), `scripts/test_plan_assemble.py`, `scripts/test_plan_compile.py`, `scripts/test_verify_provenance.py`, `tests/test_checkpoint_v060.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/مثال-كامل.md`
**Change:**
- Add optional top-level plan field `instrument`: a list of independent blocks placed between lyric lines:
  `{"role": "intro|interlude|outro|answer", "before_line": N | "after_line": N, "card": "ip:...", "start_midi": <midi>, "scale_map": "diatonic|chromatic"?, "notes"/"steps"?: explicit minor adaptation}`.
  Validate exactly one valid placement key (`before_line` 1..n_lines or `after_line` 1..n_lines; before_line 1 = intro before first lyric line, after_line last = outro), no duplicate/overlapping placements that reorder lyric lines, valid role, valid card id, no card mixing between vocal and instrument, and register/mapping rules analogous to vocal phrase cards. Multiple instrument blocks may exist as long as placements are ordered and non-conflicting (e.g., intro + interlude + outro). No instrument field is required; absent/empty means current path.
- `plan_assemble` copies/validates `instrument` from `choices.json` without choosing cards or filling missing values; error messages name block index, role, placement, card, and valid range. `plan_scaffold` output remains unchanged by default (no instrument blocks auto-added).
- `plan_compile` renders instrument blocks as complete phrases at the requested boundaries:
  - Card notes/durations are transposed/scale-mapped with the same diatonic-degree logic and explicit-chromatic opt-out as vocal phrase cards; explicit `notes` edits are compared to the card and recorded as `bank_adapted`/`explicit`. Whole card is used; no splitting/reordering segments. Pad the block to whole bars exactly as the card defines; reject meter/key mismatch clearly.
  - Work-file format when `instrument` is present: keep the header and lyric lines unchanged, and write an optional `V: Ins` block aligned bar-for-bar with each `Vocal` block. Instrument blocks emit a preceding `% section:` label and a `Vocal` rest block of the same bar count plus the `V: Ins` phrase; vocal lines emit their usual music + `w:` and a matching `V: Ins` rest block. Use the existing bar/rest conventions (`Z` full bar, etc.) and keep `w:` attached to its vocal music line. When `instrument` is absent, write byte-identical single-voice `work.abc` and `manifest.json` as v0.10.0; when present, the vocal-only reader still parses `Vocal` exactly as before and a second `Ins` parse aligns bars by index.
  - Manifest/provenance: keep all vocal line fields/shares unchanged; add an `instrument` summary/list (block index, role, placement, card, tier, source/adaptation, bar count, note count, rest share, separate bank/adapted shares) and generated `% provenance:` comments for instrument blocks. Do not count instrument notes in `full_bank`/`partial_bank`/vocal bank shares.
- `verify_provenance` recompiles deterministically and checks instrument blocks, placement, bar alignment, and separate provenance; manual provenance remains allowed and visibly flagged as before. Exit codes stay 0/1/2.
- Keep `join_lines` orthogonal: instrument block always occupies complete bars and cannot be joined into a vocal line; if both are present, validate clearly and document behavior (default false).
**Tests:** old plan without `instrument` gives byte-identical `work.abc` and `manifest.json`; a plan with intro/interlude/outro/answer cards compiles, has aligned Vocal/Ins bar counts, exact expected notes/rests, `verify_provenance` pass with `verified_share` and separate instrument provenance; card excerpt transposition/scale mapping matches; explicit note edit recorded; bad placement/role/card/meter rejected with clear messages; duplicate conflicting placements rejected; vocal shares unchanged when instrument blocks added; checkpoint v0.6.0 plan/test green and unchanged; old single-voice fixtures parse identically.
**Done when:** an agent can add optional instrument blocks to a plan, compile them into a valid two-voice work file, and verify exactly; nothing changes when the field is absent.

### W4 — Export, structural check, and review information for `Ins` (P1)

**Files:** `scripts/yue2_export.py`, `scripts/check.py`, `scripts/review.py` (info only), `scripts/yue2_check.py` (only if needed), `scripts/test_yue2.py`, `scripts/test_check.py`, `scripts/test_review.py`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/الفاحص-والعتبات.md`, `docs/مثال-كامل.md`
**Change:**
- `yue2_export.py` reads both voices from a two-voice work file (or no `Ins` voice -> current all-rest behavior). For each 1–4 bar group, emit `V: Vocal` and `V: Ins` with the same `M:`/`K:` fields and section label; compile `Ins` bars using the same duration-splitting/tie/accidental logic as Vocal, preserving rests and notes, and add the final `Z` bar in both voices when missing. Group boundaries are determined from the combined bar timeline so both voices stay aligned; when source vocal lines are unchanged, default single-voice export stays byte-identical. Update sidecar: when instrument notes exist set truthful `ins_notes_added: true` and a short strategy/source summary; keep existing sidecar values/bytes for no-instrument files.
- `check.py` work mode: parse `Vocal` exactly as now for all metrics/warnings; parse optional `V: Ins` structurally and add blocking errors for bar-count mismatch vs Vocal, malformed bar length/meter, unsupported tokens, chords in `Ins`, or missing final `Z` in `Ins` (work-file convention). Native mode: structural validation uses `yue2_check`/`yue2_abc` for both voices; vocal metrics/warnings remain unchanged; do not skip `Ins` structural truth. `--gate` stays compact and returns only status/blocking errors/n_bars/duration/exit code; no new warnings or thresholds.
- `review.py`: keep all vocal notices/warnings/comparisons/copy checks unchanged; add optional informational `instrument` block (counts, rest share, range, tier/card source summary if present) with no warning codes and no exit-code change. No new threshold in `thresholds.json`; no change to `review.py --fail-on-copy`.
- Update export/checker docs to describe the optional `Ins` line, the minimum-rests case, final `Z` in both voices, and that warnings/thresholds stay on vocal.
**Tests:** export fixture with `Vocal` + notes in `Ins`: `yue2_check` passes, `yue2_abc` report has exact expected `Ins` notes/chords empty, final `Z` in both voices, sidecar says `ins_notes_added: true`; bar-count mismatch/chord/malformed Ins rejected; no-instrument fixture remains byte-identical to v0.10.0 `score.abc` and sidecar; `check.py --gate` passes valid two-voice and rejects broken Ins; native check still gives same vocal warnings/metrics with sidecar; `review.py` output unchanged for vocal and includes info only for Ins; existing `test_yue2.py` negative cases still reject chords in Ins; checkpoint tests green.
**Done when:** scores with instrumental blocks export to valid YuE2 scores carrying `Ins` notes, the structural gate checks both voices, and default outputs and vocal review behavior are unchanged.

### W5 — Replace the rule in SKILL/docs, update install boundary and tests (P1)

**Files:** `SKILL.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/منهج-التكييف-والبنك.md`, `docs/الفاحص-والعتبات.md`, `docs/المكتبي-والاسترجاع.md`, `docs/مثال-كامل.md`, `docs/مشكلة-مفتوحة-Ins-الآلة.md` (mark resolved/closed with implementation references), `docs/README.md`, `README.md`, `bank/README.md`, `install.sh`, `tests/test_skill_docs.py`, `tests/test_install.py`, `tests/test_checkpoint_v060.py`
**Change:**
- Replace (do not stack beside) the old `Ins` rests-only bullet in `SKILL.md` with the accepted rule: `Ins` is an optional monophonic line from the bank for intro/interlude/outro/answer blocks; rests are valid when not needed; no chords and no multi-instrument arrangement; style words are advisory; no quota or hidden requirement. Add the short optional `instrument` plan snippet and the tool line for `retrieve`/`plan_worksheet --instrument` where the quick path explains tools, keeping the writing path compact.
- Update the input/output contract and export docs to reflect that `score.abc` may carry notes in `Ins` when the plan requests them, and still has final `Z|` in both voices; remove/replace every "سكتات كاملة فقط" rule statement and every claim that instrument style words never yield notes (replace with the new trigger wording). Update the worked example only if needed to show the two-voice option; default example stays truthful.
- Update `install.sh` allowlist to include `bank/instrument_cards.jsonl`; keep `scripts/instrument_bank.py`, `bank/instrument_phrases.jsonl`, and `bank/instrument_bank_report.json` repo-only and label them. `tests/test_install.py` checks fresh install includes instrument cards and that retrieve/worksheet run from installed copy.
- Replace the old doc-test assertions that require "سكتات كاملة فقط" with assertions for the new role wording, optional trigger, no-chord/no-arrangement limit, and absence of the old rule phrase in `SKILL.md`/export docs. Add a docs consistency check for no remaining "rests only"/"سكتات فقط" contradiction.
**Tests:** `tests/test_skill_docs.py` passes with new terms and explicitly asserts old phrase is gone; `tests/test_install.py` passes and installed package contains `instrument_cards.jsonl`, `review.py`, checker doc, not build scripts; fresh-install smoke retrieves an instrument card; `tests/test_checkpoint_v060.py` passes without weakened assertions; grep check finds no stale rest-only rule in installed docs; docs list/index links valid.
**Done when:** skill/docs describe the optional instrument line in one place each without contradiction, install boundary is correct, and all doc/install/checkpoint tests pass.

### W6 — Validation record and release (P0)

**Files:** `reports/v011_validation.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, `docs/archive/PLAN-v0.11.0.md`, `docs/README.md`, `README.md`, `PROGRESS.md`; release config list/entitlements if any
**Change:** Run full suites and deterministic replay checks: (a) every saved default fixture/v0.10.0 plan with no `instrument` produces byte-identical `work.abc`/`manifest.json`/`score.abc`/sidecar; (b) one fixture with A instrument card and one with C instrument card compiles, verifies provenance, passes `check.py --gate` and `yue2_check`; (c) vocal warnings/metrics on a control score are unchanged; (d) checkpoint test green. Record commands/results and sample card counts/excerpt checks in `reports/v011_validation.md`. Reread every changed doc top to bottom for rot/contradiction/confusion; fix by replacing old text. Update `CHANGELOG.md`, add §9 decision rows to `docs/DECISIONS.md`, move plan to `docs/archive/`, update README indexes, set `PROGRESS.md` to done. Run full suite, tag `v0.11.0`, merge `release/v0.11.0` into `main`, push branch/tag/main, verify `main` and tag point at release commit.
**Tests:** `python3 -m unittest discover -s tests -p 'test_*.py'` green; `python3 -m unittest discover -s scripts -p 'test_*.py'` green; `tests/test_checkpoint_v060.py` green; `tests/test_install.py` green; replay byte-equality report has pass=true for all default fixtures; one A and one C two-voice score pass `yue2_check` and `check.py --gate`.
**Done when:** all evidence recorded, docs reread and clean, release tagged and merged into `main` and pushed, `PROGRESS.md` current (including the owner listening note as next optional step, not a release blocker).

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.11.0`, target branch `main`, baseline tag `pre-v0.11.0`, release tag `v0.11.0`.
- **Start:** check push access; never print or save tokens. Commit a dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/v0.11.0` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit it, except: new/updated `bank/instrument_cards.jsonl`, `bank/instrument_phrases.jsonl`, `bank/instrument_bank_report.json`, `reports/v011_instrument_sample.md`, and `reports/v011_validation.md` when intentionally produced by W1/W6. Do not commit `data/yt_abc/` downloads (gitignored).
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.11.0` |
| C1 instrument material | W1 | none |
| C2 optional instrument path | W2–W4 | none |
| C3 docs and boundary | W5 | none |
| C4 release | W6 | `v0.11.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 instrument material and bank | W0 |
| 3 | W2 retrieval/worksheet opt-in | W1 |
| 4 | W3 plan/compile/provenance | W1, W2 |
| 5 | W4 export/check/review | W3 |
| 6 | W5 skill/docs/install/tests | W2–W4 |
| 7 | W6 validation and release | W1–W5 |

## 7. Out of scope

- **Simultaneous accompaniment under singing.** The corpus is mostly alternating blocks/responses (11 simultaneous note events in A); revisit only after owner listening and with a separate design.
- **Chords, multi-instrument arrangement, band/choir parts.** `Ins` remains one monophonic line and no chord symbols.
- **Free instrumental composition outside the bank.** The agent chooses/adapts cards or leaves rests; no auto-arranger.
- **Mandatory instrument or rest quota.** No new gate, warning, threshold, or `full_bank` target for `Ins`.
- **Instrumental thresholds/warnings and instrument copy guard.** Vocal thresholds/review unchanged; revisit with evidence.
- **Changes to `refs/`, vocal bank files, `thresholds.json`, `review.py` semantics, `copy_guard.py`, v0.6.0 checkpoint, or default export.**
- **Tier B or more YT500 data.** Not needed for this first optional line; C human cards are included, B stays deferred.
- **Owner listening promotion.** Trial with/without instrument happens after release; no claim of beauty or preference from tests.

## 8. Definition of done

- [ ] W1: A and C instrument cards exist in new bank files, every excerpt validates/re-reads strictly, audition sample exists, existing bank/ref files unchanged.
- [ ] W2: instrument retrieval/worksheet is opt-in and default retrieval/worksheet output is byte-identical.
- [ ] W3: optional `instrument` plan block compiles/verifies into aligned two-voice work file; default no-instrument work/manifest byte-identical.
- [ ] W4: exporter carries `Ins` notes; `yue2_check` and `check.py --gate` pass valid two-voice and reject broken `Ins`; vocal warnings/metrics unchanged; default score/sidecar byte-identical.
- [ ] W5: `SKILL.md`/docs no longer enforce rests-only, describe optional bank line and limits without contradiction; install includes instrument cards and fresh-install smoke passes.
- [ ] W6: validation report records default replay equality and A/C two-voice passes; full suite green; changed docs reread; version/changelog/decisions updated; plan archived; release tagged and merged into `main` and pushed; `PROGRESS.md` current.
- [ ] Full suite is green and changed docs are reread.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-28 | Add optional monophonic `Ins` line from bank cards (A and C) for independent intro/interlude/outro/answer blocks between lyric lines; visible when relevant, no quota/warning/penalty; rests remain valid. | accepted by owner |
| 2026-12-28 | Simultaneous accompaniment under singing is out of scope for v0.11.0; independent blocks only; no chords/multi-instrument arrangement. | accepted by owner |
| 2026-12-28 | Instrument material is bank-only (no free instrumental composition); cards are complete 1–4 bar phrases in separate installed file with tier tags A/C. | accepted by owner |
| 2026-12-28 | Instrument provenance is separate from vocal `full_bank`/`partial_bank`/bank shares; adding instrument notes never changes vocal shares. | accepted by owner |
| 2026-12-28 | Structural gate validates both voices; warnings/thresholds/review stay on vocal line; instrument info in review is advisory information only. | accepted by owner |
| 2026-12-28 | Stability guard: plans without `instrument` produce byte-identical work/manifest/score/sidecar as v0.10.0; vocal bank, `refs/`, thresholds, review separation, and v0.6.0 checkpoint unchanged. | accepted by owner |
