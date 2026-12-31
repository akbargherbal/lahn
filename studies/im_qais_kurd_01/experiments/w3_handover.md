# W3 — handover visibility at the worksheet (kept)

**Hypothesis:** W2 showed that the agent can use `entry_rest_16`, but it overlooks the handover at the choice point. If the worksheet shows which instrument cards already end with a rest and puts the existing `entry_rest_16` instruction beside the instrument rows and compact summary, the agent can choose a handover without a new plan field or a new rule.

**Smallest change (display only; no compile or provenance change):**

- `scripts/plan_worksheet.py` computes each instrument card's natural trailing rest in 1/16 units (`trailing_rest_16`), from the same parsed card timeline the compiler uses.
- The instrument rows and answer rows expose `tr=` / `ans_tr=` in the compact choice summary; the worksheet JSON carries the same raw fact.
- The instrument section and compact summary now include one handover note: if the chosen card ends with a rest (`tr>0`), the handover exists; otherwise set `entry_rest_16>0` on the next sung line (advice only, no default and no gate).
- No plan schema change, no compile change, no new automatic field, no bank edit, no quota.

## Settings

- **Model:** `deepseek/deepseek-flash` (provider `deepseek`, API key environment) for both W3 runs.
- **Why the model provider changed:** `opencode/deepseek-v4.1-flash-free` returned `Free usage limit reached` on 2026-12-31 before the first W3 replay. W3 therefore ran on the configured DeepSeek provider for the same model family. A paired `main` control run on the same provider is recorded below.
- **Agent / harness:** `build`, OpenCode `v2.7.0` CLI, `opencode run --auto`.
- **Workspace:** isolated temporary folder per run, installed with `bash install.sh --project` from the study branch at the W3 code state.
- **Input:** `kurd_im_qais_night_wolf.txt`.
- **Prompt:** `@.opencode/skills/lahn/ Given the lyrics and the style @kurd_im_qais_night_wolf.txt Write the abc score.`

## Results

`w3_control_main` is a paired control on unchanged `main` at `f8f9805` with the same `deepseek/deepseek-flash` provider, agent, prompt, and workspace setup, but without the W3 worksheet change.

| Measure | W1 baseline (free provider) | `main` control (DeepSeek provider) | W3 run 1 | W3 run 2 |
|---|---:|---:|---:|---:|
| BPM / work bars / duration | 76 / 76 / 240.00 s | 80 / 93 / 279.00 s | 80 / 91 / 273.00 s | 80 / 84 / 252.00 s |
| Instrument blocks / bars / share | 3 / 8 / 10.53% | 3 / 11 / 11.83% | 5 / 13 / 14.29% | 5 / 11 / 13.10% |
| Block lengths (bars) | `[4,1,3]` | `[4,4,3]` | `[3,1,4,1,4]` | `[4,2,1,1,3]` |
| Transitions / zero-gap transitions | 3 / 2 | 2 / **2** | 4 / **0** | 4 / **0** |
| `gap_16` after blocks | `[0,2,0]` | `[0,0]` | `[2,2,2,4]` | `[2,2,2,2]` |
| Post-block vocal `entry_rest_16` | `[0,0,0]` | `[0,0]` | `[2,0,0,4]` | `[2,0,0,0]` |
| Intro | 4 bars / 12.63 s | 4 bars / 12.00 s | 3 bars / 9.00 s | 4 bars / 12.00 s |
| Longest vocal-only stretch | 28 bars / 88.42 s | 44 bars / 132.00 s | 32 bars / 96.00 s | 43 bars / 129.00 s |
| Tool calls / tool time | 11 / 78.40 s | 17 / 80.37 s (1 failed, 1 probe) | 21 / 61.21 s | 13 / 66.17 s |
| Provenance / gate / YuE2 check | pass | pass | pass | pass |

The control kept both possible transitions cut (`gap_16=[0,0]`, `entry_rest_16=[0,0]`) on the same provider, so the W3 change is not a provider-side effect.

Both W3 repeats used both handover paths:

- **Run 1:** intro card `ip:ref_004:001` has `tr=0`, and the agent set line 1 `entry_rest_16=2`; answer `ip:ref_033:003` (`tr=2`) and interlude `ip:ref_078:005` (`tr=2`) supply the next gaps; answer `ip:ref_015:023` (`tr=0`) is followed by line 21 `entry_rest_16=4`.
- **Run 2:** intro card `ip:yt_MbfEAOU4KjI:001` has `tr=0`, and the agent set line 1 `entry_rest_16=2`; all three answer cards (`ip:ref_132:008`, `ip:ref_079:009`, `ip:ref_123:008`) have `tr=2` and need no extra rest on the next line.

## Decision: keep

The pass rule is met in both repeats: cut transitions dropped from 2 of 3 in W1, 2 of 2 in the paired `main` control, and 2 of 4 in the historic baseline to **0 of 4** in both W3 runs, while synchronization, provenance, gate, and YuE2 checks still pass. The agent chose both existing mechanisms (trailing card rest and explicit `entry_rest_16`) rather than ignoring a new field, and no plan field or rule was added. The redundant boolean `handover_ready` was dropped before commit; only the raw `trailing_rest_16` fact remains.

The mechanism does not by itself solve sparse distribution: longest vocal-only stretch was 32 and 43 bars in these repeats, so W4–W7 still test density and variety. Tests after the final cleanup: `scripts.test_plan_worksheet` focused tests 4 OK (26.4 s); `tests/test_install.py` 13 OK (85.8 s); `tests/test_skill_docs.py` 31 OK (9.4 s); focused compile/provenance tests 4 OK.
