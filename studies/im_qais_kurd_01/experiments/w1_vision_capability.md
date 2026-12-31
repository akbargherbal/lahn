# W1 — Capability self-test: a free vision for `im_qais_kurd_01`

**Date:** 2026-12-31  
**Branch / base:** `study/v0.19-vision` at `79946de` (from `main` at v0.18.0); no skill, code, bank, or test edits.  
**Nature of this check:** a hand capability probe by the agent, not an ordinary agent run and not listening evidence. It only answers: if a writer had this vision, could the current pipeline play it?

## 1. The poem in a few words

`im_qais_kurd_01` is the opening of Imru' al-Qais's Mu'allaqa: the night like a sea letting down its curtains over the speaker, sorrows of every kind, then the long address to the night ("أَلَا أَيُّهَا ٱلَّيۡلُ الطَّوِيلُ أَلَا انْجَلِ"), the Pleiades hung by ropes of linen, and the valley where the speaker answers the howling wolf as a fellow poor man. The style card asks for Kurd, classical Arabic tarab and operatic/symphonic weight, framed by a lone clean guitar. The repeated chorus is a return, not a new section; the wolf verse is the human low point before that return.

## 2. The free vision (written before touching tools)

1. **Open bare.** A lone clean guitar states a short, dark night theme before any voice. Let the theme finish its thought and leave a breath before the singer enters; no full band, no hurry.
2. **Keep the first verses close.** After the second opening line, let the guitar answer with a short falling sigh, then step back for the verse; the voice should feel alone with the text, not accompanied.
3. **A real breath after the first chorus.** After "شدت بيذبل", open the middle of the song with a longer instrumental space so the second half does not feel like recitation.
4. **Bring the opening theme back before chorus 2.** After the wolf verse ends ("ومن يحترث حرثي وحرثك يهزل"), let the same night theme return alone. The repeated chorus should feel like a return and land heavier because the guitar handed it back.
5. **Peak at the second chorus.** Let verse 3 and the wolf dialogue build toward the second chorus (lines 21–24), with the strongest delivery on "بكل مغار الفتل شدت بيذبل". The peak should be heard as weight and height, not just more notes.
6. **Close on the same idea.** After the last line, let the opening guitar idea close the song and leave it quiet. No drum-roll ending, no new material.
7. **Breathe at every handover.** Whenever the voice enters after an instrument block, leave a small silence so the entry is prepared, not cut.
8. **Ideal (if the bank can):** let the guitar carry a *chosen vocal phrase* from this song wordlessly for the opening or the return before chorus 2, so the theme is the song's own melody, not an unrelated instrument card.

## 3. Capability table

Probe files are in `studies/im_qais_kurd_01/experiments/w1_capability/` (supported path) and temporary probes were run under `/tmp/opencode/w1_probe/` (not committed). Exact commands are the ordinary tools: `scripts/plan_assemble.py`, `plan_compile.py`, `verify_provenance.py`, `check.py --gate`, `yue2_export.py`, `yue2_check.py`.

| # | Vision item | Result | Exact capability, limit, or error |
|---|---|---|---|
| 1 | Clean-guitar opening, then a breath before the voice | **Supported, with limits** | `instrument` block `role: intro`, `before_line: 1`, `card: ip:yt_MbfEAOU4KjI:001` (tier C, 4 bars, 38 notes), `start_midi: 62` compiles; scale-map `Fm→Dm` snapped 2 notes. Block is 4 bars = 13.33 s at 72 BPM (bars 1–4). `entry_rest_16: 4` on line 1 adds a quarter-rest gap (`gap_16=4`), so the opening is 14.17 s before the first sung word. Tested `entry_rest_16: 16` on lines 1 and 21 in the temporary `vision_chain`: compiles and all checks pass, giving a full-bar rest after the 4-bar guitar (16.67 s before the voice). Tested `entry_rest_16: 32`: fails with `error: اختلاف عدد مازورات Vocal وIns في ملف العمل.` Values 17 and 24 compile but wrap/redistribute the rest (same total bar count as 16), so 16 is the clean one-bar ceiling. **Longer playing than 4 bars is blocked** (see §4). |
| 2 | Short guitar answer after line 2 | **Supported** | `after_line: 2`, `card: ip:ref_132:008` (tier A, 2 bars, 14 notes), 6.67 s; `entry_rest_16: 4` on line 3 gives `gap_16=6` before the voice. Compiled and verified. |
| 3 | Longer space after chorus 1 (after line 10) | **Supported up to 4 bars** | `after_line: 10`, `card: ip:yt_pUnEijzCb1c:008` (4 bars, 39 notes), 13.33 s; line 11 `entry_rest_16: 4` gives `gap_16=4`. A block longer than one card is blocked (see §4). |
| 4 | Reuse the opening theme alone before chorus 2 | **Supported** | Same `ip:yt_MbfEAOU4KjI:001` added as `role: interlude`, `before_line: 21` (equivalent to `after_line: 20`), `start_midi: 62`; compiled at bars 63–66, 13.33 s, with line 21 `entry_rest_16: 4` (`gap_16=4`). Same card reused again for the outro; no duplicate warning, `verify_provenance` reports 6/6 blocks verified, `bank_note_share: 1.0`. Card `features.role: intro` used under block `role: interlude` and `outro` without error; the block role label is what is recorded. With line 21 `entry_rest_16: 16` (tested in the temporary `vision_chain`), the pre-chorus-2 non-vocal gap is 4 bars + 1 bar rest = 16.67 s and all checks pass. |
| 5 | Breath at every handover | **Supported** | `entry_rest_16` on the next vocal line is the clean field. Probe has 5 instrument-to-voice handovers, all `gap_16 > 0` (`[4,6,4,6,4]`), zero cut transitions. Tested 8 and 16 on line 7; 16 works as one full-bar rest; 32 fails as above. |
| 6 | Peak at second chorus / build in verse 3 | **Limited** | The bank and worksheet can supply stronger/softer phrase cards: options on the worksheet show `energy` from about 0.15 to 0.91, different `shape`, register via `phrase.start_midi`, and `melisma.positions`; `retrieve.py` filters role/energy/shape. But there is **no loudness, dynamics, velocity, crescendo, articulation, or expression field** in the plan schema. Adding `"dynamics": "pp"` to an instrument block and `"dynamics": "p"` to a line compiled with exit 0 and produced **byte-identical** output (`md5 eb8fc94f...`), because unknown keys are ignored; no dynamic marking appears in `work.abc`. `plan.mood`, `plan.climax_line`, and `plan.calm_line` are written metadata only: none of them appears in `work.abc` and they do not change any sound choice. So the peak can only be suggested by card choice, register, melisma and density — not by actual loudness or a dynamic arc. |
| 7 | Close on the returning guitar idea, quiet ending | **Supported up to 4 bars; no fade** | `role: outro`, `after_line: 26`, same 4-bar `ip:yt_MbfEAOU4KjI:001`, 13.33 s (bars 81–84 in the probe); compiled and verified. No ritardando, fade, or dynamic lowering field; tempo is one global `bpm` for the whole score. (Changing global `bpm` to 60 makes a 4-bar block 16.0 s but slows every section; `--bpm-table` only prints duration comparisons and says `لا يغيّر BPM`.) |
| 8 | Guitar carries a chosen vocal phrase wordlessly (ideal) | **Blocked in the instrument voice; only a vocal workaround exists** | Instrument blocks load only from `bank/instrument_cards.jsonl` (`_load_instrument_cards`, `scripts/plan_compile.py:115`). Putting a valid phrase card (`ref_132:e01`, and earlier `ref_055:e52`) as an instrument block fails: `error: instrument[4] (interlude, before_line 21): بطاقة الآلة غير موجودة في البنك: ref_132:e01`. Instrument cards are full phrases: adding `segment: 0` fails with `error: instrument[0] (intro, before_line 1): بطاقة الآلة جملة كاملة؛ لا تُقسَّم بمقطع segment.` Replacing the card's notes must match its fixed count: `error: instrument[0] (intro, before_line 1, card ...): notes يجب أن تكون قائمة بطول 38.` `notes`/`steps` only edit pitches, never durations or bar length; adding `repeat: 2` is silently ignored (identical output). A wordless **Vocal** workaround works technically: replacing lines 19–20 with `lyrics: "آه"` and `free.notes` compiles and passes provenance/gate/YuE2 (`full_bank_lines: 24`, `free_lines: 2`, `phrase_line_share: 0.923`, `bank_note_share: 0.995`, all 6 instrument blocks verified). But it is a hand-written Vocal line, not the chosen phrase card and not an instrument block; it does not satisfy this vision item. |
| — | Instrument under the singing | **Out of scope (constraint 3)** | Not opened. Also, `join_lines: true` with instrument blocks is rejected: `error: join_lines=true غير مدعوم مع كتل instrument: كتل الآلة تشغل مازورات كاملة ولا تُدمج داخل مازورة غنائية مفتوحة.` |

## 4. Longer single instrumental moment — exact limits

- Bank instrument cards have only 1–4 bars: from the full `bank/instrument_cards.jsonl`, counts are `{1 bar: 850, 2 bars: 1264, 3 bars: 2824, 4 bars: 3899}`; there is no 5+ bar card.
- `scripts/plan_compile.py` allows one instrument block per insertion slot (`before_line: N` and `after_line: N-1` are the same slot). A second block at the slot fails: `error: instrument[6] (answer, after_line=20): يتعارض مع instrument[4] (before_line=21) في نفس موضع الإدراج (بعد 20 أسطر).` Two blocks with the same `before_line: 21` fail the same way. There is no empty vocal line to put between two blocks, and cards cannot be split or repeated.
- Therefore one continuous instrument block is at most **4 bars**: 13.33 s at 72 BPM; 16.0 s at 60 BPM only by slowing the whole song. A 4-bar block plus a full-bar `entry_rest_16: 16` gives up to **16.67 s** between voice and next voice (instrument then silence, not instrument throughout). There is no per-section tempo, fermata, or ritardando field.
- The 4-bar opening theme + breath is enough to execute the core vision without a code change. The 4-bar limit does block a single, longer-than-4-bar played interlude if a writer explicitly wants one.

## 5. Hand-executed probe score (`w1_capability/`)

To test the supported items without hand-choreographing the whole song, the probe starts from `w7_run2` vocal choices unchanged (all 26 phrase cards, melismas, register, and lyrics identical) and changes only:

- `instrument`: kept intro 4 bars, answer 2 bars after line 2, interlude 4 bars after line 10, answer 2 bars after line 14; **added the same opening card (`ip:yt_MbfEAOU4KjI:001`) as a 4-bar interlude before line 21 (chorus 2)** and **replaced the 3-bar outro with the same 4-bar opening card as outro**.
- `entry_rest_16`: raised line 7 (chorus 1 entry) and line 21 (chorus 2 entry) from 2 to 4 (a quarter rest before each hook); line 1 and other lines unchanged.

Files: `w1_capability/choices_vision_probe.json`, `plan_vision_probe.json`, `manifest.json`, `work.abc`, `score.abc`, `score.sidecar.json`, and the tool outputs (`compile.json`, `verify.json`, `gate_work.json`, `export.json`, `yue2_check.json`, `gate_score.json`, `assemble.txt`).

**Checks (all pass, nothing skipped or relaxed):**

- `plan_assemble.py`: complete, 26 lines updated.
- `plan_compile.py`: 26/26 full-bank phrase lines, 6 instrument blocks, 20 instrument bars, 179 instrument notes, 84 work bars, 280.0 s nominal, rest_share_estimate 0.2988, warnings `[]`.
- `verify_provenance.py`: `status: ok`, `pass: true`, 26/26 lines verified, 6/6 instrument blocks verified, bar alignment true, `bank_note_share: 1.0`, issues `[]`.
- `check.py --gate` on `work.abc`: accepted, 84 bars, 280.0 s, 0 blocking errors.
- `yue2_export.py` + `yue2_check.py`: ok, no errors or warnings (exported score 85 measures, 283.33 s).
- `check.py --gate --sidecar score.sidecar.json --maqam Kurd` on `score.abc`: accepted, 85 bars, 283.33 s, 0 blocking errors.

**Measured effect (comparison only; W1 makes no listening claim):**

| Measure | `w7_run2` (v0.18 baseline) | W1 probe |
|---|---:|---:|
| Work bars / duration | 79 / 263.33 s | 84 / 280.0 s |
| Instrument blocks | 5 | **6** |
| Instrument bars / share | 15 / 18.99% | **20 / 23.81%** |
| Block lengths (bars) | `[4,2,4,2,3]` | `[4,2,4,2,4,4]` |
| Intro / pre-chorus-2 return | 4 bars / none | 4 bars (13.33 s) / **4 bars (13.33 s, bars 63–66), then quarter-rest gap** |
| Zero-gap transitions | 0/4 | 0/5 (gaps `[4,6,4,6,4]` sixteenths) |
| Longest vocal-only run | 27 bars / 90 s | **18 bars / 60 s** |

The probe shows the pipeline can execute the opening, answers, breath points, the returned theme before chorus 2, and the closing card. It cannot make the returned theme be the singer's own phrase, cannot make a single >4-bar block, and cannot write loudness/dynamics for the peak.

## 6. Decision: W3 first; defer W2 until the written vision asks for the blocked capability

- The core vision (items 1–5, 7) is supported by the current pipeline without code changes. The blocked items (item 8, and a single block longer than 4 bars) are real limits, but they are not needed to test the v0.19 direction itself: whether the ordinary agent first writes a poem-specific vision and then makes choices that follow it.
- W3 is the direct test of that direction. W2's own pass rule also requires the *ordinary* agent's written vision to call for the new capability; that written vision is what W3 introduces. Doing W2 before W3 would risk repeating W5 (a capability added before any agent asked for it, then reverted as unused).
- Therefore run **W3 first** (one short free vision instruction before tools, no numeric rules). If W3's replays show the agent's own note asks for a chosen vocal phrase played instrumentally, or a longer single played block, and the current pipeline blocks it, then **W2** becomes the evidence-based next change (starting with "chosen vocal phrase played by an instrument" as the more poem-specific candidate). If W3's notes stay within the supported items, skip W2 and record why.
- No skill/code/bank/test edits in W1; `main` stays at v0.18.0.
