# Validation record — v0.12.0

**Date:** 2026-12-28 · **Branch:** `release/v0.12.0` · **Base:** `main` at `2a8beee` (v0.11.0), baseline commits `b49491c` + `a5ba7f9`.

## Commands and results

| Check | Command | Result |
|---|---|---|
| Full tests suite | `python3 -m unittest discover -s tests -p 'test_*.py'` | **51 tests OK** (101.7 s) |
| Full scripts suite | `python3 -m unittest discover -s scripts -p 'test_*.py'` | **147 tests OK (1 skipped)** (396.5 s) |
| Install boundary | `python3 tests/test_install.py` | **10 tests OK** (77.9 s); fresh install reports `files: 386` (was 387; `lines_pilot.py` removed) |
| Doc tests | `python3 tests/test_skill_docs.py` | **21 tests OK** |
| Bank/doc text tests | `python3 tests/test_bank_text.py` | **2 tests OK** |
| Copy guard | `python3 scripts/test_copy_guard.py` | **9 tests OK** |
| Review | `python3 scripts/test_review.py` | **13 tests OK** |
| Checkpoint v0.6.0 | `python3 tests/test_checkpoint_v060.py` | **7 tests OK** |
| Worksheet | `python3 scripts/test_plan_worksheet.py` | **26 tests OK** |

## Focused checks

- **Remove lines pilot:** `bash install.sh --project <tmp>` reports `files: 386`; `bash install.sh --list | grep lines_pilot` is empty; `test_install.py` asserts `scripts/lines_pilot.py` is not listed or copied and the allowlist/count matches.
- **Dual-voice copy guard:** a plan using `ref_001:e01` (segments 0/1) compiled with and without an `Ins` intro block gives identical copy-guard matches and scale-robust matches (`vocal_matches=2`, `dual_matches=2`); tests assert parity in `test_copy_guard.py` and `test_review.py`. No-`Ins` fixtures and `check.py --gate` behavior unchanged.
- **Worksheet `scale_map`:** input with `scale_map: "diatonic"` reports header `scale_map=diatonic` and `scale_map_source=input`; input without the key keeps `chromatic` previews but reports `scale_map_source=default_legacy` and prints the legacy-default notice in the choice summary. `test_plan_worksheet.py` covers both and the schema includes `scale_map`.
- **Docs rot:** `refs/README.md` now lists only shipped `ref_*.abc`/`ref_*.json` + README, marks repo-only `excerpts.jsonl`/`intake_report.json`/`intake.py`/pkl, states the no-cap rule, and points copy checks to post-write `review.py`/`copy_guard.py`; `test_bank_text.py` includes `refs/README.md` in stale-pattern guards. Stale `حتى v0.10.0` labels removed from method/checker docs.
- **Melisma indexing:** `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, and `docs/مثال-كامل.md` now state `melisma.positions` is 1-based on the final note list; doc tests assert the wording.
- **Worked example:** `docs/مثال-كامل.md` uses a real diatonic phrase-card plan (`ref_037:e01`, lines 1–2) with compiled summary `phrase_lines=2`, `free_lines=1`, `rest_share_estimate=0.3229`; `test_skill_docs.py` extracts the embedded plan and matches displayed brief/summary/ABC to compilation.

## Docs reread and limits

- Changed installed docs (`SKILL.md`, `refs/README.md`, `docs/منهج-التكييف-والبنك.md`, `docs/الفاحص-والعتبات.md`, `docs/المكتبي-والاسترجاع.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/مثال-كامل.md`, `docs/README.md`, `README.md`) and the archived plan were reread for rot/contradiction/confusion; old text was replaced, not duplicated.
- No change to `thresholds.json`, bank data, `plan_compile`/`verify_provenance`, structural gate, YuE2 export, or optional `Ins` behavior; post-write review separation and v0.6.0 checkpoint remain.
- No listening or beauty judgment; deferred cost/advisory candidates (`cards_c` lazy load, C4/C5) remain out of scope.
