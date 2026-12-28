# v0.11.0 — validation record

**Date:** 2026-12-28
**Branch:** `release/v0.11.0` (base `pre-v0.11.0` = `b9d8b1f`, v0.10.0)
**Scope:** deterministic replay of default vocal-only outputs against v0.10.0, A/C two-voice pipeline fixtures, review information-only check, and full suite results. No audio listening, no beauty claim, and no session-savings claim.

## 1. Full suites and component tests

| Command | Result |
|---|---|
| `python3 -m unittest discover -s tests -p 'test_*.py'` | **50 tests OK** |
| `python3 -m unittest discover -s scripts -p 'test_*.py'` | **150 tests OK** (1 skipped) |
| `python3 scripts/test_retrieve.py` | **80/80 tests + 25/25 CLI PASS** (run after W2; retrieve/worksheet code unchanged afterward) |
| `python3 scripts/test_yue2.py` | **61/61 PASS** |
| `python3 scripts/test_check.py` | **PASS** (heldout 100%, 174/174 structural defects rejected, 12/12 warning seeds) |
| `python3 scripts/test_instrument_bank.py` | **9/9 OK** (included in scripts suite) |
| `python3 tests/test_install.py` | **10 OK** (fresh install includes `bank/instrument_cards.jsonl`, runs instrument retrieve/worksheet) |
| `python3 tests/test_skill_docs.py` | **20 OK** (includes no-rests-only contradiction check) |
| `python3 tests/test_checkpoint_v060.py` | **7 OK** (checkpoint default has no instrument side effects) |

## 2. Default vocal-only replay against v0.10.0

Baseline scripts were extracted from `pre-v0.11.0` (`git show pre-v0.11.0:scripts/<file>`), and current scripts were run on the same plans/bank/thresholds. `plan_compile` produced work.abc + manifest; `yue2_export` produced score.abc + sidecar; `check.py` full reports were compared with explicit `--thresholds thresholds.json`.

| Fixture | work.abc identical | manifest identical | score.abc identical | sidecar identical | check work/score identical |
|---|---|---|---|---|---|
| `scores/v022_smoke/plan.json` (saved legacy plan) | yes | yes | yes | yes | yes/yes (accepted, 9 warnings) |
| `base_plan` (rhythm/contour/cadence/free) | yes | yes | yes | yes | yes/yes (accepted, 7 warnings) |
| `phrase_plan` (v0.6.0 checkpoint phrase plan) | yes | yes | yes | yes | yes/yes (accepted, 8 warnings) |
| `base_plan` with `join_lines: true` | yes | yes | yes | yes | yes/yes (accepted, 9 warnings) |

Representative hashes of current no-instrument outputs (short):
- `base_plan`: work.abc `c19b49517c72144a`, score.abc `847ee12bd39c8223`
- `phrase_plan`: work.abc `9c1c21048ca40488`, score.abc `cbe1ce552de24ad0`
- `v022_smoke`: work.abc `b6761b42b0dfd8f4`, score.abc `ee682b5e21a4ce6e`
- `join_lines_plan`: work.abc `2006285213d64775`, score.abc `4bdca4a129a947d6`

No instrument notes enter vocal `full_bank`/`partial_bank`/bank shares; v0.11.0 native two-voice checks keep vocal metrics/warnings equal to the same vocal bars with `Ins` replaced by rests (covered by `test_two_voice_export_has_aligned_ins_notes_and_sidecar`).

## 3. Two-voice fixtures from A and C cards

Each fixture compiles a plan with two independent blocks (`intro before_line 1`, `interlude after_line 1`) using a real card, then verifies provenance, work gate, export, native gate, sidecar, and review.

| Fixture | Card | Tier | Added bars / Ins notes | Verify | Work gate | yue2_check | Native gate | Sidecar `ins_notes_added` | Review `instrument` |
|---|---|---|---:|---|---|---|---|---|---|
| A | `ip:ref_001:001` (Fm, 4/4, 4 bars) | A | 8 / 32 | pass (2/2 blocks, bar alignment true) | accepted, 0 errors | ok | accepted, 0 errors | true, 32 notes | present, `info_only=true`, no `ins_` advisory |
| C | `ip:yt_-IqPTB_4SI0:001` (Em, 4/4, 4 bars) | C | 8 / 40 | pass (2/2 blocks, bar alignment true) | accepted, 0 errors | ok | accepted, 0 errors | true, 40 notes | present, `info_only=true`, no `ins_` advisory |

Factory/bank checks:
- `bank/instrument_cards.jsonl`: **8,837 cards** = 2,468 A + 6,369 C; roles: intro 1,924, answer 3,221, interlude 2,790, outro 902; bars 1–4; `all_cards_validated: true` using `abclib.read_abc(strict=True, require_lyrics=False)` (no chords, no `w:`, exact bar/event comparison).
- Sources: A 177/177 parsed tracks (28,959 source notes); C 491 tracks with ABC parsed (490 with Ins notes, 1 with no Ins notes rejected; 126,159 sounding Ins notes after tie merging; metadata total 127,839 tokens before tie merging).
- Audition sample: 12 deterministic cards (6 A + 6 C) in `reports/v011_instrument_sample.md`; no audio files committed.

## 4. Limits and next step

- Deterministic tests and replay prove structure, byte-equality of defaults, and bank validation; they do not prove musical beauty or that an owner prefers a score with instrument.
- Only the two A/C sample fixtures above were run end-to-end in this record; the rest of the 8,837 cards were validated structurally during the bank build, not listened to one by one.
- No simultaneous accompaniment under singing, no chords/multi-instrument arrangement, no free instrumental composition, no B cards, no new thresholds or warnings, no change to `refs/`, vocal bank, `thresholds.json`, or v0.6.0 checkpoint.
- Next optional step: owner listening with a score with instrument and one without, plus the normal trial on another VM with the philosophy checklist; those are not release blockers.
