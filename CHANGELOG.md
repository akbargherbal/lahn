# Changelog

## v0.2.0 — 2026-12-25

Fixes and tools from the second agent feedback review. No hard gate was relaxed, no automatic melody choice was added, and the phrase cap/copy guard stay unchanged.

### Correctness and tokenization
- `check.py`: fixed native key tracking for the exported header order (`V: Vocal`, `V: Ins`, `K:...`) and per-voice mid-score key changes, so authoring-mode and native-mode maqam counts agree. Added a regression test that exports a Bb/Ajam work file and asserts zero outside-scale notes in both modes.
- `abclib.py`: added `syllabify_tokens(text)` for a whole line (whitespace-safe `w:` tokens), keeping `syllabify` per-word; `line_helper.py syllabify` now uses it. Docs point to the right function.

### Librarian
- `retrieve.py`: added `--brief` for a compact row per candidate (`id`, `type`, `score`, one-line `why`, key handle, minimal type summary/preview). Full payload remains available without `--brief`; `--out` writes what is printed; batch nested responses are briefed too.

### Plan compiler and provenance
- New `scripts/plan_compile.py`: mechanical plan → `work.abc` compiler. The agent supplies chosen rhythm/contour/cadence cards (or explicit steps/templates), `start_midi`, melisma positions, and/or free notes with a reason. The compiler applies the chosen data deterministically, splits bars, adds ties, builds `w:`, validates counts/range 40–96, writes `% section:`/`% provenance:` from actual operations, optional score-level provenance for blueprint/motif notes, and a `--manifest` JSON with per-line source/cards/transforms/hashes. Infeasible plans fail with a clear error.
- New `scripts/verify_provenance.py`: recompiles the plan deterministically and compares every work-file line block (section/provenance/music/`w:`) against the expected output; reports `verified_share`, `bank_line_share`, `free_line_share`, and issues; exit 0/1/2 for pass/mismatch/unreadable.
- `install.sh`: installs `plan_compile.py` and `verify_provenance.py`; install tests run them from a temp project.
- `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `README.md`: document the brief view, plan schema, and provenance verification; keep the mechanical-only rule.

### Tests
- `test_check.py`: PASS (including `native_key_header_order` 0/0 outside).
- `test_retrieve.py`: 52/52 + 17/17 CLI PASS (`brief_line`, `brief_batch` added).
- `test_yue2.py`: 52/52 PASS.
- `test_phase4b.py`: 108/108 PASS.
- `test_line_helper.py`: 7/7 PASS.
- `test_plan_compile.py`: 5/5 PASS.
- `test_verify_provenance.py`: 4/4 PASS.
- `tests/test_install.py`: 9/9 PASS.
- `tests/test_skill_docs.py`: 4/4 PASS.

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
