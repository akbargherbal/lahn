# HA2 — Rival explanations R1–R4 and missed causes

**Scope:** this session only (`ses_d46bd0f3effejy8P1EHqX7wgkn`, model `opencode/deepseek-v4.1-flash-free (low)`). Evidence uses `analysis/outputs_check.md`, `analysis/artifact_metrics.json`, `analysis/used_cards.json`, `analysis/session/tool_calls.json`, `inputs/ajam_f9cb7bf5.txt`, and bounded reasoning slices. **O** = observation, **I** = inference. No musical beauty judgment; R3 listening left open.

## Summary

| Rival | Verdict | Role | Confidence | Root cause if relevant |
|---|---|---|---|---|
| R1 — model tendency | undetermined (competing explanation) | possible contributor, not separable | low–medium | agent/model + skill wording confounded |
| R2 — poem tags/style prompt | refuted for absent `Ins`; not shown for sung intro | absent / contributor only to section layout | medium | skill (`Ins` rule) + agent (intro card choice) |
| R3 — bank material not memorable | open / undetermined | cannot test without listening | — | input/bank material left open |
| R4 — agent ignored cards, wrote notes | refuted | absent | high | none; all 44 lines are phrase cards |

## R1 — Model tendency toward safe, local, equally-valid choices regardless of skill text

- **O — trace:** The agent followed the skill pipeline closely: read docs/philosophy/example (`tool_calls.json` read at seq 1), scaffolded, ran blueprint+motif retrieve, used phrase cards for 44/44 lines (`artifact_metrics.json` `phrase_line_share: 1.0`), and passed all gates (`H7.nonzero_exits: []`). It explicitly cited the repetition rule: seq 10 reasoning `"Repeating the same chorus melody is desirable! But the second chorus is climax; we can reuse ref_150:e67? The rule says repetition within score desired, chorus returns."`
- **O — local craft choices:** It later chose different material for the second chorus: seq 26 `"This is musically strong: lines 29-30 peak, line31 at A5, line32 resolves low. Also uses different material for second chorus, not exact repeat, giving variety and lift."` It also swapped the outro phrase for a tonic cadence: seq 28 `"ref_039:e87 ends on F (65) at start 65, perfect final cadence!"`; artifact: chorus pairs all `identical_pitches: false`, `identical_rhythm: false` (`H1.chorus_pairs`); lines 43–44 use `ref_039:e87` vs lines 41–42 `ref_039:e42` (`H1.all_blocks`).
- **I:** R1 is a plausible competing explanation for local variation and the split chorus, but the trace cannot separate model tendency from skill wording that also asks for variety/climax (H4/H9) and from ordinary agent craft. The agent did not ignore the skill text; it cited it and then made local choices. **Verdict: undetermined, competing explanation only.** Root cause: agent/model vs skill text, confounded.

## R2 — Poem tags or style prompt caused long sung intro or absent instrumental

- **O — inputs:** Input has `[Intro | single clean guitar | close-mic'd, plate reverb, short decay]` (line 5) and `[Outro | deep male vocals | clean electric guitar]` (line 61); style prompt includes `"rhythm guitar, electric oud ... backing vocals ... massive choir"` (line 1). Artifact style words: `['guitar','oud','rhythm','choir','backing vocals']` (`R2.style_prompt_instrument_words`).
- **O — artifact:** Intro lines 1–2 last **10 bars**, and `first_vocal_onset_seconds: 0.0` (`R2.intro_bars`, `R2.first_vocal_onset_seconds`); the score's `Ins` has **0 notes in 101 bars**, and refs have 0 `Ins` notes in 177 refs (`H8`). Intro is sung because lines 1–2 are phrase-card vocal lines (`H1.all_blocks`).
- **O — trace:** The agent read the intro tag but chose a long sung melisma card for it: seq 22 `"Intro tag \"single clean guitar | close-mic'd, plate reverb, short decay\" calm; long melisma 33 notes over \"يا أيها المغتابنا\" could be beautiful tarab."` It chose `ref_041:e01` (33+11 notes), not an instrumental part. No mention of `Ins` or instrumental voicing found in inspected hot turns; `tool_calls.json` has no call editing `Ins` notes (45 calls: inspection/worksheet/assemble/compile/verify/export/check).
- **I:** Poem tags contributed section layout (a 2-line intro, repeated outro text) and "clean guitar" mood imagery in reasoning (seq 22, seq 28), but they are not evidence of causing the sung intro: the intro tag says single clean guitar, yet the agent mapped it to a calm sung phrase. The absent instrumental is explained by the skill's `Ins`=rests rule and the bank's 0/177 `Ins` notes (H8/skill), not by poem tags or style-prompt instrument words (input). **Verdict: R2 refuted as explanation for absent instrumental; not established for intro length.** Root cause: skill (`Ins` rule) + agent (intro card choice).

## R3 — Bank material itself is not memorable or hook-like

- **O — bank/choice facts:** 16 chosen cards, all `tier: "A"`, 16 unique (`used_cards.json`; `H1.phrase_blocks: 16`, `unique_phrase_cards: 16`). Mean chosen-card features: `2.75` lines, `35.438` notes, `7.75` melisma, range `9.825` semitones, `leap_gt4_share: 0.064` (`R3`). Worksheet offered 3 phrase candidates at every chorus line 5–8 and 29–32 (`R3.worksheet_phrase_candidates_refrain`). Chosen hook-role cards include `ref_150:e67` (role `hook`, energy `0.794`), `ref_145:e17` (role `hook`, energy `0.918`), `ref_038:e62` (role `hook`, energy `0.607`) (`used_cards.json`). Agent picked `ref_150:e67` for chorus 1: seq 10 `"For a triumphant soaring chorus, ref_150:e67 role hook energy .794 is strongest and L4, good."`
- **O:** Bank labels and features show hook-role/high-energy material was offered and chosen; they say nothing about whether the tune is memorable.
- **I:** "Memorable" is an ear/listening question, not provable from card features or trace. **R3 is left open; no auditioning performed.** Root cause/input material: unresolved pending listening.

## R4 — Agent ignored cards and wrote explicit notes

- **O — artifact:** `phrase_line_share: 1.0`; `final_line_sources: {"phrase": 44}` (`H3`); full/partial/free = `44/0/0`, `bank_note_share: 1.0` (`R4`); explicit phrase edits lines = `[]` (`H2`). Compile/assemble summaries report `full_bank_lines: 44, free_lines: 0` (`H7`; seq 40 tool output).
- **O — trace:** Agent treated cards as the unit from the start: seq 8 `"Core is phrase cards. We need use full phrase segments across consecutive lines."` It inspected worksheet cards and bank records (seq 8–12, 15, 17–27), and wrote `choices.json` referencing card IDs and segments. Its seq 36 `"Better use write tool with explicit JSON."` refers to manually writing the choices file, not explicit note lists; final message seq 44 says `"**Free-composition lines:** none — all 44 lines use phrase cards"`.
- **I:** R4 is false for this session. Root cause: none (no explicit-note bypass observed). **Verdict: refuted, role absent, high confidence.**

## Missed causes (not H1–H9; observed in this session)

### M1 — Worksheet top-3 shortlist + manual bank lookup outside the shortlist

- **O:** seq 25 `"Wait the top3 full worksheet line29 phrase candidates didn't include ref_037:e59 or ref_041:e59, but partial top5 did."` seq 26 `"We didn't get ref_145:e17 at line29 via worksheet top list, but it's in bank and from line32 top candidate (as L2). That's fine."` Artifacts: `plan_worksheet.py` called 5 times (1 fail; `cheap_report.md` §4), including extra `--lines 41,43` (seq 10) and `--lines 29,32` (seq 23); 22 inline Python calls; 45 tool calls vs expected 12–22 (`expected_path_v0.8.0.md` §4); 207,337 tool output chars (`cheap_report.md` §1). Compaction occurred at seq 38 (`cheap_report.md` §2).
- **I:** The worksheet's default shortlist and the readable full bank pushed the agent into repeated ad hoc inspection and selecting cards outside worksheet top-3 (chorus 2: `ref_145:e17` + `ref_038:e62`, `H1.all_blocks`). Root cause: **tool** (shortlist default) + **agent** (manual bank lookup). This is a workflow/context cost and selection-path cause, not a mechanism in H1–H9.

### M2 — Tonic-cadence priority swapped the outro phrase

- **O:** seq 27 `"final should probably resolve to tonic F."` seq 28 `"Choose ref_039:e87 instead for lines 43-44."` Artifact: lines 41–42 use `ref_039:e42`; lines 43–44 use `ref_039:e87` (`H1.all_blocks`), although the input's outro repeats the verse-4 closing lines (input lines 58–59 vs 62–63); agent itself noted repeat at seq 10 `"outro repeats 41-42 as 43-44"`.
- **I:** Cadence/tonic resolution (an ordinary musical choice permitted by the skill) drove a different melody for repeated outro text. Root cause: **agent** (permitted choice). Distinct from H1–H9: no tool blocked reuse; the agent chose cadence over repetition.

### M3 — Block-packing/section-boundary heuristic kept repeated sections on new cards

- **O:** seq 10 `"outro repeats 41-42 as 43-44, so better keep 41-42 as a 2-line phrase and 43-44 as outro 2-line phrase."` seq 25 `"could choose a 3-line phrase starting at line32 covering 32-34, combining chorus end and verse4 start, but that blurs section boundary. Avoid."` Artifacts: 16 blocks / 16 unique cards (`H1`); chorus 1 = one 4-line card `ref_150:e67`; chorus 2 = two 2-line cards `ref_145:e17` + `ref_038:e62` (`H1.all_blocks`).
- **I:** The agent packed whole cards to section/block boundaries and treated repeated sections as fresh blocks. Root cause: **agent** heuristic + skill phrase granularity. Related to H1/H3 but distinct: the agent believed duplicate cards were allowed (seq 10 `"does the plan allow same phrase card again? yes no limit"`) and never attempted one, so the H1 compile mechanism did not fire here.

### M4 — Duration arithmetic confusion left unresolved before delivery

- **O:** seq 29 `"I mis-summed bars: 1142/16 = 71.375 bars, each bar 4 beats at 88 BPM = 2.727s, nominal sec = 1142/16 * 60/88? Wait 71.375 bars * 4 beats = 285.5 beats; at 88 beats/min = 194.7 sec, not 48.66."` After compile, seq 41 `"total_ticks_32 3200 vs earlier durs sum 1142? ... Maybe phrase durations got doubled? Let me not worry; duration_prior advisory."` Artifact: compiled `nominal_duration_s: 272.73` (`summary`); final delivery reports `275.45 s` (seq 44 text).
- **I:** The agent miscomputed duration once, noticed the later mismatch, and proceeded without resolving it. Root cause: **agent/model** arithmetic; **harness/tool** reported advisory prior without requiring explanation. Limited effect on notes, but it is an observed unresolved check before delivery (distinct from H7's musical read).

## Notes on evidence limits

- Reasoning was read only in bounded slices (`slice.py`) and targeted literal searches; quotes above are literal substrings from the session.
- No musical beauty or memorability judgment; no fixes proposed or implemented.
- R1 and R3 remain the two unresolved rivals; R2 is refuted as the cause of the silent instrument; R4 is refuted by 44/44 phrase lines.
