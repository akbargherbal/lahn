# v0.9.0 validation — deterministic replay and preservation

**Date:** 2026-12-28
**Base:** `release/v0.9.0` after W5 (`efded67`), forked from `main` at `3191a03` (v0.8.0).
**Scope:** deterministic tool replay and tests only; no model trial, no listening, no raw session exports committed. Session token/time savings are **not** claimed.

## 1. Suites

Command: `python3 -m unittest discover -s tests -p 'test_*.py'` → **38 tests OK**
Command: `python3 -m unittest discover -s scripts -p 'test_*.py'` → **120 tests OK**

## 2. Replay from saved workspace artifacts

Extracted only workspace outputs from committed `reports/v060_handoff_*.zip` and `reports/v080_handoff_*.zip` into `/tmp/opencode/v090_replay` (raw session JSON not used). Recompiled each saved `plan_002.json` with the v0.9.0 `plan_compile.py`, then ran `verify_provenance.py --brief --compact` and `check.py <work.abc> --gate --compact`.

| Saved run | Header scale map / join | `work.abc` vs saved | `manifest.json` vs saved | Verify / gate |
|---|---|---|---|---|
| v0.8.0 B (`plans/plan_002.json`) | diatonic / default (no `join_lines`) | identical | identical | `verified_share=1.0`, gate accepted |
| v0.6.0 A (`plan_002.json`) | diatonic / default | identical | identical | `verified_share=1.0`, gate accepted |
| v0.8.0 A (`work/plan_002.json`) | diatonic / default | differs on line 26 provenance only: `cadence cd:00028 (last 69), scale_map D#m→D` added; no music lyric/pitch line differs | differs by cadence mapping metadata (`cadence_scale_map` on cadence lines 8/26/29/30) | `verified_share=1.0`, gate accepted |
| v0.6.0 B (`plan_002.json`) | diatonic / default | differs on lines 36, 41, 42 provenance only: `scale_map D#m→D` added to cadence note; no music lyric/pitch line differs | differs by cadence mapping metadata | `verified_share=1.0`, gate accepted |

**Reading:** plans without cadence cards are byte-identical. Existing diatonic plans with cadence cards get the intended W4 diatonic mapping record; in these saved samples the cadence pitches already stayed in scale, so only provenance/manifest mapping metadata changed and both gates stay green. The A-M1 out-of-scale case is covered by the new W4 test and error path below.

## 3. New W1–W5 fixtures (tested in the suites)

- **W1 phrase reuse:** the same 2-segment card used as two complete ordered runs compiles; strict parse, `verify_provenance` `pass`, `check.py --gate` accepted, `yue2_export` valid; dropping the last line of the second run still raises a clear incomplete-run `PlanError` (`scripts/test_plan_compile.py`).
- **W2 `join_lines`:** absent/false keeps default `work.abc`/manifest byte-identical; `join_lines: true` carries an open bar across lines, all parsed bars have full meter, `verify_provenance` and `--gate` pass, `yue2_export`/`yue2_check` pass with section labels aligned; non-boolean rejected (`scripts/test_plan_compile.py`, `scripts/test_plan_assemble.py`, `scripts/test_yue2.py`).
- **W4 cadence mapping:** D-major diatonic fixture with card `cd:00004` maps `[63,62,62]` raw to `[64,62,62]` all in D scale preserving final 62; `cadence.scale_map: "chromatic"` restores raw `[63,62,62]`; A-M1 card `yt_cd:00015` in D major raises an error naming the card, MIDI 72 (C natural), key, and chromatic/card remedies; in-scale unknown-key `yt_cd:00013` still compiles; chromatic opt-out restores old raw `[72,74,74]` (`scripts/test_plan_compile.py`).
- **W5 local trace:** scaffold `--out work/plan.json` from the root creates root `.lahn`; root-level follow-up calls append; failed JSON-stdout and stderr calls store ≤300-char `error`; `flags` preserve `--review`/`--gate`-style options, `--schema` is a probe; summary returns `span_s`, `gap_s`, `probes`, `flags_used`, `failed_calls`, `not_seen`; no-log runs still write nothing (`scripts/test_tool_trace.py`).

## 4. Limits

- Replay is deterministic tool-side evidence only, not a new model session. No claim about token/time savings or musical quality.
- No raw OpenCode session exports or extracted workspaces are committed; scratch stays in `/tmp/opencode`.
- Listening and `R3` remain with the owner; `H4`, H6/H7/H9, H8 `Ins` melody, and mandatory-refrain/counting ideas remain out of scope per `docs/archive/PLAN-v0.9.0.md` §7.
