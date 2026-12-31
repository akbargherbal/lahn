# Progress — v0.18.0 (complete)

- **Last item:** Promoted the kept `study/im-qais-kurd-01` changes into v0.18.0 after the owner's real YuE2 listening and approval: W3 worksheet handover visibility, W4a varied same-track answer options, W6 conditional instrument-distribution paragraph, W7 one-choice example framing. W2/W5 stayed reverted and W8 stayed skipped. Updated release docs, archived the plan at `docs/archive/PLAN-v0.18.0.md`, merged `study/im-qais-kurd-01` into `main` (fast-forward), and switched the working branch to `main`.
- **Next:** v0.19 planning starts from `docs/ملاحظات-الإصدار-القادم.md`; finish the owner listening questions Q2–Q12 in `studies/im_qais_kurd_01/listening_questions_after_real_generation.md`, one at a time, before settling the next plan. Old open questions remain: `usage_log`/`--ledger` worksheet wiring, `copy_guard --fail-on-copy` policy, and `start_midi` reason location.
- **Listening so far:** Q1 answered after hearing 3 real YuE2 takes from `w7_run2/score.abc`: vocal entry after the intro improved and is not sudden, but the intro is short (13.33 s; owner mentioned ~20 s as a want, not a rule). Q2–Q12 are still open.
- **Kept/reverted:** Kept W3, W4a, W6, W7. Reverted W2 and W5; skipped W8. No bank edit, instrument quota, musical-quality gate, accompaniment under vocals, `join_lines` change, or YuE2/export change.
- **Evidence:** `studies/im_qais_kurd_01/handoff.md`, `studies/im_qais_kurd_01/metrics.md`, `studies/im_qais_kurd_01/validation/dsl_hijaz_01/report.md`, `studies/im_qais_kurd_01/validation/export_parity.md`, and `reports/v018_validation.md`.
- **Parity:** 11/11 plain-vs-compressed export checks equal; compressed package ran without plain files or `__pycache__`.
- **Suites:** `scripts` 179 OK (1 skipped, 586.3 s); `tests` 64 OK (101.9 s).
- **Plan:** archived at `docs/archive/PLAN-v0.18.0.md`; next-release notes at `docs/ملاحظات-الإصدار-القادم.md`.
- **Release state:** `main` at the v0.18.0 merge commit; `study/im-qais-kurd-01` at the same commit; version 0.18.0 in `SKILL.md`, `CHANGELOG.md`, `README.md`, and `docs/README.md`.
- **Open question (provider note):** `opencode/deepseek-v4.1-flash-free` hit its usage limit on 2026-12-31, so W3–W9 replays used `deepseek/deepseek-flash`; record the provider if future runs use the free model again.
