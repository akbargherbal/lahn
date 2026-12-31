# W9 cross-case — `dsl_hijaz_01` (frozen v0.17.0 baseline vs study branch)

**Case:** `studies/v0170_sessions/dsl_hijaz_01/` (input `hijaz_05ded404.txt`, 28 vocal lines, Maqam Hijaz, 4/4).
**Branch run:** `branch/` (settings identical to W3–W7: `deepseek/deepseek-flash`, agent `build`, OpenCode v2.7.0, `opencode run --auto`, isolated workspace installed with `bash install.sh --project`, standard prompt `@.opencode/skills/lahn/ Given the lyrics and the style @hijaz_05ded404.txt Write the abc score.`).
**Decision context:** frozen baseline is the archived v0.17.0 session; the branch run includes all kept changes (W3 worksheet handover fields + one handover note, W4 `answer_options`, W6 distribution guidance, W7 clearer example label).

| Measure | v0.17.0 baseline | Study branch |
|---|---:|---:|
| BPM / work bars / duration | 76 / 86 / 271.58 s | 72 / 92 / 306.67 s |
| Instrument blocks | 4 | 6 |
| Instrument bars / share | 10 / 86 = **11.63%** | 17 / 92 = **18.48%** |
| Block lengths (bars) | `[4, 1, 3, 2]` | `[4, 1, 4, 3, 2, 3]` |
| Placements | intro; answer after line 12; interlude after 16; outro after 28 | intro; answer after 2; interlude after 12; answers after 16 and 22; outro after 28 |
| Intro | 4 bars = 12.63 s | 4 bars = 13.33 s |
| Transitions to singing / zero `gap_16` | 3 / **3** | 5 / **1** |
| `gap_16` after blocks | `[0, 0, 0]` | `[6, 3, 8, 0, 2]` |
| Vocal `entry_rest_16` after blocks | all 0 | all 0 |
| Longest instrument-free stretch | **34 bars = 107.37 s** | **30 bars = 100.00 s** |
| Tool trace | 16 calls, 0 failed, 95.65 s | 15 calls, 0 failed, 19.18 s, 2 probes |

**Checks on the branch run:** provenance `pass: true` (28/28 lines, 0 issues, `manual_provenance_unverified: false`, 6 blocks/17 bars), `check.py --gate` accepted on `work.abc`, `yue2_check.py` ok with 0 errors/0 warnings, native `check.py --gate --sidecar score.sidecar.json --maqam Hijaz` accepted.

**What improved:** blocks 4→6, instrument share 11.63%→18.48%, varied lengths `[4,1,4,3,2,3]`, placements spread through the song instead of one answer/interlude, cut transitions 3/3→1/5, longest vocal-only 34→30 bars, and the run was cheaper in tool time. **What stayed the same or opened a question:** the single remaining zero-gap transition is the 3-bar answer after line 16; `entry_rest_16` was not used in this case (the handovers came from trailing rests inside the chosen cards, as in the canary); no instrumental block was added under vocals; no quota or gate was added.

**Limits:** one baseline and one branch run on one more case with a stochastic agent and a different provider/model than the frozen sessions; it shows the kept behavior transfers to another poem/maqam, not that every case will behave the same.
