# Implementation Plan — v0.2.2: bring the YT500 human corpus into the bank as tier C, and disable the copy gate

**Date:** 2026-12-26
**Status:** released
**Base:** `main` at `fbd6337`; version 0.2.1
**Source:** owner request (2026-12-26): integrate YT500 into the bank, matched to the current bank-based workflow; and remove the originality (long-copy) feature entirely
**One sentence:** Add human pop material from YT500 (491 tracks, 266,971 vocal notes) as tier-C cards (motifs, cadences, melismas, rhythm templates, and lyric-synced phrases for the ~214 matched tracks) and remove the long-copy originality feature completely from v0.2.2, without touching tier-A refs, thresholds, blueprints, or any other gate.

## 0. In plain words

The bank today is 38,547 cards built from the 177 tier-A tracks (all Suno). That source is one style: similar tempo, few meters, all minor. The agent therefore sees one flavour of motifs, cadences and rhythmic shapes.

YT500 holds 491 human pop tracks with 266,971 sung notes. About 214 of them can get synced lyrics from `lyrics.db`. This release extracts that material into cards with the same shape and fields as existing cards, marked `tier: "C"`, and feeds them through the same librarian, plan compiler, provenance and checker path.

This release also removes the long-copy originality feature completely from the checker at the owner's request: no comparison, no flags, no corpus, no report fields, no tests, and no docs about it. No tier-C originality corpus is built.

What this release does not do: no change to `refs/` (tier A), no C blueprints or contours or breath patterns, no C in thresholds or the build/test split, no change to warning thresholds, phrase cap, or other gates. It does not add automatic melody choice. The agent still asks, chooses, adapts, compiles and checks; tier C simply widens its menu.

## 1. Source review

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| The bank has no trace of YT500. | true (verified: all 38,547 cards in `bank/cards.jsonl` are `tier: "A"`; only `data/snapshots/yt500_index.json` exists locally). | Build tier-C cards and load them in `retrieve.py`; keep them in separate tier-C bank files. |
| The system already anticipates tier C. | true (`retrieve.py:67-76` `ALLOWED_TIERS` allows C for motif/rhythm_template/cadence/melisma and phrase with trusted lyrics; rejects C for blueprint/contour/breath; `tier_allowed` at `retrieve.py:408`). | Use the existing policy; add loading, filtering, and provenance/source labels. |
| YT500 raw ABC has both voices, chords, and no lyrics. | true (docs/data-tiers.md: 0/491 with `w:`; `V: Vocal` + `V: Ins`; 266,971 vocal notes). | Extract only the Vocal channel; ignore `Ins` and chord symbols; build phrases only from tracks with matched synced lyrics. |
| Raw YT500 files are not in the repo and GCS auth is currently expired. | true (`data/yt_abc/` absent; `gcloud storage ls` returned `invalid_grant`). | W2 fetches shards and `lyrics.db.gz`; if owner login is needed, stop there for handoff, then resume. Do not commit raw shards or lyrics DB. |
| Tier-C material is pop, not the A style, so it must not shape structure or thresholds. | true. | C cards limited to motif, cadence, melisma, rhythm_template, and lyric-trusted phrase; no C blueprint/contour/breath; no C in `stats.py`/`thresholds.json`. |
| The long-copy originality gate currently rejects ≥12-event matches against tier A. | true (`check.py:1136-1160`, blocking `long_literal_copy`); owner wants the feature deleted entirely in v0.2.2 and accepts the copying risk. | W1 removes the feature: code, flags, corpus loading, report fields, copy seed, tests, and docs. |
| Synced lyrics plus DP alignment can yield human phrases with `w:` for about 214 tracks. | half (earlier matching was coarse: 262 title matches, 232 with lyrics, 214 synced; needs re-running and verification). | W5 reproduces matching from `lyrics.db.gz`, aligns only confident matches, and keeps unaligned tracks out of phrase cards. Cards carry `lyrics_trusted`/`synced_lyrics`. |

## 2. Decisions to approve

1. **The long-copy originality feature is removed entirely in v0.2.2.** No copy comparison, no `--originality` or `--refs`/exclusion flags in `check.py`, no `RefCorpus`/k-gram code, no `originality`/`authenticity` report fields, no copy seed in `corrupt.py`, no copy-specific tests, and no copy-guard docs. No tier-C originality corpus is built. Reintroducing it later requires a new decision and plan.
2. **Tier C lives beside tier A, never inside `refs/`.** C source and cards are stored separately (`data/yt500/` raw normalized source, `bank/cards_c.jsonl` and `bank/*_c.jsonl`). `refs/`, `bank/cards.jsonl`, `thresholds.json` and the A build/test split stay byte-identical.
3. **Only additive card types for C:** `motif`, `cadence`, `melisma`, `rhythm_template`, and `phrase` (phrases only with `lyrics_trusted: true` and `synced_lyrics: true`). No C `blueprint`, `contour`, or `breath`.
4. **Same card schema and feature names for C as A**, so existing scoring, adaptation handles, `why`, and `--brief` work unchanged. Every C card carries `tier: "C"`, `ref` (e.g. `yt_<track>`), `source_track_id`, and pop style provenance; ranges use relative `steps`/`durs16` so cards transpose freely.
5. **The librarian includes C wherever the existing policy allows it.** No new default gate; an optional `tiers` filter (and CLI `--tiers`) lets the agent ask for e.g. `C` only or `A,C`. `split=build` filters tier A by the A build split and keeps tier C cards. Blueprint/contour/breath requests still never return C.
6. **C phrases come only from confident synced lyrics.** No ASR in this release; unmatched tracks stay in the melody bank (motifs/cadences/melismas/templates).
7. **No other threshold, cap, or automatic-choice rule moves.** Phrase cap 1–3, repair limit, warning thresholds, human listening gate all unchanged.
8. **Provenance records tier and source.** Plan manifest, work-file provenance comments and `verify_provenance.py` include the chosen card's tier and source id; a line built from C cards is still `full_bank`/`partial_bank` as before, with the tier visible in the manifest.

## 3. Base state

Measured on 2026-12-26: `python3 scripts/test_check.py`, `python3 scripts/test_retrieve.py`, `python3 scripts/test_phase4b.py`, `python3 scripts/test_yue2.py`, `python3 scripts/test_line_helper.py`, `python3 scripts/test_plan_compile.py`, `python3 scripts/test_verify_provenance.py`, `python3 scripts/test_plan_worksheet.py`, `python3 scripts/test_plan_scaffold.py`, `python3 tests/test_install.py`, `python3 tests/test_skill_docs.py` all pass on `main` at `fbd6337`.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Long-copy originality feature exists throughout the checker and has more callers than the checker itself: `check.load_corpus`/`check_score(..., corpus, ...)`/`authenticity` are used by phase4b generation and several test suites; one librarian policy note and many docs mention it. | `scripts/check.py:35,63-210,1136-1160,1228-1232`; `scripts/corrupt.py:354-428`; `scripts/phase4b_compose.py:792,839,876-880,913,926`; `scripts/test_check.py:211,269`; `scripts/test_yue2.py:257-305,380`; `scripts/test_line_helper.py:165-168`; `scripts/test_phase4b.py:59,98-123,166-170,220`; `tests/test_install.py:229-231`; `scripts/retrieve.py:1680`; wording in `SKILL.md:71,84,175,201`, `docs/الفاحص-والعتبات.md:73,78-79,91-120`, `docs/منهج-التكييف-والبنك.md:14,60,97,104,119,128`, `docs/خطة-تصدير-YuE2-والتحقق.md:73`, `docs/لماذا-يصعب-على-النماذج-اللغوية-كتابة-سكور-ممتاز.md:48`, `docs/المكتبي-والاسترجاع.md`, `README.md:26,34,136,141`, `scores/phase4b/README.md:16,50` | Owner wants the feature deleted; code, tests, and docs assume it exists. |
| 1b | Tools that look up bank cards read `bank/cards.jsonl` directly, not through the librarian. | `scripts/plan_compile.py:86`, `scripts/line_helper.py:241`, `scripts/retrieve.py:648` | C cards would be invisible to compiler/helper even if the librarian returned them. |
| 1c | `test_retrieve.py` hardcodes the A-only bank counts (`EXPECTED_TOTAL = 38547`, `bank_all_tier_A`). | `scripts/test_retrieve.py:41-42,145-147` | Once real C cards are added to `bank/`, this test fails unless it accepts optional C files. |
| 1d | C cards will have no blueprints, and `Bank.ref_group` is filled only from blueprints (`lyric_group_id`). | `scripts/retrieve.py:628-639,669-672` | Without a group field on C cards, poem-group reuse penalty and within-response diversity ignore C tracks. |
| 1e | Phrase consumers expect full card fields (`abc`, `text`, counts, `key`/`meter`/`bpm`/`l_unit`, line range, `lyric_group_id`) and type-specific feature keys; `line_helper adapt-phrase` looks cards up directly. | `bank/phrases.jsonl` sample; feature key sets per type in `bank/cards.jsonl`; `scripts/line_helper.py:240-305` | C cards missing a field would fail at retrieve/compile/helper time, not at build time. |
| 2 | YT500 ABC shards and `lyrics.db.gz` are not downloaded; GCS auth expired. | `data/snapshots/yt500_index.json` only; no `data/yt_abc/` | Cannot extract C until fetched (owner gcloud login if needed). |
| 3 | No intake for YT500: two-voice ABC with `Ins` and chords, no `w:`. | no `scripts/intake_c.py` | No normalized vocal event source with lines/sections. |
| 4 | No bank builder for tier C. | `scripts/bank.py` hardcodes `TIER = "A"` and reads only `refs/` | Zero C cards; bank_report says `tier_A_only`. |
| 5 | Librarian loads only `bank/cards.jsonl` (A) and its `split=build` drops any ref outside A build. | `scripts/retrieve.py:628-672` | C cards would never be seen even if built. |
| 6 | No lyric matching/alignment path for YT500. | `db/lyrics_align.py` exists for one track only; no matcher | No C phrase cards with `w:`. |
| 7 | Install copies only `bank/cards.jsonl` + `bank/blueprints.jsonl` and `refs/`. | `install.sh:40-44` | Installed skill would lack C cards. |

**Already works and stays:** tier policy in `retrieve.py` (`ALLOWED_TIERS`, `tier_allowed`), tier-aware card schema, `abclib.py` parsing, mechanical `plan_compile.py`/`verify_provenance.py`, checker blocking/advisory split for structural errors and warnings, thresholds and A build/test split, phase4b scores and A/B kit, YuE2 export/validation, all existing tests (except the removed originality ones) and other gates.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release.

### W0 — Baseline and branch (P0)

**Files:** none new; `PROGRESS.md` updated here
**Change:** Confirm push access without printing tokens. Create branch `release/v0.2.2`, tag `pre-v0.2.2`, push both. Set `PROGRESS.md` for v0.2.2 with `Next: W1`.
**Tests:** Run the eleven commands in §3; all green.
**Done when:** `release/v0.2.2` and `pre-v0.2.2` are pushed and `PROGRESS.md` says `Next: W1`.

### W1 — Remove the long-copy originality feature entirely (P0)

**Files:** `scripts/check.py`; `scripts/corrupt.py`; `scripts/phase4b_compose.py`; `scripts/retrieve.py` (policy note only); `scripts/test_check.py`; `scripts/test_yue2.py`; `scripts/test_line_helper.py`; `scripts/test_phase4b.py`; `tests/test_install.py`; `SKILL.md`; `README.md`; `docs/الفاحص-والعتبات.md`; `docs/منهج-التكييف-والبنك.md`; `docs/المكتبي-والاسترجاع.md`; `docs/خطة-تصدير-YuE2-والتحقق.md`; `docs/لماذا-يصعب-على-النماذج-اللغوية-كتابة-سكور-ممتاز.md`; `scores/phase4b/README.md`; regenerated `check_test_report.json`, `phase4b_test_report.json`, `phase4b_report.json` and `scores/phase4b/*.report.json` (via `phase4b_compose.py`)
**Change:** Delete the originality feature completely from `check.py`: `AUTH_K`, `RefCorpus`, `_copy_key`, k-gram indexing/matching, the `long_literal_copy` error branch, the `originality` report field, `check_score` corpus/exclusion parameters, `load_corpus`, and CLI flags `--refs`, `--exclude-group`, `--exclude-ref`; remove the `refs_unavailable` startup path tied to corpus loading; update module/CLI docstrings and exit-code text (remove "نسخ حرفي طويل" from structural rejection list). Keep structural ABC/`w:`/bar/range checks and all warnings/thresholds unchanged. In `corrupt.py`, remove the copied-phrase seed, copy count, and copy manifest entries; update report text. Remove copy-seed expectations and the originality section from `test_check.py` (reserved-ref acceptance now needs no `exclude_group`). Update every caller found in §3 row 1: `test_yue2.py` (drop `load_corpus`, pass no corpus, drop `authenticity['checked']` assertion), `test_line_helper.py` (drop corpus and `long_literal_copy` assertion), `test_phase4b.py` (drop corpus and all `authenticity`/`new_auth_matches`/`all_authenticity_clean` checks), `phase4b_compose.py` (remove `--check-corpus`/`load_corpus`/corpus args, drop `n_matches`/`max_match_length`/`all_authenticity_clean` from reports and regenerate reports deterministically), `tests/test_install.py` (remove the `authenticity`/`n_corpus_refs` assertion and any installed-check `--refs` use), `retrieve.py:1680` (drop the `authenticity` policy key). Remove copy-guard/originality wording from `SKILL.md` (phrase cap 1–3 and adaptation guidance stay) and from the listed docs/README (including the phrase "أصالة" in method/checker docs; historical result sentences may keep numbers but not claim an active gate). Update `scores/phase4b/README.md` test count wording.
**Tests:** `check.py` accepts a 12+ note verbatim copy with exit 0 and reports no `originality`/`authenticity` field; CLI `--help` and source contain no `--originality`, `--refs`, `--exclude-group`, `--exclude-ref`, `RefCorpus`, `long_literal_copy`, `load_corpus`; all remaining structural corruptions still reject; `test_check.py`, `test_yue2.py`, `test_line_helper.py`, `test_phase4b.py`, `test_retrieve.py`, `tests/test_install.py`, `tests/test_skill_docs.py` PASS with updated counts; docs listed above contain no active copy-guard claims.
**Done when:** The originality feature no longer exists in code, flags, reports, tests, or docs, phase4b reports are regenerated without `authenticity`, and the suite is green.

### W2 — Fetch YT500 and build the normalized C vocal source (P0)

**Files:** new `scripts/intake_c.py`; new `scripts/test_intake_c.py`; `docs/data-inventory.md`; `data/yt_abc/` and `data/lyrics.db` (local only, not committed); `data/yt500/` (normalized source, local/regenerable — see housekeeping)
**Change:** Check GCS auth; if expired, stop and ask the owner to run `gcloud auth login`, then continue. Download `TRANSCRIPTS/YT500/YT500/abc/shard-*.json`, `_index.json`, `_manifest.jsonl`, and `lyrics/latest/lyrics.db.gz`. First inspect one shard and record its actual schema in `docs/data-inventory.md` (keys, track metadata, ABC layout, section labels, line breaks, meter/tempo fields). Then implement `intake_c.py`: parse each of the 491 ABC scores (use the existing strict tokenizer in `yue2_abc.py` or a small vocal-only parser), keep only the `Vocal` voice, drop `Ins` and chord symbols, convert to exact 1/16 timeline per track (bpm, meter, key, voice events as start/dur16/midi), derive vocal line grouping deterministically (use existing ABC line/section markers when present; otherwise split at rest gaps with a documented rule) and write normalized track JSONL with `source_track_id`, title/artist metadata, sections, lines, notes. Validate counts against the known totals (~266,971 vocal notes, 491 tracks) and flag rejected tracks with reasons. Do not write any tier-A files.
**Tests:** Synthetic two-voice ABC with `Ins` + chords yields vocal-only events; rest/line splitting is deterministic; malformed/empty voice tracks are flagged, not crashed; count check tolerates known metadata differences with a report; no file under `refs/` or `bank/` changes.
**Done when:** `intake_c.py` reproduces the normalized vocal source from the downloaded shards with a report (tracks, notes, lines, flagged) and a test proves `Ins`/chords never leak into notes.

### W3 — Tier-C bank builder: motifs, cadences, melismas, rhythm templates (P0)

**Files:** new `scripts/bank_c.py`; new `scripts/test_bank_c.py`; `bank/cards_c.jsonl`; `bank/motifs_c.jsonl`; `bank/cadences_c.jsonl`; `bank/rhythm_templates_c.jsonl`; `bank/README.md`; `bank/bank_report_c.json`
**Change:** Read the normalized C source and build the same unit shapes as `bank.py` does for A, with `tier: "C"`, `ref: "yt_<track_id>"`, `source_track_id`, `lyric_group_id: "yt_<track_id>"` (so group-based diversity/penalty works without blueprints; see §3 row 1d), pop style tag, the same `features` key set per type and the same `adaptation_handles` and card field layout as A, and a short `excerpt` (no lyrics needed for these types). Keep only repeated motifs (≥2 occurrences by the existing grouping rule), cadences (last 3 notes per line), melismas (≥2 notes per syllable where lines exist), and bar-level rhythm templates quantized to 1/16; aggregate counts/`n_refs` the same way. Write `bank/bank_report_c.json` with counts, aggregates, feature coverage, schema-parity check, and dropped/flagged reasons. Do not emit blueprint, contour, breath, or phrase units here. Never modify A bank files; merging logic for `cards_c` is idempotent and deterministic. Sort all cards deterministically by id.
**Tests:** Synthetic C source produces expected motif/cadence/melisma/rhythm cards with relative steps/durs; no blueprint/contour/breath/phrase cards; every card has `tier: "C"`, `ref`, `source_track_id`, `lyric_group_id`, features, adaptation handles, excerpt; a schema-parity test compares each C type's feature key set to the A type's feature key set from `bank/cards.jsonl` and fails on missing keys; ids unique and disjoint from A; rebuilding gives byte-identical files; A `bank/cards.jsonl` checksum unchanged.
**Done when:** `bank_c.py` builds tier-C cards from the real YT500 source, the bank report lists counts and feature coverage, and the test suite passes.

### W4 — Librarian, compiler and provenance integration (P0)

**Files:** `scripts/retrieve.py`; `scripts/plan_compile.py`; `scripts/line_helper.py`; `scripts/verify_provenance.py`; `scripts/plan_worksheet.py`; `scripts/test_retrieve.py`; `scripts/test_plan_compile.py`; `scripts/test_line_helper.py`; `scripts/test_verify_provenance.py`; `scripts/test_plan_worksheet.py`
**Change:** Make every card loader read both `bank/cards.jsonl` and optional `bank/cards_c.jsonl`: `retrieve.py` Bank (`:648`), `plan_compile.py` (`:86`), `line_helper.py` `_load_card` (`:241`); `plan_worksheet.py` and `verify_provenance.py` get it through those. Same card objects; `tier_counts` shows A/B/C. Keep existing `ALLOWED_TIERS`; add optional `tiers` need field and `--tiers` CLI to `retrieve.py` and `plan_worksheet.py` (subset of A/B/C, invalid → exit 2) applied after policy checks. `split=build` filters only tier-A refs; tier-C cards stay available. Populate `Bank.ref_group` from card `lyric_group_id` for cards without blueprints (C) so group diversity/penalty works (§3 row 1d); ensure a response is not all C unless asked; `why`/`brief` rows include tier label. `plan_compile.py` accepts C card ids as sources (rhythm/contour not C; cadence/motif/phrase yes) and records tier/source in the manifest and provenance comments; `verify_provenance.py` validates the new fields; `plan_worksheet.py` shows tier in candidate rows and applies the tier filter. Update `test_retrieve.py` hardcoded A-only bank assertions (§3 row 1c): keep checking the A baseline counts exist and are unchanged, and accept/assert optional C counts when `cards_c.jsonl` exists; synthetic fixtures stay isolated. No automatic selection added.
**Tests:** Synthetic C bank fixture: motif/cadence/melisma/rhythm requests return C cards; phrase request returns C only with `lyrics_trusted`+`synced_lyrics`; blueprint/contour/breath never return C; `--tiers C` and `--tiers A` filters work in retrieve and worksheet; `split=build` keeps C and filters A as before; `used` penalty, poem-group penalty and diversity across tiers/refs work for C; compiling a plan with a C rhythm/motif/cadence records tier C in manifest and verifies; line_helper can load a C phrase/card id; worksheet rows show tier; all existing tests stay green both with no C bank present and with the real `cards_c.jsonl` present.
**Done when:** The agent's existing ask→adapt→compile→check loop can pick and record tier-C cards with the same commands (retrieve, worksheet, compiler, line helper all see them) and no full-bank dump.

### W5 — Synced lyrics and tier-C phrase cards (~214 tracks) (P1)

**Files:** new `scripts/yt500_lyrics.py`; new `scripts/test_yt500_lyrics.py`; `data/yt500/lyrics_match.json`; `scripts/bank_c.py` extension; `bank/phrases_c.jsonl`; `bank/cards_c.jsonl`
**Change:** Match YT500 tracks to `lyrics.db` (13 artists / 383 tracks by artist; title normalization from the earlier inventory pass that gave ~262 matches), keep only confident matches with timestamped/synced lyrics, align lyrics to the normalized vocal notes with the same DP approach used in `db/lyrics_align.py` (syllables per word, `_` for melisma notes), and build 2–4-line phrase cards with the same full field layout as A phrase cards: valid ABC with `w:` in `abc`, `text`, `n_words`, `n_syllables`, `n_notes`, `n_melisma`, `key`, `meter`, `bpm`, `l_unit`, line range fields, `tier: "C"`, `ref`/`source_track_id`/`lyric_group_id` (`yt_<track>`), `features` with `lyrics_trusted: true`, `synced_lyrics: true` and the same A phrase feature key set (§3 row 1e), plus `usage_limit_per_score: 3`. Validate every phrase with `abclib` parse and `w:` match (zero errors like `bank.py`'s phrase check); flagged/low-coverage alignments are excluded and reported. Update `bank_report_c.json` with match/alignment counts. If sync coverage collapses below a reasonable threshold, stop and report before emitting phrase cards.
**Tests:** Synthetic synced lyrics + notes align deterministically (DP, syllables, melisma underscore); phrase ABC parses and `w:` count matches; unconfident matches produce no phrase cards; C phrase cards carry the trust flags and full field/feature schema matching A phrase cards; `retrieve.py` returns a C phrase in a phrase request and `line_helper adapt-phrase --card-id <C phrase>` can load it; rebuild is deterministic.
**Done when:** Tier-C phrase cards exist only for confidently synced tracks, every phrase re-parses cleanly, and a report records matched/flagged/excluded tracks.

### W6 — Docs, skill and install (P1)

**Files:** `SKILL.md`; `docs/data-tiers.md`; `docs/منهج-التكييف-والبنك.md`; `docs/المكتبي-والاسترجاع.md`; `docs/الفاحص-والعتبات.md`; `README.md`; `install.sh`; `tests/test_install.py`; `tests/test_skill_docs.py`
**Change:** Document tier C in the skill: what types exist, that they are human pop enrichment, when the agent may ask for them, `--tiers` usage, provenance showing tier/source, and that C phrases require trusted lyrics and count toward the 1–3 phrase cap. Remove all copy-guard/originality wording from `SKILL.md` (phrase cap and adaptation guidance stay). Update data-tiers status and the librarian/checker docs (no originality feature; unchanged thresholds). Update `install.sh` to copy `bank/cards_c.jsonl` (all bank tools read `cards_c.jsonl` directly; no separate unit files needed at runtime; `bank/*_c.jsonl` stay repo-only build data) so the installed skill has C enrichment; update `tests/test_install.py:89,103` expected installed file lists and README wording; keep the source-repo guard. Mention that raw YT500 data stays out of install.
**Tests:** `tests/test_install.py` and `tests/test_skill_docs.py` pass and confirm `bank/cards_c.jsonl` is installed when present and the installed retrieve/check run with it; docs mention `--tiers`; no stale "tier A only", "the checker rejects copying", or `--originality` claims remain.
**Done when:** Docs and skill describe tier C in one current voice with no copy-guard references, and an installed skill runs retrieve/check with C files.

### W7 — End-to-end smoke and v0.2.2 release (P0)

**Files:** `CHANGELOG.md`; `docs/DECISIONS.md`; `PROGRESS.md`; plan archived to `docs/archive/PLAN-v0.2.2.md`; `scores/v022_smoke/` (small smoke artifacts, generated only; not necessarily committed)
**Change:** Run one smoke through the full loop using a synthetic or existing short poem: ask `retrieve.py` for a motif/cadence with tier C, compile a line with a C card via `plan_compile.py`, verify provenance, run `check.py`, and confirm exit 0 and truthful manifest tier/source. Measure and record counts: C cards per type, C tracks contributing, phrases with trusted lyrics, bank file sizes, retrieval timing with C loaded (one bank load path unchanged). Write the changelog, add the decision rows from §9, reread changed docs top to bottom, archive the plan, tag `v0.2.2` and push. Run the full suite.
**Tests:** All suites green: check, retrieve, phase4b, yue2, line_helper, plan_compile, verify_provenance, plan_worksheet, plan_scaffold, intake_c, bank_c, yt500_lyrics, install, skill docs. Smoke manifest shows the C card tier/source and check exit 0.
**Done when:** v0.2.2 is tagged and pushed, full suite green, docs reread, plan archived.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.2.2`, baseline tag `pre-v0.2.2`, release tag `v0.2.2`.
- **Start:** check push access; never print or save tokens. Commit a dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit it, except: tier-C bank outputs (`bank/cards_c.jsonl`, `bank/motifs_c.jsonl`, `bank/cadences_c.jsonl`, `bank/rhythm_templates_c.jsonl`, `bank/phrases_c.jsonl`, `bank/bank_report_c.json`) and `data/yt500/lyrics_match.json` (small deterministic matching report). Raw shards (`data/yt_abc/`), `data/lyrics.db`, and normalized per-track JSONL stay local and are regenerated by `intake_c.py`.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, a GCS login handoff in W2, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.2.2` |
| C1 checker and C source | W1–W3 | `v0.2.2-c1` |
| C2 integration | W4–W5 | `v0.2.2-c2` |
| C3 release | W6–W7 | `v0.2.2` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline, branch, push | none |
| 2 | W1 remove the long-copy originality feature entirely | W0 |
| 3 | W2 fetch shards + lyrics DB, inspect schema, normalized vocal source | W0; owner GCS login if auth expired |
| 4 | W3 tier-C motif/cadence/melisma/rhythm bank builder | W2 |
| 5 | W4 librarian/compiler/helper/provenance integration | W3 |
| 6 | W5 lyrics match, alignment, phrase cards | W2, W3 |
| 7 | W6 docs, skill, install | W1, W4, W5 |
| 8 | W7 smoke, full suite, release | W6 |

## 7. Out of scope

- **Originality / copy checking (A or C).** Removed entirely this release per owner decision; reintroducing it would need a new decision and plan.
- **Tier B (the other 261 Suno tracks).** Separate expansion; revisit after v0.2.2.
- **ASR for unmatched YT500 tracks.** Those tracks contribute motifs/cadences/melismas/rhythm only; revisit only if phrase coverage is too low.
- **Tier-C blueprints, contours, or breath patterns.** Pop structure differs; blueprints/contours/breath stay A (contour A/B) as coded in `ALLOWED_TIERS`.
- **Threshold or build/test split changes.** C is enrichment, never a quality benchmark; thresholds stay A-build only.
- **Audio verification/listening of new cards.** Not required for this release; a small owner listening pass is a later quality task.
- **Automatic candidate ranking or planning.** Tools stay mechanical; the agent keeps every musical choice.
- **Committing raw YT500 data or lyrics DB.** Stay local; scripts reproduce.

## 8. Definition of done

- [ ] W1–W7 done: originality feature removed entirely (including all callers/docs/phase4b reports), YT500 vocal source extracted, tier-C bank cards built with schema parity, librarian/compiler/line_helper/provenance/worksheet support C, lyric-synced phrases built for confident matches, docs/skill/install updated, smoke pass recorded.
- [ ] `refs/`, `bank/cards.jsonl`, `thresholds.json` unchanged (checksum check in W3/W7).
- [ ] Full suite is green with both no C bank and the real `cards_c.jsonl` present, and changed docs are reread.
- [ ] Version and changelog updated, plan archived in `docs/archive/`, release tagged.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-26 | Remove the long-copy originality feature entirely from v0.2.2 (code, flags, corpus, report fields, tests, docs); no originality checking for A or C. | accepted by owner |
| 2026-12-26 | Add YT500 as tier C in separate bank files; leave tier-A refs, bank, thresholds and split unchanged. | proposed |
| 2026-12-26 | Limit tier C to motif/cadence/melisma/rhythm_template and lyric-trusted phrase; no C blueprint/contour/breath. | proposed |
| 2026-12-26 | Librarian defaults to existing tier policy; add optional `tiers`/`--tiers` filter; `split=build` keeps C. | proposed |
| 2026-12-26 | Tier-C phrase cards come only from confidently synced lyrics; no ASR this release. | proposed |
| 2026-12-26 | Provenance records card tier and source id for C-backed lines. | proposed |
| 2026-12-26 | Tier-C cards carry `lyric_group_id` and full A-equivalent schema/feature parity; all card loaders read `cards_c.jsonl` when present. | proposed |
