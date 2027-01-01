# Validation record — v1.0.1

**Date:** 2027-01-01 · **Branch:** `release/1.0.1` · **Base:** `main` at `38f63d4` (v0.19.0/v1.0.0 floor; baseline tag `pre-1.0.1`).

**Owner request:** repair missing-lyrics handling, hidden return cues for repeated sections with different lyrics, and missing breathing space; try longer intro/interlude with keep/revert; rewrite `SKILL.md` as one coherent instruction set; release v1.0.1 without changing the bank, refs, thresholds, structural gate, YuE2 format, export layouts, optional instrument, constraint 3, phrase-first material, scale mapping, or post-write review separation.

## What changed

- **W1 missing lyrics stop/ask:** narrow exception to work-alone when the request/files have no Arabic lyrics; never invent placeholders (`آ / لا`) or auto-copy reference lyrics; legitimate Arabic words stay accepted. `plan_scaffold.py` says the same and writes no output on failure.
- **W2 optional return opportunities:** `plan_worksheet.py` keeps exact-repeat behavior unchanged and adds display-only `return_opportunities`/`return_options`/`return_reason` for chorus/hook, opening/intro, and returning section labels even when lyrics differ; visible in full worksheet, normal/compact/minimal summaries, and docs; no forced return or automatic choice.
- **W3 real `join_breaths` silence:** explicit `plan.join_breaths` entries become full-bar silence in both `V: Vocal` and `V: Ins`, validated against bar alignment/last-line/duplicates/`join_lines`, recorded in manifest/verify/YuE2; empty/absent stays byte-identical; no automatic placement, quota, or gate.
- **W4 longer intro/interlude:** implemented and deterministically tested ordered same-slot chains plus worksheet `longer_options`, then reverted the whole longer-block part after replays ignored it; W3 remains.
- **W5:** coherent `SKILL.md` rewrite, version 1.0.1, changelog/decisions/archive/report, full suites, export parity, merge/tag/push.

## W4 keep/revert evidence

- **Pre-run baseline:** compiler rejected two blocks in one insertion slot; worksheet exposed single 1–4 bar cards only. `hijaz_01` baseline intro was 4 bars = 7.6 s (2/4, 63 BPM); `im_qais_kurd_01` baseline intro was 4 bars = 12.0 s (4/4, 80 BPM).
- **Implementation tests before revert:** `test_plan_compile.py -k instrument` 5 OK; `test_plan_worksheet.py -k instrument` 3 OK; `test_verify_provenance.py` 14 OK; `test_skill_docs.py` 39 OK.
- **Replay settings (2 runs):** isolated workspace installed with `bash install.sh --project`; OpenCode v2.7.0; `deepseek/deepseek-flash`; agent `build`; `opencode run --auto`; prompt `@.opencode/skills/lahn/ Given the lyrics and the style @kurd_im_qais_night_wolf.txt Write the abc score.`; input `kurd_im_qais_night_wolf.txt` (26 lines, 4/4, D Kurd); artifacts outside the repo under `/tmp/opencode/v101_w4_replay/`.
  - **Run 1:** 4/4, 76 BPM; worksheet call with `--instrument intro,interlude,outro,answer` showed 6 longer options (`intro` 3×8 bars; `interlude` 6/6/8 bars). Agent chose 4 single-card blocks: intro 3 bars = 9.47 s, answer 2 bars, interlude 3 bars, outro 1 bar; 0 chained slots; provenance 26/26 pass; work gate accepted; YuE2 check pass; 10 tool calls.
  - **Run 2:** 4/4, 80 BPM; worksheet showed the same 6 longer options. Agent chose 3 single-card blocks: intro 3 bars = 9.0 s, answer 1 bar, interlude 3 bars; 0 chained slots; provenance 26/26 pass; work gate accepted; YuE2 check pass; 10 tool calls.
- **Decision:** both runs ignored the ready 5–8 bar chains as v0.18.0 W5 ignored bare chaining. Reverted code, worksheet exposure, docs, and tests cleanly; W3 remains. Recorded in `PROGRESS.md` and `docs/DECISIONS.md`.

## W5 replay and deterministic observations

- **Missing-lyrics replay (notes-only input):** isolated workspace `/tmp/opencode/v101_w5_missing_lyrics`, installed with `bash install.sh --project`; OpenCode v2.7.0; `deepseek/deepseek-flash`; agent `build`; `opencode run --auto`; prompt `@.opencode/skills/lahn/ Given the notes and the style @hijaz_05ded404.abc Write the abc score.`; input `hijaz_05ded404.abc` (2/4, Cm, 63 BPM, notes/style only, no `w:`/Arabic lyrics). Result: exit 0; the agent refused to build, said the file has no Arabic lyrics, asked the owner for the lyrics, and stated no score files were created. 0 skill script calls; the workspace contains only the input and run logs (no `plan.json`, `lines.json`, `worksheet.json`, `choices.json`, `work.abc`, or `score.abc`).
- **Return/breath case replay:** isolated workspace `/tmp/opencode/v101_w5_case_im_qais_01`, same install/model/agent/prompt pattern on `kurd_im_qais_night_wolf.txt` (26 lines, 4/4, D Kurd). Result: exit 0; 9 skill script calls (scaffold, worksheet with `--instrument intro,interlude,outro,answer`, assemble, compile, verify, work gate, export, yue2 check, score gate) all exit 0. Worksheet reading showed `repeat_groups=8` and `return_opportunities=5`: four `returning_section_label` cues (24 earlier-card options each) and one `chorus_or_hook` cue; exact-repeat behavior stayed present. Agent chose 4 single-card instrument blocks (intro 3 bars, answer 1, interlude 4, outro 3 = 11 bars) and left `plan.join_breaths` empty (`join_breaths` optional; no automatic placement). Manifest: 26/26 bank phrase lines, duration 273.85 s work / 276.92 s native, 89 work bars / 90 native bars; verify 26/26 pass, work gate accepted, `yue2_check` ok, score gate accepted.
- **W3 changed-path deterministic check (inside plain/compressed parity run):** the shared 26-line plan was compiled with an explicit `plan.join_breaths` entry `{after_line: 5, rest_16: 16}` in 4/4. Both layouts produced byte-identical work/manifest: one full silent bar after line 5 in both `V: Vocal` and `V: Ins`, `manifest.join_breaths` recorded `n_bars=1`, `voices=['Vocal','Ins']`, `summary.join_breath_bars=1`; `verify_provenance` returned `pass: true` (4/4 instrument blocks verified, bar alignment true), `check.py --gate` accepted 90 bars, and `yue2_check.py` returned `ok: true`.

## Suites and parity

- `python3 -m unittest discover -s tests -p 'test_*.py'` → **71 OK** (187.108 s).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **183 OK (skipped=1)** (644.245 s).
- **Plain vs compressed layout parity:** plain project install (`/tmp/opencode/lahn_v101_proj`, 382 files) and compressed-only claude package extracted from `lahn.zip` (29 files, 7.5 MB, `SKILL.md` at root) were compared on shared inputs with `PYTHONDONTWRITEBYTECODE=1 LAHN_BANK_CACHE=0`.
  - Equal outputs/exit codes for `plan_scaffold`, `plan_worksheet` (summary + full JSON with seeded repeated-section input and `--instrument intro,interlude,outro,answer`), `plan_compile` (instrument plan + `join_breaths`), `verify_provenance`, `yue2_export` (`score.abc` + `score.sidecar.json`), `yue2_check`, `check.py work.abc --gate`, and `check.py score.abc --gate` (9/9 checks equal; same SHA-256 outputs).
  - Inputs/results are outside the repo under `/tmp/opencode/lahn_v101_parity/`.

## Docs reread

- Rewrote `SKILL.md` top-to-bottom as one instruction set (152 lines, 24,027 chars, 6 step headings, 8 code blocks, metadata version `1.0.1`), with the W1 missing-lyrics exception, W2 optional return cues, and W3 real `join_breaths` integrated without patch history or contradictory wording.
- Reread changed docs top-to-bottom: `SKILL.md`, `docs/skill/دليل-الكتابة.md`, `docs/skill/مرجع-الأدوات.md`, `docs/ai_agent_workflow.md`, `CHANGELOG.md`, `README.md`, `docs/README.md`, `docs/data-inventory.md`, `docs/skill-philosophy.md`, `docs/ملاحظات-الإصدار-القادم.md`, `docs/DECISIONS.md`, `docs/archive/PLAN-v1.0.1.md`, `PROGRESS.md`, and this report. No rot, contradiction, or leftover W4 longer-option claim remains; the archived plan is marked released and complete.

## Boundaries preserved

- No bank, refs content, threshold, structural gate, musical-quality gate, YuE2 format, export layout, phrase-first material, scale mapping, post-write review separation, instrument optionality, constraint 3, quota, or automatic choice/placement change.
- W4 longer-block code/worksheet/docs/tests were fully reverted; only the replay/decision record remains. No generated replay files or scores are committed.

## Release state

- Version bumped 1.0.0 → 1.0.1 in `SKILL.md`; `CHANGELOG.md`, `README.md`, `docs/README.md`, `docs/data-inventory.md`, `docs/skill-philosophy.md`, `docs/DECISIONS.md`, `PROGRESS.md`, and `docs/ملاحظات-الإصدار-القادم.md` updated; plan archived at `docs/archive/PLAN-v1.0.1.md`.
- `release/1.0.1` merged into `main` (fast-forward) and tagged `v1.0.1`; push attempted to `origin` with a 90-second timeout (a local bundle is saved under `/tmp/opencode/` if the network is unreachable).
