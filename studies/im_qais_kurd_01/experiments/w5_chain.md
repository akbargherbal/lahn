# W5 — chained instrument blocks at one position (reverted)

**Hypothesis:** with 1–4 bar cards and one-block-per-slot rejection, the agent cannot build a longer intro/interlude. Allowing several ordered blocks in one slot (for example two 4-bar intro cards = 8 bars ≈ 22 s at 86 BPM) should let the agent lengthen an intro or interlude when appropriate. The change included one short sentence in `SKILL.md` and an updated line in `docs/skill/مرجع-الأدوات.md` saying several blocks may share a position.

**Code/tests tested:** `plan_compile._parse_instrument_blocks` accepted duplicate slots; compile emitted all blocks for a slot in written order; `plan_assemble` passed them through; provenance verified each block; focused tests covered an 8-bar intro + 6-bar interlude chain, full bars, unchanged vocal lines, and four verified blocks. No bank, quota, gate, or constraint-3 change.

## Settings

Same as W3–W4: `deepseek/deepseek-flash`, agent `build`, OpenCode `v2.7.0`, `opencode run --auto`, isolated workspace installed with `bash install.sh --project`, input `kurd_im_qais_night_wolf.txt`, standard prompt `@.opencode/skills/lahn/ Given the lyrics and the style @kurd_im_qais_night_wolf.txt Write the abc score.`

## Results

| Measure | W4 run 1 | W4 run 2 | W5 run 1 | W5 run 2 |
|---|---:|---:|---:|---:|
| BPM / work bars / duration | 80 / 82 / 246 s | 80 / 87 / 261 s | 76 / 87 / 274.74 s | 84 / 93 / 265.71 s |
| Instrument blocks | 3 | 4 | 4 | 6 |
| Instrument bars / share | 10 / 82 = 12.20% | 9 / 87 = 10.34% | 8 / 87 = **9.20%** | 13 / 93 = 13.98% |
| Block lengths (bars) | `[3,4,3]` | `[3,2,2,2]` | `[2,2,2,2]` | `[3,1,2,2,1,4]` |
| Chained blocks in same slot? | no | no | **no** | **no** |
| Intro | 3 bars / 9 s | 3 bars / 9 s | 2 bars / 6.32 s | 3 bars / 8.57 s |
| Transitions / zero-gap | 2 / 0 | 3 / 0 | 3 / 1 | 5 / 1 |
| `gap_16` after blocks | `[4,2]` | `[6,4,6]` | `[13,2,0]` | `[0,4,8,14,6]` |
| Answer blocks | 4 bars after line 6 | 2 bars after line 2; 2 bars after line 10 | 2 bars after line 2 | 1 bar after line 4; 2 bars after line 20; 1 bar after line 24 |
| Longest vocal-only stretch | 56 bars / 168 s | 49 bars / 147 s | 48 bars / 151.58 s | 33 bars / 94.29 s |
| Tool calls / tool time | 23 / 45.56 s | 11 / 55.21 s | 15 / 60.55 s | 10 / 50.22 s |
| Provenance / gate / YuE2 check | pass | pass | pass | pass |

Neither repeat used the same insertion slot twice, even though both read the updated skill. All instrument blocks were single cards at separate positions; intro lengths were 2 and 3 bars (6.3 s and 8.6 s), not a chain. Run 2 did use more blocks and positions (6 blocks, 13.98%), but that came from separate single blocks, not the new chaining capability.

## Decision: revert

The plan's pass rule says chaining must be used by the agent when a longer intro/interlude is appropriate; if the agent never learns to use it from the skill, revert the unused capability rather than keep dead code. Across two repeats there were **zero chained slots**. The code and documentation changes were reverted with `git checkout` to the W4 checkpoint; only this evidence archive remains. `tests/test_skill_docs.py` was rerun after revert: 31 OK. The W5 replays passed provenance/gate/YuE2 checks, and the nested capability remains covered by existing one-block tests; no quota or distribution behavior changed. W6 will test distribution guidance separately.
