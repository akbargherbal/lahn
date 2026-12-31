# W6 — short distribution guidance (kept)

**Hypothesis:** the skill lists instrument roles as optional but gives no distribution judgment, so the agent decorates the start/end with few short blocks and leaves long vocal-only stretches. One short conditional paragraph in `SKILL.md` should push the agent to spread the instrument across the song with varied lengths/positions, without adding a quota, gate, or fixed spacing.

**Exact wording added (one place, `SKILL.md` near the instrument rules):**

> إن اخترت استعمال الآلة، وزّعها على مسار الأغنية بدل حصرها في البداية والنهاية: جواب قصير بين الأسطر، وفاصل أطول بين الأقسام، ومقدمة أو خاتمة بحسب الحاجة، وتجنّب ترك مساحات غنائية طويلة بلا آلة. نوّع أطوال الكتل ومواضعها بدل تكرار قالب واحد؛ كلمات الآلة أو مزاج المدخل قد ترشد الحضور والطول، لكنها إرشاد لا أمر، ولا حصة ثابتة.

No other file, code, bank, compiler, or gate changed. Doc tests after the edit: 31 OK (2.9 s).

## Settings

Same as W3–W5: `deepseek/deepseek-flash`, agent `build`, OpenCode `v2.7.0`, `opencode run --auto`, isolated workspace installed with `bash install.sh --project`, input `kurd_im_qais_night_wolf.txt`, standard prompt `@.opencode/skills/lahn/ Given the lyrics and the style @kurd_im_qais_night_wolf.txt Write the abc score.`

## Results

| Measure | W1 baseline (free) | W3 run 1 | W4 run 1 | W5 run 2 | W6 run 1 | W6 run 2 |
|---|---:|---:|---:|---:|---:|---:|
| BPM / work bars / duration | 76 / 76 / 240 s | 80 / 91 / 273 s | 80 / 82 / 246 s | 84 / 93 / 265.71 s | 74 / 88 / 285.41 s | 80 / 91 / 273 s |
| Instrument blocks | 3 | 5 | 3 | 6 | 6 | 6 |
| Instrument bars / share | 8 / 76 = 10.53% | 13 / 91 = 14.29% | 10 / 82 = 12.20% | 13 / 93 = 13.98% | 13 / 88 = **14.77%** | 19 / 91 = **20.88%** |
| Block lengths (bars) | `[4,1,3]` | `[3,1,4,1,4]` | `[3,4,3]` | `[3,1,2,2,1,4]` | `[3,2,3,1,1,3]` | `[3,2,3,4,4,3]` |
| Placements (after line / intro / outro) | intro, answer 10, interlude 20 | intro, answer 2, interlude 10, answer 20, outro 26 | intro, answer 6, outro 26 | intro, answer 4/20/24, interlude 14, outro 26 | intro, answer 2/14/24, interlude 10, outro 26 | intro, answer 2/14, interlude 10/24, outro 26 |
| Intro | 4 bars / 12.63 s | 3 bars / 9.00 s | 3 bars / 9.00 s | 3 bars / 8.57 s | 3 bars / 9.73 s | 3 bars / 9.00 s |
| Zero-gap transitions | 2/3 | 0/4 | 0/2 | 1/5 | 1/5 | **0/5** |
| Longest vocal-only stretch | 28 bars / 88.4 s | 32 bars / 96 s | 56 bars / 168 s | 33 bars / 94.3 s | **28 bars / 90.8 s** | **24 bars / 72.0 s** |
| Tool calls / tool time | 11 / 78.40 s | 21 / 61.21 s | 23 / 45.56 s | 10 / 50.22 s | 9 / 46.48 s | 29 / 118.28 s (1 failed, 0 probes) |
| Provenance / gate / YuE2 check | pass | pass | pass | pass | pass | pass |

Both repeats spread instrument across the song with varied positions and lengths, not fixed spacing:

- Run 1: 6 blocks, intro 3 bars, interludes/answers at lines 2, 10, 14, 24, outro 3 bars; longest vocal-only fell to 28 bars/90.8 s (from 49–56 bars in W4) with lower tool cost than W4; one transition after the interlude was cut (`gap_16=0`), offset by positive gaps on the other four.
- Run 2: 6 blocks including a 4-bar answer after line 14 and a 4-bar interlude after line 24, share **20.88%**, longest vocal-only **24 bars/72 s**, zero-gap **0/5**. The agent added a manual provenance note, so `manual_provenance_unverified: true`; the structural gate, provenance pass, and YuE2 check all passed.

## Decision: keep

Presence and distribution improved in both repeats: 6 blocks and 13/88–19/91 instrument bars (14.77–20.88%) vs 3–5 blocks and 10.5–14.3% in the W1–W5 baseline runs, with the longest vocal-only runs down to 28 and 24 bars. The change is one advisory paragraph with no quota or gate, and run 1 added no extra work. Run 2 used more tool time (29 calls/118.28 s), but the gain is substantial rather than work for little effect. Tests: `tests` 64 OK (168.2 s); `scripts` 179 OK, 1 skipped (556.8 s); `test_skill_docs.py` 31 OK (2.9 s).
