# HA2 — Rival explanations R1–R4 and missed causes (single session v0.8.0)

**Scope:** only `sessions/session_v080.json` (`ses_d46d31b2affdgGdEyLibaNW6cy`; `opencode/deepseek-v4.1-flash-free (low)`, agent `build`). No other session or score. Evidence uses seq + quote (≤300 chars) or artifact/code number. **Observation** is what the log/artifact shows; **inference** is interpretation. No musical beauty judgment; no fixes proposed.

## R1 — Model tendency toward safe, local, equally-valid choices

- **Observation (trace):** at seq 33 the agent accepted a non-candidate card by fit: `"is it allowed to use a card that wasn't a candidate for line30? Sure, the bank is available and the card fits length 9"`.
- **Observation (trace):** after compiling, it chose a safe compliance path for motif metadata: `"Since motif brief mt:01007 was chosen but not actually used for a note-level return, I should either record a genuine motif return or leave it out honestly."` (seq 48); later it recorded a motif found in the compiled notes and wrote `"maybe also mention L27 peak? No, don't fabricate."` (seq 56).
- **Observation (trace):** melisma placement was chosen by a simple local rule: `"We'll choose intuitive spots: line endings often, plus one internal long vowel."` (seq 24). It also followed skill machinery substantially: worksheet via `work/lines.json` (seq 9), provenance/gate checks (seq 37, 63), and final gates (seq 65).
- **Inference:** some choices fit R1 (fit-by-length, safe/after-the-fact metadata, line-ending default), but the same trace shows heavy skill compliance; this one trace cannot separate model tendency from H1/H2/H6/H9 wording or task structure. **R1 verdict:** plausible contributor, not separable; keep open, root cause `agent`/model (metadata: variant `low`) vs `skill` wording.

## R2 — Poem tags or style prompt caused the long sung intro or absent instrumental

- **Observation (artifacts):** style-prompt instrument words are `['guitar','oud','rhythm','choir','backing vocals']`; the poem has `[Intro | single clean guitar | close-mic'd, plate reverb, short decay]`. Artifact numbers: `intro_lines [1,2]`, `intro_bars 4`, `first_line_entry_rest_16 8`, `first_vocal_onset_seconds 1.2`; score has `Ins notes 0 / 98 bars`, all rest bars (`artifact_metrics.json` R2/H8; `outputs_check.md`).
- **Observation (trace):** the agent parsed the input literally: `"Intro 2, verse1 2, chorus 4, verse2 10, verse3 10, chorus 4, verse4 10, outro 2 = 44 lines. Repeated intro/verse1 and chorus."` (seq 3). Intro lines 1–2 use phrase card `ref_038:e02` (role `calm`) with line 1 `entry_rest_16: 8` (`choices.json`).
- **Observation (trace):** the agent explicitly scoped instruments to style text: `"rhythm guitar / electric oud / choir / symphonic-metal arrangement belongs to the style and is not written into the vocal line; Ins is rests only"` (seq 27 provenance).
- **Inference:** instrument words in the style prompt/tag did not cause the absent instrumental; the agent deliberately left `Ins` silent under the skill's rests-only rule (H8), root `skill` plus `agent` compliance. The 4-bar intro is two sung lines from the input's `[Intro]` tag (duplicated later as Verse 1), not a style-prompt instrumental intro; first vocal onset is 1.2 s. **R2 verdict:** not supported as cause; input structure (`input`) explains the intro lines, `skill` rule explains silent `Ins`.

## R3 — Bank material itself is not memorable or hook-like

- **Observation (artifacts):** 15 chosen cards, all `unit_type: phrase`; roles `{verse:12, calm:1, closing:1, hook:1}`; mean `n_lines 2.667`, `n_notes 35.0`, `n_melisma 8.667`, `range_semitones 8.66`, `leap_gt4_share 0.056` (`used_cards.json`; `artifact_metrics.json` R3).
- **Observation (artifacts):** worksheet offered 3 phrase candidates for each refrain line (lines 5–8 and 29–32) (`artifact_metrics.json` R3). On line 5 the top candidates included hook cards `ref_039:e04` (score 0.861) and `ref_041:e61` (0.835), with verse card `ref_038:e19` (0.833) third (`outputs.zip: work/worksheet.json`). Chosen: lines 5–7 `ref_038:e19` (role `verse`, `section_type: Verse 2`, energy 0.865); lines 31–32 `ref_150:e71` (role `hook`, `section_type: Chorus`, energy 0.892); lines 8, 29, 30 are bank parts (`used_cards.json`; `artifact_metrics.json` H1).
- **Inference:** the bank offers varied features and hook cards were available; whether the cards or the resulting score are "memorable" needs listening and cannot be proven from trace/artifacts. No auditioning here. **R3 verdict:** undetermined; listening part left open; possible root `bank`/`input` (offered material) plus `agent` selection, not decidable without listening.

## R4 — Agent ignored cards and wrote explicit notes

- **Observation (artifacts):** `phrase_line_share 0.9091` (40/44), final line sources `{"phrase":40,"parts":4}`, `free_lines 0`, `full_bank_lines 44`, `partial_bank_lines 0`, `bank_note_share 1.0`, `explicit_phrase_edit_lines 0`, `phrase_blocks 15 / unique cards 15 / reused {}` (`artifact_metrics.json` H1/H3/R4; `outputs_check.md`).
- **Observation (trace):** agent built `work/lines.json` and ran `plan_worksheet.py` (seq 9); wrote `work/inspect_cards.py` (seq 19); inspected/replaced cards (seq 21–23, 29–31, 33–34); wrote phrase-card choices (seq 27); compiled and verified (seq 37, 63). Delivery says: `"المصدر: 44 سطرًا من البنك (`full_bank_lines: 44`)، منها 40 سطرًا بمقتطفات لحنية كاملة المقاطع، والأسطر 8 و26 و29 و30 وصلات بنكية"` (seq 67).
- **Inference:** the 4 non-phrase lines use rhythm/contour/cadence bank cards, not free writing. **R4 verdict:** refuted; agent relied on bank cards throughout (root `agent` behavior is card-based, not explicit-note writing).

## Missed causes not in H1–H9 (actual in this session)

### M1 — Cadence-card semitone steps bypass scale mapping, producing a chromatic note (`tool`/`skill`)

- **Observation (trace):** at seq 59: `"In D major, step of 2 semitones from D down is C natural, whereas diatonic step down from D is C# (1 semitone)."`; at seq 60: `"Only real bad is L8 pos 8 = 72 (C natural). Fix line 8 cadence."`
- **Observation (code):** `skill_snapshot/scripts/plan_compile.py:752-779` subtracts cadence `csteps` directly from MIDI (`cpitches[i] = cpitches[i + 1] - csteps[i]`) without the `map_steps_to_scale` call used for contour at lines 691–694; worksheet cards use semitone steps (e.g. `yt_cd:00012 [0,2]`, seq 58/59).
- **Observation (trace/artifact):** line 8 cadence was edited from `yt_cd:00015` to `yt_cd:00013` (seq 61 edit); after rebuild, seq 64 reports `bad_count 0`, line 8 pitches `[67,76,74,76,73,74,76,76,76,74]`; final score is diatonic.
- **Inference:** this is a real tool/skill near-miss that caused an extra edit/recompile cycle before delivery. Root cause `tool`/`skill` (cadence handler lacks scale-aware mapping; agent caught and fixed the note). It is not H1–H9.

### M2 — Hand-authored per-line energy/shape metadata drove worksheet lookup (`agent`)

- **Observation (trace):** seq 9 inline Python writes `work/lines.json` with explicit per-line arrays: `"energy={1:.32,2:.36,3:.58,4:.60,5:.88,6:.82,7:.86,8:.90,9:.68,10:.72"` and `shape={1:'arch',2:'falling',3:'arch',4:'falling',...}` (seq 9 cmd), then runs `plan_worksheet.py --input work/lines.json` (seq 9; artifact `outputs.zip: work/lines.json`, 8,120 bytes).
- **Inference:** candidate retrieval was pre-shaped by 44 agent-chosen energy/shape values before any line choice; this is distinct from H9 register/climax (it is worksheet input metadata). Root cause `agent` (hand-built input choosing line-level musical targets); contributes to line-by-line rather than section-level planning. No separate defect is measured here, but the mechanism actually appears.

### M3 — Chorus material is split across a verse-role card, bank parts, and a hook card (`agent`, with H1 interaction)

- **Observation (artifacts):** first chorus lines 5–7 use `ref_038:e19` (role `verse`, `section_type: Verse 2`), line 8 uses bank parts; second chorus lines 29–30 use bank parts, lines 31–32 use `ref_150:e71` (role `hook`, `section_type: Chorus`) (`used_cards.json`; `artifact_metrics.json` H1). Worksheet line 5 ranked two hook cards above `ref_038:e19` (scores 0.861, 0.835 vs 0.833; `outputs.zip: work/worksheet.json`). After the card-reuse error at seq 28, seq 34 edit replaced lines 29–31 (`ref_038:e19`) with parts + `ref_150:e71`.
- **Inference:** card reuse failure (H1) forced a replacement, but the first chorus already used a verse-role card despite higher-scored hook candidates being offered; selection/role mixing is an additional cause of uneven chorus identity, distinct from H1 alone. Root cause `agent` selection plus `skill` card-grammar/reuse constraint. No listening claim.

### M4 — Context compaction mid-review split the task into two phases (`harness`; effect uncertain)

- **Observation (artifact/trace):** `cheap_report.md §2`: peak prompt 169,313 at seq 46; automatic compaction at seq 47 (summary 16,975 chars). Seq 48 reasoning: `"Let me pick up where I left off."` The late motif/provenance scan, line-8 cadence fix, and rebuild occur at seq 48–63.
- **Inference:** compaction is a real harness event that precedes late provenance edits and rework; this session cannot show it caused a musical or structural defect. Root cause `harness` (context limit); keep as contributing/open, not proven cause.

## Limits

- One session only; no listening/auditioning; no musical beauty judgment.
- R1 cannot be separated from skill text or task structure; R3 "memorable" remains a listening question.
- Artifact facts are from `outputs_check.md`/`artifact_metrics.json`/`used_cards.json` and `outputs.zip`; trace quotes are from selected hot turns only.
