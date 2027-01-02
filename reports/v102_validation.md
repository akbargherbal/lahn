# Validation record — v1.0.2

**Date:** 2027-01-02 · **Branch:** `release/1.0.2` · **Base:** `main` at `4d0ff7c` (v1.0.1; floor v0.19.0/v1.0.0).

**Owner request:** focus v1.0.2 on category-B setup causes of thin form (runtime docs, tool visibility, post-write review), test each change against the full set of form measures, audit every defect honestly, and rewrite `SKILL.md` as one coherent instruction set before release. No change to the bank, refs, thresholds, structural gate, YuE2 format, export layouts, optional instrument, constraint 3, phrase-first material, scale mapping, or post-write review separation. The owner approved the v1.0.2 release and tag on 2027-01-02.

## What changed

- **W1 baseline and measures:** froze the category-B defect list and full measure set in `docs/PLAN-v1.0.2.md` (now `docs/archive/PLAN-v1.0.2.md`): first vocal entry, pre-vocal instrument span/notes, instrument note-time share of full score time (plus secondary note-sum share), vocal rest share, explicit breath bars, repeated-section pitch/contour similarity, and runtime-doc/worksheet/review visibility. Recorded v1.0.1 `hijaz_01/02/03` baselines beside 177-reference context (not targets): reference medians first vocal 13.64 s, instrument share 18.9%, vocal rest 36.3%, chorus contour 0.613.
- **W2 minimum-form wording experiment (reverted):** added the philosophy's opening/breath/closing minimum form to runtime docs in listening language and de-emphasized repeated omission wording; two ordinary-agent replays versus `main` control were mixed (run 1 regressed first vocal 6.00 s vs 9.47 s and vocal rest 21.42% vs 25.79%; run 2 improved opening/instrument share/vocal rest but regressed chorus contour 0.385/0.328 vs 1.000/1.000 and wall time 521 s vs 280 s). Exact wording and measures are in the archived plan §4 W2. Per the pass rule the wording was reverted; defect 1 stays open and no minimum-form paragraph was silently re-added in W5.
- **W3 advisory post-write form measures:** `scripts/review.py` adds info-only `form_measures` (`info_only: true`): first vocal time and pre-vocal span/notes, instrument active bars/shares, vocal rest share, explicit `join_breaths` bars, repeated-section return similarity, and static reference context. Timing uses score bars when `--score` is given, otherwise work bars; `join_breath_bars` and `repeated_section_return` are `null`/`not_checked` without `--plan`. No warning code, threshold, exit-code change, `check.py --gate` change, or agent feedback loop; `scripts/test_review.py` adds four score/work variants and no-plan/return tests. On the archived v1.0.1 scores the block reproduces the W1 baseline: first vocal 0.00/8.57/8.57 s, instrument share 5.78/11.77/8.78%, vocal rest 29.79/28.39/22.92%, breath bars 2/0/0, chorus contour 1.000/0.431/0.309.
- **W4 conditional tool follow-up (skipped):** re-read the W2 replay conceptions and traces. Both runs asked only for standard intro/answer/interlude/outro blocks within existing 1–4-bar cards and one block per slot; no hidden/blocked tool need appeared and all calls exited 0. No code changed; record kept in the archived plan and `docs/DECISIONS.md`.
- **W5 coherent runtime docs and full-set replay:** rewrote `SKILL.md` top-to-bottom as one instruction set (154 lines, 24,227 chars, 6 step headings, 8 code blocks; no version history): single instrument-optionality statement (`تركها صحيح`), repeated `تركها صحيح تمامًا`/`اختياري تمامًا` formulas removed, post-write review moved into its own production section, W3 `form_measures` integrated. Aligned `docs/skill/دليل-الكتابة.md`, `docs/skill/بطاقات-البنك.md`, `docs/skill/مرجع-الأدوات.md`, and `docs/ai_agent_workflow.md`; added doc guard `test_v102_single_optionality_and_review_form_measures_docs`.

## W5 replay evidence

- **Settings (3 runs):** isolated workspaces installed with `bash install.sh --project --force` from the W5 tree; OpenCode v2.7.0; `deepseek/deepseek-flash`; agent `build`; `opencode run --auto`; prompt `@.opencode/skills/lahn/ Given the lyrics and the style @hijaz_05ded404.txt Write the abc score.`; input `hijaz_05ded404.txt` (28 lines, 4/4, D Hijaz, same case as baseline); artifacts outside the repo under `/tmp/opencode/v102_w5_run{1,2,3}/`.
- **Contract checks:** all 3 runs exited 0 with 0 failed skill calls and passed `verify_provenance` (`pass: true`, `verified_share: 1.0`), work `check.py --gate` (accepted, 0 blocking errors), `yue2_check` (`ok: true`), and score `check.py --gate` (accepted, 0 blocking errors). Line sources: run 1 28/28 full-bank, run 2 27/28 full-bank + 1 free, run 3 28/28 full-bank. Tool calls/wall times: 15/463 s, 10/308 s, 14/360 s.

| Metric | v1.0.1 baseline (hijaz_01/02/03) | W5 run 1 | W5 run 2 | W5 run 3 | Reference median (context) |
|---|---:|---:|---:|---:|---:|
| `total_duration_s` | 296.84 / 268.57 / 282.86 | 265.71 | 294.00 | 277.14 | 261.36 |
| `first_vocal_s` | 0.00 / 8.57 / 8.57 | 6.43 | 3.00 | 11.43 | 13.64 |
| `instrument_before_vocal` | no / yes / yes | yes | yes | yes | 155/177 yes |
| `pre_vocal_instrument_s` / notes | 0.00/0, 6.25/21, 6.25/21 | 5.18 / 12 | 1.88 / 5 | 7.50 / 14 | — |
| `instrument_note_time_share` | 5.8% / 11.8% / 8.8% | 7.53% | 5.10% | 12.63% | 18.9% |
| `instrument_note_time_share_of_notes` | 7.6% / 14.1% / 10.2% | 8.51% | 5.91% | 15.79% | 23.2% |
| `vocal_rest_share` | 29.8% / 28.4% / 22.9% | 19.09% | 18.75% | 32.67% | 36.3% |
| `join_breath_bars` | 2 / 0 / 0 | 1 | 0 | 0 | n/a |
| chorus `pitch_similarity` / `contour_similarity` | 1.000/1.000, 0.364/0.431, 0.377/0.309 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 0.658 / 0.613 |
| instrument blocks | 5 / 4 / 4 | 5 (intro/answer/interlude/interlude/outro) | 3 (intro/interlude/outro) | 6 (intro/answer/interlude/answer/answer/outro) | n/a |

- **Result:** behavior remained stochastic and mixed; no stable improvement in opening, instrument share, or vocal rest is claimed, and W5 was a docs-coherence cleanup required by the plan, not a music-behavior change. Chorus return measured 1.000 in all three replays; breaths were 1/0/0. `review.py --plan` ran only in run 2 and reported `form_measures` info-only (`timing_source: score`, first vocal 3.0 s, instrument share 0.051, vocal rest share 0.1875, breath bars 0, chorus return 1.0/1.0) with exit 0.

## Defect audit after W5

| # | Defect | Status | What remains open |
|---|---|---|---|
| 1 | Minimum-form rule only in development philosophy, not runtime docs | **unchanged / open** | W2 wording reverted; runtime docs still lack the minimum-form rule. |
| 2 | Repeated omission wording says leaving instrument out is fully valid | **partly improved** | Repetition removed and one neutral optionality statement kept; balanced form-required statement depends on defect 1. |
| 3 | Return encouraged in prose but optional in worksheet/documented only in `motif_returns`; weak return not flagged | **partly improved** | W3 `form_measures` exposes return similarity info-only; prose/worksheet optionality and lack of flagging remain open. |
| 4 | Instrument cards 1–4 bars, one block per insertion slot | **unchanged / open** | Out of scope; W4 skipped on W2 evidence; replays stayed within existing cards/blocks. |
| 5 | Worksheet instrument section only on explicit `--instrument`; tags alone do not prompt it | **unchanged / open** | No tool/visibility change. |
| 6 | Breathing explicit-only; no automatic placement, quota, or gate | **unchanged / open** | Replays used 1/0/0 breath bars; no automatic placement or quota added. |
| 7 | Post-write instrument stats info-only; no form measures cover opening/return; gate hides warnings | **partly improved** | W3 adds info-only `form_measures`; thin scores still pass by design, owner listening remains final. |
| 8 | Pre-tool vision note stays in session; nothing reads or compares it to score | **unchanged / open** | No code reads the note; note kept as agent guidance only. |
| 9 | `SKILL.md` long patch-like paragraphs and repeated/contradictory framing | **solved (coherence cleanup)** | Single optionality statement, review separated into production section, W3 description integrated, doc guard added. |

## Suites and parity

- `python3 -m unittest discover -s tests -p 'test_*.py'` → **72 OK**.
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **185 OK**.
- `python3 -m unittest tests.test_skill_docs -q` → **39 OK**.
- **Plain vs compressed layout parity:** plain project install (`install.sh --project --force`, 382 files) and compressed-only claude package extracted from `lahn.zip` (29 files, 7.5 MB) were compared on shared inputs with `PYTHONDONTWRITEBYTECODE=1 LAHN_BANK_CACHE=0`: `plan_scaffold`, `plan_worksheet`, `plan_assemble`, `plan_compile`, `verify_provenance`, work `check.py --gate`, `yue2_export`, `yue2_check`, score `check.py --gate`, and `review` (including `form_measures`) were all equal (10/10 exit codes, stdout/stderr, output files and SHA-256). Inputs/results under `/tmp/opencode/lahn_v102_parity/`.

## Docs reread

- Reread changed docs top-to-bottom: `SKILL.md`, `docs/skill/دليل-الكتابة.md`, `docs/skill/بطاقات-البنك.md`, `docs/skill/مرجع-الأدوات.md`, `docs/ai_agent_workflow.md`, `CHANGELOG.md`, `README.md`, `docs/README.md`, `docs/data-inventory.md`, `docs/skill-philosophy.md`, `docs/DECISIONS.md`, `docs/ملاحظات-الإصدار-القادم.md`, `docs/archive/PLAN-v1.0.2.md`, `PROGRESS.md`, and this report. No rot, contradiction, or leftover version confusion found; old text was replaced rather than kept beside new text.

## Boundaries preserved

- No bank, refs content, threshold, structural-gate, musical-quality gate, YuE2 format, export-layout, phrase-first material, scale-mapping, post-write review separation, instrument-optionality, constraint-3, quota, fixed-intro, or automatic filling/rewrite change.
- W2 wording was fully reverted; W4 skipped with no code change; no generated replay files or scores are committed.

## Release state

- Version bumped 1.0.1 → 1.0.2 in `SKILL.md` (metadata); version guard updated; `CHANGELOG.md`, `README.md`, `docs/README.md`, `docs/skill-philosophy.md`, `docs/data-inventory.md`, `docs/DECISIONS.md`, `docs/ملاحظات-الإصدار-القادم.md`, and `PROGRESS.md` updated; plan archived at `docs/archive/PLAN-v1.0.2.md`.
- `release/1.0.2` merged fast-forward into `main`, tagged `v1.0.2`, and pushed; `main`, `release/1.0.2`, and tag `v1.0.2` point at the release commit.
