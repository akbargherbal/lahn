# W2 — handover instruction only

**Hypothesis:** one short instruction in `SKILL.md` near the instrument rules will make the agent leave a handover before singing after an instrument block. The existing `entry_rest_16` field is already enough, so no code change is needed.

**Exact wording tested (reverted):**

> **تسليم الآلة إلى الغناء:** حين تسبق كتلة آلة الغناء، اجعل للغناء مدخلاً يسمعه المستمع: سكتة دخول قصيرة (`entry_rest_16`) أو نهاية جملة آلية تقود إلى أول نغمة، بدل أن تتوقف الآلة ويبدأ المغني في اللحظة نفسها بلا تمهيد. طول السكتة أو شكل النهاية قرار موسيقي حر، لا قاعدة ثابتة.

**Settings (both repeats):** same as W1 baseline — `opencode/deepseek-v4.1-flash-free`, agent `build`, `opencode run --auto`, isolated workspace, installed with `bash install.sh --project`, standard prompt `@.opencode/skills/lahn/ Given the lyrics and the style @kurd_im_qais_night_wolf.txt Write the abc score.`, input `kurd_im_qais_night_wolf.txt`. No other skill or code change.

## Results

| Measure | W1 baseline | W2 run 1 | W2 run 2 |
|---|---:|---:|---:|
| BPM / bars / duration | 76 / 76 / 240.00 s | 76 / 83 / 262.11 s | 72 / 76 / 253.33 s |
| Instrument blocks / bars / share | 3 / 8 / 10.53% | 3 / 12 / 14.46% | 4 / 10 / 13.16% |
| Block lengths (bars) | `[4,1,3]` | `[4,4,4]` | `[3,1,3,3]` |
| Transitions / zero gap | 3 / 2 | 2 / 1 | 3 / 2 |
| `gap_16` | `[0,2,0]` | `[0,4]` | `[0,1,0]` |
| `entry_rest_16` after blocks | `[0,0]` | `[0,4]` | `[0,0,0]` |
| Cut intro? | yes | **yes** | **yes** |
| Longest instrument-free | 28 bars / 88.42 s | 42 bars / 132.63 s | 42 bars / 140.0 s |
| Tool calls / tool time | 11 / 78.40 s | 27 / 143.09 s | 14 / 89.06 s |
| Gates / provenance | pass | pass | pass |

Run 1 set `entry_rest_16=4` on line 11 after the interlude (recorded in `manifest` as `entry_rest 4 (explicit)`; final message: «نَفَس بعد الفاصل»), so that one transition changed from cut to 4/16 gap. It still left the intro before line 1 at `entry_rest_16=0` and `gap_16=0`.

Run 2 set every line to `entry_rest_16=0`; the one positive gap (`1/16`) came only from a trailing rest inside the answer card, not from a chosen handover. The intro was still cut.

## Decision: revert

The target is all instrument-to-vocal transitions. Across two repeats the intro stayed cut in both, one repeat fixed only one transition, and the other fixed none. The wording did not produce a reliable effect, and run 1 added nine tool calls and 65 s of tool time with no overall density gain (longest vocal-only stretch rose from 28 to 42 bars).

**Reverted:** `SKILL.md` returned to `main` (no experiment text remains). Document tests after revert: `python3 -m unittest discover -s tests -p 'test_skill_docs.py'` → **31 OK** (3.6 s).

**Evidence for W3:** the agent can already express a handover with `entry_rest_16=4` (run 1), so the field exists and works. The failure is not missing syntax; it is that the handover is easy to overlook, especially before line 1, and the worked example writes `entry_rest_16: 0` on all 24 lines. W3 tests one small mechanism at the point where the agent chooses an instrument block, without touching the worked example yet (W7).
