# Progress — v0.18.0 (complete)

- **Last item:** Promoted the kept `study/im-qais-kurd-01` changes into v0.18.0 after the owner's real YuE2 listening and approval: W3 worksheet handover visibility, W4a varied same-track answer options, W6 conditional instrument-distribution paragraph, W7 one-choice example framing. W2/W5 stayed reverted and W8 stayed skipped. Updated release docs, archived the plan at `docs/archive/PLAN-v0.18.0.md`, merged `study/im-qais-kurd-01` into `main` (fast-forward), and switched the working branch to `main`.
- **Next:** v0.19 planning starts from `docs/ملاحظات-الإصدار-القادم.md` after the owner finished the listening questions Q1–Q12. Direction: do not stop; keep v0.18.0; v0.19 tests how the agent forms its own musical vision/decision before tools instead of executing a safe recipe, without turning 15–20 seconds or a chorus position into a rule. Old open questions remain: `usage_log`/`--ledger` worksheet wiring, `copy_guard --fail-on-copy` policy, and `start_midi` reason location.
- **Listening complete (Q1–Q12):** after 3 real YuE2 takes from `w7_run2/score.abc`, the owner heard better vocal entry and much better instrument presence; intro/interlude are short and a chance like instrument before the second chorus remains; all 3 takes move in the same direction. Answers are recorded in `docs/ملاحظات-الإصدار-القادم.md` and `studies/im_qais_kurd_01/listening_questions_after_real_generation.md`.
- **Kept/reverted:** Kept W3, W4a, W6, W7. Reverted W2 and W5; skipped W8. No bank edit, instrument quota, musical-quality gate, accompaniment under vocals, `join_lines` change, or YuE2/export change.
- **Evidence:** `studies/im_qais_kurd_01/handoff.md`, `studies/im_qais_kurd_01/metrics.md`, `studies/im_qais_kurd_01/validation/dsl_hijaz_01/report.md`, `studies/im_qais_kurd_01/validation/export_parity.md`, and `reports/v018_validation.md`.
- **Parity:** 11/11 plain-vs-compressed export checks equal; compressed package ran without plain files or `__pycache__`.
- **Suites:** `scripts` 179 OK (1 skipped, 586.3 s); `tests` 64 OK (101.9 s).
- **Plan:** archived at `docs/archive/PLAN-v0.18.0.md`; next-release notes at `docs/ملاحظات-الإصدار-القادم.md`.
- **Release state:** `main` at the v0.18.0 merge commit; `study/im-qais-kurd-01` at the same commit; version 0.18.0 in `SKILL.md`, `CHANGELOG.md`, `README.md`, and `docs/README.md`.
- **Open question (provider note):** `opencode/deepseek-v4.1-flash-free` hit its usage limit on 2026-12-31, so W3–W9 replays used `deepseek/deepseek-flash`; record the provider if future runs use the free model again.

## Next session agenda (v0.19 planning)

0. **Work on a new study branch from `main` (for example `study/v0.19-vision`), not on `main`; keep `main` clean at v0.18.0.** Create and switch to it before editing any v0.19 plan or experiment.
1. Check `git status`; try pushing `main` and tag `v0.18.0` (previous push timed out; local bundle at `/tmp/opencode/lahn-v0.18.0.bundle`). Confirm worktree clean.
2. Reread `docs/ملاحظات-الإصدار-القادم.md`, `docs/skill-philosophy.md` (§4 especially), and the completed listening answers Q1–Q12.
3. Write the v0.19 plan in the shape of `docs/PLAN.example.md`. First step is a capability self-test, not an agent experiment: write a vision paper for `im_qais_kurd_01` and try to execute it by hand with the current skill/pipeline; record exactly what the pipeline permits and where it blocks (e.g. longer instrumental moment before the second chorus, intro/interlude length).
4. Use that result to pick the smallest next change: either a limited capability change or the free vision-page step for the agent, one cause at a time. Keep no numerical rule (no 15–20 s, no fixed chorus position); test by ear/choices and revert if the paper is ignored or adds no benefit.
5. Keep the other v0.19 candidate notes for later: revisit/replace the W6 distribution paragraph; move word-level musical decisions from hand-counted indices to tool-side counting; allow instrumental use of a chosen vocal phrase if needed. Preserve bank, optional instrument, constraint 3, gate, YuE2 output, and both export layouts.
6. Stop for owner only for a decision or listening verdict; record every experiment and decision in the plan/notes.
