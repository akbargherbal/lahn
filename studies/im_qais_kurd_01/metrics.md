# Study measurements — `im_qais_kurd_01`

Read-only measurement script: `measure_score.py` (run with `--json` for the full record). It reads `work.abc` (or `score.abc`), `manifest.json`, `plan_002.json`, and `.lahn/tool_trace.jsonl`; it never edits a session.

```bash
python3 studies/im_qais_kurd_01/measure_score.py DIR
```

Definitions used for every run:

- `total_bars`, `bpm`, `duration_s`: from the compiled work score and its bar length.
- `instrument_bars`, `instrument_bar_share`: bars containing at least one sounding instrument note divided by all bars. This is the report's bar-share measure (not exact audible seconds because notes rest inside active bars).
- `instrument_blocks`: blocks from `manifest.json` (role, placement, card, bar count), cross-checked against contiguous active instrument bars in the ABC.
- `block_durations_s`: block bars × seconds per bar.
- `gap_16`: from the end of the last sounding instrument note in a block to the first vocal note after it, in 1/16 units at the score's `L:`. `0` means the voice enters on the same instant the last instrument note ends.
- `entry_rest_16`: planned vocal entry rest (`transforms.entry_rest.value`) for the vocal line after the block, from `manifest.json`.
- `longest_vocal_only`: longest run of bars with no active instrument note, in bars and seconds.
- `tool_trace`: count, failures, and sum of skill-tool durations from `.lahn/tool_trace.jsonl` (not agent wall time; the historic session's trace spans a long pause between export and review).

## Frozen v0.17.0 baseline — `studies/v0170_sessions/im_qais_kurd_01/`

Measured on 2026-12-31 from the archived session; full JSON in `baseline_metrics.json`.

| Measure | Baseline value |
|---|---|
| Input / case | `kurd_im_qais_night_wolf.txt` |
| Vocal lines | 26 |
| Meter / BPM | 4/4 / 86 |
| Total bars / nominal duration | 95 bars / 265.12 s |
| Instrument blocks | 5 |
| Instrument bars / share | 11 / 95 bars = **11.58%** |
| Block lengths (bars) | `[4, 1, 2, 2, 2]` |
| Block durations (s) | `[11.16, 2.79, 5.58, 5.58, 5.58]` |
| Intro | 4 bars = **11.16 s** (before line 1; bar range 1–4) |
| Answer | 1 bar = **2.79 s** after line 2 (bar 11) |
| Interludes | 2 bars = 5.58 s after line 10 (bars 38–39); 2 bars = 5.58 s after line 20 (bars 72–73) |
| Outro | 2 bars = 5.58 s after line 26 (bars 94–95) |
| Transitions to singing | 4 (intro, answer, 2 interludes) |
| Zero `gap_16` transitions | 2 of 4 (intro and answer); interludes have `gap_16` 4 and 14 from trailing rest inside the instrument card |
| Vocal `entry_rest_16` after blocks | `[0, 0, 0, 0]` — all four lines enter on the downbeat |
| Longest instrument-free stretch | **32 bars = 89.3 s** (bars 40–71) |
| All instrument-free runs (bars) | 6 (bars 5–10), 26 (12–37), 32 (40–71), 20 (74–93) |
| Tool trace | 19 calls, 0 failed, 71.03 s total skill-tool time; `plan_worksheet.py` 62.69 s of that |

The measurements reproduce the report's baseline: 5 blocks, 11 instrument bars of 95 (11.6%), 4-bar intro (11.16 s), 1-bar answer after line 2 (2.79 s), 32-bar longest instrument-free stretch (89.3 s), and all four post-block vocal entries at `entry_rest_16 = 0`.

## Fresh unchanged v0.17.0 baseline replay — `studies/im_qais_kurd_01/replay_baseline_v0170/`

Full settings and transcript summary in `replay_baseline_v0170/run_record.md`; full metrics in `replay_baseline_v0170/metrics.json`.

| Measure | Fresh baseline replay |
|---|---|
| Model / prompt | `opencode/deepseek-v4.1-flash-free`, standard workflow prompt, unchanged v0.17.0 skill |
| Total bars / BPM / duration | 76 bars / 76 BPM / 240.00 s |
| Instrument blocks | 3 |
| Instrument bars / share | 8 / 76 = **10.53%** |
| Block lengths (bars) | `[4, 1, 3]` |
| Block durations (s) | `[12.63, 3.16, 9.47]` |
| Intro | 4 bars = **12.63 s** |
| Answer | 1 bar = **3.16 s** after line 10 |
| Interlude | 3 bars = 9.47 s after line 20; no outro |
| Transitions / zero `gap_16` | 3 / 2; gaps `[0, 2, 0]` |
| Vocal `entry_rest_16` after blocks | `[0, 0, 0]` |
| Longest instrument-free stretch | **28 bars = 88.42 s** (bars 5–32) |
| Tool trace | 11 calls, 0 failed, 78.40 s total skill-tool time; tool span 319.4 s |

**Variation to keep in mind:** the fresh replay keeps both target defects (all post-block vocal entries `entry_rest_16=0`; 10.5% instrument share, 1-bar answer, 3-bar maximum block, 88.4 s vocal-only stretch) but makes different musical choices from the historic run (76 vs 86 BPM, 3 vs 5 blocks, answer after line 10 vs line 2). Experiments compare the same measures and repeat borderline runs rather than assuming a reproducible score.

## W3 handover visibility — `studies/im_qais_kurd_01/experiments/w3_run1/` and `w3_run2/`

Settings and model-provider note are in `experiments/w3_handover.md`; full metrics are `w3_run1/metrics.json` and `w3_run2/metrics.json`.

| Measure | `main` control (DeepSeek provider) | W3 run 1 | W3 run 2 |
|---|---:|---:|---:|
| Total bars / BPM / duration | 93 bars / 80 BPM / 279.00 s | 91 bars / 80 BPM / 273.00 s | 84 bars / 80 BPM / 252.00 s |
| Instrument blocks | 3 | 5 | 5 |
| Instrument bars / share | 11 / 93 = 11.83% | 13 / 91 = **14.29%** | 11 / 84 = **13.10%** |
| Block lengths (bars) | `[4, 4, 3]` | `[3, 1, 4, 1, 4]` | `[4, 2, 1, 1, 3]` |
| Transitions / zero `gap_16` | 2 / **2** | 4 / **0** | 4 / **0** |
| `gap_16` after blocks | `[0, 0]` | `[2, 2, 2, 4]` | `[2, 2, 2, 2]` |
| Vocal `entry_rest_16` after blocks | `[0, 0]` | `[2, 0, 0, 4]` | `[2, 0, 0, 0]` |
| Intro | 4 bars = 12.00 s | 3 bars = 9.00 s | 4 bars = 12.00 s |
| Longest instrument-free stretch | **44 bars = 132.00 s** | **32 bars = 96.00 s** | **43 bars = 129.00 s** |
| Tool trace | 17 calls, 1 failed, 1 probe, 80.37 s | 21 calls, 0 failed, 61.21 s | 13 calls, 0 failed, 66.17 s |

The paired `main` control on the same DeepSeek provider still cuts both transitions (`gap_16=[0,0]`, `entry_rest_16=[0,0]`). Both W3 repeats kept all transitions non-cut (0 of 4 zero-gap) using both available paths: a trailing rest inside the chosen instrument card, or `entry_rest_16` on the next sung line. Density and variety remain for W4–W7: longest vocal-only stretch did not improve in these two runs.

## W4 answer options — `studies/im_qais_kurd_01/experiments/w4_run1/` and `w4_run2/`

Settings and change details are in `experiments/w4_answers.md`; full metrics are in each run's `metrics.json`.

| Measure | W4 run 1 | W4 run 2 |
|---|---:|---:|
| Total bars / BPM / duration | 82 bars / 80 BPM / 246.00 s | 87 bars / 80 BPM / 261.00 s |
| Instrument blocks | 3 | 4 |
| Instrument bars / share | 10 / 82 = **12.20%** | 9 / 87 = **10.34%** |
| Block lengths (bars) | `[3, 4, 3]` | `[3, 2, 2, 2]` |
| Transitions / zero `gap_16` | 2 / **0** | 3 / **0** |
| `gap_16` after blocks | `[4, 2]` | `[6, 4, 6]` |
| Answer blocks | 1 block, **4 bars**, after line 6 | 2 blocks, **2 bars** after line 2 and **2 bars** after line 10 |
| Longest instrument-free stretch | **56 bars = 168.00 s** | **49 bars = 147.00 s** |
| Tool trace | 23 calls, 0 failed, 45.56 s | 11 calls, 0 failed, 55.21 s |

Both repeats chose longer answers than the 1-bar answers in W1–W3; run 2 directly chose a 2-bar alternate from `answer_options` instead of the primary 1-bar card. Sparse distribution remains for W5–W6.

## W5 chained blocks — reverted (`studies/im_qais_kurd_01/experiments/w5_run1/`, `w5_run2/`)

Settings and change details are in `experiments/w5_chain.md`; full metrics are in each run's `metrics.json`.

| Measure | W5 run 1 | W5 run 2 |
|---|---:|---:|
| Total bars / BPM / duration | 87 bars / 76 BPM / 274.74 s | 93 bars / 84 BPM / 265.71 s |
| Instrument blocks | 4 | 6 |
| Instrument bars / share | 8 / 87 = **9.20%** | 13 / 93 = **13.98%** |
| Block lengths (bars) | `[2, 2, 2, 2]` | `[3, 1, 2, 2, 1, 4]` |
| Chained blocks in same slot | **0** | **0** |
| Transitions / zero `gap_16` | 3 / 1 | 5 / 1 |
| `gap_16` after blocks | `[13, 2, 0]` | `[0, 4, 8, 14, 6]` |
| Intro | 2 bars = 6.32 s | 3 bars = 8.57 s |
| Longest instrument-free stretch | **48 bars = 151.58 s** | **33 bars = 94.29 s** |
| Tool trace | 15 calls, 0 failed, 60.55 s | 10 calls, 0 failed, 50.22 s |

Neither repeat used a chained slot despite the updated skill text; the capability and doc sentence were reverted.

## W6 distribution guidance — `studies/im_qais_kurd_01/experiments/w6_run1/` and `w6_run2/`

Settings and wording are in `experiments/w6_distribution.md`; full metrics are in each run's `metrics.json`.

| Measure | W6 run 1 | W6 run 2 |
|---|---:|---:|
| Total bars / BPM / duration | 88 bars / 74 BPM / 285.41 s | 91 bars / 80 BPM / 273.00 s |
| Instrument blocks | 6 | 6 |
| Instrument bars / share | 13 / 88 = **14.77%** | 19 / 91 = **20.88%** |
| Block lengths (bars) | `[3, 2, 3, 1, 1, 3]` | `[3, 2, 3, 4, 4, 3]` |
| Transitions / zero `gap_16` | 5 / 1 | 5 / **0** |
| `gap_16` after blocks | `[12, 14, 0, 6, 6]` | `[4, 2, 4, 12, 4]` |
| Intro | 3 bars = 9.73 s | 3 bars = 9.00 s |
| Longest instrument-free stretch | **28 bars = 90.81 s** | **24 bars = 72.00 s** |
| Tool trace | 9 calls, 0 failed, 46.48 s | 29 calls, 1 failed, 118.28 s |

Both repeats spread the instrument across the song with varied lengths/positions (6 blocks each); longest vocal-only stretch improved to 28 and 24 bars, and run 2 reached 20.88% instrument share with zero cut transitions. Run 2 added a manual provenance note (`manual_provenance_unverified: true`), not a gate failure.

## W7 clearer example label — kept label only (`studies/im_qais_kurd_01/experiments/w7_run1/`, `w7_run2/`)

Details are in `experiments/w7_example.md`; full metrics are in each run's `metrics.json`.

| Measure | W7 run 1 | W7 run 2 |
|---|---:|---:|
| Total bars / BPM / duration | 69 bars / 70 BPM / 236.57 s | 79 bars / 72 BPM / 263.33 s |
| Instrument blocks | 6 | 5 |
| Instrument bars / share | 13 / 69 = **18.84%** | 15 / 79 = **18.99%** |
| Block lengths (bars) | `[2, 1, 2, 2, 4, 2]` | `[4, 2, 4, 2, 3]` |
| Transitions / zero `gap_16` | 5 / **0** | 4 / **0** |
| `gap_16` after blocks | `[9, 2, 4, 4, 10]` | `[4, 6, 4, 6]` |
| Intro | 2 bars = 6.86 s | 4 bars = 13.33 s |
| Longest instrument-free stretch | **16 bars = 54.86 s** | **27 bars = 90.00 s** |
| Tool trace | 17 calls, 0 failed, 19.53 s | 17 calls, 2 failed, 16.79 s |

Both repeats kept varied block counts/lengths/positions and did not copy the example's four-block recipe; instrument share stayed near W6 (18.8–19.0%), zero cut transitions in both, and provenance/gate/YuE2 passed. Only the clearer label was kept; no contrast example was added.

## W9 cross-case — `dsl_hijaz_01` (`studies/im_qais_kurd_01/validation/dsl_hijaz_01/`)

Detailed report and checks: `validation/dsl_hijaz_01/report.md`; full metrics: `baseline_metrics.json` and `branch_metrics.json`.

| Measure | v0.17.0 baseline | Study branch |
|---|---:|---:|
| Total bars / BPM / duration | 86 bars / 76 BPM / 271.58 s | 92 bars / 72 BPM / 306.67 s |
| Instrument blocks | 4 | 6 |
| Instrument bars / share | 10 / 86 = **11.63%** | 17 / 92 = **18.48%** |
| Block lengths (bars) | `[4, 1, 3, 2]` | `[4, 1, 4, 3, 2, 3]` |
| Transitions / zero `gap_16` | 3 / **3** | 5 / **1** |
| `gap_16` after blocks | `[0, 0, 0]` | `[6, 3, 8, 0, 2]` |
| Intro | 4 bars = 12.63 s | 4 bars = 13.33 s |
| Longest instrument-free stretch | **34 bars = 107.37 s** | **30 bars = 100.00 s** |
| Tool trace | 16 calls, 0 failed, 95.65 s | 15 calls, 0 failed, 19.18 s |

The kept branch behavior transferred to a second poem/maqam: more and longer blocks spread across the song, fewer cut transitions, shorter longest vocal-only stretch, cheaper tool use; provenance 28/28, gates, and YuE2 all passed. One answer after line 16 still has `gap_16=0`, and `entry_rest_16` was not used (handover came from trailing rests in chosen cards).
