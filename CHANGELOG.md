# Changelog

## v0.1.1 — 2026-12-25

Fixes from the first agent review of the skill. No hard gate was relaxed.

### Contract and skill wording
- `SKILL.md` rewritten as one clear instruction set (no repeated patches). It now states the input contract: the Arabic lyric lines are fixed in wording, count, and order; English tags and the style prompt are advisory and may be changed or ignored; `Ins` is full-bar rests only; instrumental style is out of scope.
- Documented `abclib.syllabify`, the `_` (melisma) placement rule, line bar length, section-comment rules, and exporter behaviors (final `Z|`, rest-only `Ins`).
- `check.py` commands now pass `--maqam`.
- Step 7–8 state that warnings are signals, not a zero target; no filler rests/`_`/notes to move a number. No approved-to-ignore list.

### Tools
- `yue2_export.py`: provenance comments (`% أصل ...`, `% source ...`) no longer change section labels; explicit `% section: verse` syntax added.
- `check.py`: native mode uses sidecar lyric groups (`--sidecar`) so line warnings match the work file; without a sidecar line-only warnings are skipped. Added `--by-line` diagnostics.
- `retrieve.py`: added `seen` penalty, `batch` multi-need retrieval with cross-request variety, and `locations` echoed for `repair`; repair map covers the 2 new warning codes (18 total).
- New `scripts/line_helper.py`: `syllabify`, `format-line`, and `adapt-phrase` mechanical helpers. No automatic melody choices.
- `install.sh` installs `line_helper.py`.

### Quality guardrails
- New metrics and build-derived warnings: `line_start_pattern_dominant` (same entry/rest offset on most lines) and `melisma_end_dominant` (most lines end with melisma).
- New warning seeds `rest_every_line` and `melisma_every_line` (12 total).
- Existing phase4b scores now show one legacy `melisma_end_dominant` warning each; old baseline shows 16 warnings. Tests accept only that legacy warning.

### Tests
- `test_check.py`: 12/12 seeds, 29/29 heldout refs accepted.
- `test_retrieve.py`: 52/52 + 15/15 CLI.
- `test_yue2.py`: 52/52.
- `test_phase4b.py`: 108/108.
- `test_line_helper.py`: 6/6.
- `tests/test_install.py`: 9/9.
- `tests/test_skill_docs.py`: 3/3.

## v0.1.0

Initial baseline: A-tier refs and bank, librarian, thresholds and checker, YuE2 export, phase4b scores and A/B kit.
