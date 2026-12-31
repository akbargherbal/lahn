# W7 — worked example label (kept: clearer label only)

**Hypothesis:** the only worked example shows four instrument blocks (intro, answer after line 2, interlude after line 10, outro) and may still read as the expected default even though its prose says it is not a template.

**Baseline:** W4–W6 replays already varied the shape on their own (W4: 3 blocks; W6: 6 blocks each with lengths `[3,2,3,1,1,3]` and `[3,2,3,4,4,3]`), so the example was not strongly anchoring the agent. No contrast example was added, and no chained-block contrast was added because W5 was reverted.

**Smallest change (label only, in `docs/skill/مثال-كامل.md` and one pointer in `SKILL.md`):**

- Opening paragraph now calls the good path **اختيارًا واحدًا صالحًا بسيطًا** (one simple valid choice), not a complete example, template, or standard to copy, and states that its four-block instrument shape belongs to this poem, not a fixed template.
- Section 2 states explicitly that the four blocks are one simple valid shape for this poem, not a template: fewer or more blocks, different lengths/positions, or leaving the instrument out remain valid.
- Closing paragraph repeats that the good path is one valid choice among others.
- `SKILL.md` pointer now says `اختيار واحد محقق` instead of `مثال محقق`.
- No new example, no code change, no quota, no gate, no real bank IDs, and no change to commands or numbers.

Doc/ID guards and the production example compile/gate/export test: 31 tests OK (1.2 s).

## Settings

Same as W3–W6: `deepseek/deepseek-flash`, agent `build`, OpenCode `v2.7.0`, `opencode run --auto`, isolated workspace installed with `bash install.sh --project`, input `kurd_im_qais_night_wolf.txt`, standard prompt `@.opencode/skills/lahn/ Given the lyrics and the style @kurd_im_qais_night_wolf.txt Write the abc score.`

## Results

| Measure | W6 run 1 | W6 run 2 | W7 run 1 | W7 run 2 |
|---|---:|---:|---:|---:|
| BPM / work bars / duration | 74 / 88 / 285.41 s | 80 / 91 / 273.00 s | 70 / 69 / 236.57 s | 72 / 79 / 263.33 s |
| Instrument blocks | 6 | 6 | 6 | 5 |
| Instrument bars / share | 13/88 = 14.77% | 19/91 = 20.88% | 13/69 = **18.84%** | 15/79 = **18.99%** |
| Block lengths (bars) | `[3,2,3,1,1,3]` | `[3,2,3,4,4,3]` | `[2,1,2,2,4,2]` | `[4,2,4,2,3]` |
| Placements | intro, answer 2/14/24, interlude 10, outro 26 | intro, answer 2/14, interlude 10/24, outro 26 | intro, answer 2, interlude 6/14/20, outro 26 | intro 4 bars, answer 2/14, interlude 10, outro 26 |
| Intro | 3 bars / 9.73 s | 3 bars / 9.00 s | 2 bars / 6.86 s | **4 bars / 13.33 s** |
| Zero-gap transitions | 1/5 | 0/5 | **0/5** | **0/4** |
| Longest vocal-only stretch | 28 bars / 90.81 s | 24 bars / 72.00 s | 16 bars / 54.86 s | 27 bars / 90.00 s |
| Tool calls / tool time | 9 / 46.48 s | 29 / 118.28 s | 17 / 19.53 s (0 failed) | 17 / 16.79 s (2 failed) |
| Provenance / gate / YuE2 | pass | pass | pass | pass |

Both repeats kept varied shapes and still did not copy the example's four-block recipe: run 1 used 6 blocks with three interludes, run 2 used 5 blocks with a 4-bar intro and answers after lines 2 and 14. Instrument share stayed in the W6 range (18.84–18.99%), longest vocal-only did not worsen beyond W6's range, and both had zero cut transitions. All provenance lines/blocks, structural gates, and YuE2 checks passed; neither run needed a manual provenance note.

## Decision: keep clearer label only

The label is clearer and unambiguous, doc/ID guards and example command tests pass, and replay shows no regression in presence, distribution, handover, or gates. The example did not anchor the agent before the label change either (W4–W6 already varied shapes), so no contrast example is added; only the clearer label stays. Context growth is negligible (three short edits in the production example and one pointer phrase in `SKILL.md`, +4 net lines). Tests: `tests` 64 OK (46.8 s); `scripts` 179 OK (166.0 s); `test_skill_docs.py` 31 OK (1.2 s).
