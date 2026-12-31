# Progress — study/im-qais-kurd-01

- **Last item:** Owner responded to the W9 blind pair (2026-12-31): they identified `B` as the old v0.17.0 baseline **before opening `blind_map.json`**, from the distinctive intro and abrupt singer entry. The synth A/B pair was not blind for the canary and is not used as the promotion judgment. Recorded in `studies/im_qais_kurd_01/handoff.md`, `blind_listening/README.md`, and the plan W9 result.
- **Next (owner decision):** Owner has already generated **3 real YuE2 takes** externally from `studies/im_qais_kurd_01/experiments/w7_run2/score.abc` (tracks `case_study_post_1070_kurd_imru_al_qais_01_*`); this VM has no NVIDIA GPU (CPU-only PyTorch), the YuE2 pipeline at `/home/akbar/Jupyter_Notebooks/OpenCode/arabmaqamrock` requires CUDA. Next session the owner listens to the 3 takes and answers the agenda questions in `studies/im_qais_kurd_01/listening_questions_after_real_generation.md`. No merge or release until the owner gives that verdict and decides whether to promote W3/W4/W6/W7 into a future release plan (or hold/stop).
- **Kept:** W3 (worksheet handover fields + one note), W4 (`answer_options`), W6 (one conditional distribution paragraph), W7 (clearer example label). **Reverted/skipped:** W2 (wording alone failed), W5 (chained blocks unused), W8 (review already has advisory instrument stats; measurement stays in study folder).
- **Evidence:** W9 cross-case `dsl_hijaz_01` vs frozen v0.17.0 baseline: 4→6 blocks, instrument share 11.63%→**18.48%**, block lengths `[4,1,3,2]`→`[4,1,4,3,2,3]`, zero-gap transitions 3/3→**1/5**, longest vocal-only 34→**30 bars** (107.37→100.00 s), 16→15 calls; provenance 28/28, gate and YuE2 native passed. Details: `studies/im_qais_kurd_01/validation/dsl_hijaz_01/report.md` and `studies/im_qais_kurd_01/handoff.md`.
- **Parity:** 11/11 plain-vs-compressed export checks equal; extracted compressed package ran without plain files or `__pycache__`. Detail: `studies/im_qais_kurd_01/validation/export_parity.md`.
- **Suites:** `tests` 64 OK (42.3 s); `scripts` 179 OK (167.1 s); `test_skill_docs.py` 31 OK (1.2 s), on the final kept skill/docs/code state.
- **Plan:** `docs/PLAN-study-im-qais-kurd-01.md`. `main` stays at `f8f9805`; branch `study/im-qais-kurd-01` only.
- **Open question:** provider note — `opencode/deepseek-v4.1-flash-free` hit its usage limit on 2026-12-31, so W3–W9 replays used `deepseek/deepseek-flash`; record the provider if future runs use the free model again.

## Next session agenda (2026-12-31)

Full questions with timestamps: `studies/im_qais_kurd_01/listening_questions_after_real_generation.md`.

1. Owner listens to the 3 real YuE2 takes generated from `w7_run2/score.abc`; judge against what was heard before, not one take against another (all three use the same score; differences are generation randomness).
2. Answer the listening questions in four groups:
   - **Cut entry (W3):** at ~0:13, ~0:37–0:44, ~1:43–1:57, ~2:37–2:44 — is each vocal entry after instrument prepared, or sudden? Expected from the score: 0 cut entries of 4.
   - **Instrument presence and layout (W4/W6):** are all 5 blocks audible (intro 0:00–0:13, answer 0:37–0:43, interlude 1:43–1:57, answer 2:37–2:43, outro 4:13–4:23)? Is the intro/interlude length right? The second half 2:43–4:13 has no instrument for ~90 s (27 bars) — does it feel sparse/recitation-like, or did recitation feeling go away anyway? Is missing accompaniment under vocals the remaining cause?
   - **Variety (W7):** do the 5 differently placed blocks `[4,2,4,2,3]` feel varied, or still like one repeated template?
   - **Verdict:** are the two original problems (cut entry; sparse instrument/recitation feel) gone, reduced, or unchanged? Is the verdict the same on all 3 takes? Promote kept changes (W3/W4/W6/W7) to a future release plan, adjust first, or stop — and if useful, whether constraint 3 (accompaniment under vocals) should be opened separately?
3. Record the verdict in the plan W9 result, `PROGRESS.md`, and `handoff.md`; if the owner promotes, write a aligned future release plan in the shape of `docs/PLAN.example.md` without merging to `main` or releasing until owner approval.
