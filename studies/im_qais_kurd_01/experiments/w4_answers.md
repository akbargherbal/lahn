# W4 — varied answer lengths in the worksheet (W4a kept; W4b not needed)

**Hypothesis:** the worksheet exposed only one shortest same-track answer per phrase option (`eligible[0]`, fewest bars first), so a longer answer was hard to discover even when the track had one. Showing distinct-length alternatives next to the same option should let the agent choose a longer answer without changing compilation or adding a gate.

**Smallest change (display only):**

- `scripts/plan_worksheet.py` now builds an `answer_options` list beside the existing `answer` field: up to three same-track, same-meter answer cards with distinct bar lengths (shortest, lower-middle, longest where lengths differ), each with its own ready `instrument_block`, natural start, trailing rest and facts. `answer` stays the existing shortest pick (W4a); no compiler or provenance change.
- Phrases keep deterministic ordering; reuse options update every answer option's `after_line`/`instrument_block` placement. Wrong track or wrong meter still gives no answer.
- Compact summary shows `ans_opts` with additional lengths and ready blocks in normal mode, and compact `bars:id:nat:tr` entries in the capped fallback (full worksheet has the complete fields and blocks). No bank edit, no quota, no new rule.
- The redundant answer option IDs are not added to the JSON schema beyond the new `answer_options` / `answer_options_rule` keys.

## Settings

Same as W3: `deepseek/deepseek-flash`, agent `build`, OpenCode `v2.7.0`, `opencode run --auto`, isolated workspace installed with `bash install.sh --project`, input `kurd_im_qais_night_wolf.txt`, standard prompt `@.opencode/skills/lahn/ Given the lyrics and the style @kurd_im_qais_night_wolf.txt Write the abc score.` The free OpenCode provider was still rate-limited, so the paired W3 provider is used.

## Results

| Measure | W1 baseline (free) | W3 run 1 | W3 run 2 | W4 run 1 | W4 run 2 |
|---|---:|---:|---:|---:|---:|
| BPM / work bars / duration | 76 / 76 / 240 s | 80 / 91 / 273 s | 80 / 84 / 252 s | 80 / 82 / 246 s | 80 / 87 / 261 s |
| Instrument blocks / bars / share | 3 / 8 / 10.53% | 5 / 13 / 14.29% | 5 / 11 / 13.10% | 3 / 10 / 12.20% | 4 / 9 / 10.34% |
| Block lengths (bars) | `[4,1,3]` | `[3,1,4,1,4]` | `[4,2,1,1,3]` | `[3,4,3]` | `[3,2,2,2]` |
| Answer blocks (bars, placement) | 1 bar after line 10 | 1 bar after line 2; 1 bar after line 20 | 2 bars after line 2; 1 bar after line 4; 1 bar after line 10 | **4 bars** after line 6 | **2 bars** after line 2; **2 bars** after line 10 |
| Zero-gap transitions | 2/3 | 0/4 | 0/4 | 0/2 | 0/3 |
| `gap_16` after blocks | `[0,2,0]` | `[2,2,2,4]` | `[2,2,2,2]` | `[4,2]` | `[6,4,6]` |
| Longest vocal-only stretch | 28 bars / 88.4 s | 32 / 96 s | 43 / 129 s | **56 bars / 168 s** | 49 bars / 147 s |
| Tool calls / tool time | 11 / 78.40 s | 21 / 61.21 s | 13 / 66.17 s | 23 / 45.56 s | 11 / 55.21 s |
| Provenance / gate / YuE2 check | pass | pass | pass | pass | pass |

**What changed in the answer choice:**

- **W4 run 1:** the agent chose a **4-bar** answer after line 6 (`ip:yt_EvPNBiu0ofk:008`) instead of any 1-bar answer. That card was listed in the worksheet's instrument answer candidates, not in a phrase option's `answer_options`; the summary also showed 19 `ans_opts` entries, so this run shows longer-answer behavior but not direct selection from `ans_opts`.
- **W4 run 2:** the phrase option `ref_034:e40` had primary `answer=ip:ref_034:003` (1 bar) and `answer_options=[ip:ref_034:003 (1 bar), ip:ref_034:008 (2 bars), ip:ref_034:011 (4 bars)]`. The agent chose the **2-bar alternate `ip:ref_034:008`** for the answer after line 10; the first answer after line 2 was the track's shortest 2-bar card `ip:ref_132:008`. This is direct evidence that the visible varied lengths were used.

## Decision: keep W4a; skip W4b

The agent can now see several distinct answer lengths, and in both repeats chose an answer longer than the 1-bar answers seen in W1/W2/W3; run 2 directly selected a non-default `answer_options` entry. Deterministic tests cover distinct lengths, same-track/meter restriction, reuse placement, summary blocks and cap behavior. `tests` 64 OK (167.8 s); `scripts` 179 OK, 1 skipped (554.5 s); `test_skill_docs.py` 31 OK (4.8 s). W4a did not solve sparse distribution: instrument share was 12.2% and 10.3%, and longest vocal-only stretches were 56 and 49 bars, so W5 (chained blocks) and W6 (distribution guidance) remain. W4b is not run because the agent did not stay on the single shortest default.
