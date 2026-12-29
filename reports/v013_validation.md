# Validation record — v0.13.0

**Date:** 2026-12-29 · **Branch:** `release/v0.13.0` · **Base:** `main` at `6f5f31c` (v0.12.0), baseline tag `pre-v0.13.0`.

## Commands and results

| Check | Command | Result |
|---|---|---|
| Full tests suite | `python3 -m unittest discover -s tests -p 'test_*.py'` | **53 tests OK** (95.6 s) |
| Full scripts suite | `python3 -m unittest discover -s scripts -p 'test_*.py'` | **161 tests OK (1 skipped)** |
| Worksheet focused | `python3 -m unittest discover -s scripts -p 'test_plan_worksheet.py'` | **34 tests OK** (187.9 s) |
| Doc tests + guards | `python3 -m unittest discover -s tests -p 'test_skill_docs.py'` | **23 tests OK** |
| Bank/doc text tests | `python3 -m unittest discover -s tests -p 'test_bank_text.py'` | **2 tests OK** |
| Checkpoint v0.6.0 | `python3 -m unittest discover -s tests -p 'test_checkpoint_v060.py'` | **7 tests OK** |
| Worked example compile | included in `test_skill_docs.py` (`test_worked_example_matches_compiled_plan`) | **OK** |

`scripts/test_plan_worksheet.py` setup loads instrument cards (`ensure_instrument_cards()`) so the bank matches retrieval; test-only setup fix, no production behavior change.

The full suites include the focused W1–W5 checks: complete card segments/labels/raw values/shortlist reasons/`--more`/read-only JSON; natural-start parity with `plan_compile` and manual override; attached same-track/same-meter answers plus `no_same_track_answer`, no cross-track borrowing, and no auto-written `instrument`; assemble/compile/verify/gate tests for no-instrument, attached-answer, reuse, and new-card plans with literal sections/provenance; doc guard self-check; and the v0.6.0 checkpoint.

## Deterministic before/after worksheet comparison (no agent run)

Fixed input: four lines (lines 1/3 and 2/4 are exact repeated lyrics after whitespace collapse), `meter=4/4`, `key=D`, `bpm=80`, `scale_map=diatonic`, `design_order=[3,1,2,4]`, `climax_line=3`, `calm_line=1`, saved outside the repository as `/tmp/opencode/v013_compare/fixed_poem_lines.json`.

Both sides were run with the same input and command:

```bash
PYTHONHASHSEED=0 python3 scripts/plan_worksheet.py \
  --input fixed_poem_lines.json --allow-missing-briefs \
  --summary --brief --out worksheet.json --compact
```

The "before" side used `pre-v0.13.0` scripts extracted with `git archive pre-v0.13.0 scripts` and symlinked to the same unmodified `bank/`, `refs/`, and `thresholds.json`; the "after" side used the release scripts. Each side was run twice; both runs produced byte-identical output.

| Measure | Before (`pre-v0.13.0`) | After (`v0.13.0`) |
|---|---|---|
| Full worksheet bytes / SHA-256 | 30,220 / `e854f26f4541a2a12ff2bb240b10cc303a86c9a74b225480c51bfaa7c771386e` | 305,467 / `bb0df4604446ea41ebc928f4c7d3cde6c299a5aeb69f827e2cbbd483843dc91e` |
| Choice-summary bytes / SHA-256 | 2,506 / `b9dc6c71cba3bd8144083b81a6b36178a19005a1e85dfd1f4cec69e37c5cd4f5` | 11,993 (11,197 chars) / `aa5fa94403ae22214ad47327e2d12260954bb27bfc47c6728c6b21ae14e38a92` |
| Top-level keys | `header`, `lines`, `n_lines`, `status`, `tool`, `version` | same + `phrase_cards`, `reading` |
| Existing per-line keys | 17 keys | identical 17 keys (additive change) |
| Phrase presentation | 3 per-line rows per line (12 rows) | 2 panels for lines [1,2] and [3,4]; 24 complete options each, 4 shortlisted + 20 in `more_ids` |
| Option fields | no card panel labels/raw density/neighbour/melisma | `density`, `neighbour_share`, `energy`, `melisma_rate` with plain labels, full segments, `why_shown` |
| Natural starts | absent | `natural_start_midi` on all 48 segment entries per panel |
| Attached same-track answers | absent | 14 options with compatible answer, 10 honest `answer: null` (`no_same_track_answer`) in each panel |
| Reading/repeat | absent | literal `sections_roles` (`verse`/`return`), 2 repeat groups `[1,3]` and `[2,4]` as `return/reuse opportunity`, cues echoed |
| Reuse options | absent | panel 2 has 24 `reuse_options` from panel 1 (`reuse_of_panels: [1]`) beside new-card options |
| Summary terms present | none of natural/why/answer/reading/repeat/reuse/`--more` | natural start, `why`, answer, reading, repeat groups, reuse links |
| `--more` summary | n/a | 20,056 chars (≤ 24,000 bound); all option/reuse IDs present |
| Hidden ranking / choice output | none | no `choice`/`choices` substring in full JSON; `role_fit` appears only inside the negative policy sentence "No aesthetic score or role_fit threshold"; no selection or `instrument` written |

## Scope and artifact checks

- `git diff --name-only pre-v0.13.0..HEAD -- bank refs thresholds.json scripts/check.py scripts/review.py scripts/copy_guard.py scripts/yue2_export.py scripts/plan_compile.py scripts/verify_provenance.py reports/v012_findings tests/test_checkpoint_v060.py` is empty: bank, refs, thresholds, structural gate, post-write review/copy guard, compiler, provenance verifier, export, findings evidence, and checkpoint test are unchanged.
- Worksheet changes are read-only and additive; no script chooses cards, notes, melisma, `start_midi`, `instrument`, or sections, and no generated `choices.json` is written.
- `reports/v012_findings/` is untouched. Temporary comparison files live only under `/tmp/opencode/v013_compare` and are not committed.
- Docs guard covers installed docs and includes a self-check that forbidden hidden-taste/forced phrases are detected; instrument/musical choice optionality and equal-or-shorter worksheet paragraphs remain asserted.

## Docs reread and limits

- Reread changed docs top to bottom (`SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/مثال-كامل.md`, `docs/README.md`, `README.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, archived `docs/archive/PLAN-v0.13.0.md`); old worksheet text was replaced, not stacked, and no rot/contradiction remained.
- No new composing rule, threshold, warning, gate, bank/ref change, export change, or agent experiment. No listening or beauty claim is made; the before/after comparison is deterministic interface evidence only.
