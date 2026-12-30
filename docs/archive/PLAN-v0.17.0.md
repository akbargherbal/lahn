# Implementation Plan — v0.17.0: diversify worksheet material, hide own-poem refs, remove copyable example IDs, and unify maqam key spelling

**Date:** 2026-12-30
**Status:** released on 2026-12-30
**Base:** `main` at `18123fe` (tag `v0.16.0`); release branch `release/v0.17.0`; version 0.16.0 → 0.17.0
**Source:** owner request of 2026-12-30 after reviewing the four session-analysis reports for Antara and Imru' al-Qais (two sessions each), plus earlier verification of the maqam export defect.
**One sentence:** Make the worksheet give different material on different runs while keeping a seed for reproducibility, stop offering refs that contain the input poem's own verses, stop publishing copyable real card IDs in the worked example, and make modal key names parse and export consistently.

## 0. In plain words

The worksheet is read-only and useful, but four real problems showed up:

- Two different poems with a similar shape got almost the same shortlists and instrument cards because every tie is broken by bank order. The production line should be able to give each session different material while still reproducing a run when needed.
- The bank contains full songs whose lines include the exact lines of the input poem (Antara in `ref_104`/`ref_106`/`ref_107` and partly `ref_028`; Imru' al-Qais in `ref_112`). The worksheet had no exclusion, so it could offer a melody made for the same verses.
- The installed worked example published real card IDs (`ref_001:e01`, `ip:ref_004:001`, …), and sessions copied those IDs and instrument cards instead of choosing from the worksheet. The example should still show the true workflow and numbers, but with placeholders that cannot be pasted into a plan.
- A modal key such as `D Kurd` was truncated at the first space while reading or exporting ABC, so it exported as `K:D` (Ajam/major) instead of `K:Dm` (minor). Planner, compiler and exporter did not agree on modal spellings.

This release fixes those four things and nothing musical: no new gate, threshold, ranking, forced choice, bank change, or phrase-first change. The v0.15.0 checkpoint (and the v0.6.0 behavior it preserves) stays untouched.

## 1. Source review

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| The worksheet pool/shortlist and instrument candidates always pick the same material for the same input shape | **true** — greedy coverage ties are broken by bank index (`-idx`) and retrieval ties by bank order; two different poems with the same line shape shared 8 of 10 shortlist cards in the reports | W1 adds seeded tie-breaking for panel pools, shortlists and instrument candidates; seed is recorded and can be fixed with `--seed`/header `seed` |
| The worksheet can offer refs whose own lines are the input poem | **true** — exact normalized matching finds Antara lines in `ref_104`, `ref_106`, `ref_107`, partly `ref_028`, and Imru' al-Qais lines in `ref_112`; the worksheet has no exclusion and `retrieve.py`'s `exclude_refs` is never passed by it | W1 normalizes input lines, detects matching refs (plain or compressed refs layout), excludes them from panel pools and all worksheet retrieval, and records `header.excluded_refs` |
| A modal key such as `D Kurd` exports as `K:D` (Ajam/major) instead of minor | **true** — `read_abc` splits `K:` at whitespace and stores only `D`; `yue2_export.native_key` also truncates at whitespace before reading the mode; `card_source_key` and `key_alternations` split or reject modes; `parse_key_scale` rejects `Dphr`, trailing punctuation, parentheticals and leading `K:` | W2 unifies key parsing/normalization in `abclib.py`, preserves the full `K:` value, fixes planner/compiler/exporter agreement, and adds focused tests and sidecar checks |
| The worked example's real card IDs are reused by sessions | **true** — all four reviewed reports show `explicit_edits: none` and reuse of worked-example phrase/instrument IDs or cards; the Imru' al-Qais session used the example instrument cards and `Dm` thinking it covered Kurd | W3 replaces real IDs in the worked-example docs, `SKILL.md`, tool reference and card reference with consistent placeholders, keeps exact numeric verification through an internal test mapping, and guards production/example docs against real bank IDs |
| Melisma hand-counting caused wrong output | **false / retracted** — the complaint was retracted after review; melisma handling is not changed | no change |
| Usage ledger/`--ledger` wiring must be added to the worksheet in this release | **out of scope** — discussed but not approved as required; production-line diversity remains the owner/line concern | documented in out-of-scope; no ledger logic added |

## 2. Decisions to approve

1. **Seed the worksheet's choice-free diversification.** Add `--seed` and input header `seed`. With no seed, draw a random integer seed per run and record it in `header.seed`. The same seed and input must reproduce identical output. Seed changes only tie-breaking order in the phrase panel pool/shortlist and instrument candidates; it adds no aesthetic score, ranking, filter, warning or gate, and the worksheet still chooses nothing. Panel caches include the seed and excluded refs so cached material cannot leak between runs.
2. **Exclude refs containing the input poem's own lines.** Normalize each input lyric line (strip diacritics/tatweel/punctuation, unify hamza/alef/teh marbuta/yeh forms, case-fold, collapse whitespace) and match it against `refs/ref_*.json` `lines[].text` (reading plain `refs/` or `refs.jsonl.gz` through the shared reader). Exclude every matching ref from phrase pools and all worksheet retrieval, including instrument cards, and record the sorted ref IDs in `header.excluded_refs`. Do not add a rule on the agent; this is automatic material hygiene.
3. **One key vocabulary for planner, compiler and exporter.** Extend `abclib.parse_key_scale`/key normalization to accept standard keys plus modal spellings (`D Kurd`, `D Nahawand`, `D Hijaz`, `D Ajam`, `Dphr`, trailing punctuation/parentheticals, leading `K:`). Modal keys map by tonic to a minor native key (`D Kurd`, `D Nahawand`, `D Hijaz`, `Dphr` → `Dm`); `D Ajam` maps to major (`D`). Preserve the full `K:` value in `read_abc` and `card_source_key`; make `yue2_export.native_key`, `abclib.key_alternations` and `abclib.parse_key_scale` agree. The sidecar keeps `source.initial_key` (full original), `source.native_key` (mapped) and `key_was_remapped`. Existing standard-key behavior stays.
4. **Anonymize worked-example IDs without losing truth.** Replace real card/instrument/ref IDs in `docs/skill/مثال-كامل.md`, `docs/مثال-كامل.md`, `SKILL.md`, `docs/skill/مرجع-الأدوات.md` and `docs/skill/بطاقات-البنك.md` with consistent placeholders (`P1`…`P9` for the nine phrase cards, `I1`…`I4` for the four instrument cards; the two extra dev-snippet cards use placeholders too). Keep the real compiled/verify/export/gate numbers and show the shapes/outcomes truthfully. Tests map placeholders to real IDs through an internal fixture to keep verifying actual compilation; add a doc guard that production docs and the worked-example docs contain no real bank card/ref IDs. State in `SKILL.md` and the worked example that placeholders are not real cards and the reader must choose from the worksheet.
5. **Keep scope tight.** No bank/ref/thresholds/data edits, no musical logic changes, no change to phrase-first or scale mapping, no gate/review-policy change, no automatic choice, no ledger wiring. The four fixed defects are the whole release.

## 3. Base state

Measured on 2026-12-30 on `main` at `18123fe` (tag `v0.16.0`):
- `python3 -m unittest discover -s tests -p 'test_*.py'` → **62 OK** (101.9 s).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **175 OK (1 skipped)**.
- Working tree clean; remote `origin https://github.com/akbargherbal/lahn.git`.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | No seed in worksheet; greedy tie-breaks use bank order; panel cache key omits seed/exclusions | `scripts/plan_worksheet.py` (`_build_panel_pool`, `_select_panel_shortlist`, `_panel_cache_key`, `_build_phrase_cards`, `_instrument_section`, `run_worksheet`, `main`, `SCHEMA`); `scripts/retrieve.py` (`Librarian.group`/`_select`) | Different sessions/poems get the same shortlists and instrument cards; no reproducibility control |
| 2 | Own-poem refs are not detected or excluded | `scripts/plan_worksheet.py`, `scripts/retrieve.py` (existing `exclude_refs` unused by worksheet) | Worksheet can offer cards from a bank ref that contains the input poem's own verses |
| 3 | Real card/instrument/ref IDs in installed docs/examples | `SKILL.md`, `docs/skill/مثال-كامل.md`, `docs/skill/مرجع-الأدوات.md`, `docs/skill/بطاقات-البنك.md`, `docs/مثال-كامل.md`, `tests/test_skill_docs.py` | Agents copy example IDs instead of choosing; tests currently pin the real IDs |
| 4 | Modal `K:` values truncated/rejected inconsistently | `scripts/abclib.py` (`parse_key_scale`, `_KEY_RE`, `_SCALE_MODES`, `key_alternations`, `read_abc`, `card_source_key`); `scripts/yue2_export.py` (`native_key`, sidecar) | `D Kurd` exports as `K:D` (Ajam); planner/compiler/exporter disagree on modal spellings; sidecar misreports remap |
| 5 | No regression coverage for seeds/exclusions/modal keys | `scripts/test_plan_worksheet.py`, `scripts/test_yue2.py`, `tests/test_skill_docs.py` | Future changes could silently reintroduce the defects |

**Already works and stays:** v0.15.0 quality checkpoint and v0.6.0 winning behavior; phrase-first complete-card material; scale-aware mapping; structural gate and post-write review separation; manual choice and worksheet read-only behavior; optional instrument; summary 24,000-char cap and fallbacks; plain OpenCode install and compressed claude.ai package parity; source bank/refs/thresholds unchanged; 12-TET disclosure.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release and merges the release branch into `main`.

### W0 — Baseline, branch, plan (P0)

**Files:** `docs/archive/PLAN-v0.17.0.md`, `PROGRESS.md`
**Change:** Check push access without printing or saving tokens. Create `release/v0.17.0` from `main` at `18123fe`, tag that base commit `pre-v0.17.0`, commit the plan and progress, push branch/tag. Record baseline suite results (already measured: tests 62 OK, scripts 175 OK / 1 skipped).
**Tests:** both full suites green before edits.
**Done when:** branch/tag state is clear, plan committed, baseline recorded.

### W1 — Seeded worksheet diversification and own-poem ref exclusion (P0)

**Files:** `scripts/plan_worksheet.py`, `scripts/retrieve.py` (minimal internal seed tie-break hook if needed), `scripts/test_plan_worksheet.py`, `scripts/test_retrieve.py` (only if a retrieve change is needed), `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/مثال-كامل.md`
**Change:**
- Add seed handling: `run_worksheet(..., seed=None)` reads header `seed` unless an explicit seed is passed; CLI `--seed` overrides; default random integer recorded as `header.seed` (always present). Same seed + input reproduces identical JSON byte-for-byte; different seeds change selection order among eligible cards.
- Seeded tie-break in `_build_panel_pool` (shuffle eligible candidate order before greedy coverage) and `_select_panel_shortlist` (seeded tie-break order); deterministic seeded ordering for `_instrument_section` candidates (influence `retrieve` selection without changing scores/ranking semantics). Keep the pool/shortlist descriptions truthful (seeded tie-break, no aesthetic score/threshold).
- Include `seed` and excluded refs (and used-related inputs if they affect options) in `_panel_cache_key`; ensure cache does not mix runs.
- Own-poem detection: normalize input lyrics as decided; load ref lines through `abclib.RefReader` (plain dir or `refs.jsonl.gz`); match any line; compute sorted excluded ref ids from all input lines before `--lines` filtering; pass `exclude_refs` to every worksheet `lib.retrieve` call and filter phrase panel candidates; add `header.excluded_refs` (sorted list, present as `[]` when none) and expose in schema/summary.
- Update `_choice_summary_report` header to show seed (and excluded refs when present); update `PANEL_POOL_RULE`/`PANEL_SHORTLIST_RULE`; update `SCHEMA` flags/header keys/output notes. Keep 24,000-char cap behavior.
- Document `--seed`/`seed`, `excluded_refs`, and own-poem exclusion in production docs and dev docs; keep `SKILL.md` under its length/line/block limits and delete no winning behavior.
- Update existing worksheet tests to pass a fixed seed where determinism/exact IDs are asserted (e.g. put `seed` in `base_doc`); add tests for same-seed reproducibility, different-seed difference (phrase panels and instrument candidates), header/CLI precedence, cache isolation, own-poem exclusion on normal-lines fixtures and compressed refs layout, excluded refs absent from all candidates, and no exclusion when input lines are not in refs. If base fixture lines are themselves bank poem lines, update fixtures to neutral lines or assert the new exclusion explicitly while preserving the feature tests.
**Tests:** focused `scripts/test_plan_worksheet.py` green; full `scripts` suite green; plain/compressed parity tests still green.
**Done when:** seeded runs have recorded/reproducible seeds, own-poem refs are excluded and recorded, no existing worksheet behavior is weakened, docs match, tests green.

### W2 — Unified maqam key parsing and export mapping (P0)

**Files:** `scripts/abclib.py`, `scripts/yue2_export.py`, `scripts/test_yue2.py`, `scripts/test_plan_worksheet.py`/`scripts/test_plan_compile.py`/`scripts/test_compressed_layout.py` (focused cases), docs that state key mapping (`SKILL.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/skill/مرجع-الأدوات.md`)
**Change:**
- In `abclib.py`, normalize/parse key strings through one helper: accept leading `K:`, underscores, extra punctuation/parentheticals, modal names (`kurd`/`phrygian`/`phr`, `nahawand`, `hijaz`, `ajam`, Arabic names) and existing standard major/minor forms. Extend `_SCALE_MODES` with `phr`/`phrygian` (Kurd intervals). `parse_key_scale` returns tonic/interval data for all these variants.
- Make `key_alternations` use parsed tonic + major/minor class so `D Kurd`/`Dphr`/`D Nahawand`/`D Hijaz` follow the minor key signature and `D Ajam` follows major, matching export; preserve current behavior for standard keys.
- Preserve full modal `K:` values in `read_abc` (standalone and inline `[K:]`) while ignoring trailing non-key tokens such as clef/transpose; update `card_source_key` to capture/normalize the full K value instead of only the first token.
- In `yue2_export.native_key`, normalize before mode detection and route through shared key classification so `D Kurd`/`D Nahawand`/`D Hijaz`/`Dphr` → `Dm` (or enharmonic minor on that tonic), `D Ajam` → `D` (or major on that tonic), still handling all `yue2_abc.KEYS`. Keep `source.initial_key`, `source.native_key`, `key_was_remapped` truthfully reporting the remap; verify native header/group `K:` uses mapped key and sounding pitches round-trip.
- Ensure planner/compiler (`plan_compile`, worksheet mapping/`card_source_key`) use the same parser so plans with `D Kurd`/`Dphr` map scales identically to standard `Dm` where appropriate and compiler writes the original plan key to work ABC.
- Add focused tests for parse/alternations/native_key across `D Kurd`, `D Nahawand`, `D Hijaz`, `D Ajam`, `Dphr`, `D Kurd :`, `D Kurd (Phrygian)`, `K:D Kurd`, `D# Kurd`; `read_abc` standalone/inline K preservation; `card_source_key`; end-to-end export sidecar/header for those keys; and compiler mapping parity. Keep `AUTHORING` `Dphr` test and existing flat/standard key tests green.
- Update docs/examples wording only where they currently say modal mapping without the unified rule.
**Tests:** `scripts/test_yue2.py` (custom check runner), focused abclib/compile tests, full script suite green.
**Done when:** `D Kurd` exports as `K:Dm` with sidecar `initial_key: "D Kurd"`, `native_key: "Dm"`, `key_was_remapped: true`; planner/compiler/exporter agree; standard keys unchanged.

### W3 — Anonymized worked example, doc guards, and schema examples (P1)

**Files:** `docs/skill/مثال-كامل.md`, `docs/مثال-كامل.md`, `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, `docs/skill/بطاقات-البنك.md`, `tests/test_skill_docs.py` (and `tests/test_bank_text.py` only if a guard needs it)
**Change:**
- Replace every real card/instrument/ref ID in the listed docs with consistent placeholders: `P1`…`P9` for the nine phrase cards in the worked example, `I1`…`I4` for the four instrument cards, plus placeholders for the two extra dev-snippet cards. Update JSON choices, prose, summary/brief snippets and work-ABC provenance snippets consistently.
- In `docs/skill/بطاقات-البنك.md`, make the card JSON an explicitly labeled shape example with placeholder ID/ref/excerpt (`ref_NNN:eNN`, `ref_NNN`) instead of `ref_040:e63`; keep all field descriptions truthful. In `docs/skill/مرجع-الأدوات.md`, replace `rt:00889` and `ref_001:e01` with placeholders; in `SKILL.md`, replace the instrument example IDs with placeholders. Add one short note that placeholders are not real cards and must be chosen from the worksheet.
- Keep the worked example's verified numeric results truthful (24 lines, 4 instrument blocks, 9 cards, 70 melisma positions, 24/24 natural starts, 406/88 notes, 79→80 bars, 237/240 s, exact summary/brief shapes) while IDs are placeholders. Do not mention repo-only paths in production docs; keep `SKILL.md` fresh-reader limits.
- Update `tests/test_skill_docs.py`: add an internal placeholder→real-ID mapping fixture; expand doc choices for assembly/compile/verify/export tests; compare displayed verify brief after replacing real card IDs with placeholders; replace the real-card lookup test with a shape/placeholder test; add a guard asserting production docs and the worked-example docs contain no real bank card/ref IDs (while allowing documented format placeholders). Keep all existing doc-purity, framing, JSON-parse and size guards.
**Tests:** `tests/test_skill_docs.py` green; `tests/test_bank_text.py`, `tests/test_install.py` green; strict production docs still free of dev/version-history wording.
**Done when:** no real bank IDs in production docs or example docs, placeholders are consistent and explained, and numeric/workflow tests still verify the real underlying example via the fixture.

### W4 — Validation, release docs, version 0.17.0, merge and push (P0)

**Files:** `reports/v017_validation.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, `docs/ملاحظات-الإصدار-القادم.md`, `docs/README.md`, `README.md`, `PROGRESS.md`, `SKILL.md` (`metadata.version: "0.17.0"`), `docs/archive/PLAN-v0.17.0.md`
**Change:**
- Run full `tests` and `scripts` suites plus focused worksheet, yue2, docs, install, compressed-layout and checkpoint tests; record exact counts and timings in `reports/v017_validation.md`.
- Verify plain OpenCode install and compressed claude.ai package still work and agree after W1/W2 changes; verify worksheet run on fixed poem gives recorded seed and reproducible output; verify own-poem exclusion on actual Antara/Imru' lines; verify `D Kurd` authoring compiles/exports/gates with `K:Dm` and sidecar remap; verify docs contain no leaked real IDs.
- Reread `SKILL.md` top to bottom as a fresh reader and reread every changed doc top to bottom; fix rot, contradiction, confusion by replacing old text. Confirm `docs/ملاحظات-الإصدار-القادم.md` is cleared to its management rule and rewritten for the next release (not a history log). Add decision rows to `docs/DECISIONS.md`. Update `CHANGELOG.md`, root/docs README versions, `PROGRESS.md`, and archive path references.
- Merge `release/v0.17.0` into `main` (fast-forward when possible), tag `v0.17.0`, push `main` and the tag, verify remote refs point at the release commit. Keep generated outputs out of git.
**Tests:** full suites green; validation report includes exact outputs; remote verification succeeds.
**Done when:** release committed/tagged/merged/pushed; `PROGRESS.md` current; plan archived; docs reread; no stray background processes.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.17.0`, target branch `main`, baseline tag `pre-v0.17.0`, release tag `v0.17.0`.
- **Start:** check push access without printing tokens. Create `release/v0.17.0` from `main` at `18123fe`, tag `pre-v0.17.0` at that commit, commit plan + progress as W0, push branch/tag.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`; use short network timeouts (`GIT_TERMINAL_PROMPT=0 timeout 90s git push ...`), never background push/fetch.
- **Tests:** each workstream ends green; a red intermediate commit must name the expected failures and why.
- **Progress:** update `PROGRESS.md` in the same commit (last item, next item, suite result, open questions).
- **Resume:** read `PROGRESS.md`, run suite, continue at `Next`.
- **Final merge:** after W4 green, tag `v0.17.0`, merge `release/v0.17.0` into `main` (fast-forward if possible), push `main` and tag, verify both point at release commit.
- **History:** no force-push/squash/rebase of shared branch; fix with new commits.
- **Push fails:** report it, keep committing, save `git bundle create <path> --all` after each step.
- **Generated output:** do not commit generated worksheet/score/zip outputs or temporary trees; commit source, tests, docs, archived plan, validation report.
- **Do not ask between workstreams.** Stop only for an approval/decision the code cannot settle, a conflict with §2, unfixable push, or release tag.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.17.0` |
| C1 worksheet seed/exclusion | W1 | none |
| C2 maqam export | W2 | none |
| C3 anonymized docs | W3 | none |
| C4 release | W4 | `v0.17.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline/plan/branch | none |
| 2 | W1 seeded diversification + own-poem exclusion | W0 |
| 3 | W2 maqam key normalization/export | W0 |
| 4 | W3 worked-example anonymization + guards | W1, W2 |
| 5 | W4 validation/release/merge/push | W1, W2, W3 |

## 7. Out of scope

- **Usage ledger / worksheet `--ledger` wiring.** Discussed but not approved as must-have; production-line diversity stays outside the worksheet. Revisit when the owner/production line decides.
- **Changing bank/refs data, thresholds, gates, review policy, copy_guard policy, `start_midi` reason location, or 12-TET scope.**
- **Automatic card/pitch/melisma/instrument selection or new musical rules.** The worksheet still chooses nothing; seed only changes tie order.
- **New agent/listening experiment or beauty claim.**
- **Rewriting development docs unrelated to the changed examples.** Only touched example/production docs and required wording are edited.

## 8. Definition of done

- [ ] W1: seeded worksheet records `header.seed`, same seed reproduces identical output, different seeds change tie-broken material, own-poem refs are excluded and recorded in `header.excluded_refs` (plain and compressed refs).
- [ ] W2: modal keys parse consistently; `D Kurd`/`D Nahawand`/`D Hijaz`/`Dphr` export as minor and `D Ajam` as major; full `K:` preserved in `read_abc`/`card_source_key`; sidecar shows remap; standard keys unchanged.
- [ ] W3: production docs and worked-example docs contain no real bank IDs; placeholders are consistent/explained; tests map placeholders internally and all numeric/workflow checks pass.
- [ ] W4: full suites green, validation report written, `SKILL.md` reread and version 0.17.0, changelog/decisions/notes/READMEs/PROGRESS updated, plan archived.
- [ ] `release/v0.17.0` merged into `main`, tag `v0.17.0` created, both pushed and verified at the release commit.
- [ ] Every step pushed; no generated output committed; no stray background processes.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-30 | Add seeded tie-break diversification to `plan_worksheet.py` panels and instrument candidates; default random seed recorded in `header.seed`; `--seed`/header `seed` reproduce identical output; no aesthetic ranking/filter/gate. | proposed |
| 2026-12-30 | Exclude refs whose lines match the input poem after Arabic normalization, from worksheet phrase pools and all retrieval; record `header.excluded_refs`; no agent rule. | proposed |
| 2026-12-30 | Unify modal key parsing/mapping across planner, compiler and exporter: Kurd/Nahawand/Hijaz/Dphr minor, Ajam major; preserve full `K:` in `read_abc`/`card_source_key`; show remap in sidecar. | proposed |
| 2026-12-30 | Replace real card/instrument/ref IDs in the worked example and production docs with placeholders; keep numeric verification via internal test mapping; guard docs against real bank IDs. | proposed |
| 2026-12-30 | Keep usage-ledger/`--ledger` worksheet wiring out of v0.17.0; preserve bank, thresholds, gates, score mapping, phrase-first and v0.15.0/v0.6.0 checkpoints. | proposed |
