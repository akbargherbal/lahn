# Implementation Plan — v0.14.0: repeat-aware panels, usable answers, visible duration character, truthful summary cap, and a lean production skill surface

**Date:** 2026-12-29
**Status:** approved
**Base:** `main` at `062820d`; version 0.13.0
**Source:** `reports/v013_findings/final_report.md`, `docs/archive/post_v0130_expectations.md`, the two v0.13.0 Antara runs (`dsl_01`, `dsl_02`), and the owner request of 2026-12-29 (fresh-reader `SKILL.md` check and production-docs/example audit)
> **Approved by the owner on 2026-12-29** to implement and push to GitHub. The file name and tag use `v0.14.0` as the working name.
**One sentence:** Fix the v0.13.0 worksheet defects that the Antara runs exposed and make the exported skill a lean, coherent production instruction set — a fresh-reader rewrite of `SKILL.md` and a separate production docs/example bundle that keeps development philosophy in the repository only — without adding a musical rule, threshold, gate, automatic choice, or bank/export change.

## 0. In plain words

The v0.13.0 worksheet changed what the agent sees, and both Antara runs chose complete cards from several sources and passed all structural checks. Four parts of the v0.13.0 result still did not do their job:

- Repeat opportunities were printed, but `reuse_options` was empty in every panel because the code required the earlier and later panels to have exactly the same number of lines. Repeat pairs crossed panels of 2 and 4 lines, and a 2-line card was hidden inside a 4-line panel; one run had to call `--lines` twice more to find its chosen pair cards. The worksheet is meant to make repeated material visible in one pass.
- Each chosen card had a same-track answer available in almost every case (7/8 and 6/7 unique chosen cards), yet neither run used any attached answer. The worksheet prints the answer id in compact form and says it is optional, but gives no ready-to-copy `instrument` block and the worked example never uses one. The result was 0% and 3.7% instrument time. Omission must stay valid and tools must keep never writing `instrument`; the answer must simply be as readable and usable as the card itself.
- Card descriptions show density, ornament, energy, shape and melisma, but not how many very short notes a card contains. Several chosen cards labelled "medium movement" or "spacious" carried 48–65% sixteenth notes; final scores had 30–32% short notes against 6% in the reference. Also the saved `dsl_01` summary was 32,794 characters (34,937 bytes) despite its header saying `cap=24000`.
- The exported production surface is not clean. `SKILL.md` grew by patches: rules and caveats repeat across the quick path, common mistakes, hard rules, work method and tools sections; step 2/3 and the tools section are dense; its first instruction points the score-writing agent at `docs/skill-philosophy.md` as "the reference for judging any proposal or change", which is development governance, not score writing. The exported docs also contain development material: philosophy research/experiments/hypotheses/v0.6 checkpoint/future-reader instructions, checker build distributions and threshold tables, export implementation history and repo tests, data-factory/build status, and corpus provenance. A production agent reading them either narrows its context without getting a writing aid, or gets pulled into development talk. The owner asked that development files stay as they are in the repository, while the skill export ships only production material: analogies and approach that help write the score, useful reference facts, and examples that each earn their place.

Natural starts were followed in only 4/28 and 14/28 lines because both runs lowered lines for the input's "deep baritone" style tag. That is an allowed adaptation with a recorded reason; v0.14.0 will not force a register or add a register rule. It will only clarify in production wording that `natural_start_midi` is a suggested reference and that style tags describe mood/energy, not an instruction to transpose every line.

This release fixes worksheet mechanics, rewrites `SKILL.md` as one clear instruction set, and separates the production docs/example bundle from the development docs. It does not change `bank/`, `refs/`, `thresholds.json`, the compiler, the structural gate, post-write review, export, or any v0.6.0 checkpoint behaviour. It adds no auto-selection, no auto-instrument, no forced reuse, no new warning, and no listening or beauty claim. Validation is deterministic on tests and the saved Antara input; no new agent run is included.

## 1. Source review

Measured on 2026-12-29 from `reports/v013_findings/final_report.md`, the ignored run artifacts under `local_workspace/v0130_agents_output/`, and a fresh read of the exported files.

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| v0.13.0 made complete described cards visible; both runs used varied sources/roles and passed the gates 28/28 | **true** (`dsl_01` 8 unique cards/7 source tracks; `dsl_02` 7 unique cards/5 tracks; both `check --gate` accepted and `verify_provenance` 28/28) | Keep the card display, shortlist, `--more`, literal sections and gates unchanged; do not add a new selection rule |
| Repeat/reuse was available in v0.13.0 | **false** (`reuse_panels` empty in all panels; `plan_worksheet.py:764` requires `len(segs) == len(cur_lines)` and `:825` requires each card's segments to equal the whole panel; `:1074` splits panels only by section and max 4 lines) | W1 adds repeat-span awareness and removes the same-size reuse limitation; reuse stays optional |
| The attached answer is ignored because it is hard to see/use, not because the agent refuses the instrument | **true** (answers existed on 7/8 and 6/7 unique chosen cards; `dsl_02` manually fetched an intro instrument card; summary at `plan_worksheet.py:1762-1764` only says optional/"add in instrument if wanted"; worked example main plan at `docs/مثال-كامل.md` has no instrument and puts it in a separate optional section) | W2 shows a copyable optional `instrument` block and production docs document its exact placement; never auto-writes `instrument`; omission remains valid |
| Card descriptions are enough to see short-note load | **false** (options expose density/neighbour/shape/energy/melisma at `plan_worksheet.py:1569-1638` but no short-note share; chosen cards such as `ref_002:e04` 65%, `ref_004:e49` 57%, `ref_005:e13` 58% sixteenths, including labels "medium movement") | W3 exposes a raw duration/short-note profile per card; no label threshold, ranking, warning or gate |
| The 24 KB summary cap is honest | **false** (`plan_worksheet.py:1854-1861` returns `build(0)` even when it exceeds `CHOICE_SUMMARY_MAX_CHARS`; saved `dsl_01` summary is 32,794 characters / 34,937 bytes with `cap=24000`) | W3 makes the cap enforceable on rich real panels while keeping every option and answer id reachable |
| The low natural starts are a worksheet bug that needs a rule | **half / do not force** (`natural_start_midi` is a suggested reference; lowering is allowed and was documented for "deep baritone" from the style input; `SKILL.md:28` says suggested and allowed, `:52` says general style text is mood/energy, not notes) | W5 clarifies production wording only; no register gate, penalty, or forced natural start |
| Low instrument share is caused only by short bank answers | **out of scope** (answers are 1–2 bars, but zero attached answers were tried; fixing answer length or reaching the reference's 26.5% instrument share is a material/shape question) | W2 makes existing answers usable; never lengthens/borrows/invents answers; no instrument-share target |
| A new musical rule, threshold, warning, gate, bank change or automatic choice is needed | **false** (the defects are presentation, matching and usability; v0.6.0 behaviour and gates already work) | Keep all of them unchanged; add tests and doc guards against creep |
| `SKILL.md` reads as one clear instruction set for a fresh reader | **false** (13 code blocks and the same rules repeat across lines 21–32, 36–44, 46–52, 61, 111–118, 120–254; phrase-first, scale map, warning policy, optional `Ins`, `join_lines`, gate/export steps and provenance are each restated several times; line 11 is development governance; prose paragraphs are very dense) | W5 reads `SKILL.md` top to bottom as a fresh reader, lists confusion/overlap, then rewrites it as one flow instead of patching; move detail to production reference; keep all required behaviour |
| Exported docs only help write a score | **false** (`docs/skill-philosophy.md` contains research references, failed-path history, failure hypotheses, unresolved questions, future-reader instructions and the v0.6.0 checkpoint; `docs/الفاحص-والعتبات.md` contains build distributions, threshold tables, corrupt tests and regeneration; `docs/خطة-تصدير-YuE2-والتحقق.md` contains implementation history and repo acceptance tests; `docs/منهج-التكييف-والبنك.md` contains data-factory/build-status/history; `bank/README.md` and `refs/README.md` contain build/repo details) | W4 keeps development docs unchanged in the repo but stops exporting them; creates a small production bundle with a short craft brief, one operational reference, a short card reference and a verified worked example; installer allowlist and tests updated |
| Every exported example earns its context cost | **false/mixed** (`SKILL.md` has duplicate gate/export snippets in quick path and steps, a long command dump, repeated blueprint/motif/line/phrase/cadence examples; `docs/مثال-كامل.md` repeats outputs and prose; docs repeat the same instrument/plan snippets) | W4 audits every example block individually (keep / shorten / remove) and records the decision; W5 keeps only canonical, copyable examples that show a unique shape or action and verifies all kept examples |
| Production docs can share the development docs without loss | **false/@owner decision** (owner wants development files left as they are, while the exported skill must carry only production material; dev governance and meta-skills confuse score writing) | Separate production docs path under `docs/skill/`; dev docs remain repo-only and unchanged; update the v0.7 allowlist decision in `DECISIONS.md` |

### Exported-doc audit (initial decisions; W4 records one row per example block)

| Current file | Dev-only or low-value content | Production decision |
|---|---|---|
| `docs/skill-philosophy.md` | experiment/research history, failure hypotheses, unresolved questions, future-reader instructions, v0.6 checkpoint, change-governance reading | Do **not** ship this file. Ship `docs/skill/دليل-الكتابة.md`: short plain brief with the core idea, useful analogies (mechanic, lazy programmer, AutoCAD/editor), role split, adaptation freedom, repetition inside vs variety between. No meta-skills, self-reflection, research, history, checkpoints, or "judge proposals" talk |
| `docs/منهج-التكييف-والبنك.md` | §4 history, §6 data factory, §7 build order, §8 build status, repeated tool details and version notes | Condense useful task facts into `docs/skill/مرجع-الأدوات.md`; leave dev file unchanged |
| `docs/المكتبي-والاسترجاع.md` | test reports/counts, cache internals, development status, duplicate tables | Keep only production invocation, need/response fields, brief/tier/repair essentials in the merged reference |
| `docs/خطة-تصدير-YuE2-والتحقق.md` | implementation changes, repo-only phase4b, cost analysis, acceptance tests | Keep production contract, pre-export checklist, agent gate vs production review in the merged reference; leave dev file unchanged |
| `docs/الفاحص-والعتبات.md` | build split/distributions, threshold tables, corrupt tests/seeds, regeneration commands | Do not ship threshold/build tables; production reference states gate vs review, blocking errors vs advisory warnings, exit codes, 12-TET note, no warning chasing |
| `docs/مثال-كامل.md` | repeated output dumps, prose that repeats rules, pre-v0.14 worksheet fields | Ship `docs/skill/مثال-كامل.md`: compact verified walkthrough updated for v0.14 (repeat panels, answer copy block, raw duration profile, strict summary); record per-example keep/shorten/remove audit |
| `bank/README.md` | build counts/methods, repo-only schemas, generation | Ship short `docs/skill/بطاقات-البنك.md`: card fields/IDs, unit types, `instrument_phrase`, useful excerpt notes; no build/repo-only sections |
| `refs/README.md` | corpus origin, DP alignment details, feature definitions for build, quality flags, regeneration | Do not ship; repo-only development reference |
| `SKILL.md` examples (13 code blocks) | duplicate gate/export commands, long command dump, many request snippets, repeated instrument/plan examples | W5 audit: keep one canonical copyable shape per action; move rarely needed request/field examples to production reference or schema; keep one short work-ABC example; remove duplicates and version/patch talk |

Additional source findings that shape W4/W5: production docs must not contain `v0.x` patch history, test/build commands, repository-only paths, research references, AGENTS/development checklists, or claims that an agent should judge skill changes. Examples that remain must be valid against the current tools, bank and fixtures, and must not add a new rule or imply auto-selection.

## 2. Decisions to approve

1. **Make panels and reuse repeat-span aware, not panel-size aware.** Detect contiguous repeated lyric spans of at least two lines, align panel boundaries so those spans get panels of their own length, and offer earlier complete cards for the matching later span as optional reuse choices. Do not require equal parent-panel sizes, do not force reuse, and keep sections/roles literal and provenance truthful. This also exposes short (2-line) cards that were previously hidden inside a 4-line panel, removing the need for extra `--lines` calls in the repeat case.
2. **Make the attached answer usable without making it automatic.** Keep the same-track, same-meter answer attached to each card option and keep omission valid. Add a read-only, copyable `instrument` block (role `answer`, `after_line`, card id, `start_midi`) to the worksheet/data and a concise how-to example in the production summary/reference; update the production worked example with a real optional attached-answer path. `plan_assemble`/`plan_compile` must continue to write no `instrument` unless the agent put it in `choices.json`.
3. **Describe short-note character with raw facts, not a new rule.** Add to each card option a raw duration profile: share of notes at the shortest 16th unit (`durs_16 <= 1`), note count, and median duration. Show it in the full worksheet and compact summary in plain abbreviated form. Do not add a beauty label threshold, warning, ranking, filter, target, or gate; shortlist rules and option order stay unchanged.
4. **Make the 24,000-character summary cap true.** When the normal summary exceeds the cap, use the existing compact rendering path for all summaries (not only `--more`) and a deterministic minimal fallback that keeps every panel, option id, reuse id and answer id addressable while dropping previews/reasons/extra description first. Full details remain in `worksheet.json`; no candidate is hidden or removed.
5. **Clarify natural start and style tags in production docs only.** State plainly that `natural_start_midi` is a suggested reference from the card's mapped first pitch; changing `start_midi` remains allowed and should be documented when there is a musical reason. Style tags such as "deep baritone" describe mood/energy, not a hard transposition instruction. Add no register rule, check, warning, or default fill.
6. **Keep development docs in the repository; export a separate production bundle.** Leave development files (`docs/skill-philosophy.md`, full `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/الفاحص-والعتبات.md`, `docs/مثال-كامل.md`, `bank/README.md`, `refs/README.md`, `AGENTS.md`) as development references in the repo. Create `docs/skill/` for the exported skill: a short craft brief with useful analogies (no meta-skills/self-reflection/development history), one concise operational reference, a short card reference and a verified worked example. Change `install.sh` and tests so dev docs and `refs/README.md` are not installed. This deliberately changes the v0.7 allowlist decision; add a decision row saying so.
7. **Rewrite `SKILL.md` from top to bottom as a fresh reader, not as another patch.** Read it as a new agent would, inventory every overlap, contradiction, unexplained term, long dense paragraph, development-only sentence and duplicate example, then rewrite it as one clear instruction set. Keep required boundaries and fields, but say each rule once, use the production docs only where detail belongs, and remove version/patch history and development governance from the production file.
8. **Audit every exported example on its own.** For each command, JSON, ABC, output or prose example in `SKILL.md` and the production docs, record what the agent can do differently because of it; keep only examples that show a unique copyable shape/action or prevent a real format error, shorten verbose ones, and remove duplicates or development trivia. Keep every example valid against the current tools/bank and verify kept examples in tests or validation.
9. **Preserve v0.6.0 and the separation of work.** No change to phrase-first selection, scale mapping, manual choice, optional `Ins`, bank/refs/thresholds, structural gate, post-write review, export contract, or score text rules. One poem and one model are evidence of these worksheet defects, not proof of beauty. No new agent run or listening claim is part of this release.

## 3. Base state

Measured on 2026-12-29 on `main` at `062820d`:
- `python3 -m unittest discover -s tests -p 'test_*.py'` = **53 tests OK** (114.1 s).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` = **161 tests OK, 1 skipped** (392.9 s).
- `python3 -m unittest discover -s tests -p 'test_checkpoint_v060.py'` = **7 tests OK**.
- Untracked evidence report exists at `reports/v013_findings/final_report.md`; raw runs stay ignored under `local_workspace/`.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Reuse requires identical panel/card line counts; panels split only by section and max 4 lines | `scripts/plan_worksheet.py:730` `_attach_panel_reuse`, `:764` `len(segs) != len(cur_lines)`, `:816-825` `_panel_card_option` exact length, `:1074-1095` `_panel_groups` | `reuse_panels=[]` in every Antara panel; 2-line cards for repeated pairs hidden inside 4-line panels; `dsl_01` needed extra `--lines` worksheets |
| 2 | Attached answer is visible only as compact fields; no copyable `instrument` block; worked example omits instrument | `scripts/plan_worksheet.py:1612-1630`, `:1668-1700`, `:1762-1764`; `SKILL.md:28,52`; `docs/مثال-كامل.md` §6 | 0 attached answers used in both runs; instrument time 0% / 3.7%; agent had to fetch intro manually |
| 3 | Card options omit short-note share; raw `durs_16` is only in full payload | `scripts/plan_worksheet.py:1569-1638`; `LABEL_DEFS` has density/neighbour but no duration descriptor | Chosen cards carry 48–65% sixteenths while labelled "medium movement"/"spacious"; output short-dur share 30–32% vs REF 6% |
| 4 | Summary cap fallback returns an over-cap layout | `scripts/plan_worksheet.py:1700-1861` (`return build(0)` at `:1861`), `CHOICE_SUMMARY_MAX_CHARS = 24000` at `:1455` | Saved `dsl_01` summary 32,794 chars (34,937 bytes) despite header `cap=24000`; violates promise and adds reading load |
| 5 | Natural-start wording is permissive but style-tag role is scattered; no register rule should be added | `SKILL.md:28,52`; input style files with "deep baritone vocals" | Both runs lowered most lines for deep baritone; expectation not met, but adaptation was documented and allowed |
| 6 | `SKILL.md` is a layered patch set, not one fresh-reader instruction set | `SKILL.md:11,21,28-34,36-44,46-52,61,72-94,96-118,120-254`; repeated rules/examples across all five sections | Fresh reader has to decide which mention is authoritative; context bloat; development governance points at `docs/skill-philosophy.md` |
| 7 | Exported docs mix production help with development research/history/tests/threshold tables | `install.sh:24-59`; `docs/skill-philosophy.md` §§2,9–12; `docs/الفاحص-والعتبات.md` §§1–6; `docs/خطة-تصدير-YuE2-والتحقق.md` "التغييرات المنفذة/معايير القبول"; `docs/منهج-التكييف-والبنك.md` §§4,6–8; `bank/README.md` build sections; `refs/README.md` | Production agent's context narrows or is pulled into development; docs repeat or stale beside SKILL |
| 8 | Examples are duplicated or verbose and not audited for production value | 13 code blocks in `SKILL.md`; `docs/مثال-كامل.md` result dumps; repeated plan/instrument/request examples in docs | Reading cost without a unique action/format; increases chance of stale examples |
| 9 | Tests lock the v0.7 dev-doc export behaviour and do not guard a production-only surface | `tests/test_install.py:130-155`, `tests/test_skill_docs.py:16-26,464-475`, `tests/test_bank_text.py:23-33` | Shipping dev docs looks required; no test catches dev/meta text or broken production-doc links |

**Already works and stays:** complete phrase-card panels, plain descriptions/raw values, mixed shortlist with `why_shown`, `--more` and full worksheet; `natural_start_midi` parity with compiler mapping; optional same-track/same-meter answer attachment and honest `answer: null`; literal sections/roles and repeat groups; manual `choices.json` + mechanical `plan_assemble.py`; optional instrument compile/gate/provenance/export; vocal-only byte stability; structural `check.py --gate`; post-write `review.py`/`copy_guard.py`; `bank/`, `refs/`, `thresholds.json`; 24 KB summary intent; v0.6.0 checkpoint tests; `reports/v013_findings/` as source evidence; development docs in the repository remain available for development and are not rewritten by this release.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release and merges the release branch into `main`.

### W0 — Baseline, plan approval, branch (P0)

**Files:** `docs/PLAN-v0.14.0.md`, `reports/v013_findings/final_report.md`, `docs/README.md`, `PROGRESS.md`
**Change:** Confirm owner approval and push access; never print or save tokens. Verify the tree is clean at `062820d` (otherwise commit the dirty baseline as `baseline`). Create branch `release/v0.14.0`, mark this plan approved, add its index entry in `docs/README.md`, commit the v0.13 findings report as source evidence, reset `PROGRESS.md` (last/next/suite/open questions), commit W0, tag `pre-v0.14.0`, push branch and tag.
**Tests:** Full baseline suites green (`tests` 53 OK; `scripts` 161 OK, 1 skipped; checkpoint 7 OK).
**Done when:** branch, baseline tag, approved plan, plan index entry, findings report, and `PROGRESS.md` are pushed.

### W1 — Repeat-aware panels and working reuse options (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, `scripts/test_plan_assemble.py`
**Change:**
- Detect contiguous repeated lyric spans of at least two consecutive lines from the normalized input lines. When such a span is embedded in a larger section panel, align panel boundaries so the repeated span becomes its own panel(s) with its exact line count; fill the remaining non-repeat chunks with the existing section-aware 2–4-line rule. Preserve existing panels when there is no repeat boundary. Do not rename/invent sections or roles.
- Replace the parent-panel-size requirement in `_attach_panel_reuse` with matching by the actual repeated target line span and ordered normalized lyrics. Offer earlier complete cards for the same span (all segments in order) as `reuse_options` on the later panel, alongside new-card options. Keep the existing deterministic order/shortlist behavior for reuse and `already_used` marking; do not force selection.
- Ensure the repeat-span panels make shorter complete cards (e.g. 2-line cards for the Antara pairs 1–2/3–4 and 25–26/27–28, and for 23–24 after the 25–26 boundary) visible without extra `--lines` calls. The worksheet remains read-only; the plan still chooses nothing.
**Tests:** On a fixture with repeated 2-line spans inside 4-line panels (and a non-repeat control): the repeated spans appear as exact panels with complete card options; later panels carry `reuse_options` for the earlier whole cards; a reuse plan and a new-card plan both assemble/compile/check and keep literal sections/provenance; no-repeat fixture keeps its panel grouping/reuse empty; deterministic repeated runs; no automatic choice. Existing worksheet/assemble tests adjusted only for intended panel boundaries and remain green.
**Done when:** repeated whole cards are offered for reuse in mixed-size cases with one worksheet call, and both reuse and new-card paths pass unchanged.

### W2 — Make the attached answer usable without auto-filling it (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, `scripts/test_plan_assemble.py`, `scripts/test_plan_compile.py`, `scripts/test_verify_provenance.py`, `scripts/test_check.py`
**Change:**
- For each option with a same-track/same-meter `answer`, add a read-only `choices_block` (or equivalently named field) object with the exact `instrument` entry the agent could copy: `role: "answer"`, placement `after_line` = panel last line, `card` = answer id, `start_midi` = answer natural start, and any required scale field matching current plan contract. Keep all existing `answer` fields unchanged and keep `answer: null`/reason honest when none exists.
- In the concise summary show the answer id/placement and a short instruction that the block can be copied into `instrument` in `choices.json`; show a compact block form only on demand/in full output if it would inflate the summary. Keep the header statement that omission is valid and the worksheet never writes `instrument`.
- W4 adds the production worked-example snippet showing the copied answer block in `choices.json` plus its assembled/compiled result. No compiler/gate/provenance logic change; adding an answer uses the existing optional `instrument` path. Cover both omission (vocal-only) and copied-answer paths; confirm vocal-only outputs remain byte-identical to pre-change.
**Tests:** Fixture with answer shows matching block/placement/natural start; same-track-no-answer stays null; different-track/wrong-meter never attached; worksheet still writes no `choices`/`instrument`; copied block assembles, compiles, passes `check --gate`, and `verify_provenance` (tampered answer card still fails); omitting the block leaves no `instrument` and byte-identical vocal-only outputs; checkpoint tests unchanged.
**Done when:** an attached answer has an exact optional block to copy in one step, omission stays valid/default-safe, and both paths pass gates without automatic filling.

### W3 — Show raw duration character and enforce the summary cap (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`
**Change:**
- Compute a raw duration profile per complete card option from its segments' `durs_16`: `n_notes`, `short16_share` (share of notes with `durs_16 <= 1`), and `median_dur_16` (or equivalent clearly documented raw fields). Add it to full option JSON and compact/full summary output in concise abbreviated form (`sn=` or similar). Document the definition in `SCHEMA`/header. Use it for display only: no label thresholds, no filtering, no re-ranking, no shortlist-rule change, no warning or gate.
- Fix `_choice_summary_report` so `len(text) <= max_chars` is true for all inputs, including rich 28-line panels with phrase cards, reuse and answers. When the normal build exceeds the cap, run the existing compact rendering levels for every summary (not only `show_more`) and add a deterministic minimal fallback that preserves every panel header, option id, reuse id and answer id; trim previews, reasons and extra descriptions before identifiers. Keep full payload in `worksheet.json`. W4 documents the enforced behaviour in the production reference.
**Tests:** Duration profile matches a hand-computed fixture and chosen real cards (`ref_002:e04`, `ref_004:e49`, `ref_005:e13`); existing shortlist IDs/order unchanged by the new field; `_choice_summary_report` returns ≤24,000 characters on a rich multi-panel fixture containing every card/reuse/answer id while all ids remain present/searchable; a forced tiny `max_chars` test keeps deterministic compact output; no warning/gate/threshold touched; existing cap tests green.
**Done when:** the worksheet shows the short-note character of each card as a raw fact, and no summary can exceed its declared cap while losing candidate access.

### W4 — Separate production docs/examples from development docs (P1)

**Files:** new `docs/skill/دليل-الكتابة.md`, `docs/skill/مرجع-الأدوات.md`, `docs/skill/بطاقات-البنك.md`, `docs/skill/مثال-كامل.md`; `install.sh`; `tests/test_install.py`; `tests/test_skill_docs.py`; `tests/test_bank_text.py`; `docs/README.md` (production-bundle note only)
**Change:**
- Keep all development docs unchanged in the repo (`docs/skill-philosophy.md`, full `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/الفاحص-والعتبات.md`, `docs/مثال-كامل.md`, `bank/README.md`, `refs/README.md`). They remain development references; do not ship them in the skill.
- Create the compact production bundle under `docs/skill/`: (a) `دليل-الكتابة.md` — production craft brief with core idea, useful analogies, who decides what, adaptation freedom and the two kinds of repetition; no research, failure history, hypotheses, unresolved development questions, v0.6 checkpoint, future-reader governance or meta-skills/self-reflection; (b) `مرجع-الأدوات.md` — one concise on-demand reference for retrieval needs/response/repair/tiers, worksheet/plan/choices/compile/verify fields, strict fit/join/instrument behavior, gate vs post-write review, export contract/preflight and the v0.14 answer-copy/duration/summary changes; no build/test histories, threshold tables, repo-only paths or development status; (c) `بطاقات-البنك.md` — concise card/unit/ID field reference (`unit_type`, features/excerpt, `instrument_phrase`); (d) `مثال-كامل.md` — compact verified three-line walkthrough updated for v0.14, including the optional attached-answer block path; remove repeated result dumps and prose; keep only unique copyable blocks.
- Audit every example block individually across `SKILL.md` (to be rewritten in W5) and the four production docs: record keep/shorten/remove and the unique action/format it serves. Remove duplicate gate/export commands, long command dumps, redundant request snippets and development trivia; move rare request/field examples to `مرجع-الأدوات.md` or rely on `--schema`; keep one canonical copyable shape per action. Verify every kept JSON/ABC/command example and any computed output against the current tools/bank in tests or validation.
- Update `install.sh` allowlist to install only `SKILL.md`, `scripts/*` runtime files, `thresholds.json`, `bank/cards*.jsonl`, `bank/blueprints.jsonl`, `bank/instrument_cards.jsonl`, `refs/ref_*.abc`, `refs/ref_*.json`, and `docs/skill/*.md` (drop the dev docs, `bank/README.md` and `refs/README.md`). Update comments/help text that describe docs. `docs/README.md` notes which docs are development-only and which production bundle is installed.
- Update tests: installation exact-tree/list tests expect the production bundle and explicitly reject dev docs/refs README bank dev README; production docs have no broken internal paths and are all referenced from `SKILL.md`; doc guards apply to installed/production docs and forbid hidden taste/forced rules/dev meta markers (version history, checkpoint, research references, build/test commands, change-governance) while preserving the existing development-doc guards. Update the v0.7 philosophy-install assertion to assert the new production brief installs and the dev philosophy stays repo-only, with decision rows for that change. Extend the existing worked-example test to also validate the production example and optional answer snippet.
**Tests:** `tests/test_install.py` green with expected production tree and dev docs absent; `tests/test_skill_docs.py` guards green (dev docs still intact, production docs clean, example blocks valid, production example compiles/passes gate/verify with and without answer, links valid); `tests/test_bank_text.py` scans production docs for stale phrase cap and passes; no dev doc content changed; full `tests` and scripts suite green after W4.
**Done when:** the installed skill contains only production docs/examples that each justify their context cost, dev docs remain untouched in the repo, the optional answer example is real, and installer/doc tests lock the boundary.

### W5 — Rewrite `SKILL.md` as a fresh-reader instruction set (P1)

**Files:** `SKILL.md`, `tests/test_skill_docs.py` (and `docs/skill/` links only if needed), `PROGRESS.md`
**Change:**
- First pass: read the installed `SKILL.md` top to bottom as a fresh reader with no memory of the project; record every overlap, contradiction, unanswered question, undefined term, patch-history/version note, development-only sentence, dense paragraph, duplicate example and ordering problem. Keep the inventory in `reports/v014_validation.md` at release.
- Rewrite, do not append: one clear opening (what the skill makes and the agent's job); fixed vs advisory input in one home; one canonical end-to-end flow instead of separate quick path/work method/tools repetitions; each hard rule and boundary stated once where used; useful commands at their step; detailed fields in `مرجع-الأدوات.md`/`--schema`; production docs linked only where needed and noted as on-demand. Remove the development-governance instruction (`docs/skill-philosophy.md` as "reference for judging any proposal or change"), version/history notes, repeated broad tool dumps and verbose examples. Keep plain terms defined once and the voice consistent.
- Fold in v0.14 surface: repeat-aware panels/optional reuse choices; optional same-track answer with copyable `instrument` block and omission valid; raw duration profile as display only; strict summary cap with full worksheet; clarify `natural_start_midi`/style-tag role. Keep all required semantics from v0.13: phrase-first, scale map, manual choice, optional `Ins`/`join_lines`, gate vs production review, export and 12-TET note, no auto-selection, no new thresholds/rules.
- Keep tests strong: retain semantic requirements that still apply, update only assertions that locked removed duplication/dev references or old structure, add fresh-reader guards for production-only references and no duplicate contradictory rules; assert the production example links. Measure before/after length/structure (lines, chars, code blocks, repeated key phrases) for the validation report; target one coherent flow and equal-or-lighter instruction load.
**Tests:** `tests/test_skill_docs.py`, `tests/test_install.py`, `tests/test_bank_text.py`, `tests/test_checkpoint_v060.py` all green; required behaviour terms and guards remain; fresh-reader checklist passed; every code block in production docs/SKILL audited and valid; no dev docs modified.
**Done when:** a fresh reader can follow one flow from poem to exported score without asking which repeated statement is authoritative, production-only docs links resolve, examples are unique and verified, and all required behaviour/guards still pass.

### W6 — Validation record and release (P0)

**Files:** new `reports/v014_validation.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, `docs/archive/PLAN-v0.14.0.md`, `docs/README.md`, `README.md`, `PROGRESS.md`, `SKILL.md` (frontmatter version), docs dates/status lines
**Change:** Run full suites and focused checks: (a) W1 repeat-span panels/reuse on the saved Antara input and fixtures, both reuse and new-card paths; (b) W2 answer copy block, omission and copied-answer paths, gate/provenance and vocal-only byte stability; (c) W3 duration profile accuracy and strict 24 KB summary cap on the real 28-line input; (d) W4/W5 production install audit (temp install shows only production docs/examples; dev docs remain repo-only/unchanged), example-block keep/shorten/remove table, fresh-reader inventory and before/after SKILL.md size/duplication comparison, worked example with/without answer, doc guards, and `test_checkpoint_v060.py`; (e) full `tests` and `scripts` suites; (f) deterministic before/after worksheet comparison on the same fixed Antara lines input showing new panels/reuse/answer block/duration profile/summary size, with choices still absent and no agent run; (g) confirm `reports/v013_findings/` unchanged and no raw/generated run outputs committed. Record commands/results in `reports/v014_validation.md`. Reread every changed production doc top to bottom and reread `SKILL.md` fresh. Update `CHANGELOG.md`, add §9 decision rows to `docs/DECISIONS.md`, bump `SKILL.md` frontmatter/version/changelog to v0.14.0, archive the plan to `docs/archive/PLAN-v0.14.0.md`, update README/docs indexes, set `PROGRESS.md` done, tag `v0.14.0`, merge `release/v0.14.0` into `main`, push branch/tag/main, and verify both point at release commit.
**Tests:** Full `python3 -m unittest discover -s tests -p 'test_*.py'` and `python3 -m unittest discover -s scripts -p 'test_*.py'` green; focused worksheet/assemble/compile/verify/check/checkpoint/doc/install tests green; validation report records all checks and audits.
**Done when:** all evidence recorded, docs reread and clean, production export verified, release tagged and merged into `main` and pushed, `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.14.0`, target branch `main`, baseline tag `pre-v0.14.0`, release tag `v0.14.0`.
- **Start:** check push access; never print or save tokens. Commit a dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/v0.14.0` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit generated output, except: `reports/v014_validation.md`, `reports/v013_findings/final_report.md` (committed as source evidence in W0), and small deterministic test fixtures needed under `tests/`/`scripts/` if the suite requires them. Do not commit temporary output, `local_workspace/`, raw sessions, or run artifacts.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.14.0` |
| C1 repeat-aware reuse and usable answer | W1–W2 | none |
| C2 duration profile, cap, production docs | W3–W4 | none |
| C3 fresh-reader SKILL and verified production surface | W5 | none |
| C4 release | W6 | `v0.14.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 repeat-aware panels and reuse | W0 |
| 3 | W2 attached-answer copy block and paths | W0, W1 |
| 4 | W3 duration profile and summary cap | W0, W1 |
| 5 | W4 production docs/example bundle and installer boundary | W1–W3 |
| 6 | W5 fresh-reader SKILL.md rewrite | W1–W4 |
| 7 | W6 validation and release | W1–W5 |

## 7. Out of scope

- **Editing development docs' content.** `docs/skill-philosophy.md`, the full `docs/منهج…`, `docs/المكتبي…`, `docs/خطة-تصدير…`, `docs/الفاحص-والعتبات.md`, `docs/مثال-كامل.md`, `bank/README.md`, `refs/README.md` and `AGENTS.md` stay as development references in the repo; only the release index/changelog/decision/plan bookkeeping is updated and they are removed from the production install. Their production replacements are separate files under `docs/skill/`.
- **Bank, refs, thresholds, gates, warnings, export contract.** No bank rebuild, answer lengthening, new warning code, `thresholds.json` change, `check.py --gate`/`review.py`/`copy_guard.py` change, or export change.
- **Automatic selection or filling.** No script chooses cards, reuse, notes, melisma, `start_midi`, or `instrument`; no automatic placement of answers; no generated `choices.json`.
- **Forcing natural starts or interpreting style tags as register commands.** No register gate, penalty, or forced transposition; lowering/raising stays an allowed, documented adaptation.
- **Forcing reuse or repetition.** Reuse remains one offered path; new-card choices stay equally valid; no invented sections or mandatory motif/chorus.
- **New experiments, listening, beauty claims, instrument-share targets.** No new agent run; no claim that the chosen cards or resulting scores sound better; no target to match REF percentages.
- **Broader worksheet redesign or performance work.** Keep the existing card/shortlist/instrument architecture; change only the defects above.
- **Production post-write review and historical reports.** Keep `reports/v013_findings/` as source evidence and all earlier release plans/CHANGELOG entries untouched apart from the new release entries.
- **Translating/rewriting development research or adding new philosophical claims.** The production brief only condenses what already guides writing; no new musical rule or aesthetic guarantee.

## 8. Definition of done

- [ ] W1: repeated line spans get their own panel(s) and later panels show earlier complete cards as optional reuse options; no extra `--lines` needed for those spans; reuse and new-card plans pass with literal provenance.
- [ ] W2: each attached answer comes with a copyable optional `instrument` block and placement; omission stays valid and byte-identical for vocal-only output; copied-answer path passes assemble/compile/gate/verify.
- [ ] W3: each card option shows a raw short-note/duration profile with no new threshold/ranking; every summary is ≤24,000 characters while all candidate ids remain accessible; full worksheet unchanged in detail.
- [ ] W4: production bundle exists under `docs/skill/`; only it is installed; dev docs stay unchanged and repo-only; every exported example and doc has a recorded value decision; worked example and optional answer path verified; installer/doc tests lock the boundary.
- [ ] W5: `SKILL.md` read fresh and rewritten as one clear instruction set; overlaps/contradictions/development/governance/patch-history removed; production links resolve; v0.14 surface and all required semantics covered; fresh-reader and doc tests green.
- [ ] W6: validation report records suites, focused checks, production install audit, example audit, fresh-reader inventory and before/after length, and deterministic before/after Antara worksheet comparison (no agent run); changed docs reread; version/changelog/decisions updated; plan archived; release tagged and merged into `main` and pushed; `PROGRESS.md` current.
- [ ] Full suite is green and changed docs are reread.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-29 | Align worksheet panels to contiguous repeated lyric spans and match reuse options by target span/ordered lyrics rather than equal parent-panel size; keep reuse optional and sections literal | proposed |
| 2026-12-29 | Show each attached same-track/same-meter answer as a copyable optional `instrument` block with placement and a worked example; omission stays valid and no tool writes `instrument` automatically | proposed |
| 2026-12-29 | Show raw card duration/short-note-share facts in worksheet output with no label threshold, ranking, warning, gate, or shortlist change | proposed |
| 2026-12-29 | Enforce the 24,000-character summary cap for all summaries with compact fallback preserving every option/reuse/answer id; full details stay in `worksheet.json` | proposed |
| 2026-12-29 | Clarify in production docs that `natural_start_midi` is a suggested reference and style tags describe mood/energy, not a transposition rule; add no register gate or forced start | proposed |
| 2026-12-29 | Keep development docs unchanged in the repository and export a dedicated compact production docs bundle under `docs/skill/` (craft brief without meta-skills/self-reflection/research/history, concise tool reference, card reference, verified example); stop installing dev docs and `refs/README.md` (changes the v0.7 allowlist decision) | proposed |
| 2026-12-29 | Rewrite `SKILL.md` top to bottom as a fresh reader into one instruction set, removing overlaps, patch/version history and development governance; audit every exported example individually and keep only unique, verified, task-helping examples | proposed |
| 2026-12-29 | Preserve v0.6.0 checkpoint, gates, bank, thresholds, export, and manual choice; validate deterministically with no new agent run, no listening/beauty claim, and no new musical rule | proposed |
