# Study case: `im_qais_kurd_01`

This is the canary case for the `study/im-qais-kurd-01` branch. Its frozen v0.17.0 baseline is archived at:

`studies/v0170_sessions/im_qais_kurd_01/`

The input is `kurd_im_qais_night_wolf.txt` (and `poem.txt`/`lines.json` derived from it). The baseline outputs include `choices.json`, `plan.json`, `plan_002.json`, `score.abc`, `work.abc`, `manifest.json`, `score.sidecar.json`, `worksheet.json`, and `.lahn/tool_trace.*`.

Baseline facts recorded in the report: 26 vocal lines, 95 bars at 86 BPM, 5 instrument blocks, 11 instrument bars (11.6% of bars), 4-bar intro (~11.2 s), 1-bar answer after line 2, two 2-bar interludes, 2-bar outro.

Keep the archive unchanged for comparison. Save fresh baseline and experiment replays under this folder, with the model, prompt, settings, time, and metrics in each run record.

Files:

- `measure_score.py` — read-only measurement script (blocks, bar share, gaps, entry rests, longest instrument-free stretch, tool trace).
- `metrics.md` — baseline and replay measurement tables.
- `baseline_metrics.json` — full metric record for the frozen historic baseline.
- `replay_baseline_v0170/` — W1 fresh baseline replay on unchanged v0.17.0 skill, with `run_record.md` and compact artifacts.
- `experiments/` — experiment replays after W1 (one folder per experiment).
- `validation/` — W9 cross-case `dsl_hijaz_01` baseline/branch artifacts and plain-vs-compressed export parity record.
- `blind_listening/` — anonymized A/B files (`A.mp3`, `B.mp3`), instructions, answer template, and hidden `blind_map.json` for the owner.
- `handoff.md` — W9 summary: kept/reverted changes, evidence, and the owner listening question.
