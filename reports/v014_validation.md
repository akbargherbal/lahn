# Validation record — v0.14.0

**Date:** 2026-12-29 · **Branch:** `release/v0.14.0` · **Base:** `main` at `062820d` (post-v0.13.0 notes), baseline tag `pre-v0.14.0`.

## W4 — Production docs and example audit

Kept development docs unchanged in the repository: `docs/skill-philosophy.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/الفاحص-والعتبات.md`, `docs/مثال-كامل.md`, `bank/README.md`, `refs/README.md`, `AGENTS.md`.

Production bundle under `docs/skill/`: `دليل-الكتابة.md`, `مرجع-الأدوات.md`, `بطاقات-البنك.md`, `مثال-كامل.md`. `install.sh` installs only these docs (plus runtime scripts/bank/refs); dev docs and READMEs are rejected.

### Example-block decisions (production docs)

| Doc / block | Decision | Unique action or format served |
|---|---|---|
| `بطاقات-البنك.md` L16 real card JSON (`ref_040:e63`) | keep | Real card shape and fields (`unit_type`, `features`, `adaptation_handles`, `excerpt`); checked field-by-field against `bank/cards.jsonl` in tests |
| `دليل-الكتابة.md` | no code blocks | Prose craft brief only; no example context cost |
| `مثال-كامل.md` 1 poem input | keep | Concrete 3-line poem with literal section tags and derived roles; used by the test to scaffold the example |
| `مثال-كامل.md` 2 scaffold command | keep | Canonical scaffold invocation with `--title`, meter/key/BPM; output title and sections verified |
| `مثال-كامل.md` 3 `lines.json` | keep | Worksheet input header and line shape; section/role parity with scaffold verified; worksheet options checked |
| `مثال-كامل.md` 4 worksheet command | keep | Canonical read-only worksheet with `--summary --brief --compact` and `--out` |
| `مثال-كامل.md` 5 option excerpt JSON | keep | Unique shape of `duration_profile` and optional `answer.instrument_block`; exact values matched against the run worksheet |
| `مثال-كامل.md` 6 repeat summary snippet | keep | Only copy of repeat-aware panel/reuse wording; reproduced on a 4-line repeated-lyrics fixture (`PANEL 2 lines=3,4 n=24 matching=3993 pool_limited=1` and reuse line) |
| `مثال-كامل.md` 7 `choices.json` | keep | Canonical full manual choices shape (`phrase` segments, explicit rhythm/contour, melisma, entry rest); assembled and compiled in tests |
| `مثال-كامل.md` 8 assemble command | keep | Canonical scaffold + choices assembly |
| `مثال-كامل.md` 9 optional answer header snippet | keep | Unique copyable `instrument` header key for the attached answer; answer path assembled, compiled, gated, verified and exported in tests |
| `مثال-كامل.md` 10 compile + verify commands | keep | Canonical compile and provenance-check pair; `--brief --compact` output matches exact JSON |
| `مثال-كامل.md` 11 verify brief output JSON | keep | Exact brief provenance report; equality tested |
| `مثال-كامل.md` 12 `work.abc` block | keep | One canonical work-file format example (header, sections, provenance, `w:`); exact compiled text tested |
| `مثال-كامل.md` 13 gate/export/check commands | keep | Canonical finish sequence and both vocal-only and answer paths; gate/export/yue2_check tested |
| `مرجع-الأدوات.md` 1 retrieve command block | keep | Four invocation modes with unique shapes: inline JSON, `--need-file`, `--needs-file --out`, instrument need; exercised successfully |
| `مرجع-الأدوات.md` 2 worksheet command block | keep | Unique partial `--lines 1,3` and `--instrument ...` queries; both executed successfully with the worked-example input |
| `مرجع-الأدوات.md` old answer JSON block (L65) | remove | Duplicate of the worked-example answer snippet and answer table; replaced by a short pointer to `مثال-كامل.md` §1–§2 |
| `مرجع-الأدوات.md` 3 scaffold/assemble anchor commands | keep | Unique `--climax-line`/`--calm-line` and anchor `--lines` workflow; flags checked against `--schema` |

### W4 checks

- `python3 -m unittest discover -s tests -p 'test_*.py'` → **57 tests OK** (119.9 s).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **164 tests OK (1 skipped)** (422.1 s).
- `python3 tests/test_skill_docs.py` → **27 tests OK** (production docs clean, links resolve, production example compiles/passes gate/verifies/exports with and without answer, real card example matches bank, production JSON blocks parse).
- `python3 tests/test_install.py` → **10 tests OK** (exact installed production tree, dev docs/READMEs absent, `$SKILL/` and relative doc paths resolve, fresh install smoke).
- `python3 tests/test_bank_text.py` → **2 tests OK**.
- Worked-example verification: scaffold → worksheet → assemble → compile → verify → gate → export → yue2_check → score gate both without and with the copied answer block; compact compile summary for answer path contains `instrument_blocks: 1`, `instrument_bars: 1`, `instrument_notes: 9`; verify prefix contains `instrument.verified_blocks: 1`, `verified_share: 1.0`.
- Repeat snippet verified on a 4-line repeated-lyrics fixture (panel 2 lines 3,4; reuse from panel 1; new-card path remains valid).
- `git diff` for the listed development docs and `AGENTS.md` is empty.

## W5 — Fresh-reader `SKILL.md` rewrite

### Fresh-reader inventory before rewrite

Read as a new agent with no project memory (pre-W5 `SKILL.md`: 254 lines, 33,714 chars, 4,451 words, 13 code blocks):

- **Overlaps/duplicate rules:** Arabic text immutability stated in the opening contract, "القواعد الصلبة", and the method; phrase-first/all-segments-in-order/no-cap stated in the quick path, tools list, hard rules, and line-writing section; optional `Ins`/`instrument` and its omission stated in the quick path, fixed/advisory inputs, tools quick reference, instrument example, compiler bullets, and hard rules; `scale_map`/`diatonic`/`chromatic`/explicit lists repeated in quick path, tool reference, hard rules, and line method; `fit` strict/cycle vs worksheet previews repeated in quick path, tool reference, hard rule text, and line method; `melisma.positions` 1-based repeated in compiler, phrase choice, and line-writing; `join_lines` repeated in quick path, tools quick reference, and line method; `--schema` repeated in tools and compiler/verifier; gate/review separation repeated in quick path, tools, hard rules, gate step, and export step; export steps/commands and quarter-tone note repeated in quick path and final flow.
- **Duplicate examples:** the 21-command bash dump repeats commands already shown in steps; repeated request JSON snippets duplicate each other and the production reference; the instrument example repeats the optional block described elsewhere; the work-ABC example appears beside the full worked example.
- **Ordering problem:** "المسار السريع" presents the full flow (steps 1–6), then "أدواتك" and "طريقة العمل" present the same flow again in different order; fixed/advisory input rules and hard rules sit after both, so a fresh reader must choose which mention is authoritative.
- **Dense paragraphs/undefined terms:** quick-path steps 1–3 and 6 bundle scaffold, duration prior, tool trace, workbook fields, selection, scale map, fit, `join_lines`, and provenance in single dense paragraphs; tools bullets repeat field lists already in production references; terms are defined only after multiple uses.
- **Development-only/patch language:** the prior W4 edit removed the governance link; the rewrite removes remaining old-structure references and keeps the production links on-demand only.
- **Target:** one flow (poem structure → worksheet → manual choices → compile/verify → structural gate → export/delivery), fixed/advisory inputs once, commands at their step, fields on-demand in `مرجع-الأدوات.md`/`--schema`, no repeated quick-path/tool/method copies.

Pre-rewrite metrics: 254 lines, 33,714 chars, 4,451 words, 13 code blocks; repeated key terms (`phrase` 24, `scale_map` 16, `instrument` 22, `--gate` 13, `plan_assemble` 10, `review.py` 7).

### Post-rewrite result

Rewrote `SKILL.md` as one flow: fixed/advisory input in one home; six ordered steps (scaffold → read-only worksheet → manual choices/assemble → compile/verify → structural gate → export/deliver); commands once at their step; detailed fields on-demand in `docs/skill/مرجع-الأدوات.md` and `--schema`; no quick-path/tool/method copies; no development-governance, version-history, or duplicate request snippets.

Post-rewrite metrics: **142 lines, 20,955 chars, 2,748 words, 8 code blocks** (from 254 lines, 33,714 chars, 4,451 words, 13 code blocks). Repetition counts dropped: `phrase` 24→10, `scale_map` 16→11, `--gate` 13→5, `plan_assemble` 10→7, `review.py` 7→2, `join_lines` 4→2, `melisma.positions` 4→2.

Fresh-reader rewrite checks:

- `python3 tests/test_skill_docs.py` → **28 tests OK** (includes new fresh-reader flow/budget guard: ≤180 lines, ≤30,000 chars, ≤8 code blocks, six flow steps, old duplicate headings absent, one canonical gate/export command, all JSON blocks parse, all `$SKILL/` paths resolve, production-doc links and dev-doc boundary preserved).
- `python3 tests/test_install.py` → **10 tests OK** (fresh install includes production docs/SKILL and rejects dev docs).
- `python3 tests/test_bank_text.py` → **2 tests OK**.
- `python3 -m unittest discover -s tests -p 'test_checkpoint_v060.py'` → **7 tests OK**.
- Reread rewritten `SKILL.md` top to bottom; fixed wording/typos and kept every required semantic phrase tested by the doc guards.

## W6 — Full validation and release

### Full suites and focused checks

- `python3 -m unittest discover -s tests -p 'test_*.py'` → **58 tests OK** (118.1 s).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **164 tests OK (1 skipped)** (410.4 s).
- Focused W1–W3 checks (`test_plan_worksheet`: repeat-span exact panels/reuse, attached answer fields, answer never borrowed/wrong meter, raw duration profile, rich-panel summary cap IDs; `test_plan_compile`: answer block natural start + vocal byte stability, instrument-absent byte identity; `test_verify_provenance`: answer block verify + tamper, instrument alignment + tamper) → **9 tests OK** (47.8 s).
- `python3 tests/test_skill_docs.py` → **28 tests OK**; `python3 tests/test_install.py` → **10 tests OK**; `python3 tests/test_bank_text.py` → **2 tests OK**; `python3 -m unittest discover -s tests -p 'test_checkpoint_v060.py'` → **7 tests OK**.

### Production install and boundary audit

- `bash install.sh --list` includes `docs/skill/*.md` and the runtime scripts/thresholds/compact bank/refs only; it excludes `docs/skill-philosophy.md`, all development `docs/*.md` outside `docs/skill/`, `bank/README.md`, `refs/README.md`, project tests, build tools, and raw data.
- Temp `--project` install tests deploy exactly the allowlisted tree (four production docs under `docs/skill/`), reject every development doc/README, and verify installed `$SKILL/` and relative doc paths resolve. Fresh-install smoke runs `retrieve.py`/`review.py` from another project.
- Development docs and `AGENTS.md` unchanged: `git diff --stat pre-v0.14.0 -- docs/skill-philosophy.md docs/منهج-التكييف-والبنك.md docs/المكتبي-والاسترجاع.md docs/خطة-تصدير-YuE2-والتحقق.md docs/الفاحص-والعتبات.md docs/مثال-كامل.md bank/README.md refs/README.md AGENTS.md` → **empty**.
- `reports/v013_findings/` unchanged: `git diff --stat pre-v0.14.0 -- reports/v013_findings` → **empty** (only `final_report.md` tracked); no raw sessions, `local_workspace/`, downloaded files, or generated score/worksheet artifacts committed.

### Final exported example-block audit (`SKILL.md`)

| Block | Decision | Unique action or format served |
|---|---|---|
| L37–39 scaffold command | keep | Canonical `plan_scaffold.py` invocation; step 1 copyable call |
| L45–47 retrieve blueprint command | keep | One unique optional blueprint request/brief call; motif uses same tool, `--needs-file` described in prose; reference has other modes |
| L55–57 worksheet command | keep | Canonical read-only worksheet call with `--summary --brief --compact --out` |
| L79–84 instrument JSON | keep | One copyable optional `instrument` header list shape (`intro`/`interlude`); attached answer copy shape is the distinct worked-example §2 path |
| L88–90 assemble command | keep | Canonical manual `choices.json` + scaffold assembly |
| L96–99 compile + verify commands | keep | Canonical compile/verify pair; brief output contract described inline |
| L107–109 structural gate command | keep | Canonical `check.py --gate` call |
| L120–124 export + yue2_check + score gate commands | keep | Canonical export/finish sequence; duplicated quick-path copies removed |
| Old SKILL: 21-command dump, blueprint/motif/line/phrase/cadence/melisma/breath request snippets, provenance example, phrase choice line, batch request, work-ABC block, repeated gate/export blocks | removed | Duplicated reference/worked-example material or old quick-path structure; canonical work-ABC example lives in `docs/skill/مثال-كامل.md` §3 |

Production-doc example decisions are in the W4 table above; all kept JSON blocks parse, kept commands/paths resolve, and the worked example compiles/passes gate/verifies/exports both vocal-only and with the copied answer block.

### Deterministic before/after Antara worksheet comparison

Same fixed input `local_workspace/v0130_agents_output/dsl_01/lines.json`, same command `python3 scripts/plan_worksheet.py --input lines.json --out worksheet.json --summary --brief --compact` run from two temporary directories: baseline code from tag `pre-v0.14.0` in `/tmp/opencode/lahn-pre-v0.14.0` and release code from `/content/lahn`; both runs ~91 s. No agent run and no `choices.json`.

| Observation | Before (`pre-v0.14.0`) | After (v0.14.0) |
|---|---|---|
| Panels / line spans | 8 panels: `[1,2] [3,4,5,6] [7,8,9,10] [11,12,13,14] [15,16,17,18] [19,20,21,22] [23,24,25,26] [27,28]` | 10 panels: `[1,2] [3,4] [5,6,7,8] [9,10,11,12] [13,14,15,16] [17,18] [19,20,21,22] [23,24] [25,26] [27,28]` |
| Panel options / reuse options | 192 options / 0 reuse options | 240 options / 48 reuse options (panel 2 lines 3–4 reuses panel 1; panel 10 lines 27–28 reuses panel 9) |
| Attached answers / copyable blocks | 120 answers / 0 `instrument_block` | 150 answers / 150 `instrument_block` |
| Raw `duration_profile` in full worksheet | 0 options | 240 options |
| Summary size | 32,794 chars, 399 lines (over 24,000 cap) | 13,541 chars, 175 lines (≤24,000 cap; minimal ID index) |
| IDs reachable in summary | 79 unique option IDs; all present | 80 unique option IDs; all present, plus reuse and answer IDs (0 missing) |
| Read-only / no choices | top keys only worksheet/reading; no `choices`/`instrument`; files: `lines.json`, `summary.txt`, `worksheet.json` | same: no `choices`/`instrument`, no `choices.json`, same three files |

The capped Antara summary is the deterministic minimal ID index (full details/previews/duration profiles stay in `worksheet.json`); a normal under-cap summary shows `dn=/sn=/md=` as verified by the focused duration-profile test and production worked example.

### Docs, release, and integrity

- Updated `SKILL.md` frontmatter to `0.14.0`, added the v0.14.0 changelog entry, added decision rows to `docs/DECISIONS.md`, archived the approved plan to `docs/archive/PLAN-v0.14.0.md`, and updated `README.md`/`docs/README.md` indexes/status/installer description.
- Reread the changed production docs (`docs/skill/*` and `SKILL.md`) and release docs top to bottom; fixed wording/typos and verified no rot/contradiction/confusion remains.
- Release actions: tag `v0.14.0`, fast-forward `main` from `release/v0.14.0`, push branch/tag/main; verified both `main` and `v0.14.0` point at the release commit. No new agent run, listening claim, beauty claim, or new musical rule.
