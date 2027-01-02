# Changelog

## v1.0.2 — 2027-01-02

Focuses on category-B setup causes (runtime docs, tool visibility, post-write review), not model architecture or fine-tuning, without changing the bank, refs, thresholds, structural gate, YuE2 output, export layouts, optional instrument, constraint 3, phrase-first material, scale mapping, or post-write review separation.

### Advisory post-write form measures (W3)
- `scripts/review.py` adds an info-only `form_measures` block to the review report: time from start to first vocal note and any pre-vocal span, instrument active bars and note-time share, vocal rest share, explicit `join_breaths` bars, and repeated-section pitch/contour return similarity. Timing uses the score when `--score` is supplied, otherwise the work file; join-breath and return measures are `null`/`not_checked` without `--plan`.
- The block is marked `info_only: true` and carries static reference context only: no warning threshold, no exit-code effect, no change to `check.py --gate`, and no feedback loop to the agent. `docs/skill/مرجع-الأدوات.md`, `SKILL.md`, and `docs/ai_agent_workflow.md` describe it.

### Runtime-doc coherence and omission wording (W2, W5)
- `SKILL.md` was rewritten top-to-bottom as one coherent instruction set (154 lines, 6 steps, 8 code blocks): one clear instrument-optionality statement (`تركها صحيح`), no repeated `تركها صحيح تمامًا`/`اختياري تمامًا` formulas, post-write review in its own production section, and the W3 `form_measures` description integrated.
- The minimum-form wording experiment (W2) was tested with two ordinary-agent replays and reverted after mixed form measures; the minimum-form rule remains in `docs/skill-philosophy.md` only and stays open.
- `docs/skill/دليل-الكتابة.md`, `docs/skill/بطاقات-البنك.md`, `docs/skill/مرجع-الأدوات.md`, and `docs/ai_agent_workflow.md` were aligned; `tests/test_skill_docs.py` adds a guard for single optionality wording and `form_measures` docs.
- The conditional tool follow-up (W4) was skipped because W2 replays asked only for standard blocks available within existing 1–4-bar cards; no code changed.

### Validation and release (W6)
- Full-set replay (3 runs), baseline/measure tables, and the honest defect audit (`solved`/`partly improved`/`unchanged`/`open`) are recorded in `reports/v102_validation.md` and the archived plan `docs/archive/PLAN-v1.0.2.md`. No stable behavioral improvement is claimed; defects 1, 4, 5, 6, 8 stay open and 2, 3, 7 are partly improved.
- Plain and compressed export layouts remain equal on all ten pipeline steps; release state is recorded in `reports/v102_validation.md`.

## v1.0.1 — 2027-01-01

Repairs three owner-listening defects without changing the bank, refs, thresholds, structural gate, YuE2 output, export layouts, optional instrument, constraint 3, phrase-first material, scale mapping, or post-write review separation.

### Missing lyrics: stop and ask (W1)
- `SKILL.md`, `docs/skill/دليل-الكتابة.md`, `docs/ai_agent_workflow.md`, `docs/skill/مرجع-الأدوات.md`, and `scripts/plan_scaffold.py` add one narrow exception to the work-alone rule: when the request and its files contain no Arabic lyrics, stop before scaffolding and ask the owner for the lyrics. Never invent a substitute poem, vocalise, or `آ / لا` placeholder and never copy reference lyrics automatically; legitimate Arabic words stay accepted. The scaffold error says the same and writes no output on failure.

### Optional return opportunities from literal section tags (W2)
- `scripts/plan_worksheet.py` keeps exact-repeat `repeat_groups`/`reuse_options` unchanged and adds display-only `return_opportunities` for chorus/hook, opening/intro, or a section label that appeared earlier, even when lyrics differ. Later panels show `return_options` with `return_of_panels`/`return_reason`; the same cue refs appear in the full worksheet and in normal, compact, and minimal summaries.
- Return is an opportunity only: reusing an earlier whole card in order or choosing a new card are both valid; nothing is forced, renamed, or invented, and no lyrics or melody are copied automatically. The worksheet still never writes `choices.json` or `instrument`.

### Real full-bar silence via `plan.join_breaths` (W3)
- `scripts/plan_compile.py` validates explicit `plan.join_breaths` entries (`after_line` and `rest_16` as a positive multiple of the meter's full-bar units: 16 in 4/4, 12 in 3/4, 8 in 2/4), rejects non-aligned values, the last line, unknown lines, duplicates, and `join_lines: true`, and emits full silent bars in both `V: Vocal` and `V: Ins` with `% breath:` provenance and manifest/summary fields (`join_breaths`, `join_breath_bars`).
- `scripts/verify_provenance.py` verifies both voices when instrument blocks or breaths exist and reports `join_breaths`. Empty or absent `join_breaths` keeps byte-identical output. Placement stays optional and writer-chosen: no automatic placement, default entry, quota, warning, or gate.

### Longer intro/interlude from existing cards: tested and reverted (W4)
- Ordered same-slot instrument chains and worksheet 5–8 bar `longer_options` were implemented and passed focused deterministic tests, but two agent replays on `im_qais_kurd_01` ignored the six ready longer options and kept single 3-bar intro/interlude cards (0 chained slots), matching the unused v0.18.0 W5 result.
- Per the plan's keep/revert rule, the longer-block code, worksheet exposure, docs, and tests were reverted cleanly; W3 real breaths remain. No bank edit, card lengthening, quota, or gate was added.

### Validation and release (W5)
- `SKILL.md` was rewritten top-to-bottom as one coherent instruction set for 1.0.1 (no stacked patches, contradictions, or leftover wording) and carries metadata version `1.0.1`.
- Validation, replay details, plain/compressed export parity, and release state are recorded in `reports/v101_validation.md`; the plan is archived at `docs/archive/PLAN-v1.0.1.md`.

## v1.0.0 — 2027-01-01

Promotes version 0.19.0 to 1.0.0 and records it as the non-regression stop point: future releases start from it, may not roll back its kept behavior, and never return to 0.x versions; v0.15.0 and v0.6.0 remain recorded checkpoints inside it. This is a record-and-cleanup release: no change to music logic, bank, refs content, thresholds, structural gate, phrase-first material, optional instrument, constraint 3, `join_lines`, YuE2 output, or either export layout.

### Stop point and version 1.0.0
- `SKILL.md` metadata version is `1.0.0`; `README.md`, `docs/README.md`, `docs/skill-philosophy.md`, `docs/data-inventory.md`, `docs/DECISIONS.md`, `PROGRESS.md`, and next-release notes record v0.19.0 as the frozen floor and 1.0.0 as the current version.
- Next goals are recorded only (not implemented): lift quality past 9/10 via finetuning, and reduce cost from ~25k–40k tokens per generated score.
- Stale current-version lines (v0.15.0/v0.17.0) corrected in the data inventory and README.

### Private detail and path cleanup
- Removed the owner email and real GCS bucket name from tracked files; docs use “ask the owner” and `gs://<bucket>` and say to ask the owner for access.
- Replaced absolute local home and notebook-root paths with relative or generic references across docs, reports, studies, scripts, metadata, data, and database files; JSON/JSONL, the enriched dataset pickle, and SQLite remain valid, and script behavior is unchanged.
- Scrubbed the real bucket name from the enriched dataset pickle (`audio_uri` and `alignment_uris`) and replaced the absolute notebook root in the SQLite track source path; the new guard scans binary tracked files too (`git grep -a`).
- New guard `tests/test_skill_docs.py::test_tracked_files_have_no_private_details_or_absolute_machine_paths` fails if tracked files contain the email, real bucket name, or absolute home/notebook-root prefixes.

### Release validation
- `reports/v100_validation.md` records suites, export checks, and release state; the plan is archived at `docs/archive/PLAN-v1.0.0.md`; `release/1.0.0` was merged into `main` (fast-forward) and tagged `v1.0.0`.

## v0.19.0 — 2026-12-31

Promotes the kept `study/v0.19-vision` work after the owner reviewed the version and asked for a Claude package check before merging: a visible free vision note before numeric tools (W3-b) and a documentation coherence audit (D1). No change to code, bank, thresholds, structural gate, music logic, phrase-first material, optional instrument, constraint 3, `join_lines`, YuE2 output, or either export layout. W2 was skipped; W4 and W5 were not run as separate items and remain next-release notes.

### Free vision note before numeric tools (W3-b)
- `SKILL.md` and `docs/ai_agent_workflow.md` ask the agent, after reading the poem and skill and before the first plan/worksheet script, to write a short visible note in its reply about what this poem needs: how it opens, where the ear needs a breath or space, where the peak is, how it closes, and the role of instrument or silence. The safe valid choice stays available; no template, fixed length, required keys, numeric target, or gate.
- Evidence (`studies/im_qais_kurd_01/experiments/w3_vision_note.md` and `w3_vision_3/`–`w3_vision_4/`): two runs on `im_qais_kurd_01` wrote visible notes before any skill script and followed poem-specific claims (opening phrase return and closing in run 3; four light monophonic blocks, peak at the wolf address, closing D4 in run 4). Both pass provenance, gate, and YuE2 checks. W3-a failed and was replaced by the clearer wording.

### Documentation coherence (D1)
- Updated `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, `docs/skill/مثال-كامل.md`, `docs/ai_agent_workflow.md`, and `docs/الفاحص-والعتبات.md`: `answer_options` is described beside `answer`; stale worksheet segment keys are corrected (`source_n_syllables`, `feasible_for_line`); `--by-line`/`--compare` are attributed to `check.py` while `review.py` includes them in its full report; the `Ins` optionality is stated once with one advisory distribution sentence; long worksheet/`choices.json` paragraphs are split; the placeholder meta note stays only in the worked example; `full_bank` wording is clearer; the W3 vision paragraph sits first under the path heading.
- New guard `tests/test_skill_docs.py::test_v019_answer_options_and_review_flag_attribution_docs` checks the corrected fields and flags.

### Claude package and release validation
- `bash install.sh --claude --out lahn.zip` builds a 29-file, 7.5 MB package with `SKILL.md` at root, gzip bank files, `refs.jsonl.gz` (354 refs), no nested ZIP, and no plain refs directory; extracted compressed-only smoke checks passed (`retrieve.py`, `check.py`, `yue2_check.py`, `review.py`).
- `reports/v019_validation.md` records the final suites, package checks, and release state; the plan is archived at `docs/archive/PLAN-v0.19.0.md`; `study/v0.19-vision` was merged into `main` (fast-forward) and tagged `v0.19.0`.

## v0.18.0 — 2026-12-31

Promotes the kept single-cause experiments from `study/im-qais-kurd-01` on the `im_qais_kurd_01` case: worksheet handover visibility (W3), varied same-track answer options (W4a), conditional instrument-distribution guidance (W6), and clearer worked-example framing (W7). W2 (wording-only handover) and W5 (chained blocks) were reverted; W8 (extra review numbers) was skipped. The v0.15.0/v0.17.0 checkpoints, phrase-first material, scale mapping, structural gate, post-write review separation, optional instrument, bank/refs/thresholds, YuE2 output, and plain OpenCode/compressed claude.ai exports are unchanged. No quota, musical-quality gate, accompaniment under vocals, `join_lines` change, or bank edit.

### Worksheet handover visibility (W3)
- `scripts/plan_worksheet.py` exposes `trailing_rest_16` on instrument/answer cards and in the summary, and shows `tr=`/`entry_rest_16` information with a plain handover note: after an instrument block, either the card already ends with a rest or the next sung line can set `entry_rest_16 > 0`; the choice and length remain the writer's. The tool never fills `choices.json` or writes an instrument block automatically.
- Evidence in the study replays: 0 cut entries of 4 in each W3 run versus 2/2 in the control, with no change to gates or music logic.

### Varied same-track answer options (W4a)
- The worksheet adds `answer_options`: up to three optional same-track, same-meter answer cards spanning distinct bar lengths (shortest, middle, longest where lengths differ), each with its own ready-to-copy `instrument_block`. The existing `answer` remains the deterministic shortest-first default; pick one or none. Summary and tests include the present, missing, and reuse cases.

### Conditional instrument-distribution guidance (W6)
- Added one conditional paragraph in `SKILL.md`: if the writer chooses instrument blocks, distribute them across the song instead of only at the start and end (short answer between lines, longer interlude between sections, avoid long vocal-only stretches, vary block lengths and positions). It is guidance without a quota, warning, gate, or automatic choice; omitting instrument remains fully valid. Study replays: 6 blocks and higher instrument share; the paragraph is kept for v0.19 to revisit with listening evidence.

### Worked-example framing (W7)
- `docs/skill/مثال-كامل.md` and the `SKILL.md` pointer label the Qamar Baghdad score as one valid choice, not a template or standard, including its 4-block instrument layout; study replays still varied shape (5–6 blocks).

### Validation and release (W9)
- Study evidence: `studies/im_qais_kurd_01/handoff.md`, `studies/im_qais_kurd_01/metrics.md`, `studies/im_qais_kurd_01/validation/dsl_hijaz_01/report.md`, and `studies/im_qais_kurd_01/validation/export_parity.md`. Cross-case `dsl_hijaz_01` improved from 4 to 6 blocks, 11.63%→18.48% instrument share, 3/3→1/5 zero-gap transitions; plain/compressed exports matched 11/11 checks.
- Owner approved the branch after 3 real YuE2 takes from `w7_run2/score.abc`: Q1 answer says the vocal entry after the intro improved and is not sudden, but the intro is short. Listening questions Q2–Q12 remain open for v0.19 in `studies/im_qais_kurd_01/listening_questions_after_real_generation.md` and `docs/ملاحظات-الإصدار-القادم.md`.
- `reports/v018_validation.md` records the final suites and release state. `study/im-qais-kurd-01` was merged into `main` (fast-forward) and the plan archived at `docs/archive/PLAN-v0.18.0.md`.

## v0.17.0 — 2026-12-30

Fixes verified worksheet diversification, own-poem source leak, worked-example ID leak, and maqam/export defects from the four session-analysis reports. The v0.15.0 quality checkpoint (including the v0.6.0 winning behavior), phrase-first material, scale mapping, structural gate, post-write review separation, manual choice, bank/refs/thresholds, 12-TET scope, and plain OpenCode/compressed claude.ai exports are unchanged.

### Seeded worksheet diversification and own-poem ref exclusion (W1)
- `scripts/plan_worksheet.py` adds `--seed` / header `seed`; with no seed a random integer is drawn and recorded in `header.seed`. Same seed and input reproduce identical output; different seeds change only tie-break order in the phrase panel pool/shortlist and instrument candidates (via a private tie-break in `retrieve.Librarian.group`, with no score, ranking, filter, warning or gate change). Panel cache keys include seed, excluded refs and used ids.
- The worksheet normalizes Arabic input lines (strip diacritics/tatweel/punctuation; unify hamza/alef/teh marbuta/yeh forms; collapse whitespace) and matches them against `refs/ref_*.json` `lines[].text` through the shared plain-or-compressed `RefReader`. Matching refs are excluded from phrase pools and all worksheet retrieval (including instrument candidates) and recorded sorted in `header.excluded_refs`. Detection runs on all input lines before `--lines` filtering; summary header shows `seed` and `excluded_refs`.
- On the report poems: Antara 28 verse lines → `ref_028`, `ref_104`, `ref_106`, `ref_107` excluded; Imru' al-Qais 26 lines → `ref_112` excluded; no excluded ref appears among candidates.
- Docs updated (`SKILL.md`, `docs/skill/مرجع-الأدوات.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/مثال-كامل.md`).

### Unified modal key parsing and export mapping (W2)
- `scripts/abclib.py` unifies key parsing/normalization: `parse_key_scale` accepts standard and modal spellings (`D Kurd`, `D Nahawand`, `D Hijaz`, `D Ajam`, `Dphr`, trailing punctuation/parentheticals, leading `K:`, underscores); `key_alternations` follows the parsed major/minor class; `read_abc` preserves the full `K:` value for standalone and inline key changes while ignoring trailing ABC attributes; `card_source_key` captures the full K value.
- `scripts/yue2_export.py` maps modal keys by tonic/mode: `Kurd`/`Nahawand`/`Hijaz`/`Dphr` (and `Phrygian`) → native minor (`D Kurd` → `Dm`, `D# Kurd` → `D#m`), `Ajam` → native major (`D Ajam` → `D`). The sidecar keeps `source.initial_key` (full original), `source.native_key` (mapped) and `key_was_remapped`.
- Tests: `scripts/test_yue2.py` adds modal parse/export/sidecar/roundtrip cases and `read_abc`/`card_source_key` coverage; `scripts/test_plan_compile.py` adds planner/compiler modal parity.

### Anonymized worked examples and doc guards (W3)
- Replaced real card/instrument/ref IDs in `docs/skill/مثال-كامل.md`, `docs/مثال-كامل.md`, `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, and `docs/skill/بطاقات-البنك.md` with consistent placeholders (`P1`…`P9` phrase cards, `I1`…`I4` instrument cards, `P10`/`P11` in the dev snippet, generic `ref_NNN:eNN`/`ip:ref_NNN:NNN` shapes). The card-reference JSON is labeled an anonymized shape example; real numbers/workflow results stay truthful.
- `tests/test_skill_docs.py` maps placeholders to real IDs through an internal fixture for assemble/compile/verify/export tests, anonymizes the displayed verify brief before comparison, and guards production/example docs against real-looking bank card/ref IDs.

### Validation and release (W4)
- `reports/v017_validation.md` records baseline and final suites, seed/exclusion evidence, modal export end-to-end checks, doc rereads, and release state.
- Source bank, refs, thresholds, gates, and music logic unchanged; no generated output committed.

## v0.16.0 — 2026-12-30

Adds a separate claude.ai ZIP export with a compressed runtime bank while keeping the source bank, OpenCode installs, music logic, data, and tool outputs unchanged. The v0.15.0 checkpoint (including the v0.6.0 winning behavior), phrase-first material, scale mapping, structural gate, post-write review separation, manual choice, thresholds, gates, and 12-TET scope are unchanged.

### Shared plain-or-compressed runtime readers (W1)
- `scripts/abclib.py` adds standard-library readers for both runtime layouts: data files prefer the plain file and otherwise read a sibling `.gz`; references prefer a plain `refs/` directory and otherwise read the sibling gzip JSONL bundle `refs.jsonl.gz` (or a direct bundle path). Compressed data is read directly, never unpacked or written into the skill folder.
- Routed bank/ref readers through the helpers: `retrieve.py` (cards, cards C, blueprints, instrument cards, cache fingerprint), `plan_compile.py` (cards/instrument cards), `line_helper.py` (phrase card lookup), `abclib.card_source_key` (refs JSON key), `duration_prior.py` (refs JSON), and `copy_guard.py` (refs ABC). Plain files still win when both exist; custom `--bank`/`--refs` paths work in either layout.
- New `scripts/test_compressed_layout.py` proves compressed-only parity on fixed data: full card counts/IDs and lazy instrument loading, tier/split retrieval, compressed-source cache fingerprints, plan compilation with instrument, line helper, duration prior, card source key, copy guard, and no writes inside a read-only tree.

### `install.sh --claude` package builder (W2)
- Added `bash install.sh --claude [--out FILE] [--force]` (default `./lahn.zip`) and repository-only `tools/package_claude.py`. It stages the same runtime allowlist, stores `cards.jsonl`, `cards_c.jsonl`, and `instrument_cards.jsonl` as deterministic `.gz`, stores only runtime `ref_*.abc`/`ref_*.json` in the gzip JSONL data file `refs.jsonl.gz`, and writes `SKILL.md` at the outer ZIP root. A real claude.ai upload rejected a nested `refs.zip`, so the package uses the data bundle instead of any nested ZIP.
- Package guard: root `SKILL.md`; no plain bank copies or `refs/` directory; no repository-only files or `__pycache__`/`.pyc`; at most 200 files and 30,000,000 uncompressed entry bytes; deterministic output; existing output requires `--force`.
- `--project` and `--global` keep the exact plain 382-path v0.15.0 layout (contents from this release's source); tests cover package layout, limits, deterministic rebuild, argument errors, and extracting/running the compressed-only package.

### Frontmatter, invocation, and production docs (W3)
- `SKILL.md` moves `version` into standard frontmatter `metadata.version` (keeping `name` and `description`) and defines `$SKILL` as the folder containing `SKILL.md`, with path-substitution wording when the shell variable is not set.
- Production docs (`مرجع-الأدوات.md`, `بطاقات-البنك.md`) now describe the `.gz` and `refs.jsonl.gz` storage truthfully and say not to unpack it; doc guards updated. `docs/skill-philosophy.md` records v0.15.0 as the current checkpoint preserving v0.6.0 behavior.

### Validation and release prep (W4)
- `reports/v016_validation.md` records full suites, package limits/metrics, decompressed-byte equality, plain-install allowlist parity, read-only compressed-only end-to-end workflow parity, and the live claude.ai upload/run check (the rebuilt package with `refs.jsonl.gz` was uploaded to claude.ai by the owner and confirmed working).
- Source bank/refs stay plain and unchanged; no generated archive is committed.

## v0.15.0 — 2026-12-30

Documentation-and-example release from the Qamar Baghdad Track 2 result and owner clarifications: the next-release notes now match the session, the old three-line example is replaced by a **good-way-vs-poor-way** walkthrough (the Qamar score as one good path, not an ideal or standard, against the weaker prior score), `SKILL.md` and production docs present style prompts/tags as negotiable context and cards/worksheet as raw material/menu, and the long-summary fallback keeps compact facts before the pure ID index within the existing 24,000-character cap. The v0.6.0 checkpoint, phrase-first material, scale mapping, structural gate, post-write review separation, manual choice, bank, thresholds, export contract, and 12-TET scope are unchanged. No new musical rule, threshold, gate, automatic choice, copy-guard policy change, agent experiment, or listening/beauty claim.

### Next-release notes (W1)
- Rewrote `docs/ملاحظات-الإصدار-القادم.md` from the Track 2 result and owner clarifications: style prompt as generator-oriented, negotiable context with writer tradeoffs; tags as guidance; only Arabic verses fixed; adding music between verses encouraged; cards as raw material and worksheet as a menu; good-way-vs-poor-way example decision; 240.0 s, 406 Vocal, 88 Ins/11 bars (~13.7%), 4 blocks including answer after line 2, 24/24 natural starts, final D4, owner listening 8.5/10; both scores 100% bank notes and passing gates; copy-guard policy unresolved; corrected long-summary finding; removed stale Track 2 / old-example / `--brief` claims.

### Coherent `SKILL.md` and production docs (W2)
- Rewrote `SKILL.md` top-to-bottom as one instruction set (143 lines, 31,569 chars, 6 step headings, 8 code blocks): prompt/tags negotiable, only Arabic verses fixed, worksheet as library not form, positive optional breathing/character, style prompt/tags not an instrument trigger; internal repetition clarified as musical form while reuse stays optional. Removed overlaps, stale wording, and contradictions.
- Aligned `docs/skill/دليل-الكتابة.md` (added cards-as-raw-material, prompt/tags, positive breathing, advisory common-mistakes list), `docs/skill/بطاقات-البنك.md` (menu wording, `full_bank` provenance not quality, prompt/tags, optional instrument options), and `docs/skill/مرجع-الأدوات.md` (summary fallback, prompt/tags wording, optionality).

### Good-way-vs-poor-way Qamar example (W3)
- Replaced the old three-line example in `docs/skill/مثال-كامل.md` and `docs/مثال-كامل.md` with the 24-line «قمر بغداد» walkthrough: scaffold (`4/4`, `Dm`, `80`, climax 21, calm 3), worksheet/reading notes, full embedded `choices.json` (24 lines, 4 instrument blocks, 9 cards, 70 melisma positions), assemble/compile/verify/gate/export commands with verified results, and the good-vs-poor contrast (`own_score` vs `dsl_02`: 240.0 vs 210.0 s, 406/88 vs 380/46 notes, 4 vs 3 blocks/no answer, 24/24 vs 2/24 natural starts, D4 vs A3, no in-session review loop vs loop). Frames the good score honestly as one good way with limits (100% bank cards, one card per line, second shaping pass), not perfect or a standard.
- Removed old example strings/cards; updated production-tool phrase schema example and development method/index wording.

### Tests, references, and guards (W4)
- Updated `tests/test_skill_docs.py` to extract embedded Qamar choices, match `studies/qamar_baghdad/own_score/choices.json`, scaffold/assemble/compile/verify/gate/export against the current bank, assert the embedded summaries/briefs and key decisions (24/24 natural starts, 9 cards, 70 melismas, 4 blocks incl. answer after line 2, final D4, 406/88/80/240.0), and guard good-vs-poor framing, limits, old-example absence, and production-doc cleanliness.
- Updated `README.md` and `docs/README.md` example descriptions. `test_checkpoint_v060.py` unchanged.

### Optional long-summary readability fallback (W5, owner-approved)
- `scripts/plan_worksheet.py` now tries a deterministic intermediate fallback before the pure ID index when the normal/compact summary exceeds the 24,000-character cap: explicit explanation header, compact one-line facts for shortlisted/reuse options and answers, all option/reuse/answer/line IDs preserved, then pure ID index with an explicit cap-reason message if even that cannot fit. No selection, ranking, threshold, warning, gate, or full-worksheet authority change. On the 24-line Qamar input the summary is 22,581 chars with compact facts and every ID; `scripts/test_plan_worksheet.py` covers rich multi-panel determinism, IDs, facts, and the explicit minimal fallback.
- Updated summary wording in `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, and the next-release notes.

### Validation and release (W6)
- `reports/v015_validation.md` records full suites, example end-to-end runs, W5 summary check, doc rereads, and release state.
- `tests`: **58 OK**; `scripts` unittest: **164 OK (1 skipped)**; `test_skill_docs.py`: **28 OK**; `test_install.py`: **10 OK**; `test_bank_text.py`: **2 OK**; `test_checkpoint_v060.py`: **7 OK**. No new agent run, generated output, listening/beauty claim, or copy-guard policy change.

## v0.14.0 — 2026-12-29

Repeat-aware worksheet panels/reuse, usable optional attached answers without automatic `instrument`, raw duration facts with a truthful 24,000-character summary cap, a production-only docs/example bundle with unchanged development docs, and a fresh-reader `SKILL.md`. The v0.6.0 checkpoint, phrase-first material, scale-aware mapping, structural gate, post-write review separation, bank, thresholds, export contract, and manual choice are unchanged. No new musical rule, threshold, warning, gate, automatic selection, agent experiment, or listening/beauty claim.

### Repeat-span panels and reuse (W1)
- `scripts/plan_worksheet.py` detects contiguous repeated lyric spans (at least two lines), aligns panel boundaries so each repeated span gets a panel of its exact length, and offers earlier complete cards for the matching later span as optional `reuse_options` matched by target span/ordered lyrics rather than equal parent-panel size. Sections/roles stay literal and new-card choices remain equally valid.
- On the fixed 28-line Antara input the worksheet now has 10 panels (including dedicated panels for lines 3–4 and 27–28) with reuse offers at panels 2 and 10; both reuse and new-card plans assemble/compile/verify/pass the gate.

### Usable optional attached answers (W2)
- Each same-track/same-meter answer stays attached to its phrase option and gains a read-only copyable `instrument_block` (`role: answer`, `after_line`, `card`, `start_midi`), with `same_track: true`; the worksheet still writes no `choices.json` and no `instrument`. Omission remains valid and vocal-only output stays byte-identical.
- The production worked example shows the copied answer block in `choices.json` plus both compiled paths; copied-answer assemble/compile/verify/gate/export are tested, including tampered-card failure.

### Raw duration facts and strict summary cap (W3)
- Every phrase option carries raw `duration_profile` (`n_notes`, `short16_share` for `durs_16 <= 1`, `median_dur_16`), shown as `dn=/sn=/md=` in normal compact summaries. It is display-only: no label threshold, ranking, filter, shortlist-order change, warning, or gate.
- The 24,000-character summary cap is enforced for all summaries: compact rendering plus a deterministic minimal ID index that preserves every panel, option, reuse, answer, and line ID before dropping previews/reasons/details; full details always stay in `worksheet.json`. On the fixed Antara input the summary is 13,541 chars (from 32,794) with every option/reuse/answer ID present.

### Production docs bundle and installer boundary (W4)
- New installed bundle under `docs/skill/`: `دليل-الكتابة.md` (short craft brief), `مرجع-الأدوات.md` (concise on-demand operational reference), `بطاقات-البنك.md` (card/unit/ID reference with a real card example), and `مثال-كامل.md` (verified three-line walkthrough with optional answer path, repeat snippet, raw profile and cap wording).
- Development docs remain unchanged and repository-only (`docs/skill-philosophy.md`, full `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/الفاحص-والعتبات.md`, `docs/مثال-كامل.md`, `bank/README.md`, `refs/README.md`). `install.sh` now installs `docs/skill/*.md` and drops dev docs/READMEs; install/doc/bank tests lock the boundary and reject dev metadata. Every exported example block has a recorded keep/shorten/remove decision in `reports/v014_validation.md`.

### Fresh-reader `SKILL.md` rewrite (W5)
- Rewrote `SKILL.md` from top to bottom as one six-step flow (scaffold → read-only worksheet → manual choices/assemble → compile/verify → structural gate → export/deliver), with fixed/advisory inputs in one home, each rule once where used, commands at their step, and detailed fields on-demand in `docs/skill/مرجع-الأدوات.md`/`--schema`. Removed the old quick-path/tools/method duplication, long command dump, duplicate request snippets, and development governance.
- Size/structure: 254 → 142 lines, 33,714 → 20,955 chars, 13 → 8 code blocks (`phrase` 24→10, `--gate` 13→5, `review.py` 7→2). Folded in repeat panels/reuse, optional answer block, raw duration profile, strict summary cap, and the plain `natural_start_midi`/style-tag wording without new rules.

### Validation and release (W6)
- `reports/v014_validation.md` records full suites, focused checks, production install audit, example-block audit, fresh-reader inventory and before/after metrics, deterministic before/after Antara worksheet comparison, and confirmation that `reports/v013_findings/` and development docs are unchanged.
- `tests`: **58 OK**; `scripts` unittest: **164 OK (1 skipped)**; focused `test_skill_docs.py`: **28 OK**; `test_install.py`: **10 OK**; `test_bank_text.py`: **2 OK**; `test_checkpoint_v060.py`: **7 OK**. No new agent run, generated output, or listening/beauty claim.

## v0.13.0 — 2026-12-29

Living read-only worksheet from the owner-approved v0.13.0 plan and the v0.12.0 findings. The worksheet now shows complete phrase cards with plain musical description, mapped natural starts, optional same-track answers, and reading/repeat options; it selects nothing. The v0.6.0 checkpoint, phrase-first workflow, scale mapping, structural gate, post-write review separation, thresholds, bank, refs, compiler, and YuE2 export are unchanged. No new composing rule, hidden ranking, warning, gate, or agent experiment.

### Living phrase cards (W1)
- `scripts/plan_worksheet.py` adds `phrase_cards`: panels covering 2–4 consecutive input lines with complete phrase-card options (all segments, source/mapped pitches, durations, tokens, `target_line`, `required_melisma_extra`), plain musical labels plus raw values (`density`, `neighbour_share`, `energy`, `melisma_rate`), and a deterministic mixed shortlist of up to 4 options with `why_shown` reasons. The full 24-card pool remains in the worksheet and `more_ids`/`--more` keep every option reachable; the 24 KB choice-summary bound and compact fallbacks still hold. The worksheet stays read-only: it writes no plan/choices and the full JSON contains no `choice`/`choices` key or substring.
- `--summary`, `--brief`, and `--summary --brief` keep their existing meanings; existing per-line candidate fields remain additive and available.

### Natural starts and same-track answers (W2–W3)
- `natural_start_midi` is shown for every phrase segment and attached answer using the same diatonic/chromatic mapping path as `plan_compile`, with basis/reason; a missing legacy `scale_map` keeps chromatic previews labeled `scale_map_source: "default_legacy"`. Explicit `start_midi` remains the agent's manual choice and is not auto-filled.
- Each phrase option attaches an existing same-track, same-meter `answer` instrument card by default (id, bars, notes, rests, shape, mapped natural start, other same-track answer ids) when one exists; otherwise it shows `answer: null` with `answer_reason: "no_same_track_answer"`. It never borrows another track or meter and never writes `instrument`; omission remains valid.

### Reading and repeat opportunities (W4)
- The read-only `reading` block echoes optional plan cues (`design_order`, `climax_line`, `calm_line` when present) and literal section/role pairs, and reports exact repeated lyrics (whitespace-collapsed) as `return/reuse opportunity` groups.
- At a repeated panel, the earlier panel's complete card options appear as `reuse_options` with `reuse_of_panel`/from/target line metadata alongside new-card options; both reuse and new-card plans assemble, compile, verify, and pass the gate with literal sections/provenance. No sections, `chorus`, or `motif_returns` are invented and reuse is not forced.

### Docs, worked example, and guards (W5)
- Rewrote worksheet text in `SKILL.md` (steps 2–3, quick reference) and matching method/retrieval/worked-example passages to one current story in equal or shorter space; no new mandatory step, field duty, command, or musical rule.
- Updated `docs/مثال-كامل.md` §2 to show `phrase_cards` fields while its embedded plan remains valid and matched to compilation. Added doc guards in `tests/test_skill_docs.py` against experimental `role_fit`/hidden-taste thresholds and forced-instrument/reuse/spacious instructions, plus a guard self-check and optionality assertions.

### Validation and release (W6)
- `reports/v013_validation.md` records full/focused suites, the v0.6.0 checkpoint, doc guards, deterministic before/after comparison on one fixed four-line poem input (same input for `pre-v0.13.0` and `v0.13.0`), and confirmation that `reports/v012_findings/`, bank, refs, thresholds, gates, and export code are unchanged.
- `tests`: **53 OK**; `scripts` unittest: **161 OK (1 skipped)**; `test_plan_worksheet.py`: **34 OK**; `test_skill_docs.py`: **23 OK**; `test_bank_text.py`: **2 OK**; `test_checkpoint_v060.py`: **7 OK**.

## v0.12.0 — 2026-12-28

Cleanup of installed-skill rot from the v0.11.0 audit plus the two truthful-tool defects confirmed by the v0.11.0 investigation. The v0.6.0 checkpoint, phrase-first workflow, scale mapping, structural gate, thresholds, YuE2 export, optional `Ins` behavior, bank data, and post-write review separation remain unchanged. No new composing rules.

### Installed-skill rot cleanup (W1–W2)
- Removed legacy `scripts/lines_pilot.py` and its test from the repository and `install.sh` allowlist (installed file count 387 → 386); it had no caller in SKILL, installed docs, or runtime scripts. Historical CHANGELOG/archive remain.
- Rewrote installed `refs/README.md` to match shipped data: only `ref_*.abc`/`ref_*.json` + README are installed; `excerpts.jsonl`, `intake_report.json`, `scripts/intake.py`, and the pkl are marked repository-only; removed the stale 1–3 phrase cap and now points copy checking to post-write `review.py`/`copy_guard.py`.
- Removed brittle “until v0.10.0” status labels from installed method/checker docs, refreshed export-doc date, and stated explicitly that `melisma.positions` is 1-based on the final note list in `SKILL.md`, the method doc, and the worked example. Added doc-test guards (including `refs/README.md` in stale-pattern checks).
- Replaced the worked example's legacy/no-phrase plan with a real diatonic phrase-card plan (`ref_037:e01` on lines 1–2, compiled summary/ABC/verification matched by tests).

### Truthful tools (W3–W4)
- `scripts/copy_guard.py` now reads only the `Vocal` voice on dual-voice files (`V: Vocal`/`V: Ins`), so `review.py`/`copy_guard` findings on a score with instrument notes match the Vocal-only result; exact/near/scale-robust thresholds, `ok`, exit codes, `--fail-on-copy`, and `check.py --gate` are unchanged. Added dual-voice parity regression tests in `test_copy_guard.py` and `test_review.py`.
- `scripts/plan_worksheet.py` adds `scale_map` to input-header schema/help and reports `scale_map_source` (`input` vs `default_legacy`); a missing field still keeps legacy chromatic previews but is labeled and noted in the summary instead of silently claiming chromatic. `SKILL.md`/docs/example say to copy `scale_map` from the plan into `lines.json`.

### Validation and tests (W5)
- `reports/v012_validation.md` records full suites, focused checks (copy-guard dual-voice parity, worksheet scale_map source, remove-lines-pilot install count 386, updated example compile), and doc reread.
- `tests`: **51 OK**; `scripts` unittest: **147 OK (1 skipped)**; full focused checks recorded in `reports/v012_validation.md`.

## v0.11.0 — 2026-12-28

Optional instrumental line from the bank, closing the open `Ins` issue without changing the default vocal workflow. The v0.6.0 checkpoint, vocal bank, `refs/`, thresholds, warnings, post-write review separation, and default exported score/sidecar remain unchanged. No simultaneous accompaniment, chords, multi-instrument arrangement, free instrumental composition, mandatory instrument, or new instrumental thresholds.

### Instrument bank from tiers A and C (W1)
- New repository-only `scripts/instrument_bank.py` extracts complete 1–4 bar `Ins` phrases from tier A (`data/177_abc_lyrics_dataset_enriched.pkl`, 177 tracks, 28,959 source notes) and tier C (`data/yt_abc/shard-*.json`, 491 parsed tracks, 126,159 sounding notes after tie merging; 127,839 metadata tokens), validates every excerpt with `abclib.read_abc(strict=True, require_lyrics=False)`, deduplicates exact repetitions while keeping sources, and writes `bank/instrument_cards.jsonl` (8,837 cards: 2,468 A, 6,369 C), repo-only `bank/instrument_phrases.jsonl`, and `bank/instrument_bank_report.json`.
- Cards carry role guidance (`intro`/`interlude`/`outro`/`answer`), features, adaptation handles, source/tier provenance, and a self-contained ABC excerpt with no `w:`/chords. Tracked audition sample in `reports/v011_instrument_sample.md`. `bank/README.md` documents schema and installed/repo boundary.

### Opt-in retrieval and worksheet (W2)
- `scripts/retrieve.py` accepts need type `instrument` (roles intro/interlude/outro/answer, optional `n_bars`/`max_bars`/`key`/`meter`/`register`/`energy`, `tiers` A/C), backed by lazy loading of `bank/instrument_cards.jsonl` only when an instrument need or `ip:` used/seen id appears; vocal responses and default bank loading are unchanged. Invalid role/tier returns exit 2.
- `scripts/plan_worksheet.py --instrument <roles>` appends a separate compact `instrument` candidates section to the worksheet and summaries; without the flag output is unchanged. It chooses nothing.
- Docs and tool notes describe the optional trigger (explicit request or clear section tags) and that general style words remain mood/energy only.

### Optional plan blocks, compiler, and provenance (W3)
- New optional top-level plan/choices field `instrument`: complete `instrument_phrase` cards placed between lyric lines via one of `before_line`/`after_line` (1..n_lines), valid roles, non-conflicting slots, `start_midi` required, same diatonic/chromatic scale mapping and explicit `notes`/`steps` handling as vocal phrases (`bank_adapted`/`explicit`), meter mismatch rejected, `join_lines` rejected together with instrument. `plan_assemble.py` copies and validates the field; `plan_scaffold.py` output is unchanged.
- `plan_compile.py` emits byte-identical single-voice `work.abc`/`manifest.json` when `instrument` is absent or empty. When present it writes two-voice authoring work (`V: Vocal`/`V: Ins`, bar-aligned, final rests in both voices) and a separate `manifest.instrument` section (blocks + summary, bank/adapted/explicit shares); vocal line fields/shares and `full_bank`/`partial_bank` accounting do not include instrument notes.
- `verify_provenance.py` verifies instrument blocks, placements, provenance, and Vocal/Ins bar alignment, adding an `instrument` report section only when present.

### Export, structural gate, and review information (W4)
- `yue2_export.py` reads optional `V: Ins` notes, compiles them with the same duration/accidental logic as Vocal, keeps combined group boundaries aligned, adds a final `Z|` bar in both voices when missing, and writes truthful sidecar fields (`ins_notes_added: true`, `ins_strategy`, `ins_summary`); no-instrument output/sidecar remain byte-identical to v0.10.0.
- `check.py` work mode parses `Vocal` as before and structurally validates optional `V: Ins` (parse/tokens, chords `ins_chord`, bar count/metrics alignment, final rest `ins_final_bar_not_Z`); native mode keeps `yue2_check`/`yue2_abc` structural truth for both voices and vocal metrics/warnings unchanged. `--gate` remains compact with no new warnings.
- `review.py` adds an informational `instrument` block (counts, rest share, range, source summary from plan/provenance) only when instrument data exists; no warning codes, threshold, or exit-code change; `--fail-on-copy` unchanged.

### Skill/docs/install boundary (W5)
- `SKILL.md` replaces the rests-only rule with the accepted optional monophonic bank line rule (rests valid, no chords/simultaneous accompaniment/arrangement, style words advisory, no quota/penalty), adds the `instrument` plan snippet and trigger/tool wording.
- Export/checker/method/retriever/worked-example docs updated; open issue marked resolved; `install.sh` ships `bank/instrument_cards.jsonl` while build script/detailed JSON/report stay repository-only. Tests assert no stale rests-only contradiction and installed copy runs instrument retrieve/worksheet.

### Validation and tests (W6)
- `reports/v011_validation.md` records byte-identical default replay against `pre-v0.11.0` (work, manifest, score, sidecar, check reports) and A/C two-voice fixtures passing provenance, `check.py --gate`, `yue2_check`, and review info-only checks.
- `tests`: **50 OK**; `scripts` unittest: **150 OK** (1 skipped); standalone `test_retrieve`: **80/80 + 25/25 CLI PASS**; `test_yue2`: **61/61 PASS**; `test_check`: **PASS**.

## v0.10.0 — 2026-12-28

Truth and post-write checking from the v0.9.0 investigation (sessions A/B and the owner-approved plan). Generated reports, the worked example, and the installed package now state only what was compiled and what the tools can represent. The v0.6.0 checkpoint, thresholds, structural gate, export contract, manual choice, and post-write review separation remain unchanged; no new musical rules, gate changes, final-tonic gate, quarter-tone engine, beauty claims, or session-savings claims. The large bank-card text migration is intentional (W7); other bank fields, order, ids, features, and scores are unchanged.

### Truthful provenance (W1)
- `scripts/plan_compile.py`: `% provenance:` is written from compiled operations only; each line's `adaptation` (lyrics/segments, melisma, entry rest, scale map, register/transpose, explicit edits) is recorded in the manifest and summarized in provenance; motif/return/ending claims come only from compiled facts and `motif_returns`. Manual `provenance` stays allowed, is printed as `% provenance manual (unverified):`, and is flagged `manual_provenance_unverified`. No forced musical edits.
- `scripts/verify_provenance.py`: preserves exit codes 0/1/2 and surfaces per-line `adaptation` and `manual_provenance_unverified`; docs and tests align.

### Scale-robust copy advisory (W2)
- `scripts/copy_guard.py`, `scripts/review.py`: adds a separate advisory `scale_robust_matches` list with `scale_robust_count` and thresholds `min_scale_notes: 10` / `scale_match_mode: scale_degree_plus_duration`. Existing exact/near `matches`, `ok`, exit codes 0/1/2, `--fail-on-copy`, and `check.py --gate` are unchanged; matches are post-write only. Sanitized A/B regression fixture plus 81 composed false-positive controls (0 matches).

### Quarter-tone scope and conditional disclosure (W3)
- `SKILL.md` and docs state the 12-TET/semitone/YuE2 limit and that the four `check.py` maqam scales are approximations, not quarter-tone support. A request with quarter-tone/microtonal wording adds one conditional delivery-note sentence and is never blocked; tests prove compile/export/gate still pass.

### Advisory final-cadence note (W4)
- `scripts/check.py`, `scripts/review.py`: `--compare` adds `final_cadence` (final pitch/pitch class vs key tonic, remains advisory); `review.py --plan` adds `cadence_context` showing whether the last line records a cadence choice. No gate, transposition, exit-code change, or inside-loop target.

### Worked example truth (W5)
- `docs/مثال-كامل.md`: embedded plan output matches `plan_compile`; the example is labeled legacy/no-phrase (`phrase_lines: 0`, `phrase_line_share: 0.0`) and `rest_share_estimate` is corrected to `0.1875`; a docs test extracts and compiles it.

### Installed package boundary (W6)
- `install.sh`: ships `scripts/review.py` and `docs/الفاحص-والعتبات.md`; `scripts/bank.py`, `scripts/intake.py`, `bank/phrases.jsonl`, and `bank/excerpts.jsonl` stay repository-only and are labeled as such in installed docs (`bank/README.md`, checker/retriever/philosophy docs). `review.py --work` can run with `--schema` and compiled-plan fixtures. Fresh-install smoke test scans installed references and runs `review.py` outside the repo.

### Stale phrase-cap cleanup (W7)
- Removes stale `1–3` phrase-cap text from `scripts/retrieve.py`, `scripts/bank.py`, and all 9,204 + 5,626 affected phrase cards in `bank/cards.jsonl`/`bank/cards_c.jsonl` (only the adaptation handle and embedded phrase comment changed; `usage_limit_per_score` remains compatibility metadata only). Retrieval candidate ids, scores, and order are unchanged; migration checksums/counts are in the validation report.

### Validation and tests (W8)
- `reports/v010_validation.md`: deterministic replay of saved v0.9.0 A/B plans (compiled music/export/gate preserved; provenance metadata changed as intended), A/B advisories side by side, false-positive counts, W3–W7 checks, migration checksums/ranking identity, and explicit limits (two sessions, no listening, no beauty/savings claim, delivery-note compliance not yet tested); no raw sessions or generated score artifacts committed.
- `tests`: **48 OK**; `scripts`: **129 OK** (1 skipped); retrieve script: **71/71 + 25 CLI PASS**.

## v0.9.0 — 2026-12-28

Evidence-backed fixes from the v0.8.0 investigation (H1/H2/H5 confirmed in both sessions; A-M1 cadence scale bug) plus the owner-requested local trace housekeeping. The v0.6.0 checkpoint, bank data, thresholds, gates, export contract, and manual choice remain unchanged; no mandatory refrain/motif, no numeric critique rules, no return-counting check.

### Phrase-card reuse (W1)
- `scripts/plan_compile.py`: phrase cards are validated per use — each use must contain all its segments in order on consecutive lines — and the same card may return later as another complete run. Incomplete, reordered, or interleaved uses still fail with a card/segment/line error. No reuse obligation, cap, or check; `copy_guard` stays post-write.
- `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `bank/README.md`: wording updated for reusable complete phrase cards.

### Opt-in line joining (W2)
- New optional plan/choices header `join_lines` (default false/omitted; `plan_compile.py`, `plan_assemble.py`). When true, a non-final line does not get padding rests; the next line (with its `entry_rest_16`) continues the open bar; the final line still pads to close the score; no automatic ties or duration changes. Default output (`work.abc`/`manifest.json`) is byte-identical; when enabled the manifest records `plan.join_lines` and `summary.joined_line_boundaries`.
- `scripts/line_helper.py`: joined streaming renderer. `scripts/abclib.py` + `scripts/yue2_export.py`: bars keep their source line and section labels align to real bar starts when a bar spans physical lines.
- Docs (`SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`) explain the opt-in option and default preservation.

### Motif/return wording (W3)
- `SKILL.md`, `docs/منهج-التكييف-والبنك.md`: `motif_returns`/`provenance` are records of compiled facts after choice, not note generators or automatic line links; a real return needs reusing a complete phrase card or chosen notes that state the motif. One short refrain-return sentence added; no new field, gate, or count.

### Cadence scale mapping (W4)
- `scripts/plan_compile.py`: in `scale_map: "diatonic"`, cadence card steps are degree-mapped from the card's source key to the plan key while keeping the chosen final pitch; records `cadence_scale_map` and provenance mapping. If the source key is unavailable or an out-of-scale pitch would result, compilation fails with line/card/pitch/key and remedies (another card, in-scale override, or explicit `chromatic`). `cadence.scale_map: "chromatic"` (or header `chromatic`) keeps raw semitone behavior unchanged.
- `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/مثال-كامل.md`: cadence mapping/opt-out documented; schema lists `cadence.scale_map`.

### Local `.lahn` trace (W5)
- `scripts/tool_trace.py`: creates the trace at the session invocation root when `plan_scaffold.py --out` writes under it (so final root gates/`yue2_check` log in `work/` layouts); stores a ≤300-char `error` snippet on nonzero exits; records full option `flags` and marks `--schema`/`--help` as `probe`; `summary`/strip add `span_s`, `gap_s`, `probes`, `stage_calls`, `flags_used`, `failed_calls`, and `not_seen` core scripts, plus explicit flags/failed sections in the Markdown strip. Local skill-script-only; no reasoning/full stdout logging.
- `SKILL.md`, `docs/دليل-رصد-الجلسات.md`, `docs/README.md`: quick-review behavior and limits documented.

### Validation and tests
- `reports/v090_validation.md`: deterministic replay of saved v0.6.0/v0.8.0 plans (plans without cadence cards byte-identical; cadence-bearing samples record mapping metadata only with verify `1.0` and gate accepted) and W1–W5 fixtures; no raw sessions committed; no token/time savings claimed.
- `tests`: **38 OK**; `scripts`: **120 OK** (new/updated tests for phrase reuse, join_lines, cadence mapping, trace root/error/flags/probe/summary, docs).

## v0.8.0 — 2026-12-27

Quality-first cost reduction: make the choice material readable without calculation, speed up the mechanical bank tools, and clarify their contracts. The musical workflow, bank data, thresholds, gates, export contract, manual choice, and v0.6.0 checkpoint behavior are unchanged; C7–C9 single-session candidates are deferred.

### Readable choice summary (C1)
- `scripts/plan_worksheet.py`: `--summary --brief` now prints a bounded structured text choice view (hard cap 24,000 chars; A/B 44-line replays 23,666/23,934 chars). Each line shows candidate counts, a shortlist row per type with the decision fields (phrase segments/feasibility/source/role/energy plus short first-segment preview; rhythm/contour/cadence fit/length/range/validity), and compact `+` IDs of the remaining returned candidates. `--summary` alone and `--brief` alone keep their prior shapes; `--out` still writes the full worksheet unchanged. No choice/ranking is made.
- `SKILL.md`, `docs/منهج-التكييف-والبنك.md`: quick path uses `--out worksheet.json --summary --brief`; `SCHEMA.line_keys` now includes `phrase`.

### Bank/source caching and fast scoring (C2)
- `scripts/retrieve.py`: optional fingerprinted on-disk `Bank` index cache (default `~/.cache/lahn`, `LAHN_CACHE_DIR` override, `LAHN_BANK_CACHE=0` disable, atomic write, corrupt/stale fallback, small banks untouched unless cache dir is explicit); fast numeric scoring paths for phrase/contour/rhythm/cadence with full reasons recomputed only for the displayed shortlist; tier-check and repeat-query caches. Outputs stay identical.
- `scripts/abclib.py`: `card_source_key` ref-JSON cache keyed by path + mtime + size; `clear_source_key_cache()` helper. `scripts/test_plan_worksheet.py` adds cache roundtrip/invalidation/corruption/disable and fast-vs-full scorer equality tests.
- Local replay timing: pre-W2 B worksheet run 20.87 s; post-W2 15.57–16.81 s on the same machine (indicative, hardware-dependent); no session token claim.

### Compile summary and fit/error contracts (C4/C5)
- `scripts/plan_compile.py`: accepts `--compact`; when `--out` writes `work.abc` (with or without `--manifest`) prints a short JSON summary (A/B 397/413 chars) with line counts, shares, BPM, nominal duration, rest/padding metrics, and default-empty warning codes; `--review` keeps advisory codes only. Without `--out` stdout remains pure ABC. No default duration-range alert; `work.abc` and `manifest.json` unchanged.
- `scripts/plan_compile.py` + `scripts/plan_assemble.py`: actionable errors include line, card/type, required vs actual length, valid `start_midi` range, requested value, required phrase segments/lines, and accepted `fit` values. Contract documented: plan `fit` is `strict` (default) or `cycle`; `trim`/`tile` remain worksheet preview labels only. Schemas list `fit_values`/`preview_only_fit_modes`; validation pass/fail rules are unchanged.

### Skill, docs, and bank fields (C3/C6)
- `SKILL.md`: quick-reference section for bank card fields (`unit_type`, not `type`), plan fields, and schemas; clarified mechanical-helper examples (small format/count/check helper writing long output to a file; forbidden choosing/generating choices/plan/melisma) without a blanket Python ban or agent print cap; fit/summary/compile guidance aligned.
- `bank/README.md`: added `cards.jsonl` field table (`unit_type`, `tier`, `ref`, `features`, `excerpt`, etc.), added `cards_c.jsonl` row, and removed stale phrase-cap text.
- `docs/المكتبي-والاسترجاع.md`, `docs/منهج-التكييف-والبنك.md`: cache/CLI/contract notes and updated retrieve test count.

### Validation and tests
- `reports/v080_validation.md`: deterministic replay on saved v0.6.0 artifacts — full `worksheet.json` equal for A/B, compiled `work.abc` byte-identical and manifests equal; choice summary caps and compile summaries recorded. No raw sessions committed.
- `tests`: **30 OK**; `scripts`: **114 OK**; retrieve script: **71/71 + 25 CLI PASS**.

## v0.7.0 — 2026-12-27

Housekeeping, documentation, and observability only. The musical workflow, thresholds, gates, bank data, and export contract are unchanged from v0.6.0, which is recorded as the quality checkpoint and guarded by a regression test.

### Checkpoint and required philosophy
- `AGENTS.md`: added required reading of `docs/skill-philosophy.md` every session and the v0.6.0 checkpoint rule (owner trial 7.5–8/10; do not weaken phrase-first/scale-map/gate behavior without evidence and owner approval).
- `SKILL.md`, `install.sh`, `tests/test_skill_docs.py`, `tests/test_install.py`: skill sessions are told to read the philosophy, and a fresh install ships it.
- New `tests/test_checkpoint_v060.py`: pins diatonic `scale_map`, `design_order`, phrase provenance, default warning-free compile/verify, structural-only `--gate`, production `review.py`, optional briefs, and `plan_assemble` required choices.
- `docs/DECISIONS.md` and `docs/skill-philosophy.md`: checkpoint and philosophy decisions recorded.

### Cheap trace and offline session strip
- New `scripts/tool_trace.py`: zero-token local trace in `.lahn/tool_trace.jsonl` plus readable `.lahn/tool_trace.md`, auto-started by `plan_scaffold.py --out`; runtime CLI scripts append name, short args, duration, and exit code without changing behavior or music.
- New `tools/session_strip.py`: deterministic extractor for exported OpenCode session JSON (summary, timeline, tool calls, strip) with no model calls; counts real script invocations separately from help/schema/mentions and reports inline Python heredocs.
- `.lahn/` is ignored; `scripts/test_tool_trace.py` and `tests/test_session_strip.py` cover trace logging, error exits, scaffold creation, and bounded extraction.

### Documentation housekeeping
- Rewrote `README.md` and cleaned active docs (`docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/المكتبي-والاسترجاع.md`, `docs/منهج-التكييف-والبنك.md`, `docs/data-inventory.md`, `docs/دليل-رصد-الجلسات.md`, `docs/مثال-كامل.md`) to remove stale phrases and contradictions.
- `docs/README.md` now indexes current docs, archive plans through v0.7.0, findings reports, and reports; `tests/test_skill_docs.py` checks version sync, index links, and stale phrases.

### v0.6.0 trial baseline (two isolated groups)
- Built isolated handoff packages (`reports/v060_handoff.zip` containing `reports/v060_handoff_A.zip` and `reports/v060_handoff_B.zip`) so each investigation group sees one session only.
- Recorded both independent reports and their post-completion merge in `reports/v060_findings/` (`group_A/`, `group_B/`, `final_report.md`, `deviations.json`, `v080_candidates.md`, `open_questions.md`) with `both`/`single` pattern tags; raw session exports stay out of git.
- Baseline headline: both sessions passed all gates in order with no warning chasing; both exceeded the call/output budget (A: 55 calls, 229,722 tool-output chars, peak 169,935 with compaction; B: 34 calls, 239,047 chars, peak 156,846). Repeated patterns (`both`): worksheet summary/detail gap and large inspection prints, full doc reads in S0, inline scripts/rule ambiguity, silent `plan_compile`, retry friction in `plan_assemble`, and worksheet/retrieve load time. Single-session observations are tagged `single`; v0.8.0 candidates are proposals only, not implemented here.

### Tests
- `python3 -m unittest discover -s tests -p 'test_*.py'` = **30 tests OK** (install 9, docs 12, session_strip 3, checkpoint 6); `python3 -m unittest discover -s scripts -p 'test_*.py'` = **106 tests OK (1 skipped)**.

## v0.6.0 — 2026-12-27

Makes the full phrase card the main bank unit, maps bank notes into the plan scale, and moves musical warnings, copy checking, and cross-score variety out of the agent loop. No new thresholds, no changed threshold values, no automatic selector/melisma generator, and no bank data rebuild.

### Phrase-first material and scale-aware notes
- `scripts/plan_compile.py`: plan lines accept `phrase: {card, segment, start_midi, scale_map?, notes?/steps?/durs_16?}`. Phrase ABC segments supply notes and durations together; all segments of a card must be used in order on consecutive plan lines; poem lyrics and `melisma.positions` must match the segment note count. Provenance reports `components.phrase` (`bank`/`bank_adapted`/`explicit`), `phrase_card`, `phrase_segment`, `phrase_fit_effect`, `phrase_lines`/`phrase_line_share`, and `bank_*_share`. Light duration/step adaptations stay `bank_adapted`.
- `scripts/abclib.py`: `parse_key_scale`, `target_scale_pcs`, `map_pitches_to_scale`, `map_steps_to_scale` (degree-preserving mapping with octave alignment), and `card_source_key` (phrase ABC `K:` or `refs/ref_NNN.json`). New plans get `scale_map: "diatonic"` from `plan_scaffold.py`; plans without the field keep chromatic for replay; `scale_map: "chromatic"` opts out; explicit notes/steps stay untouched.
- `scripts/plan_worksheet.py`: returns `phrase` candidates per line with segments, per-segment note/syllable counts, source key and `feasible_for_line_segments`; contour rows carry `scale_map`, `mapped_preview_steps`, and `outside_target_scale_estimate`/`outside_target_scale_without_map`; summary includes phrase candidate ids and outside-scale estimates.
- `scripts/retrieve.py` and `bank/README.md`: lift the 0–3 phrase-per-score cap (`PHRASE_LIMIT_PER_SCORE = None`); responses carry `used_phrase_count` and no `phrase_budget` blocking; phrase cards remain readable from the installed compact bank.

### Structural gate and production review
- `scripts/plan_compile.py` and `scripts/verify_provenance.py`: default output has `warnings: []`; `--review` restores the advisory codes (`bulk_cycle_fit`, `duration_far_from_prior`, `trailing_padding_high`). Exit codes and summary metrics unchanged.
- `scripts/check.py --gate`: agent-facing structural gate returning `status`, `exit_code`, `blocking_errors`, `structural_errors`, `n_bars`, `duration_s` with no warnings, `by_line`, `comparison`, or `maqam_note`; exit codes 0/1/2 unchanged.
- New production-line `scripts/review.py`: one JSON report with full `check.py` report for `work.abc` (and optional `score.abc`+sidecar), `--by-line`/`--compare`, `copy_guard` on `work.abc` with 1-based lyric line numbers, optional `--plan` advisory warnings, and optional `--ledger` usage record; default exit 0, `--fail-on-copy` exit 1 on copy match.
- `scripts/copy_guard.py`: matches now include `line` (1-based) beside `line_index`.

### Worksheet and plan-writing mechanics
- `scripts/plan_worksheet.py`: blueprint/motif briefs are optional (recorded when passed, recorded as `briefs_missing`/`briefs_invalid` info when bad, never fail); `--brief` keeps compact choice fields (`template`, `preview_durs_16`, `preview_steps`, `mapped_preview_steps`, `steps`, legal/end ranges) bounded to 24 items; `design_order` is echoed in header and summary.
- New `scripts/plan_assemble.py`: merges explicit agent choices into a numbered plan atomically, validates cards/fields with compiler helpers, accepts `--lines` for anchor-first work, rejects missing musical values, unknown cards and poem-lyric edits; chooses nothing.
- `scripts/plan_scaffold.py`: writes `scale_map: "diatonic"`, `design_order` (climax line then calm line then rest; new `--climax-line`/`--calm-line` flags), and `plan.climax_line`/`plan.calm_line` when given.
- `install.sh`: adds `scripts/plan_assemble.py` to the runtime allowlist (`review.py` stays production-line only).

### Skill, docs, and philosophy alignment
- `SKILL.md` rewritten as one instruction set: phrase cards first, scale_map, optional briefs, `plan_assemble.py`, `check.py --gate`, `review.py` outside the agent loop; removed mandatory briefs, 0–3 phrase cap, duration/padding warning-fix loop, pre-export `--compare` loop, and in-song variety rule; inside-score repetition explicitly allowed; cross-score variety and copy checking owned by the production line.
- Docs aligned: `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/الفاحص-والعتبات.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/مثال-كامل.md`, `docs/data-inventory.md` (fixed the false "no automated copy check since v0.2.2" line), `docs/README.md`, `README.md`, `tests/test_skill_docs.py`.

### Tests and replay
- All 20 suites green: check PASS, phase4b PASS, retrieve 71/71 + 25 CLI, yue2 52/52, plan_compile 22, plan_worksheet 19, verify_provenance 9, plan_scaffold 6, plan_assemble 4, review 5, copy_guard 5, skill_docs 10, install 9, other suites green.
- Local replay of v0.5.0 session outputs in `/tmp/opencode` (not committed): old plan without `scale_map` compiles byte-identically to saved `work.abc`, default manifest/verify warnings empty, `check.py --gate` exit 0, `review.py` on `work.abc` flags the 2 copy near-matches (lines 38/42 vs ref_051/ref_037), and a new scaffold+phrase smoke test on a 4-line poem returns phrase candidates for all lines.

## v0.5.0 — 2026-12-27

Catches short/empty scores before export while keeping the mechanical-only rule: no automatic selector/melisma generator, no blocking gate, no change to existing warning thresholds, and no bank change.

### Advisory duration and padding diagnostics
- `plan_compile.py`: when the plan carries a valid `duration_prior.broad_range_seconds`, compares compiled `nominal_duration_s` against it and adds advisory `duration_far_from_prior` warning with current duration, prior estimate/range, needed beats at current BPM, and suggested BPM range for the same notes. Exit codes unchanged.
- `abclib.py::liveliness_metrics`: adds `trailing_padding_ticks_32` and `trailing_padding_share` = trailing rests after each line's last note to the end of its bar, divided by total ticks.
- `thresholds.json`: adds diagnostic `trailing_padding_share.warn_high = 0.15` (documented as a v0.5.0 diagnostic limit, not build-derived); `check.py` emits advisory `trailing_padding_high`. `plan_compile.py` and `verify_provenance.py` report the same metric and warning.
- `verify_provenance.py`: mirrors compiler warnings and adds `nominal_duration_s`, `trailing_padding_ticks_32`, `trailing_padding_share` to its summary (full and brief warnings include the new codes); exit semantics unchanged.

### Worksheet and guidance
- `plan_worksheet.py --summary`: each type summary now includes `candidate_ids`; rhythm rows include `top_total_note_units_16` and `candidate_total_note_units_16` (candidate order), so rank and length are visible together. Full worksheet unchanged and still chooses nothing.
- `SKILL.md` and docs: document the duration reaction rule (one local correction of BPM or melisma/entry rests after `duration_far_from_prior` before export, no full rebuild), trailing-padding/entry-rest overflow note, candidate lengths in summary, and state plainly that `full_bank` is provenance not a target; light adaptation/melisma allowed after review. Pre-export checklist now asks to read `manifest.warnings` and fix duration/padding advisories locally before export.
- `docs/الفاحص-والعتبات.md` and `docs/منهج-التكييف-والبنك.md` updated for the new metric, warnings, and summary fields.

### Tests and replay
- All 18 suites green: `test_plan_compile.py` 19/19, `test_plan_worksheet.py` 16/16, `test_verify_provenance.py` 8/8, `test_plan_scaffold.py` 6/6 (1 skip), `test_retrieve.py` 71/71 + 25 CLI, `test_yue2.py` 52/52, `tests/test_install.py` 9/9, `tests/test_skill_docs.py` 9/9, other suites green.
- Local replay of the saved v0.4.0 44-line plan in `/tmp/opencode` (not committed): compile returns exit 0 with `nominal_duration_s=170.77`, `trailing_padding_ticks_32=616`, `trailing_padding_share=0.2601`, and advisories `duration_far_from_prior` (range 262.8–328.8) and `trailing_padding_high` (0.15); `verify_provenance --brief` passes with both warnings; `check.py` reports `trailing_padding_high` alongside the existing leap advisory, all exit 0.

## v0.4.0 — 2026-12-27

Closes the repeatable skill and tool traps found in the v0.3.1 trial while keeping the mechanical-only rule: no automatic melody/card/melisma choice, no new warning threshold, no new blocking gate, and no bank change.

### Order gate and worksheet
- `plan_worksheet.py`: requires valid `blueprint_brief.json` and `motif_brief.json` by default (`--blueprint-brief`/`--motif-brief` or header `briefs: {blueprint, motif}`), failing with exit 1 and `briefs_missing`/`briefs_invalid`; `--allow-missing-briefs` is a marked legacy/pilot escape that records `briefs_missing: true` and `header.briefs`.
- `plan_worksheet.py`: `--lines 5,9` / `5-9` partial rerun (with `header.lines_filter`), `--summary` compact per-line overview (with `--out` keeping the full file), real `--brief` row shortening, and at most one best non-exact alternative per type marked `fallback_alternative: true` when exact rows exist.
- `SKILL.md`: retrieve blueprint and motif briefs before the worksheet; decide melisma/note count and `exact_len` before the first run; one worksheet pass plus `--lines` partial reruns; explicit ban on scripts that re-select/rebuild all lines with allowed mechanical helpers listed.

### Planning rules in tools and SKILL
- `plan_compile.py`: manifest summary adds `rest_share_estimate` (same definition as `check.py`) and `fit_cycle_counts`; top-level `warnings` adds advisory `bulk_cycle_fit` when one component uses `fit: "cycle"` on more than half of lines; `--bpm-table 76,88,104` adds `duration_by_bpm` from compiled ticks without recompiling or changing BPM.
- `verify_provenance.py`: mirrors `rest_share_estimate`, `fit_cycle_counts`, and advisory `bulk_cycle_fit`; exit codes unchanged.
- `SKILL.md` and docs state the duration formula `nominal_duration_s = total_ticks_32 / 8 * 60 / BPM`, that lowering BPM lengthens the score, that final `duration_s` includes closing-bar padding, the 15%–50% rest-share band and 0.176 planning estimate, and consistent `fit:cycle` wording (allowed only after per-line review; changed length is `bank_adapted`).

### Compact verification and schemas
- `verify_provenance.py --brief`: flat summary object with `status`, `pass`, `verified_lines`, `n_lines`, `verified_share`, `issues`, `issues_count`, `manual_provenance_unverified`, `fit_cycle_counts`, `warnings` (full JSON remains default; `--compact` remains minified full).
- `--schema` added to `plan_scaffold.py`, `plan_worksheet.py`, `plan_compile.py`, and `verify_provenance.py` for concise input/CLI/output descriptions without loading the bank.
- Pre-export checklist in `SKILL.md` and docs: record `post_join_review` after reading `--compare` before the first export, use `verify_provenance.py --brief`, and mention `manual_provenance_unverified: true` in delivery when present. Example docs updated.

### Tests and replay
- All 18 suites green: `test_plan_worksheet` 16/16, `test_plan_compile` 17/17, `test_verify_provenance` 7/7, `test_plan_scaffold` 6/6 (1 skip), `test_retrieve` 71/71 + 25 CLI, `test_check`, `test_phase4b`, `test_yue2` 52/52, other suites green, `tests/test_install` 9/9, `tests/test_skill_docs` 8/8.
- Local replay of the saved v0.3.1 44-line trial input in `/tmp/opencode` (not committed): worksheet without briefs failed `briefs_missing` in 0.08s; with real briefs and `--summary` one run produced 44 lines and a 192,668-byte full file in 37.5s; compile with `--bpm-table` reported 76→410.53s, 88→354.55s, 104→300.0s and `rest_share_estimate=0.2755`; verify `--brief` passed 44/44 and reported `bulk_cycle_fit` (44 rhythm/16 contour cycles) as advisory without changing exit code.

## v0.3.1 — 2026-12-26

Fixes the three main friction points from the owner review of the v0.3.0 trial: mismatched card lengths, slow worksheet runs with long `used` lists, and misleading provenance labels. No warning threshold, blocking gate, phrase cap, or mechanical-only rule changed; no automatic melody selector was added.

### Exact-length cards first
- `retrieve.py`: new optional `exact_len` (with `line_notes` for `rhythm_template`, `n_notes` for `contour`) returns only cards whose note count matches exactly; query echoes the fields.
- `plan_worksheet.py`: asks for exact-length rhythm and contour cards first using each line's required note count, retries that type alone on no match, and records `exact_preference: {rhythm, contour} = exact|fallback|off`. Opt out with `exact_len: false` or `--no-exact-preference`. Still read-only and chooses nothing.

### Speed
- `retrieve.py`: `used`/`seen` card-id sets and explicit `avoid_templates`/`used_templates` set are built once per request instead of per candidate; exclude sets are normalized once. Results and scores are unchanged. A local worksheet run with 1,200 `used` ids now takes ~0.1 s.

### Honest bank shares
- `plan_compile.py`: `fit: "cycle"` that changes length is recorded as `bank_adapted` (not `bank`). Each line now reports `bank_rhythm_share`, `bank_pitch_share`, and `bank_note_share` (notes whose duration and pitch both come from bank-derived components); the summary reports note-weighted shares and `mean_line_bank_note_share`.
- `verify_provenance.py`: mirrors the new per-line and summary shares; old source labels remain for compatibility.
- Docs define the shares and state that `partial_bank` alone can come from a 3-note cadence card; `manual_provenance_unverified` means only header prose is unchecked.

### Comparison line numbers
- `check.py --compare`: `line`, `line_a`/`line_b`, and motif locations now use 1-based lyric line numbers 1..N; the original ABC/sidecar line is kept as `source_line` where available. No metric definition changed.

### Docs and example
- `SKILL.md`: exact-length preference and one-pass worksheet rule, strict card-length contract, 16 units = one 4/4 bar, `fit: "cycle"` labeling, 0–3 phrases, provenance recorded in `plan.provenance`, global re-selection is not local repair, `--compare` is reviewed not treated as a gate, and share/flag meanings.
- `docs/مثال-كامل.md`: updated to the new worksheet exact rows and honest provenance output (the example's explicit lists are `free`/`partial_bank` with shares 0, not `full_bank`); music unchanged.

### Tests
All 18 suites green: `test_retrieve.py` 71/71 + 25 CLI, `test_plan_worksheet.py` 14/14, `test_plan_compile.py` 16/16, `test_verify_provenance.py` 5/5, `test_check.py`, `test_phase4b.py`, `test_yue2.py` 52/52, `test_line_helper.py`, `test_plan_scaffold.py`, `test_duration_prior.py`, `test_intake_c.py`, `test_bank_c.py`, `test_yt500_lyrics.py`, `test_copy_guard.py`, `test_usage_log.py`, `test_lines_pilot.py`, `tests/test_install.py` 9/9, `tests/test_skill_docs.py` 7/7.


## v0.3.0 — 2026-12-26

Fixes the five measured defects from item 4 of the feasibility study and adds four opt-in pilots (items 3, 2, 5, 1). Default workflow, warning thresholds, gates, phrase cap, and mechanical-only rule are unchanged. Item 6 (maqam conversion) is dropped: direct target-maqam writing already works.

### Mechanical fixes (item 4)
- `plan_compile.py` carries card rests and entry positions automatically: rhythm `first_rest_mode_16`, then contour `gap_before_16`/`entry_offset_16`; an explicit `entry_rest_16` still wins and is recorded as `override: true` in `transforms.entry_rest` and the provenance report.
- `_fit_effect` now reports `changed_count`, `changed_share`, `l1_change_share`, `similarity`, and `light_adaptation`. An explicit list beside a card is `bank_adapted` only for a light edit (same length, ≤1/3 positions and ≤1/3 L1 change) and otherwise `explicit` with the replaced card recorded; such lines are no longer `full_bank`.
- Tier C phrase cards with no Arabic vowel marks or where syllable count equals word count (over one word) are excluded from default phrase results; `--tiers C` still shows them for inspection.
- Rest convention in work files: `z`/`zN` inside bars, `Z` for a full-bar rest, `ZN` for multi-bar silence, final bar `Z`.
- `SKILL.md` trimmed from 236 lines / 3,107 words / 22,096 chars to 221 / 2,540 / 18,206 by pointing tool detail to docs while keeping operational rules and commands.

### Opt-in pilots (defaults unchanged)
- **Item 3:** `plan_scaffold.py` emits blank `plan` (mood, climax, calm, motif, join breaths) and `post_join_review` fields; `plan_compile.py` records them in manifest and provenance without changing music.
- **Item 2:** `retrieve.py` accepts soft `pattern` (approximate L/S) for contour/phrase scoring and `diverse: true` (or `candidate_mode: "diverse"`) to return up to five distinct unranked candidates with reasons instead of numeric scores.
- **Item 5:** new `scripts/usage_log.py` (opt-in local JSONL ledger outside the skill folder), `retrieve.py --ledger` penalty for previously used cards, and `scripts/copy_guard.py` with `check.py --copy-guard` to reject exact/near-exact reference copies.
- **Item 1:** new `scripts/lines_pilot.py` extracts deduplicated whole sung lines without lyrics (4,992 lines, 4,969 unique) into a pilot shelf and searches it by soft syllable/pattern match; unadapted copies are flagged by `copy_guard.py`.
- New runtime scripts installed: `copy_guard.py`, `usage_log.py`, `lines_pilot.py`.

### Tests
All suites green: existing 15 suites plus new `test_copy_guard.py`, `test_usage_log.py`, `test_lines_pilot.py`; pilot artifacts under `local_workspace/checkpoint_c1`–`c4` (not committed).


## v0.2.3 — 2026-12-26

Adds advisory duration/BPM guidance from the 177 references, an opt-in `check.py --compare` report, a small complete worked example, and clarity fixes from the v0.2.2 agent review. No warning threshold, blocking gate, phrase cap, repair limit, or mechanical-only rule changed.

### Duration and BPM guidance (advisory only)
- New `scripts/duration_prior.py` (installed with the skill): counts **Arabic letters + harakat only** (no spaces, punctuation, tags, style prompt, or syllables), reads the 177 references, and returns a median duration estimate, usual and broad ranges, and the reference BPM distribution. On the 44-line v0.2.2 sample it gives 4:50 (usual 4:35–5:07, broad 4:23–5:29).
- `plan_scaffold.py` attaches `duration_prior` to the plan header as advice; it never blocks or forces a number. BPM stays a musical choice inside the user's range.
- `plan_compile.py` manifest summary adds exact `bpm`, `beats_quarters`, `total_ticks_32`, and `nominal_duration_s` from the compiled work file.
- `check.py` metrics add `duration_s` and `pitch_span_semitones`; `range_semitones` is unchanged (p95−p05) and `--help` explains the names.

### Fair comparison report
- New opt-in `check.py --compare` adds a `comparison` object with explicit definitions: `section_blocks`/`section_means`, `peak_vs_rest` (chorus/hook/peak vs rest and highest block vs others), `adjacent_openings` (first up to 4 pitches: MIDI interval signature), `motif_repeats` (3/4/5 maxima and repeated 4-note windows), `cadence_distribution`, exact `duration`, `vocal_range` (full span plus advisory 18–24 semitone practical guidance), and a heuristic `prosody` report (long syllable on below-line-median note). No new warnings or gates.

### Clarity and worksheet
- `abclib.syllable_weight` (approximate long/short) and worksheet rows now include full `tokens` and `syllable_weights`; cadence preview basis is documented and `target_last_midi` is the way to preview against a chosen ending.
- `SKILL.md` clarifies: `melisma.positions` index the final note list (6 syllables + `[3,8]` = 8 notes); `cadence.card` replaces the last `len(steps)+1` notes backward from `override_last_midi` or the contour end; breath cards map to `entry_rest_16`/rests with no separate field; peak-first is a design order (batch compilation after it is allowed); practical single-singer range guidance; metric names.
- New `docs/مثال-كامل.md`: a real 3-line example from poem/scaffold/duration prior through worksheet, complete `plan.json`, `work.abc`, verify provenance, `check.py --compare`, export, and native check. Installed with the skill.

### Tests
All suites green: `test_check.py`, `test_retrieve.py`, `test_phase4b.py`, `test_yue2.py`, `test_line_helper.py`, `test_plan_compile.py`, `test_verify_provenance.py`, `test_plan_worksheet.py`, `test_plan_scaffold.py`, new `test_duration_prior.py`, `test_intake_c.py`, `test_bank_c.py`, `test_yt500_lyrics.py`, `tests/test_install.py` (9/9), `tests/test_skill_docs.py` (6/6).

## v0.2.2 — 2026-12-26

Brings human pop material from YT500 into the bank as tier C and removes the long-copy originality feature entirely. No threshold, phrase cap, hard gate, or automatic-selection rule changed; tier-A `refs/`, `bank/cards.jsonl`, and `thresholds.json` are unchanged.

### Tier C (YT500) bank enrichment
- New `scripts/intake_c.py`: parses the 491 YT500 ABC shards, keeps only the `Vocal` voice (drops `Ins` and chord symbols), normalizes lines/bars to a JSONL source (`data/yt500/tracks.jsonl`, local/regenerable), and reports 491/495 tracks, 263,879 sounding notes (ties merged), 19,561 lines.
- New `scripts/bank_c.py`: builds `bank/rhythm_templates_c.jsonl` (3,521), `bank/motifs_c.jsonl` (43,225), `bank/cadences_c.jsonl` (1,712), `bank/cards_c.jsonl`, and `bank/bank_report_c.json`. Cards carry `tier: "C"`, `style: "pop"`, `ref: yt_*`, `source_track_id`, `lyric_group_id`, and feature-key parity with tier A. No C blueprints, contours, or breath cards.
- New `scripts/yt500_lyrics.py`: matches YT500 tracks to `lyrics.db` (264 matches, 213 synced), aligns synced lines to vocal lines by DP (210 tracks, 3,787 lines), and writes `bank/phrases_c.jsonl` (5,626 trusted phrase cards with valid ABC + `w:`; `lyrics_trusted`/`synced_lyrics` in features) merged into `bank/cards_c.jsonl` (54,084 C cards total).
- `retrieve.py`, `plan_compile.py`, `line_helper.py`, and `plan_worksheet.py` load `bank/cards_c.jsonl` when present; optional `tiers`/`--tiers` filter; `split=build` keeps C cards; C cards populate `ref_group` from `lyric_group_id` for diversity. Provenance/worksheet/cards show tier and source; `plan_compile.py` records `card_meta` and appends `[tier C; <ref>]` only for non-A cards.
- Install ships `bank/cards_c.jsonl`; docs and `SKILL.md` explain tier C usage.

### Originality feature removed
- `check.py`: removed `RefCorpus`, k-gram matching, `long_literal_copy`, `authenticity` report field, `--refs`/`--exclude-group`/`--exclude-ref` flags, and `load_corpus`.
- `corrupt.py` no longer seeds copied phrases; tests, phase4b tools/reports, `retrieve.py` policy note, `SKILL.md`, and docs updated accordingly. Copying no longer blocks or is reported.

### Tests
- `test_check.py`, `test_retrieve.py` (59/59 + 25/25 CLI), `test_phase4b.py`, `test_yue2.py`, `test_line_helper.py`, `test_plan_compile.py`, `test_verify_provenance.py`, `test_plan_worksheet.py`, `test_plan_scaffold.py`, `test_intake_c.py`, `test_bank_c.py`, `test_yt500_lyrics.py`, `tests/test_install.py`, `tests/test_skill_docs.py`: all PASS.

## v0.2.1 — 2026-12-25

Makes the bank-based middle layer fast, deliberate, and locally repairable. No hard gate, warning threshold, phrase cap, copy guard, or repair limit was relaxed; no automatic melody choice was added.

### Speed and planning options
- `retrieve.py`: added `--needs-file` (JSON array/JSONL, one bank load per process) with `--independent` seen control, and opt-in `--pool-top 6–12` with `--brief`; default 3–5 policy unchanged.
- New `scripts/plan_worksheet.py`: read-only line compatibility worksheet; loads the bank once and shows syllable/note counts, rhythm/contour fit effects and previews, legal `start_midi` ranges, near-previous starts, end-pitch ranges, cadence outcomes, and `already_used` flags. It chooses nothing and ranks by no warning/beauty score.
- New `scripts/plan_scaffold.py`: builds `plan.json` skeleton from the poem (sections/roles/lyrics order and duplicates preserved, style prompt ignored) with empty choice fields.
- `abclib.atomic_write_text`: atomic `--out` writes for scaffold, worksheet, compiler, verifier, and retrieval.

### Compiler and provenance
- `plan_compile.py`: explicit `rhythm.template`/`durs_16` and `contour.steps` may adapt a named bank card (`bank_adapted`) without forced cycling; strict length remains the default, and `fit: "cycle"` records its real effect (`source_len`, `target_len`, changed, added/removed). Manifest format v2.
- Provenance states are now `full_bank`/`partial_bank`/`free` per line with per-component `bank`/`bank_adapted`/`explicit`/`none`; summary reports all three shares.
- Optional header `motif_returns` generates motif-return provenance from compiled facts; manual score-level provenance is flagged `manual_provenance_unverified` by `verify_provenance.py`, which also reports granular counts and fit effects.

### Checker and local repair
- `check.py`: `--by-line` now includes per-line `leaps` (total, intra-line, boundary-out, line-start, internal, cadence) and maps `leap_gt4_high` to contributing lines; global warnings carry grouped `detail.by_line`/`affected_lines`/`top_lines`, with leap boundary/intra/start/internal/cadence totals computed before truncation.
- Warnings carry `severity: "advisory"`, structural errors `severity: "blocking"`, and reports expose `outcome: {blocking_errors, advisory_warnings}`. Thresholds and exit codes are unchanged.
- `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/الفاحص-والعتبات.md`, `docs/المكتبي-والاسترجاع.md`, and `README.md` document the fast path, local repair, truthful provenance, and common failure modes; `install.sh` now installs `plan_scaffold.py` and `plan_worksheet.py`.

### Tests
- `test_check.py`: PASS (including leap diagnostics/groups and pre-truncation grouping).
- `test_retrieve.py`: 52/52 + 25/25 CLI PASS (`needs-file`, one bank load, output separation, seen accumulation, pool-top).
- `test_phase4b.py`: 108/108 PASS.
- `test_yue2.py`: 52/52 PASS.
- `test_line_helper.py`: 7/7 PASS.
- `test_plan_compile.py`: 9/9 PASS.
- `test_verify_provenance.py`: 5/5 PASS.
- `test_plan_worksheet.py`: 10/10 PASS.
- `test_plan_scaffold.py`: 6/6 PASS.
- `tests/test_install.py`: 9/9 PASS.
- `tests/test_skill_docs.py`: 4/4 PASS.
- Mechanical benchmark: 44-line one-load retrieval 5.34 s / 1 bank load vs 44 single CLI calls 30.51 s / 44 bank loads (see `docs/BENCHMARK-v0.2.1.md`).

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
