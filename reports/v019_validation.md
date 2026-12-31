# Validation record — v0.19.0

**Date:** 2026-12-31 · **Branch:** `main` (fast-forward merge of `study/v0.19-vision` at `f6227f5`) · **Base:** `main` at `16d34b6` (v0.18.0).

**Owner request:** the owner reviewed v0.19.0 as good and deserving merge into `main`, asked to verify the Claude package first, and then asked to merge and push to GitHub.

## What changed

- **W3-b — free vision note before numeric tools:** `SKILL.md` and stage 0 of `docs/ai_agent_workflow.md` ask for a short visible note in the reply after reading the poem and skill and before the first plan/worksheet script: how the song opens, where the ear needs a breath or space, where the peak is, how it closes, and the role of instrument or silence. No template, fixed length, required keys, numeric target, or gate; the safe valid choice stays available.
- **D1 — documentation coherence:** `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, `docs/skill/مثال-كامل.md`, `docs/ai_agent_workflow.md`, and `docs/الفاحص-والعتبات.md` now describe `answer_options` beside `answer`, use actual worksheet field names (`source_n_syllables`, `feasible_for_line`, option/segment keys), attribute `--by-line`/`--compare` to `check.py` while `review.py` includes them in its full report, state instrument optionality once with one advisory distribution sentence, split long worksheet/`choices.json` paragraphs, keep the placeholder meta note only in the worked example, and put the exact W3 paragraph first under the path heading.
- **Skipped/deferred:** W2 was skipped after W3 evidence. W4 and W5 were not run separately before the owner-approved release; their remaining items are recorded in `docs/ملاحظات-الإصدار-القادم.md`.

## Evidence

- W3-b two runs on `im_qais_kurd_01` (`deepseek/deepseek-flash`, 2026-12-31 18:19–18:28 UTC) wrote visible notes before any skill script and followed poem-specific claims; both pass provenance/gate/YuE2. Details: `studies/im_qais_kurd_01/experiments/w3_vision_note.md`, `w3_vision_3/`, `w3_vision_4/`.
- Documentation guard `test_v019_answer_options_and_review_flag_attribution_docs` checks the corrected fields and that `review.py` has no `--by-line`/`--compare` flags.
- D1 baseline suites: `test_skill_docs.py` 33 OK; `tests` 66 OK (110.4 s); `scripts` 179 OK (1 skipped, 370.7 s).

## Claude package check

- Correct command: `bash install.sh --claude --out /content/lahn.zip` (a trailing path argument without `--out` is rejected by design).
- Built package: 29 files, 7,803,797 archive bytes (7.5 MB), 9,267,136 uncompressed entry bytes; `SKILL.md` once at root, gzip bank files, `refs.jsonl.gz` with 354 refs, no nested ZIP, no plain `refs/` directory, no plain bank copies.
- Extracted compressed-only smoke checks passed: `retrieve.py` status ok, `check.py` accepted (exit 0) on `w3_vision_4/score.abc`, `yue2_check.py` ok, `review.py --schema` flags exclude `--by-line`/`--compare`; no `__pycache__` or `.pyc` in the extracted tree.
- Tests: `tests/test_install.py` 13 OK (156.3 s); `scripts/test_compressed_layout.py` 11 OK (174.6 s).

## Boundaries preserved

- No change to code, bank, refs, thresholds, structural gate, music logic, phrase-first material, optional instrument, accompaniment-under-vocals constraint, `join_lines`, YuE2 output, or plain/compressed export layouts.
- No instrument quota, musical-quality gate, bank edit, or hand-tuned score.

## Suites on final release docs

- `python3 -m unittest discover -s tests -p 'test_skill_docs.py'` → **33 OK** (5.3 s)
- `python3 -m unittest discover -s tests -p 'test_*.py'` → **66 OK** (186.7 s)
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **179 OK (1 skipped)** (598.9 s)

## Release state

- Version bumped 0.18.0 → 0.19.0 in `SKILL.md`; `CHANGELOG.md`, `README.md`, `docs/README.md`, `PROGRESS.md`, and `docs/DECISIONS.md` updated; next-release notes rewritten for v0.20.
- Plan archived at `docs/archive/PLAN-v0.19.0.md`; `study/v0.19-vision` merged into `main` (fast-forward); tag `v0.19.0` and `main` pushed to GitHub; working branch `main`.
