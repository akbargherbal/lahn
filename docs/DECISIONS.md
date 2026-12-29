# Decisions

| Date | Decision | Status |
|---|---|---|
| 2026-12-25 | Keep hard gates and warning thresholds; add opposite-side warnings for uniform line starts and line-ending melisma instead of relaxing checks. | accepted by owner |
| 2026-12-25 | Fix the input contract: bracketed style tags guide mood; structural tags map to song-part tags; repeated lines are kept; `Ins` is rests only. | accepted by owner |
| 2026-12-25 | Helpers are mechanical only: format, syllabify, transpose/adapt chosen material; no automatic melody choice. | accepted by owner |
| 2026-12-25 | Native check uses sidecar line groups and skips line-only warnings when no sidecar exists. | accepted by owner |
| 2026-12-25 | Release v0.1.1 gets a changelog, a decision log, and a release tag; no new package version file. | accepted by owner |
| 2026-12-25 | Before any release, read `SKILL.md` top to bottom as a fresh reader. It must read as one clear instruction set, not a patch history or log. Rewrite overlaps instead of stacking fixes. | accepted by owner |
| 2026-12-25 | English tags and the style prompt are advisory only; the Arabic lyric lines are fixed in wording, count, and order/place. | accepted by owner |
| 2026-12-25 | Fix native key tracking so authoring and native maqam checks agree for the exported header order. | accepted by owner |
| 2026-12-25 | Keep `abclib.syllabify` per word and add whitespace-safe `syllabify_tokens` for lines and `w:`. | accepted by owner |
| 2026-12-25 | Add `retrieve.py --brief` as an opt-in compact view; keep full retrieval responses unchanged. | accepted by owner |
| 2026-12-25 | Add a mechanical plan compiler; the agent chooses all musical material and the compiler only formats, applies chosen cards, checks, and records provenance. | accepted by owner |
| 2026-12-25 | Plan-compiled provenance is emitted from actual operations and verified against the plan; free lines are marked as free. | accepted by owner |
| 2026-12-25 | Keep the phrase cap, copy guard, hard gates, warning thresholds, repair limit, and human listening gate unchanged; defer phrase expansion, new quality gates, and candidate loops. | accepted by owner |
| 2026-12-25 | Add one-load `retrieve.py --needs-file` and opt-in bounded `--pool-top`; keep default 3–5 policy and never dump the bank. | accepted by owner |
| 2026-12-25 | Add a read-only line compatibility worksheet; it presents options/trade-offs and chooses nothing, with no warning-derived score. | accepted by owner |
| 2026-12-25 | Allow explicit adapted templates/steps beside source cards; keep strict default and record actual fit effects; stop treating bulk `cycle` as the default path. | accepted by owner |
| 2026-12-25 | Report `full_bank`/`partial_bank`/`free` per line and `bank`/`bank_adapted`/`explicit`/`none` per component, with structured `motif_returns` provenance and unverified manual notes. | accepted by owner |
| 2026-12-25 | Add per-line/boundary/intra-line checker diagnostics and blocking/advisory labels; keep thresholds, warnings, and local repair limits unchanged. | accepted by owner |
| 2026-12-25 | Add plan scaffold and atomic writes; keep manual plan path and all existing tools working. | accepted by owner |
| 2026-12-25 | Keep autonomous planner, threshold changes, warning hiding, phrase-cap changes, and new beauty metrics out of scope for v0.2.1. | accepted by owner |
| 2026-12-26 | Remove the long-copy originality feature entirely from v0.2.2 (code, flags, corpus, report fields, tests, docs); no originality checking for A or C. | accepted by owner |
| 2026-12-26 | Add YT500 as tier C in separate bank files (`bank/*_c.jsonl`, `cards_c.jsonl`); leave tier-A refs, bank, thresholds and split unchanged. | accepted by owner |
| 2026-12-26 | Limit tier C to motif/cadence/melisma/rhythm_template and lyric-trusted phrase; no C blueprint/contour/breath. | accepted by owner |
| 2026-12-26 | Librarian defaults to existing tier policy; add optional `tiers`/`--tiers` filter; `split=build` keeps C. | accepted by owner |
| 2026-12-26 | Tier-C phrase cards come only from confidently synced lyrics; no ASR this release. | accepted by owner |
| 2026-12-26 | Provenance records card tier and source id for C-backed lines. | accepted by owner |
| 2026-12-26 | Tier-C cards carry `lyric_group_id` and full A-equivalent schema/feature parity; all card loaders read `cards_c.jsonl` when present. | accepted by owner |
| 2026-12-26 | Estimate duration from raw Arabic letters + harakat (not syllables), with an advisory range from the 177 refs and no gate. | accepted by owner |
| 2026-12-26 | Keep BPM a musical choice; show reference distribution and exact post-plan BPM/beat trade-off only as advice. | accepted by owner |
| 2026-12-26 | Add opt-in `check.py --compare` with fixed definitions for section/peak/adjacent/motif/cadence/duration/range/prosody; no new warnings. | accepted by owner |
| 2026-12-26 | Keep warnings as signals, keep tools mechanical-only, add no auto plan builder or scale snapping. | accepted by owner |
| 2026-12-26 | Add approximate syllable weights and advisory vocal-range/prosody info; no blocking gate. | accepted by owner |
| 2026-12-26 | Add a small complete worked example and clarify melisma/cadence/breath/peak-first wording. | accepted by owner |
| 2026-12-26 | Drop maqam conversion (item 6); keep direct target-maqam writing and soft scale check. | accepted by owner |
| 2026-12-26 | Carry card rests/entry offsets automatically unless explicitly overridden; record the override. | accepted by owner |
| 2026-12-26 | Replace yes/no change report with measurable change; don't label unrelated explicit lists `full_bank`. | accepted by owner |
| 2026-12-26 | Exclude vowel-less/word-count tier C phrases from default results; keep them under explicit `--tiers C`. | accepted by owner |
| 2026-12-26 | Standard rest convention: lowercase `z` inside bars, `Z` full-bar, `ZN` multi-bar, final bar `Z`. | accepted by owner |
| 2026-12-26 | Own pilot features stay opt-in until owner listening at checkpoints; no randomness for variety. | accepted by owner |
| 2026-12-26 | v0.3.0 ships item 4 fixes and opt-in pilots for items 3, 2, 5 and 1; default workflow unchanged, no pilot promoted yet. | accepted by owner |
| 2026-12-26 | Worksheet asks for exact-length rhythm/contour cards first with automatic per-type fallback; opt-out available; no automatic choice. | accepted by owner |
| 2026-12-26 | Cache used/seen/exclude lookups in retrieve without changing scores or results. | accepted by owner |
| 2026-12-26 | Report note-based bank shares; length-changed cycle is `bank_adapted`; keep old source labels for compatibility. | accepted by owner |
| 2026-12-26 | `--compare` locations use 1-based lyric line numbers; keep `source_line`. | accepted by owner |
| 2026-12-26 | Do not add auto selector, metric-chasing helpers, motif inserter or fixed style tables in v0.3.1. | accepted by owner |
| 2026-12-27 | Require saved blueprint and motif briefs before `plan_worksheet`; legacy bypass records missing briefs. | accepted by owner |
| 2026-12-27 | Worksheet supports `--lines`, `--summary`, real `--brief`, and one non-exact fallback alternative; no automatic choice. | accepted by owner |
| 2026-12-27 | Add no global selector or melisma generator; state the ban and list mechanical helpers in SKILL. | accepted by owner |
| 2026-12-27 | Put BPM/duration/rest formulas in SKILL and `rest_share_estimate`/`--bpm-table` in compiler; advisory only. | accepted by owner |
| 2026-12-27 | Keep `fit:cycle` compatibility but report counts and add non-blocking `bulk_cycle_fit` warning; align docs. | accepted by owner |
| 2026-12-27 | `verify_provenance --brief` flat summary; `--schema` on authoring tools; `post_join_review` before first export. | accepted by owner |
| 2026-12-27 | Do not change warning thresholds, gates, bank, or add automatic selectors in v0.4.0. | accepted by owner |
| 2026-12-27 | Give front matter a minimum of care: keep key metadata such as the skill version in one canonical place (e.g. `SKILL.md` front matter) and in sync with the release, without duplicating it across files. | accepted by owner |
| 2026-12-27 | Keep both session-review methods: short triage (outputs -> hypotheses -> session-only agent prompt) for one bounded question, and the full multi-agent investigation for complex sessions with multiple symptoms or cost/route analysis; choose by the guide's decision table. | accepted by owner |
| 2026-12-27 | Add advisory `duration_far_from_prior` warning comparing compiled duration to `duration_prior.broad_range_seconds` with needed beats/BPM; no gate, exit codes unchanged. | accepted by owner |
| 2026-12-27 | Add `trailing_padding_share` metric and diagnostic advisory threshold 0.15 (`trailing_padding_high`) in check/compile/verify; 15% is a v0.5.0 diagnostic limit, not build-derived. | accepted by owner |
| 2026-12-27 | Show rhythm candidate ids and total units in `plan_worksheet --summary`; keep full worksheet unchanged and choose nothing. | accepted by owner |
| 2026-12-27 | State in SKILL/docs that `full_bank` is provenance not a goal, and allow one local correction on duration warning before export; no auto selector/melisma generator. | accepted by owner |
| 2026-12-27 | Adopt `docs/skill-philosophy.md` as the canonical philosophy document; archive the earlier `لماذا-يصعب-على-النماذج-اللغوية-كتابة-سكور-ممتاز.md` under `docs/archive/`. | accepted by owner |
| 2026-12-27 | Phrase cards are the main plan unit (segments consecutive across lines, notes+durations together); fragments remain spare parts; lift the 0–3 phrase cap; adaptation documented and similarity checked after writing. | accepted by owner |
| 2026-12-27 | Add diatonic scale mapping for contour/phrase cards from source key to plan key; new plans default diatonic from scaffold, old plans without the field stay chromatic for replay; per-card `chromatic` opt-out. | accepted by owner |
| 2026-12-27 | Split structural gate from musical review: default compile/verify omit advisory warnings (`--review` restores); `check.py --gate` is the agent checker; full check/compare/copy_guard/ledger live in production-line `review.py` on `work.abc`. | accepted by owner |
| 2026-12-27 | Remove in-song variety rule; inside-score repetition/motif returns allowed; cross-score variety and copy checking are production-line responsibilities (exclude_refs/ledger), not agent instructions. | accepted by owner |
| 2026-12-27 | Make blueprint/motif briefs optional; include compact choice fields in worksheet `--brief`; add `plan_assemble.py` mechanical plan writer from manual choices; display design order with climax/calm first; no automatic selection. | accepted by owner |
| 2026-12-27 | Treat v0.6.0 as the project quality checkpoint (owner trial 7.5–8/10); later releases may not weaken its phrase-first/gate behavior without evidence and owner approval; guard it with a checkpoint regression test. | accepted by owner |
| 2026-12-27 | Make `docs/skill-philosophy.md` the unofficial benchmark and required reading in `AGENTS.md` and `SKILL.md`; ship it with the installed skill; proposals that contradict it need evidence and an explicit reason. | accepted by owner |
| 2026-12-27 | Add zero-token local tool/script trace logging in the work folder (`.lahn/tool_trace.jsonl` + `.lahn/tool_trace.md`), auto-started by `plan_scaffold.py`; add offline `tools/session_strip.py` for exported session JSON; no harness plugin or subagents needed for a cheap review. | accepted by owner |
| 2026-12-27 | Record the two v0.6.0 trial sessions from owner-supplied exports in `reports/v060_findings/` using deterministic extraction first and the monitoring guide; raw sessions stay out of git. | accepted by owner |
| 2026-12-27 | Monitor the two v0.6.0 trials with two fully isolated agent groups on a separate machine; each group sees one session only, uses the high/medium model split, and writes its own report before any comparison; merge with `both`/`single` pattern tags. | accepted by owner |
| 2026-12-27 | v0.7.0 is docs/housekeeping/observability only: no change to the musical workflow, thresholds, gates, bank, or export contract; cost reduction is the next release's goal. | accepted by owner |
| 2026-12-27 | v0.8.0 is quality-first cost reduction: change only tool interfaces, tool speed, and documentation clarity; preserve v0.6.0 workflow/checkpoint, bank, thresholds, gates, export, and manual choice. | accepted by owner |
| 2026-12-27 | Add a bounded structured `--summary --brief` worksheet choice view; full worksheet and candidate sets/order unchanged; no hidden ranking or automatic choice. | accepted by owner |
| 2026-12-27 | Cache the parsed bank index and source-key metadata by file fingerprint with atomic fallback and opt-out; outputs must remain identical. | accepted by owner |
| 2026-12-27 | `plan_compile` accepts `--compact` and prints a short summary when writing files; stdout ABC remains pure without `--out`; default warnings stay empty. | accepted by owner |
| 2026-12-27 | Keep plan/compile `fit` at strict/cycle only; `trim`/`tile` remain worksheet preview labels; improve assemble/compile error messages without relaxing validation. | accepted by owner |
| 2026-12-27 | Clarify script boundary/bank fields/schema and shorten SKILL quick path without adding “do not read docs”, blanket script ban, or agent print cap. | accepted by owner |
| 2026-12-27 | Defer C7–C9 single-session candidates; keep copy checking, cross-score variety, and advisory warnings outside the agent loop; do not make `full_bank`/44 coverage a target. | accepted by owner |
| 2026-12-27 | Validate with deterministic replay and preservation tests; do not claim session token/time savings until an owner trial on another VM with the updated checklist. | accepted by owner |
| 2026-12-28 | Test `skill_critique.md` hypotheses H1–H9 with isolated per-session groups (A/B) like v0.6.0; merge only after both; tag patterns `both`/`single`; no skill/code behavior change during the investigation. | accepted by owner |
| 2026-12-28 | The earlier blind listening result (original preferred over copied refrain) is recorded as inconclusive due to design limits; no `repeat_of` or reuse change is started from it alone. | accepted by owner |
| 2026-12-28 | v0.9.0 scope (line joining, phrase-card reuse, text cleanup, or alternatives) is decided only after the owner accepts the merged hypothesis verdicts. | accepted by owner |
| 2026-12-28 | v0.9.0 implements evidence-backed C1–C4 plus local trace T1 from the v0.8.0 investigation; preserve v0.6.0 checkpoint, bank, thresholds, gates, export, and manual choice. | accepted by owner |
| 2026-12-28 | Allow a phrase card to be reused when every use contains all segments in order on consecutive lines; no obligation, cap, or counting check; copy checking stays post-write. | accepted by owner |
| 2026-12-28 | Add opt-in plan header `join_lines` (default false) so lines can continue inside a bar without forced padding; default outputs stay byte-identical; no automatic ties or duration changes. | accepted by owner |
| 2026-12-28 | Clarify that `motif_returns`/`provenance` record compiled facts rather than generate notes; no mandatory motif/refrain and no return check; a real return uses reuse or chosen notes. | accepted by owner |
| 2026-12-28 | Map cadence steps through the diatonic scale mapping when source key is available, else reject out-of-scale cadence clearly; explicit `chromatic` keeps raw semitone behavior unchanged. | accepted by owner |
| 2026-12-28 | Improve local `.lahn` trace: root log discovery, ≤300-char failure snippet, flags/probes, and summary failed/not-seen/span; skill-script-only, local, no agent rule. | accepted by owner |
| 2026-12-28 | Defer H4 text cleanup, H3/H6/H7/H9 changes, H8 `Ins` melody, R3 listening, mandatory refrain/motif, and numeric critique rules; validate with deterministic replay and claim no session savings before an owner trial. | accepted by owner |
| 2026-12-28 | Next release implements C2 truthful provenance, C1 scale-robust post-write copy advisory, C4 quarter-tone scope/disclosure, C3 advisory final-cadence note, C5 worked-example truth, C6 install boundary, and C8 stale cap cleanup; preserve v0.6.0 checkpoint, thresholds, gate, export, and review separation. | accepted by owner |
| 2026-12-28 | Generated provenance records compiled operations only; manual provenance remains allowed and visibly marked `manual_provenance_unverified`; no forced musical edits. | accepted by owner |
| 2026-12-28 | Add a scale-robust copy comparison as a post-write advisory only; preserve existing exact/near `ok`, exit codes, `--fail-on-copy`, and gate behavior; promote only after false-positive evidence and owner approval. | accepted by owner |
| 2026-12-28 | Document 12-TET/semitone/YuE2 scope and add one conditional delivery-note limitation sentence for quarter-tone/microtonal requests; never block such input. | accepted by owner |
| 2026-12-28 | Show final pitch/pitch class vs tonic and plan cadence context as post-write advice only; no final-tonic gate, transposition, exit-code change, or inside-loop target. | accepted by owner |
| 2026-12-28 | Worked example must match its compiled plan; label legacy/no-phrase use explicitly or show a real phrase line. | accepted by owner |
| 2026-12-28 | Install `scripts/review.py` and `docs/الفاحص-والعتبات.md`; keep build-only bank/scripts repository-only and label them; add fresh-install path smoke test. | accepted by owner |
| 2026-12-28 | Remove stale `1–3` phrase-cap wording from retriever/generator and affected phrase cards; keep legacy `usage_limit_per_score` metadata only; preserve retrieval ranking and no-cap rule. | accepted by owner |
| 2026-12-28 | Defer C7 retrieval performance, C9 `quick_validate`, C10 melisma advisory, H5/H6/H13 single-session items, and H7 listening; make no new musical rules or beauty/savings claims. | accepted by owner |
| 2026-12-28 | Supersede the 2026-12-25 `Ins` rests-only input rule and the H8 deferral with an optional monophonic `Ins` line from bank cards (A and C) for independent intro/interlude/outro/answer blocks between lyric lines; visible when relevant, no quota/warning/penalty; rests remain valid when not needed. | accepted by owner |
| 2026-12-28 | Simultaneous accompaniment under singing is out of scope for v0.11.0; independent blocks only; no chords and no multi-instrument arrangement. | accepted by owner |
| 2026-12-28 | Instrument material is bank-only (no free instrumental composition); cards are complete 1–4 bar phrases in the separate installed `bank/instrument_cards.jsonl` with A/C tier tags. | accepted by owner |
| 2026-12-28 | Instrument provenance is separate from vocal `full_bank`/`partial_bank`/bank shares; adding instrument notes never changes vocal shares. | accepted by owner |
| 2026-12-28 | Structural gate validates both voices; warnings/thresholds/review stay on the vocal line; instrument info in review is advisory information only with no warning codes or exit-code change. | accepted by owner |
| 2026-12-28 | Stability guard: plans without `instrument` produce byte-identical work/manifest/score/sidecar as v0.10.0; vocal bank, `refs/`, thresholds, `review.py` separation, and the v0.6.0 checkpoint remain unchanged. | accepted by owner |
| 2026-12-28 | Remove legacy `scripts/lines_pilot.py` and its test from the installed skill and repository; keep production/post-write tools and their data. | accepted by owner |
| 2026-12-28 | Repair `refs/README.md` in the installed skill (shipped vs repo-only files, no-cap rule, post-write copy check) and remove brittle version labels from installed docs. | accepted by owner |
| 2026-12-28 | State melisma positions as 1-based on the final note list in SKILL/docs; no code behavior change. | accepted by owner |
| 2026-12-28 | Make copy_guard voice-aware on dual-voice scores (`Vocal` parsing) with regression tests; keep post-write review separation, gate, and thresholds unchanged. | accepted by owner |
| 2026-12-28 | Make worksheet `scale_map` truthful: accept and report the input value, mark a missing legacy default explicitly, and pass `scale_map` from the plan in `lines.json` docs. | accepted by owner |
| 2026-12-28 | Keep the worked example updated to a real diatonic phrase-card plan (already in baseline) and tested against compiled outputs; no return to legacy/no-phrase example. | accepted by owner |
| 2026-12-29 | Present phrase cards as complete per-panel options with plain musical descriptions, raw values, transparent mixed shortlist reasons, full worksheet retention, and `--more`; tool describes/offers only and imports no experimental `role_fit` thresholds. | accepted by owner |
| 2026-12-29 | Show `natural_start_midi` for every phrase segment and attached answer from the same scale mapping as `plan_compile`; keep manual `start_midi` required and do not auto-fill/reject registers. | accepted by owner |
| 2026-12-29 | Attach each phrase card's same-track, same-meter answer as the presented default in the worksheet; keep omission valid, never borrow another track, and never write `instrument` automatically. | accepted by owner |
| 2026-12-29 | Show exact-repeat/reading opportunities using literal metadata and repeated lyrics as options; keep sections/roles literal in plans/provenance and do not force reuse/chorus. | accepted by owner |
| 2026-12-29 | Keep SKILL/docs worksheet instruction load equal or lighter; validate with deterministic tests and a before/after comparison on a fixed poem (no new agent run); no new musical rule, threshold, gate, bank, or export change; preserve v0.6.0 checkpoint and make no listening claims. | accepted by owner |
| 2026-12-29 | Align worksheet panels to contiguous repeated lyric spans and match reuse options by target span/ordered lyrics rather than equal parent-panel size; keep reuse optional and sections literal. | accepted by owner |
| 2026-12-29 | Show each attached same-track/same-meter answer as a copyable optional `instrument` block with placement and a worked example; omission stays valid and no tool writes `instrument` automatically. | accepted by owner |
| 2026-12-29 | Show raw card duration/short-note-share facts in worksheet output with no label threshold, ranking, warning, gate, or shortlist change. | accepted by owner |
| 2026-12-29 | Enforce the 24,000-character summary cap for all summaries with compact fallback preserving every option/reuse/answer id; full details stay in `worksheet.json`. | accepted by owner |
| 2026-12-29 | Clarify in production docs that `natural_start_midi` is a suggested reference and style tags describe mood/energy, not a transposition rule; add no register gate or forced start. | accepted by owner |
| 2026-12-29 | Keep development docs unchanged in the repository and export a dedicated compact production docs bundle under `docs/skill/` (craft brief without meta-skills/self-reflection/research/history, concise tool reference, card reference, verified example); stop installing dev docs and `refs/README.md` (changes the v0.7 allowlist decision). | accepted by owner |
| 2026-12-29 | Rewrite `SKILL.md` top to bottom as a fresh reader into one instruction set, removing overlaps, patch/version history and development governance; audit every exported example individually and keep only unique, verified, task-helping examples. | accepted by owner |
| 2026-12-29 | Preserve v0.6.0 checkpoint, gates, bank, thresholds, export, and manual choice; validate deterministically with no new agent run, no listening/beauty claim, and no new musical rule. | accepted by owner |
| 2026-12-29 | Keep `docs/ملاحظات-الإصدار-القادم.md` as temporary next-release notes, not a historical log. Before every release, delete all its content except the top management rule and rewrite it from scratch; history stays in git. | accepted by owner |
| 2026-12-29 | Add a manual reference-comparison track for the next release: author a score ourselves with the skill toward an excellent reference, and/or compare an excellent reference with the two agent scores for Qamar Baghdad (`dsl_01`, `dsl_02`); the owner will provide the reference. | accepted by owner |
| 2026-12-29 | Create `studies/` for case-study workspaces, starting with `studies/qamar_baghdad/` holding the poem, canonical copies of the two agent session outputs, and a `reference/` folder. Run two tracks there: (1) compare the agent sessions with an excellent reference for weaknesses and strengths, (2) author a score ourselves with the skill toward that reference ("eat your own dog food") to expose structural blockers in the skill; the owner provides the reference. | accepted by owner |
| 2026-12-29 | Run Track 2 ("eat your own dog food") on branch `study/qamar-baghdad-own-score`: owner and assistant author a score (y') with the skill to stand beside the Qamar Baghdad reference audio (y) without copying or cloning it, using only the skill's available tools; target at least 8.5/10 by owner listening (reference 9.5/10, agent outputs 6.5/10). Record every obstacle or gate encountered while writing as top-priority next-release evidence, since hidden blockers may appear only by authoring with the skill. | accepted by owner |
| 2026-12-29 | Change Track 2 method: while authoring on `study/qamar-baghdad-own-score`, fix each skill blocker directly on that branch, record the obstacle, fix, and observed result, and continue; never touch `main` during this work. Each fix is validated live during authoring instead of waiting for a release; all fixes are reviewed together at the end before any merge to `main`. This replaces "do not modify the skill during the study". | accepted by owner |
| 2026-12-29 | Track 2 target is general aesthetic value only: do not copy material from the reference, and do not require matching its duration, meter, tempo, key, structure, or amount of instrumentation; any original score using skill tools is acceptable if owner listening reaches at least 8.5/10. | accepted by owner |
| 2026-12-29 | Qamar Baghdad is a case study for discovering what blocks the skill, not a template or ruler for future poems; every resulting fix must remain general to the skill. | accepted by owner |
| 2026-12-29 | The Arabic lyrics are the fixed text: no adding or removing words. The only forbidden verse operations are moving a verse from its place, repeating it, or deleting it; melody, adaptation, fills, and independent instrumental breaks are the score writer's broad freedom. | accepted by owner |
| 2026-12-29 | Section tags (`[Intro]`, `[Verse]`...) and the style prompt belong to the music-generation model (Suno etc.), not directives to the score writer; do not treat them as requests or execution orders. | accepted by owner |
| 2026-12-29 | The owner's Antara markup (adding instrumental breaths between lines and sections) illustrates score-writer personality and breathing; it is not a rule set: no fixed break positions, counts, or thresholds, and no new gate or warning. | accepted by owner |
