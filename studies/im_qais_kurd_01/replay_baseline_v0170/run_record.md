# Fresh v0.17.0 baseline replay — `im_qais_kurd_01`

**Date:** 2026-12-31
**Purpose:** W1 baseline replay on unchanged v0.17.0 skill before any experiment.

## Settings

- **Model:** `opencode/deepseek-v4.1-flash-free`
- **Agent:** `build`
- **Variant:** default (no variant flag; the archived sessions' exact variant/settings were not stored)
- **Harness:** OpenCode `v2.7.0` CLI, `opencode run --auto` (auto-approve tool permissions)
- **Workspace:** isolated temporary folder `/tmp/opencode/im_qais_kurd_01_baseline_v0170`
- **Skill:** installed from the study branch with `bash install.sh --project <workspace>`; runtime files identical to `main` at `f8f9805` (no skill/code changes in the study branch)
- **Input:** `kurd_im_qais_night_wolf.txt` (copied from the frozen session archive)
- **Prompt:** `@.opencode/skills/lahn/ Given the lyrics and the style @kurd_im_qais_night_wolf.txt Write the abc score.`
- **Command:** `opencode run --model opencode/deepseek-v4.1-flash-free --agent build --auto --title im_qais_kurd_01_baseline_v0170 '<prompt>'`
- **Run time:** about 5.5 min wall time; tool trace span 319.4 s, total skill-tool time 78.40 s, 11 calls, 0 failed, 0 probes
- **Difference from the historic run:** the archive does not contain the original prompt, model variant, or exact wall time; v0.17.0 sessions were DeepSeek/OpenCode sessions per the report. This replay used the standard workflow prompt above. (The fresh workspace also had empty redirect files `run_err.txt`/`run_output.txt` while the run started; the agent read the empty `run_err.txt` once. This did not change the skill or input. Future runs redirect logs outside the workspace.)
- **Warnings/errors:** none from the skill; final agent message reports gates accepted and no manual provenance.

## Output and checks

- `verify_provenance.py --work work.abc --plan plan_002.json --brief --compact` → `pass: true`, 26/26 lines, 3/3 instrument blocks, 0 issues, `manual_provenance_unverified: false`
- `check.py work.abc --gate --compact` → `accepted`, exit 0, 76 bars, 240.0 s
- `yue2_check.py score.abc --compact` → `ok: true`, 77 measures, 243.16 s
- `check.py score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd` → `accepted`, exit 0, 77 bars, 243.16 s

## Result compared with the frozen historic baseline

| Measure | Frozen historic baseline | Fresh baseline replay |
|---|---:|---:|
| BPM | 86 | 76 |
| Total bars (work score) | 95 | 76 |
| Nominal duration | 265.12 s | 240.00 s |
| Instrument blocks | 5 | 3 |
| Instrument bars / share | 11 / 95 = 11.58% | 8 / 76 = 10.53% |
| Block lengths (bars) | `[4, 1, 2, 2, 2]` | `[4, 1, 3]` |
| Intro | 4 bars = 11.16 s | 4 bars = 12.63 s |
| Answer | 1 bar = 2.79 s after line 2 | 1 bar = 3.16 s after line 10 |
| Interludes | 2 bars after line 10; 2 bars after line 20 | 3 bars after line 20 only |
| Outro | 2 bars after line 26 | none |
| Longest instrument-free stretch | 32 bars = 89.3 s | 28 bars = 88.42 s |
| Transition gaps `gap_16` | `[0, 0, 4, 14]` | `[0, 2, 0]` |
| Vocal `entry_rest_16` after blocks | `[0, 0, 0, 0]` | `[0, 0, 0]` |
| Tool calls / tool time | 19 / 71.03 s | 11 / 78.40 s |

**Interpretation:** the two failures persist in the fresh baseline: all post-block vocal entries are on the downbeat (`entry_rest_16=0`), the shortest block is a 1-bar answer (3.16 s), no block exceeds 4 bars, instrument share is 10.5% of bars, and the longest instrument-free stretch is 28 bars (88.4 s). The run-to-run musical choices vary (BPM, answer placement, block count), so later experiments compare the targeted measures and repeat borderline runs rather than treating one score as identical.
