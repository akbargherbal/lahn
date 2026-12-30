# Validation record — v0.17.0

**Date:** 2026-12-30 · **Branch:** `release/v0.17.0` · **Base:** `main` at `18123fe` (tag `v0.16.0`), baseline tag `pre-v0.17.0`.

**Owner request:** fix the verified worksheet diversification, own-poem source leak, worked-example ID leak, and maqam/export defects from the four session-analysis reports; preserve the v0.15.0 quality checkpoint (including v0.6.0 winning behavior), phrase-first material, scale mapping, structural gate, post-write review separation, bank/refs/thresholds, manual choice, and plain OpenCode/compressed claude.ai exports.

## W0 — Baseline and branch

- Baseline before edits: `python3 -m unittest discover -s tests -p 'test_*.py'` → **62 OK** (101.9 s); `python3 -m unittest discover -s scripts -p 'test_*.py'` → **175 OK (1 skipped)**.
- Branch `release/v0.17.0` from `main` at `18123fe`, tag `pre-v0.17.0`, plan at `docs/archive/PLAN-v0.17.0.md`.

## W1 — Seeded worksheet diversification and own-poem ref exclusion

- `scripts/plan_worksheet.py`:
  - Added `--seed` and input header `seed`; default is a random integer recorded in `header.seed`. Same seed/input reproduces identical JSON; seed changes only tie-break order in the phrase panel pool/shortlist and instrument candidate retrieval (via private `_seed` tie-break in `retrieve.Librarian.group`, no score/ranking change).
  - `_panel_cache_key` now includes seed, excluded refs and used ids; panel reuse across runs cannot mix cached material.
  - Added Arabic line normalization (diacritics/tatweel/punctuation stripped; hamza/alef/teh marbuta/yeh unified; case folded; whitespace collapsed) and own-poem ref detection through `abclib.RefReader` (plain `refs/` or `refs.jsonl.gz`), run on all input lines before `--lines` filtering.
  - Excluded matching refs from phrase pools and all worksheet retrieval (including instrument cards) and recorded sorted `header.excluded_refs`; summary header shows `seed` and `excluded_refs`; schema updated.
  - Updated pool/shortlist rule text and docs (`SKILL.md`, `docs/skill/مرجع-الأدوات.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/مثال-كامل.md`) truthfully.
- Focused tests: `scripts/test_plan_worksheet.py` covers same-seed reproducibility after different runs, different-seed differences in phrase pool/shortlist and instrument candidates, random seed recording/fixing, CLI `--seed` override and invalid seed, cache isolation, neutral-line no-exclusion, normalized Arabic matching, excluded refs absent from all candidate kinds, and compressed `refs.jsonl.gz` matching.
- End-to-end poem validation on the actual report inputs (verse lines extracted):
  - Antara (`kurd_982e3dca.txt`, 28 verse lines) → `header.excluded_refs = ["ref_028", "ref_104", "ref_106", "ref_107"]`, no excluded ref in phrase panels or instrument candidates.
  - Imru' al-Qais (`kurd_im_qais_night_wolf.txt`, 26 verse lines) → `header.excluded_refs = ["ref_112"]`, no excluded ref in phrase panels or instrument candidates.
  - Fixed seed `12345` recorded in both; rerunning the same seed/input gives byte-identical output; different seeds produce different shortlist/instrument candidate ids.

## W2 — Unified modal key parsing and export mapping

- `scripts/abclib.py`: unified key tokenization (`_key_parts`, `normalize_key_field`), extended `parse_key_scale`/`_SCALE_MODES` (Kurd/Nahawand/Hijaz/Ajam plus `phr`/`phrygian`, trailing punctuation, parentheticals, leading `K:`, underscores), made `key_alternations` follow parsed major/minor class, preserved full modal `K:` values in `read_abc` (standalone and inline) while ignoring trailing ABC attributes, and made `card_source_key` capture/normalize the full K value.
- `scripts/yue2_export.py`: `native_key` normalizes before mode detection and maps modal keys by tonic/mode: `D Kurd`/`D Nahawand`/`D Hijaz`/`Dphr`(and `Phrygian`) → `Dm` (or enharmonic minor on that tonic, e.g. `D# Kurd` → `D#m`); `D Ajam` → `D`; all `yue2_abc.KEYS` and existing standard keys remain supported. Sidecar keeps full `source.initial_key`, mapped `source.native_key`, and `key_was_remapped`.
- Focused tests: `scripts/test_yue2.py` 66/66 PASS (adds modal parse/export/sidecar/roundtrip cases, `read_abc` standalone+inline K preservation, `card_source_key`); `scripts/test_plan_compile.py` adds planner/compiler modal parity (`D Kurd` == `Dphr`, `D Nahawand` == `Dm`, work ABC keeps plan key).
- CLI end-to-end validation plan (`key: "D Kurd"`, `scale_map: "diatonic"`, bank `rt:00003` + `ct:ref_037:L01`):
  - `plan_compile.py`: rc 0, `work.abc` contains `K:D Kurd`.
  - `check.py work.abc --gate --compact`: rc 0, `"status": "accepted"`.
  - `yue2_export.py`: rc 0, `score.abc` contains `K:Dm`; sidecar `source = {initial_key: "D Kurd", native_key: "Dm", key_was_remapped: true}`.
  - `yue2_check.py score.abc --compact`: rc 0, `"ok": true`.
  - `check.py score.abc --gate --compact --sidecar ...`: rc 0, `"status": "accepted"`, dialect `yue2-native`.

## W3 — Anonymized worked examples, doc guards, and tests

- Replaced real card/instrument/ref IDs in `docs/skill/مثال-كامل.md`, `docs/مثال-كامل.md`, `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, and `docs/skill/بطاقات-البنك.md` with consistent placeholders: `P1`…`P9` for the nine worked-example phrase cards, `I1`…`I4` for the four instrument cards, `P10`/`P11` in the dev snippet, and generic `ref_NNN:eNN` / `ip:ref_NNN:NNN` shapes in schema/reference examples. `rt:00889` replaced by `rt:NNNNN`; card-reference JSON is labeled as an anonymized shape example.
- Kept the worked example's real numeric results (24 lines, 4 instrument blocks, 9 cards, 70 melisma positions, 24/24 natural starts, 406/88 notes, 79→80 bars, 237/240 s) and flow truthful; added notes that placeholders are not real cards.
- `tests/test_skill_docs.py`: added internal placeholder↔real mapping fixture and helpers; expands doc choices before assemble/compile/verify/export tests and anonymizes the displayed verify brief for comparison; replaced the real-card lookup test with an anonymized-shape test; added a guard that production docs and the example docs contain no real-looking card/ref IDs (allowing documented `…` formats).
- Focused `tests/test_skill_docs.py` → **30 OK** (before final release version/doc edits; rerun planned in final suite).

## W4 — Release docs, version, merge and push

- `SKILL.md` metadata version `0.17.0`; `CHANGELOG.md` entry added; decision rows appended to `docs/DECISIONS.md`; `docs/ملاحظات-الإصدار-القادم.md` cleared to its management rule and rewritten for the next release; `README.md` and `docs/README.md` current version/plan/report links updated; plan archived at `docs/archive/PLAN-v0.17.0.md`.
- Reread `SKILL.md` top to bottom as a fresh reader and reread changed docs (`docs/skill/مرجع-الأدوات.md`, `docs/skill/بطاقات-البنك.md`, `docs/skill/مثال-كامل.md`, `docs/مثال-كامل.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/ملاحظات-الإصدار-القادم.md`, `docs/DECISIONS.md`, `README.md`, `docs/README.md`); corrected the worked-example choices note and added the worksheet seed/exclusion bullet.

### Suites

- Final post-fix `python3 -m unittest discover -s tests -p 'test_*.py'` → **63 OK** (172.3 s; slower due to concurrent background validation).
- Final post-fix `python3 -m unittest discover -s scripts -p 'test_*.py'` → **178 OK (1 skipped)** (518.4 s; includes new worksheet seed/exclusion and modal key tests; `scripts/test_plan_assemble.py` updated to use a seeded worksheet option with an attached answer instead of assuming one fixed card in the random pool).
- Focused: `scripts/test_yue2.py` **66/66 PASS**; `scripts/test_plan_compile.py` modal parity test OK; `scripts/test_plan_assemble.py` attached-answer path OK; `scripts/test_plan_worksheet.py` seed/exclusion/duration/summary focused tests OK; `tests/test_skill_docs.py` **30 OK** (9.5 s).

### Release state

- `release/v0.17.0` merged into `main` (fast-forward), tag `v0.17.0` created and pushed with `main`; remote verification recorded in `PROGRESS.md` and the final reply. No generated worksheet/score/zip output committed; source bank/refs/thresholds unchanged (working tree clean before release commit except listed source/test/doc/report changes).
