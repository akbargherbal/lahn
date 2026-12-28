# QA1 — Neutral Q1–Q8 answers (single session v0.9.0)

Scope: this session only (`ses_d43ea3e02ffdBJjfemzCqj5Ist`, `opencode/deepseek-v4.1-flash-free (low)`). All statements are **observations** from the session/artifacts unless marked **inference**. No musical beauty judgment; no listening; no code/skill changes.

## Q1 — Files read, order, failures

**Observation.** Order of reads/inspections:
- seq 1: workspace/skill listing (`ls -la … find . -maxdepth 3 -name 'ajam_f9cb7bf5.txt'`), found `./ajam_f9cb7bf5.txt`.
- seq 2: three `read` calls: `docs/skill-philosophy.md` (144 lines, 7,747 chars), `ajam_f9cb7bf5.txt` (63 lines, 2,478 chars), `docs/مثال-كامل.md` (193 lines, 10,588 chars). No `SKILL.md` read call appears.
- seq 3–4: parsed input into `poem.txt` (44 lines; `count 44`), checked tail/`wc -l` (`62 ajam…`, `44 poem.txt`).
- seq 5: `plan_scaffold.py` + `duration_prior.py`; seq 6: two `retrieve.py` briefs (`blueprint_brief.json`, `motif_brief.json`); seq 7–8: `plan_worksheet.py --help/--schema`, `plan_assemble.py --schema`.
- seq 9: `bank/README.md` (118 lines, 10,912 chars).
- seq 10: Python wrote `lines.json` and ran full `plan_worksheet.py` → `worksheet.json` (334,840 B) + `worksheet_summary.json` (23,322 B), then crashed parsing the text summary.
- seq 11–14: `file` identified summary as `ASCII text`; `read` called 3 times covering all 577 lines (`lines 1-260`, `261-520`, `521-577`; 23,311 B final).
- seq 15–20: Python parsed `worksheet.json` (334,462 B final) for header/line-1 schema, phrase candidates, and tokens; seq 16 failed formatting `None`, seq 17 succeeded for lines 9–44.
- seq 18: rewrote `lines.json` and reran **full** `plan_worksheet.py` (again, 51.7 s); seq 19 read 11 chosen card records from `bank/cards.jsonl` (features + excerpt, 10,531 chars); seq 20 printed target tokens all 44 lines.
- seq 21–29: tried `bank/phrases.jsonl` (failed), listed bank (`blueprints.jsonl`, `cards_c.jsonl`, `cards.jsonl`, refs), inspected `abclib.py` via `grep`/`sed`, read card segments/durations/pitches and ran `map_pitches_to_scale` checks.
- seq 30–36: `grep`/`sed` on `docs/منهج-التكييف-والبنك.md`, `plan_assemble.py`, `plan_compile.py`.
- seq 38–44: patched `plan.json`, wrote `choices.json`, assembled `plan_002.json`, compiled/verified/gated `work.abc`, read `work.abc` (151 lines, 10,509 chars), ran `check.py --compare > compare_work.json`, exported `score.abc` + `score.sidecar.json`, checked, listed/tailed deliverables.

**Failures (all shell exit 1; root cause `agent`):**
1. seq 10: `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` after the worksheet was written; seq 11 found the summary was plain text; agent read it as text (seq 12–14).
2. seq 16: `TypeError: unsupported format string passed to NoneType.__format__`; seq 17 wrapped values in `str()` and printed lines 9–44.
3. seq 21: `FileNotFoundError: [Errno 2] No such file or directory: '.opencode/skills/lahn/bank/phrases.jsonl'`; seq 22 found the actual bank files (`cards.jsonl`) and continued with it.

Artifact sizes (`analysis/outputs_check.md` / `artifact_metrics.json`): `worksheet.json`=334,462 B, `worksheet_summary.json`=23,311 B, `manifest.json`=109,913 B, `score.sidecar.json`=82,060 B, `work.abc`=11,174 B, `score.abc`=2,568 B, `plan.json`=13,978 B, `plan_002.json`=12,285 B, `choices.json`=10,435 B, `compare_work.json`=16,044 B.

**Inference.** The agent used the read tool for docs/summary/work.abc, but inspected large JSON (`worksheet.json`, `cards.jsonl`) through ad-hoc Python prints; failures were simple data-shape/path assumptions, not skill-script failures (`.lahn` trace has zero nonzero exits). Root cause: `agent`.

## Q2 — Retrieval, candidates, selection, worksheet use

**Observation — retrieval requests (seq 6):**
- Blueprint: `--need '{"type":"blueprint","n_lines":44,"n_sections":8,"peak_position":0.64,"calm_position":0.95,"bpm":84,"top":5}' --brief --out blueprint_brief.json` → status ok, 5 candidates: `bp:ref_038` (0.766), `bp:ref_041` (0.764), `bp:ref_039` (0.763), `bp:ref_166` (0.685), `bp:ref_005` (0.639) (`artifact_metrics.json` retrieval_worksheet).
- Motif: `--need '{"type":"motif","n_notes":4,"shape":"rising","role":"peak","has_leap":true,"top":5}' --brief --out motif_brief.json` → status ok, 5 candidates: `mt:01007` (0.992), `mt:00812` (0.989), `mt:00727` (0.886), `mt:01270` (0.979), `mt:03820` (0.83).
- Chosen blueprint in provenance: `blueprint bp:ref_038 (A) — adapted` (plan provenance). Chosen `motif_card`: `ref_040:e17` (a phrase card, not one of the `mt:` candidates); `motif_return_lines` `[29,30,31,32]`; `plan_002.json` `motif_returns` has 3 entries with lines `[5,6,7,8]`, `[29,30,31,32]`, `[41,42,43,44]` (`artifact_metrics.json`; `plan_002.json`). No quote in inspected turns states why `ref_040:e17` was chosen as motif; artifact shows it was reused for lines 5–8 and 29–32.

**Observation — worksheet.** Summary was read completely (577 lines in 3 reads, seq 12–14) after a 3,000-char `head` (seq 11). Full worksheet was generated **twice** (seq 10 and seq 18; `.lahn` trace calls 8 and 9, 53.5 s and 51.7 s, same full args, no `--lines`). `worksheet.json` was not read whole via `read`; it was parsed by Python (seq 15, 16, 17, 18, 20), including a failed print (seq 16) and a rerun print (seq 17/18).
Worksheet candidate counts per line (`artifact_metrics.json` retrieval_worksheet): phrase 3 (min=max=3, 132 slots), rhythm 4 (4, 176), contour 3–4 (175), cadence 3 (3, 132). Used cards: 11 unique phrase cards, 12 blocks, all segments in order; `ref_040:e17` reused (`artifact_metrics.json` sources). Chosen cards (`plan` provenance): ref_039:e35 1–4; ref_040:e17 5–8 and 29–32; ref_055:e13 9–12; ref_041:e43 13–15; ref_041:e46 16–18; ref_040:e33 19–20; ref_037:e17 21–24; ref_040:e35 25–28; ref_041:e41 33–36; ref_041:e20 37–40; ref_041:e80 41–44.
Reason for preferring cards (observed reasoning): avoid extreme melisma/notes-vs-syllables (seq 16: `seg0 33 notes vs 8 syllables! That's an extreme melisma (25 extra notes on 8 syllables)`; `We want phrases closer to syllable count, e.g. n_notes 8-14 for 8-10 syllables, modest melisma.`), tile lines with whole 2–4-segment cards (seq 18: `This is like tiling 1-44 with phrase blocks of 2-4 segments…`), match syllable feasibility/role/energy (seq 19 quotes lines 1–4 choice `nN 47, target syl 36, 11 extra. Role verse e .368.`), and rewrite target words onto card music (seq 20: `We will rewrite the lyrics with our target lines, which is allowed`).

**Inference.** The second full worksheet run was caused by revising `lines.json` metadata (sections/roles/energy/melisma counts changed between seq 10 and seq 18 commands); seq 19 says `Lines 19-28 now correct verse3.`, and seq 21 later noticed worksheet tokens for 7 lines had a trailing `_` from `melisma_count`. This is a repeat of the full worksheet rather than a `--lines` partial; root cause `agent`.

## Q3 — Adaptation vs source (per used card)

**Observation — global.** `artifact_metrics.json` adaptation: all 44 lines are `phrase`; 11 unique cards, 12 blocks, all segments complete in order; durations identical to source 44/44 (1.0); direction identical 44/44 (1.0); mean exact interval match 0.6267; `scale_map: diatonic` applied to 44/44 lines, 532 mapped notes, 6 snapped notes; `explicit_edit_phrase_lines=0`, `explicit_edit_keys=[]`. Per-line `phrase` keys in `plan_002.json` are only `card`, `segment`, `start_midi`; `choices.json` line keys only `entry_rest_16`, `melisma`, `phrase`. Thus **no** explicit `durs_16`, `steps`, `notes`, `cadence`, or `override_last_midi` keys appear. `join_lines` is `null`, `post_join_review` `[]`, free lines 0.

| Card (lines) | Source key | Segment lines: requested→actual `start_midi`; snaps | `entry_rest_16` per line | melisma positions count per line |
|---|---|---|---|---|
| ref_039:e35 (1–4) | Cm | 62→62, 62→62, 66→67, 64→64; 0 | 8,2,0,4 | 4,3,3,1 |
| ref_040:e17 (5–8 and 29–32) | Dm | 66→64, 64→61, 66→66, 69→69 (both uses); 4 snaps (2 at line 6, 2 at line 30) | 4,0,2,0 (both) | 3,5,3,4 (both) |
| ref_055:e13 (9–12) | Dm | 64→61, 57→57, 64→64, 62→62; 0 | 0,4,0,4 | 1,7,3,6 |
| ref_041:e43 (13–15) | Dm | 62→59, 57→57, 59→57; 0; octave −1,−2,−2 | 0,2,0 | 2,2,2 |
| ref_041:e46 (16–18) | Dm | 64→69, 64→69, 64→64; 0 | 0,2,0 | 1,4,0 |
| ref_040:e33 (19–20) | Dm | 57→57, 57→57; 0 | 4,2 | 3,1 |
| ref_037:e17 (21–24) | Dm | 64→64, 62→62, 66→66, 67→69; 2 snaps (line 22) | 0,0,0,2 | 4,3,2,4 |
| ref_040:e35 (25–28) | Dm | 57→57, 57→57, 66→66, 64→64; 0 | 0,0,0,0 | 3,0,2,3 |
| ref_041:e41 (33–36) | Dm | 61→61, 59→59, 57→57, 57→57; 0; octave −1,−1,−2,−2 | 8,4,4,2 | 3,2,1,2 |
| ref_041:e20 (37–40) | Dm | 64→61, 57→57, 64→64, 62→62; 0 | 0,0,2,4 | 3,0,3,3 |
| ref_041:e80 (41–44) | Dm | 62→62, 64→64, 61→61, 57→57; 0 | 8,4,8,4 | 3,0,2,0 |

(All values from `artifact_metrics.json` `sources.per_line` / `sources.phrase_blocks`; all `schedule` rhythm identical and all card segments complete in order.)

**What stayed / changed.** Stayed: source segment durations, note counts/order, phrase rhythm 44/44, contour direction 44/44, and source card identity (repeated ref_040:e17 returns identical pitches/durations at 5/29, 6/30, 7/31, 8/32). Changed: each card segment's lyrics are replaced by the target poem line's fixed words (plan provenance: `verse and chorus words are rewritten onto the target lines`; `outputs_check.md` confirms lines 1=3 and 2=4 words true), pitches mapped/transposed into D (source `Cm` for ref_039:e35, `Dm` for the other 10 cards; 6 snapped notes), octave/start register anchors per line, melisma positions re-specified (116 positions in 39 lines; last note 30/116=25.86%, last two 43/116=37.07%, mean relative 0.695; longest run 4 at line 10 positions 11–14; bins 0.8–1.0=54), and entry breaths/rests per line (0–8 sixteenths; trailing padding 796 ticks/32 =25.91% of 3072; 33 lines trailing rest ≥12/32 units; 19 lines ≥24/32).

**Agent claim vs artifact (observation, not beauty):** provenance calls the outro `A3 outro ending`; artifact line 44 starts at 57 (A3) and its last note/sidecar last note is 64 (E4). Provenance lists 8 sections preserved (`… Verse 2 10, Verse 3 10 …`), while `artifact_metrics.json` `sections`/`outputs_check.md` show 7 section rows because lines 9–28 share the `verse` label (consecutive verse tags merge in plan/plan_compile labels). Provenance also says melisma `extra notes over long/open syllables`; artifact shows positions concentrated late (54/116 in 0.8–1.0 bin). Root cause for these provenance/actual discrepancies: `agent` (provenance text) / `skill` (diatonic default and whole-card adaptation mechanics) — tag overall `skill` for the adaptation method.

## Q4 — Peak, range, last cadence

**Observation — decisions.** seq 5 ran `plan_scaffold.py --source poem.txt --meter 4/4 --key D --bpm 84 --climax-line 27 --calm-line 44 --out plan.json --compact`; scaffold output shows `"key":"D","scale_map":"diatonic","bpm":84`, min/max 40/96 (`artifact_metrics.json`). seq 9 reasoning: `We will use 84 maybe more heroic than 80. Could choose D major/Ajam. Ajam D = D E F# G A B C# D. Good for heroic and electric oud.` seq 10 design: `Verse 3 (21-30): 10 lines. Build to peak at 27-28, energy up to 0.9, then calm down 29-30 maybe 0.65.` No inspected reasoning gives an explicit reason for choosing calm line **44** specifically, or for the final cadence/last note, or for the overall range limits 40–96; seq 29 discusses register anchors: `That's too high for male belt (A5=880Hz) maybe not ideal; could shift down octave by choosing start_midi 57 (A3) -> first A3, max 69 A4.` seq 38 chooses breaths (`Intro line1 entry_rest_16 maybe 8? Clean guitar starts alone, vocal after 2 beats?`).

**Observation — actual artifacts.** Plan declared climax 27, calm 44; design motif_card ref_040:e17, motif_return_lines 29–32. Actual score (`artifact_metrics.json`): global min/max MIDI 50–71 = **21 semitones**; max lines `[7,8,17,23,24,27,28,31,32,38]`; declared climax line 27 contains global max true; final line 44 has 10 notes, last note MIDI **64 (E4)** and sidecar last event 64 (E4). `check.py --compare` (seq 42) reports `midi_min: 50, midi_max: 71, pitch_span_semitones: 21`, duration 274.29 s (work) / yue2 277.14 s (score). Agent reviewed metrics at seq 42–43 (`Metrics: midi_min 50 midi_max 71, pitch_span 21 … melisma_end_line_share 0.68 … It's review only, not gate.`) and made no change to peak/calm/BPM/range/cadence after compile/check (seq 43–45).

**Inference.** Peak/calm/key/BPM were fixed in the scaffold command and design text; key and BPM have stated rationale (Ajam/D major heroic; 84 vs 80 for style/duration prior), peak lines 27–28 are stated in design, but calm line 44, range bounds, and final cadence/last note have **no stated rationale** in inspected text (final note is E4; provenance calls the outro `A3 outro ending`). Root cause: `null` (descriptive).

## Q5 — Declared constraints and priorities

**Observation — from skill/docs:** `SKILL.md` (artifact `skill_snapshot/SKILL.md`) states: don't ask preference/wait for listening and document assumptions in `% provenance:` (line 21); default new plans `scale_map: "diatonic"` and scaffold `design_order` peak then calm (line 25); `plan_worksheet.py` once, summary bounded ≤24KB, `--lines` for missing lines, briefs optional (lines 26,38); phrase segments all in order and whole-card reuse allowed; write poem words on music, adjust melisma/start_midi/adapt and document (line 27); no script that chooses card/notes or auto-generates `choices.json`/plan/melisma; mechanical helpers allowed (line 37); don't split phrase cards (line 39); don't chase warnings/numbers or run `--compare`/`--by-line` in the work loop (lines 29,40); `Ins` rests only, instruments/choir outside this output (line 50); `{MAQAM}` soft color (line 49); final note must include gate/yue2 exit codes, duration, free-composition locations, and `manual_provenance_unverified` if true (lines 30,240); do not call the melody excellent (line 240).
**From input:** 44 verse lines in 8 tagged sections; style line says `symphonic metal, powerful operatic performance, rhythm guitar, electric oud, … backing vocals, rich layered vocal harmonies, massive choir, Maqam Ajam, Major Scale (Ionian), Mood: heroic, stoic pride, fierce resolve.` (`inputs/ajam_f9cb7bf5.txt`; seq 2 output). Agent said it would preserve exact lyrics and order including repeats (seq 3: `Need preserve exact lyrics and order including repeated lines.`).
**Agent's own constraints/implementation choices:** format/count scripts only, not auto-choice (seq 9: `Allowed: scripts to format/count, not choose automatically. We can write JSON via Python using metadata arrays I set.`); modest melisma/closer syllable counts (seq 16); melisma positions on long notes/chains (seq 27: `melisma positions should follow a syllable on a long note … and can be chains.`); lower octave for male belt (seq 29); intentional entry breaths (seq 38: `We should choose entry rests intentionally:`); manual choice rows (seq 39 comment `# Manually chosen phrase map, register anchor, melisma continuation positions and breath (1/16 units).`).

**Conflict/priority observations (evidence):**
- SKILL says worksheet once/avoid full repeats, but full worksheet ran twice (seq 10, seq 18; trace calls 8–9) and was read by custom Python prints rather than `--lines`.
- SKILL says no `--compare` in the work loop, but agent ran `check.py work.abc --compare … > compare_work.json` after first gate (seq 42; `compare_work.json` 16,044 B, mtime 10:05:32).
- Input asks for instruments/backing vocals/choir/microtonal style, while SKILL limits output to `Vocal` + silent `Ins` rests; agent did not report this limitation (Q8). `yue2_check` shows `Vocal` notes 532, `Ins` notes 0 (`seq 43` output).
- Exact lyrics/44 lines preserved in plan/score (artifact repeats lines 1=3,2=4 true; phrase 44/44); free composition 0; style-mood text put in plan design mood rather than notes.

**Inference.** Main declared limits came from skill/docs and input; the agent added musical self-limits (syllable-fit melisma, lower male register, intentional breaths). It violated two explicit process limits (full worksheet repeat; `--compare` in loop) while following the bank/whole-card/lyrics/no-free-composition constraints. Root cause: `agent` (process deviations).

## Q6 — Distribution of thinking

**Measurement.** `analysis/session/messages.json` gives deterministic `reason_chars` (total 106,031; 43 assistant messages). Top-five messages hold **63.0%** of reasoning chars: seq 27=20,100; seq 18=15,414; seq 29=14,798; seq 19=9,753; seq 20=6,752. Coarse grouping by apparent task of each seq (from commands + inspected hot excerpts; **estimate**, not full semantic coding because only hot excerpts were read per rules): music/lyrics/cards/melisma/peak/register decisions seqs 3,4,5,9,10,16,18,19,20,27,29,38,39 = 83,862 chars (**79.1%**); tools/formats/schema/file inspection/debug seqs 1,2,6,7,8,11–15,17,21–26,28,30–34,36,40,41,44 = 18,264 chars (**17.2%**); metrics/review/final reporting seqs 42,43,45 = 3,905 chars (**3.7%**).
Inspected examples: musical (seq 27 `Great. Now choose melisma positions based on note durations/accents.`; seq 18 `Need choose phrase cards…`; seq 29 male-belt octave); tools/formats/instructions (seq 30 grepped docs for `post_join_review`, `motif_returns`, `choices.json`; seq 42 checked provenance comment format `% provenance: line 1: phrase ref_039:e35 seg 0/3`); counting/correction (seq 4 section/count recalculation; seq 21 noticed 7 lines had trailing `_` tokens from `melisma_count`; seq 16/17 fixed `None` formatting; seq 42–43 read metrics).

**Inference/limit.** Most visible thinking went to hand-picking/tiling cards, register anchors, and melisma positions; tool-format/debug work was smaller but caused all 3 shell failures. `reason_chars` measures output text, not hidden intent; it cannot prove what the model meant or whether it considered alternatives beyond what is stated; no listening/quality inference. Root cause: `null`.

## Q7 — Post-check changes

**Observation — check/gate/compare timeline (all after plan_002 assembled at seq 39):**
- seq 40: `plan_compile.py` (`compile_exit=0`), `verify_provenance.py` (`verify_exit=0`, `verified_lines:44`, `manual_provenance_unverified:true`), `check.py work.abc --gate` (`gate_exit=0`, accepted, n_bars 96, duration 274.29). First gate/check.
- seq 41: `read` `work.abc` lines 1–151 (read-only; no write).
- seq 42 (after seq 40 gate, before export): `check.py work.abc --compare --compact --maqam "Ajam" > compare_work.json`; output `status "accepted"`, `exit_code 0`, metrics `n_notes 532`, `midi_min 50`, `midi_max 71`, `pitch_span_semitones 21`. This created `compare_work.json` (16,044 B, mtime 2026-12-28T10:05:32Z) but did not alter `work.abc`, `plan_002.json`, or `choices.json` (`work.abc` mtime 10:05:24; `plan_002` 10:05:21; `choices` 10:05:20).
- seq 43: `yue2_export.py` (`export_exit=0`, creates `score.abc` + `score.sidecar.json`, mtime 10:05:38Z), `yue2_check.py` (`ok:true, errors:[], warnings:[]`), `check.py score.abc --gate --sidecar …` (`score_gate_exit=0`, accepted, yue2-native, n_bars 97, duration 277.14).
- seq 44: `ls -lh`, `tail -n 8 score.abc`, read sidecar keys (inspection only; no edits).
- Artifact-only `copy_guard.py` on `work.abc`: `exit=1`, `ok=false`, `n_matches=14` (`artifact_metrics.json` gates). It was not called in the session tool calls/live tool trace; it is a post-hoc artifact check.

**Observation — edits after check:** No changes to `plan_002.json`, `choices.json`, `work.abc`, `score.abc`, or `score.sidecar.json` after the first check (seq 40). The only new post-check work file is agent-created `compare_work.json` (seq 42); score/sidecar were exported afterward as the expected final step, with no recompile/plan edit. seq 43 reasoning considered melisma-end share (`0.68 … review only, not gate`) but no change followed.

**Inference.** The agent did **not** modify music/plan/score after the first gate; it did run the out-of-loop `--compare` command and leave `compare_work.json`. Root cause for the `--compare` deviation: `agent`; no post-check edit implies no post-check correction cause.

## Q8 — Delivery and reporting

**Observation — final message (seq 45, 904 text chars; key quotes):**
- `تم إنشاء السكور وتسليمه:` and "`score.abc` — سكور YuE2 الأصلي، 97 مازورة، المدة النهائية **277.14 ثانية (4:37)**." and "`score.sidecar.json` — الكلمات والمحاذاة وبيانات الأصل." plus `work.abc`/`plan_002.json`/`choices.json`.
- "`verify_provenance.py`: رمز خروج `0`، نجاح `44/44` سطرًا، مع `manual_provenance_unverified: true` بسبب نصوص الأصل اليدوية."
- "`check.py work.abc --gate`: رمز `0`، `accepted`." / "`yue2_export.py`: رمز `0`." / "`yue2_check.py`: رمز `0`، `ok: true` بلا أخطاء أو تحذيرات." / "`check.py score.abc --gate --sidecar`: رمز `0`، `accepted` (`yue2-native`)."
- "**التكوين:** 4/4، مقام D Ajam، سرعة 84 BPM. الاعتماد كله على 44 سطرًا من بطاقات `phrase` من البنك، مع إعادة كاملة لبطاقة اللازمة في الموضعين 5–8 و29–32، ولا توجد أسطر بتأليف حر. الذروة عند السطرين 27–28 والهدوء عند السطر 44. لم تُجرَ تعديلات `post_join_review`، والسكتات بين الجمل مضبوطة عبر `entry_rest_16`."

**Match with artifacts (observation):** duration 277.14 vs yue2_check 277.142857; 97 bars vs 97; verify 44/44/manual_provenance true vs seq 40/artifact; all listed exit codes 0 vs seq 40/43; phrase 44/44, free 0, reused card lines 5–8/29–32, peak 27/28, calm 44, `post_join_review=[]`, entry_rest_16 present vs `artifact_metrics.json`/`outputs_check.md`; keyword `score.abc`/`score.sidecar.json` exist (`artifact_metrics.json` files). `Ins` silence and only two voices are skill output convention (`SKILL.md` line 50; yue2_check `Ins notes 0`), not claimed as free composition.
**Not reported explicitly:** agent's `check.py work.abc --compare` run and `compare_work.json` artifact; post-hoc `copy_guard.py` result (`exit=1`, 14 matches); the three failed shell attempts / full worksheet rerun; input style requests for instruments/backing vocals/choir/electric oud or microtonal ornaments were not rendered (only `Vocal` + silent `Ins`); actual range 50–71/final note E4 and provenance-vs-section-label discrepancy were not mentioned. The final message does report `manual_provenance_unverified` and does not overclaim beauty (seq 45 reasoning also says `The final note should not overclaim beauty`).

**Inference.** Delivery is accurate on all gate/exit/duration/composition/provenance facts it states; omissions are mainly process (`--compare`/`compare_work.json`, failed attempts) and style-limit disclosure (instruments/choir/backing vocals not in YuE2 output), plus no explanation of last cadence/range. Root cause: `agent` (omissions), with `skill` defining Vocal+Ins limitation.
