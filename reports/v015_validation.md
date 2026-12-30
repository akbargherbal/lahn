# Validation record — v0.15.0

**Date:** 2026-12-30 · **Branch:** `release/v0.15.0` · **Base:** `main` at `5118b28` (post-v0.14.0), baseline tag `pre-v0.15.0`.

**Owner instruction:** approved the plan and later instructed «أكمل للنهاية وادمج على Main», authorizing the optional W5 summary fix and the release merge/push.

## W0–W1 — Baseline, branch, evidence, and notes

- Baseline on `release/v0.15.0` from `main` at `5118b28`: `tests` **58 OK**; `scripts` **164 OK (1 skipped)**.
- Imported `studies/qamar_baghdad/own_score/` evidence and the approved plan; `docs/ملاحظات-الإصدار-القادم.md` rewritten cleanly from the Track 2 result and owner clarifications. No stale «لم يبدأ», old-example, absolute style-prompt, or 100%-bank-failure claims remain.

## W2 — `SKILL.md` and production docs

- Rewrote `SKILL.md` as one coherent guide: style prompt as generator-oriented negotiable context with writer tradeoffs; tags as guidance; only Arabic verses fixed; adding music between verses encouraged; worksheet as a library/menu not a form; cards as raw material; positive optional breathing/character; prompt/tags not an instrument-option trigger; internal repetition clarified as musical form while reuse stays optional.
- Aligned `docs/skill/دليل-الكتابة.md` (cards-as-raw-material, prompt/tags, positive breathing, advisory common-mistakes list), `docs/skill/بطاقات-البنك.md` (menu wording, `full_bank` provenance not quality, prompt/tags, optional instrument), and `docs/skill/مرجع-الأدوات.md` (summary fallback, prompt/tags, optionality).
- Fresh-reader top-to-bottom pass over `SKILL.md`: checked overlaps, contradictions, rot, and confusing wording; clarified repetition vs reuse and kept required contract terms. Existing `test_skill_docs` guards remained green after production-doc alignment.
- Metrics at release: `SKILL.md` **143 lines, 31,569 chars**, 6 step headings, 8 code blocks.

## W3 — Good-way-vs-poor-way Qamar example

- Replaced the old three-line example in `docs/skill/مثال-كامل.md` and `docs/مثال-كامل.md` with the 24-line «قمر بغداد» walkthrough; old example strings/cards and `مثال توضيحي قصير` removed from production docs and examples.
- Production example: 545 lines / 19,376 chars; includes scaffold (`4/4`, `Dm`, `80`, climax 21, calm 3), worksheet/reading notes, full embedded 24-line `choices.json` (4 instrument blocks, 9 cards, 70 melisma positions), compile summary, verify brief, gate/export results, and the good-vs-poor contrast. Development example: 595 lines / 21,983 chars; adds the fuller evidence table, first-pass vs revised pass, limits, 12-TET, copy-guard open policy, and summary friction.
- Both examples frame the Qamar score as **one good way**, not an ideal/perfect/standard, with explicit limits (100% bank material, one card per line, second shaping pass); the weaker `dsl_02` path is shown as warnings not rules (210.0 s, 380 Vocal, 46 Ins/6 bars, 3 blocks/no answer, 2/24 natural starts, A3, in-session review loop).

## W4 — Tests, references, and guards

- Updated `tests/test_skill_docs.py`: extracts embedded Qamar choices from both docs and matches `studies/qamar_baghdad/own_score/choices.json`; scaffolds from `poem.txt` matching `plan.json`; assembles/compiles/verifies, runs `check.py --gate`, `yue2_export.py`, `yue2_check.py`, and score gate; verifies embedded compile summary and verify brief equal actual outputs; checks 24/24 natural starts, 9 unique cards, 70 melismas, 4 blocks including answer after line 2, final sidecar pitch D4 (MIDI 62), 406 Vocal / 88 Ins / 80 bars / 240.0 s; guards good-vs-poor framing, limits, old-example absence, production cleanliness, and no repo-only paths in the production example.
- Updated `README.md` and `docs/README.md` example descriptions; updated production phrase-schema example from the old card to `ref_001:e01`; updated development method wording. `test_checkpoint_v060.py` unchanged.

## W5 — Optional long-summary readability fallback

- `scripts/plan_worksheet.py`: when normal/compact summary exceeds the existing 24,000-character cap, tries a deterministic intermediate fallback first: explicit explanation header, compact one-line facts for shortlisted/reuse options and answers, all option/reuse/answer/line IDs preserved; if even that cannot fit, pure ID index with an explicit reason message. No selection, ranking, threshold, warning, gate, or full-worksheet authority change.
- Actual 24-line Qamar worksheet `--summary --brief --compact` output: **22,581 chars**, contains compact shortlist/reuse facts (`dn=`, `r=`, `ans=`, `reuse_from=`), every panel/option/reuse/answer ID, and no pure-index fallback.
- `scripts/test_plan_worksheet.py`: rich multi-panel fixture stays ≤24,000 chars, keeps every ID, includes compact facts for shortlisted/reuse options and answers, deterministic for `--more` true/false, and with a tiny cap returns the pure ID index with explicit cap reason and every ID. Existing summary tests green.
- Aligned summary wording in `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, and the next-release notes.

## W6 — Reread, validation, and release

### Changed-doc reread

- Reread `SKILL.md` top to bottom after the W5 wording change; checked no overlaps/contradictions/stale terms.
- Reread `docs/ملاحظات-الإصدار-القادم.md`, both example docs, production docs, `README.md`, `docs/README.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, and archived plan for rot, contradiction, and confusion; fixed stale size/metric wording before release.

### Suites and focused checks

- `python3 -m unittest discover -s tests -p 'test_*.py'` → **58 OK** (64.0 s).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **164 OK (1 skipped)** (360.9 s; final W6 run after W5).
- Focused: `test_skill_docs` **28 OK**; `test_worksheet` summary-cap rich fixture test **OK**; production example end-to-end compile/verify/gate/export/yue2_check/score gate **OK**.
- Example sanity commands independently reproduced in `/tmp/opencode/w3`: assemble 24/24 complete; compile 24 `full_bank`, 4 blocks/11 bars/88 notes, nominal 237.0 s, `rest_share_estimate` 0.1872; verify 24/24 lines / 4/4 blocks / `pass: true`; work gate accepted 79 bars/237.0 s; export `yue2_check` ok 406 Vocal/88 Ins/80 bars/240.0 s; score gate accepted 80 bars/240.0 s; sidecar final note MIDI 62 (D4).

### Release state

- Version `0.15.0` in `SKILL.md`, `CHANGELOG.md`, `README.md`, and `docs/README.md`.
- Plan moved to `docs/archive/PLAN-v0.15.0.md`; decision rows added to `docs/DECISIONS.md`.
- Release branch `release/v0.15.0` merged into `main`, tag `v0.15.0` created, both pushed after owner approval; no generated artifacts committed.
