# Findings to return — single-session investigation (v0.11.0)

Write all reports in this folder. This package covers one session only; do not assume or refer to any other session.

Required files:
- `QA1_questions.md` — answers to Q1–Q8 with artifact facts, session seq/quote, observation vs inference, root cause where relevant.
- `answers.json` — machine-readable answers for Q1–Q8 in the schema of `analysis/questions_group.md`.
- `QA2_workflow_cost.md` — S0–S8 vs expected, gates, repeats, custom scripts, relevant cost facts.
- `QA3_crosscheck_open_questions.md` — cross-check of numbers/quotes, top 5 quotes, what the session cannot establish.
- `final_report.md` — ≤200 lines: session identity, workflow/cost, Q1–Q8 answers with evidence, top deviations/facts, limits.
- `open_questions.md` — what this session alone cannot answer.

Rules: every claim cites `seq` + literal quote ≤300 chars or an artifact/code number; mark observation vs inference; use `analysis/slice.py` on hot turns only (≤~1,500 chars reasoning per message); never dump the raw session/timeline; do not edit inputs or `skill_snapshot/`; no code or skill changes.
