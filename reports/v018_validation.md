# Validation record — v0.18.0

**Date:** 2026-12-31 · **Branch:** `study/im-qais-kurd-01` merged into `main` · **Base:** `main` at `f8f9805` (v0.17.0).

**Owner request:** merge the better `study/im-qais-kurd-01` changes once into `main` and switch the working branch to `main`; v0.19 planning starts from the recorded notes and the remaining listening questions.

## What changed

- **W3 — handover visibility:** `plan_worksheet.py` shows `trailing_rest_16` on instrument/answer entries and the summary, with a plain handover note (`tr>` or `entry_rest_16 > 0` on the next sung line). No automatic choice or file write.
- **W4a — varied answer options:** `answer_options` lists up to three optional same-track, same-meter answer cards with distinct bar lengths (shortest/middle/longest where present), each with its own ready `instrument_block`; `answer` stays the shortest-first option.
- **W6 — conditional distribution guidance:** one paragraph in `SKILL.md` tells the writer, if using instrument, to distribute blocks across the song and vary lengths/positions; no quota, warning, gate, or required instrument.
- **W7 — example framing:** the Qamar Baghdad example is labeled one valid choice, not a template or standard; its 4-block instrument shape is explicitly one option.
- **Reverted/skipped:** W2 (wording-only handover) and W5 (chained blocks) were reverted; W8 (extra review numbers) was skipped.

## Study evidence

- Case `im_qais_kurd_01`: W7 run 2 used for the real listening, 79 bars at 72 BPM, 5 blocks, instrument share 18.99%, 0 cut transitions of 4, longest vocal-only 27 bars (90.0 s).
- W3 repeats: 0 cut entries of 4 in each run versus 2/2 in the control.
- W4 runs selected longer answers (2–4 bars).
- W6 repeats: 6 blocks, instrument shares 14.77% and 20.88%; the paragraph is kept but flagged in `docs/ملاحظات-الإصدار-القادم.md` for v0.19 review with listening evidence.
- W7 repeats still varied shape (5–6 blocks, 18.84–18.99% instrument share, 0 cut transitions).
- Cross-case `dsl_hijaz_01`: 4→6 blocks, 11.63%→18.48% instrument share, blocks `[4,1,3,2]`→`[4,1,4,3,2,3]`, zero-gap transitions 3/3→1/5, longest vocal-only 34→30 bars; gates, provenance 28/28, and YuE2 native check passed.
- Export parity: 11/11 plain-vs-compressed checks equal; compressed package ran without plain files or `__pycache__`.
- Full details: `studies/im_qais_kurd_01/handoff.md`, `studies/im_qais_kurd_01/metrics.md`, `studies/im_qais_kurd_01/validation/dsl_hijaz_01/report.md`, `studies/im_qais_kurd_01/validation/export_parity.md`.

## Owner listening and promotion

- The synth A/B pair was not blind (owner recognized the baseline `B` before opening the map), so it was discarded as a verdict.
- Owner generated and heard 3 real YuE2 takes from `studies/im_qais_kurd_01/experiments/w7_run2/score.abc`.
- Q1 answer: the vocal entry after the intro improved and is not sudden; the intro is short (score intro is 4 bars at 72 BPM = 13.33 s; owner mentioned about 20 s as a want, not a rule).
- The owner judged the branch better than v0.17.0 and approved merging it once into `main`. Q2–Q12 remain open for v0.19 in `studies/im_qais_kurd_01/listening_questions_after_real_generation.md` and `docs/ملاحظات-الإصدار-القادم.md`.

## Boundaries preserved

- No change to bank/`refs/`/thresholds, structural gate, music logic, phrase-first material, optional instrument, constraint 3 (no accompaniment under vocals), `join_lines`, YuE2 output, or plain/compressed export layouts.
- No instrument quota, musical-quality gate, bank edit, or hand-tuned score.

## Suites

- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **179 OK (1 skipped)** (586.3 s) on the final code.
- `python3 -m unittest discover -s tests -p 'test_*.py'` → **64 OK** (101.9 s, rerun after adding this report).

## Release state

- Version bumped 0.17.0 → 0.18.0 in `SKILL.md`; `CHANGELOG.md`, `README.md`, `docs/README.md`, `PROGRESS.md`, `docs/DECISIONS.md`, and `AGENTS.md` updated.
- Plan archived at `docs/archive/PLAN-v0.18.0.md`; v0.19 notes remain in `docs/ملاحظات-الإصدار-القادم.md`.
- `study/im-qais-kurd-01` merged into `main` (fast-forward); working branch is `main`.
