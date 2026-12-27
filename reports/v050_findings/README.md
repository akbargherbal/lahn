# Findings to return

Write one report per sub-agent plus the merged outputs here:

- `SA1_current_vs_expected.md` — stage map S0–S8, order/gates, H7 design order, initial trace for H1/H5/H6 awareness.
- `SA2_plan_workshop.md` — custom scripts, plan versions 001→006, BPM 108→45, rhythm-card and entry-rest edits, H3/H4/H9.
- `SA3_gates_and_decisions.md` — gates/checks/warnings, H3/H8/H2/H7 reasoning, copy_guard/ledger, final delivery accuracy.
- `SA4_cost_context_time.md` — context growth, time split, failures/repeats, cost drivers, budget comparison.
- `final_report.md` — merged report (≤200 lines) with a verdict table for H3, H4, H8, H9 and trace parts of H1, H2, H5, H6, H7.
- `deviations.json` — list of `{id, stage, expected, actual, msg_seqs, cost, cause, proposed_edit, confidence}`.
- `open_questions.md` — what the session alone cannot answer.

Rules: every claim has `seq` + short quote/number; mark observation vs inference; never dump the raw session or whole `events.jsonl` into context; use `analysis/slice.py` for bounded excerpts; do not edit inputs or skill snapshot.
