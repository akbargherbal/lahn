# QA1 — Neutral Q1–Q8 answers (one session only: dsl_01)

Session: `ses_d42197884ffdhW4eo52KjSTp30` — `opencode/deepseek-v4.1-flash-free (low)`, 46 messages, 57 tool calls, wall 362.1s, tool time 217.9s (`analysis/session/messages.json`, `analysis/cheap_report.md`).
Observation = literal trace/artifact; Inference = interpretation. No beauty judgment; no listening.

---

## Q1 — Files read, order, failures

**Observation**
- First reads (full): `SKILL.md` (seq 1, 34,676 chars, 254 lines), skill-tree `find` listing (seq 1, 26,336 chars), then at seq 2 `docs/skill-philosophy.md` (7,748), `docs/مثال-كامل.md` (12,910), `bank/README.md` (15,056), and the input `ajam_f9cb7bf5.txt` (2,479 chars, 63 lines).
- At seq 3 the agent extracted the poem to `poem.txt` (44 lines) with inline Python; seq 4 ran `plan_scaffold.py` → `plan.json`; seq 5 ran `retrieve.py` for blueprint/motif briefs plus `plan_assemble.py --schema` and `plan_compile.py --schema`.
- At seq 6 it read `docs/المكتبي-والاسترجاع.md` lines 1–180 (13,405 chars), `plan_worksheet.py --help`, and made phrase + intro-instrument retrieve calls. Seq 7 read `plan_worksheet.py --schema`.
- At seq 8 it built `lines.json` (10,202 B) and ran the worksheet, writing `worksheet.json` (336,161 B) and `worksheet_summary.json` (23,442 B). At seq 9 it read `worksheet_summary.json` in full (26,292 chars, 577 lines: reasoning "Need parse full summary. It's 23KB manageable. Let's read entire.").
- The 336 KB `worksheet.json` was **never printed whole**; it was queried selectively with inline Python at seq 10, 11, 12, 14, 15, 16, 19, 20 (and seq 13 listed phrase ids for lines 41–44).
- Code reads: `plan_assemble.py` lines 154–300 (seq 23), lines 44–54 (seq 25), grep (seq 22/24); `plan_compile.py` grep/lines 250–290 and 800–840 (seq 33/34). Agent round-tripped `work.abc`: seq 31 lines 1–120, seq 36 lines 1–90, seq 40 lines 218–226, seq 41 lines 105–300.
- `manifest.json` (150,097 B) was written at seq 29 but **never printed/read**; only the compact compile summary was read. `score.sidecar.json` (92,421 B) was not read whole; at seq 43 only selected keys/summary fields were printed. `choices.json` (9,870 B) was written whole with `write` at seq 27.
- **Only failure:** seq 12 `shell` exit 1 (inline Python `StopIteration`) because the agent looked up phrase id `ref_152:e08` on line 41 when it belongs to line 42. Recovery: seq 13 listed real phrase ids for lines 41–44; seq 14 reasoned "Ah earlier table said L41 ref_152:e08 due to bug in my computation? It listed candidates from L41 and looked ahead to L42 for segment notes, but p id ref_152:e08 shown at L42, not L41. I misread."; seq 15 re-ran the corrected map (exit 0). All other tool commands returned exit 0 (or no exit for read/write). Seq 30 and 32 are harness Code-Mode catalog notices, not agent errors.

**Inference:** Reading was broad at skill/document level (full SKILL, three docs, bank README) and disciplined on bulky plan artifacts (no full worksheet/manifest/sidecar dump). Root cause of the single failure: **agent** (bad lookup in its own inline script), repaired immediately. `root_cause: agent`.

---

## Q2 — Retrieval, worksheet, selection, instrument

**Observation — retrieve requests and results**
- Blueprint (seq 5): `{"type":"blueprint","n_lines":44,"n_sections":8,"peak_position":0.72,"calm_position":0.98,"bpm":92,"top":4}` → 4 candidates: `bp:ref_037` (0.768), `bp:ref_041` (0.749), `bp:ref_126` (0.697), `bp:ref_005` (0.654) (`outputs.zip:blueprint_brief.json`). Chosen `bp:ref_037`; seq 6: "Interesting blueprint ref_037 exactly matches section structure 2,2,4,10,10,4,10,2, total 44! Great use bp:ref_037 adapted; peak line 38 in blueprint, but our chosen 32."
- Motif (seq 5): `{"type":"motif","n_notes":4,"shape":"rising","role":"peak","has_leap":true,"top":4}` → `mt:01007` (0.992, steps 5-0-0), `mt:00812`, `mt:00727`, `mt:01270` (`outputs.zip:motif_brief.json`). Chosen `mt:01007`; seq 27: "constructed line 27 contour ct:ref_010:L23 starts [5,0,0,2,0,3...] which literally contains motif steps [5,0,0]"; `motif_returns` = `[{"lines":[27]}]`.
- Phrase retrieve (seq 6): `{"type":"phrase","role":"peak","energy":0.85,"n_syllables":12,"shape":"arch","top":5}` → candidates `ref_010:e36`, `ref_008:e59`, `ref_052:e31`, … (seq 6 output). **None of these 5 was used**; final phrase cards all came from the worksheet. No reason stated for skipping them (inference: worksheet offered per-line exact-fit cards and multi-line phrase blocks).
- Instrument retrieves (3 calls): intro `{"type":"instrument","role":"intro","tiers":"A,C"}` (seq 6, 4 candidates incl. `ip:ref_001:001`, `ip:ref_002:001`, `ip:ref_003:001`, `ip:ref_004:001`); outro `{"type":"instrument","role":"outro","tiers":"A,C","max_bars":2,"top":5}` (seq 17: `ip:ref_004:011`, `ip:ref_017:009`, `ip:ref_018:018`, `ip:ref_019:011`, `ip:ref_026:009`); outro low `{"type":"instrument","role":"outro","tiers":"A","max_bars":2,"register":"low","top":5}` (seq 17: `ip:ref_068:009`, `ip:ref_070:022`, `ip:ref_115:016`, `ip:ref_135:013`, `ip:ref_093:012`). It also inspected 3 bank card records directly at seq 18 (`ip:ref_003:001`, `ip:ref_115:016`, `ip:ref_004:001`).

**Observation — worksheet and choices**
- `plan_worksheet.py` was run once for content at seq 8 (`--input lines.json --blueprint-brief blueprint_brief.json --motif-brief motif_brief.json --out worksheet.json --summary --brief --compact`); earlier calls were `--help` (seq 6) and `--schema` (seq 7). No `--lines` re-run; no second full worksheet.
- Summary read in full (seq 9). Full worksheet totals (`outputs.zip:worksheet.json`): 132 phrase candidates, 171 rhythm, 176 contour, 132 cadence across 44 lines (3 phrase candidates per line max field avg). `header.scale_map = "chromatic"` vs plan `diatonic`; seq 9: "Summary says header scale_map=chromatic? Input didn't specify scale map, worksheet default chromatic maybe. But plan uses diatonic. Fine."
- Final selection (`outputs.zip:choices.json`, `analysis/outputs_check.md`): 14 unique phrase cards / 41 phrase uses, each run starting segment 0 in order (14 runs, all `complete: true`). `ref_150:e67` reused at lines 5–8 and 29–32 (chorus return). Three lines not covered by phrases were built from bank rhythm+contour+cadence: line 27 (`rt:01159` + `ct:ref_010:L23` + `cd:00031`), line 28 (`rt:01389` + `ct:ref_038:L40` + `cd:00031`), line 44 (`rt:01213` + `ct:ref_051:L36` + `cd:00062`).
- Stated reasons: seq 10 "If choose phrase for line 5 segment 0, then must use segment 1 on line 6, segment2 on line 7, segment3 on line 8 consecutively. That is ideal for chorus lines 5-8 using ref_150:e67." Seq 12: "We need select blocks non-overlapping covering maybe 30+ lines. Phrase cards average excess 2-8 melisma per line; that's hyper-melismatic but style asks melismatic, tarab." Seq 14: "Then line 44 final alone rhythm+contour/cadence with exact 12 notes and 2 melismas; can end on D."
- Instrument decision: initially favored `ip:ref_003:001` for intro (seq 18: "ip:ref_003:001 (Cm, 4/4, 2 bars, 10 notes, rest 0.375) gentle clean guitar. Choose ip:ref_003:001 intro."), then after inspecting card fields switched at seq 19: "Intro ip:ref_003:001 starts high (75-79) and has long first bar rest 3 beats then two e; could be clean guitar. ip:ref_004:001 is more melodic arpeggio in Dm, 3 bars; start 62 good for guitar, 26 notes." Quote seq 19: "We'll choose ip:ref_004:001 for intro start 62, and ip:ref_115:016 for outro start 62." It considered interludes but did not add one (seq 19: "Could also add interlude between Verse 4 and Outro or between Verse 2 and Verse 3 to give instrumental breathing; but style has symphonic metal, electric oud. Yet skill says instrument single line only; adding interludes could be nice." Also "Need not overdo. Intro/outro from explicit tags sufficient.").
- Instrument blocks in plan: intro before line 1 (`ip:ref_004:001`, start_midi 62), outro after line 44 (`ip:ref_115:016`, start_midi 62); no `--instrument` worksheet call; options were reviewed from retrieve outputs + card inspection (`analysis/artifact_metrics.json:instrument.plan_blocks`).

**Inference:** Manual selection followed worksheet-first, phrase-first with contiguous multi-line blocks; instrument choice was a manual re-evaluation after card details (register) changed the first pick. No retrieval loop. `root_cause: agent`.

---

## Q3 — Adaptation vs source cards

**Observation**
- All 44 lines are `full_bank` (44/44; `partial=0`, `free=0`; `bank_note_share=1.0`); 41 lines use 14 phrase cards; 3 link lines use 9 bank rhythm/contour/cadence cards (`analysis/artifact_metrics.json`).
- **Lyrics:** all 44 lines rewritten to the fixed poem; `lyrics_matches_poem=44/44: true`. Source card texts differ (`analysis/used_cards.json`: e.g. `ref_048:e01` has its own source poem text while final line 1 is "يَا أَيُّهَا الْمُغْتَابُنَا").
- **Layer/pitches:** every line uses `scale_map: diatonic` (44/44) with source keys Dm/D#m/Gm/Fm/Cm → target D; `mapped_notes=565`, `snapped_notes=3` (line 11 snapped 2, line 44 snapped 1; all others 0). No line/card used chromatic override. Worksheet header said chromatic, plan diatonic.
- **Explicit keys in plan:** only `cadence.override_last_midi` on lines 27 (66), 28 (69), 44 (62); no `durs_16`, `steps`, `notes`, `cadence` overrides on phrase lines (`choices.json`; artifact `explicit_edits` list). `start_midi` was set per phrase (e.g., 62/64/66) to place register; final per-line first/last MIDI are in `outputs_check.md §2`.
- **Rhythm/durations:** card durations/rhythms are kept as written by the bank cards (no explicit duration edits); what changes is the number of notes: line `n_notes` equals target syllables + chosen melisma (e.g., L1 8+7=15; L27 11+1=12; L28 9+2=11; L44 10+2=12).
- **Cadence:** phrase lines end with card's natural ending; end-pitch overrides only on 27/28/44. Line 44 last MIDI 62 = D4, matches tonic true.
- **Melisma:** 149 positions across 42 lines (max 8 in a line), explicitly distributed by the agent; seq 20: "The tokens are a good base. We can generate final token sequence by appending extra underscores at end, but skill says don't put all extra at end. Better distribute additional melismas at meaningful open syllables (long vowel / word end)." After the first compile, positions were corrected twice (seq 35 +1 to 1-based; seq 39 moved melisma off closed/inside-word syllables, e.g. seq 38: "Line24 (w at 161): تَخْ _ فَى _ ... melisma after تَخْ (closed syllable inside word \"تخفى\") awkward, m at 0. Should move to فَى (index1) or final.").
- **Entry rest:** explicit `entry_rest_16` on 6 lines (L3=2, L9=2, L19=2, L33=4, L41=2, L44=4; total 16); rest 0 elsewhere.
- **Motif claim vs notes:** provenance says motif 5-0-0 embedded in line 27 via `ct:ref_010:L23`; work.abc line 27 vocal notes begin 69→74→74→74 (steps 5,0,0) and reach MIDI 79 (`outputs.zip:work.abc`; `analysis/outputs_check.md`).
- **Instrument blocks:** 2 bank cards copied whole (`bank_note_share=1.0`, `adapted_note_share=0`, `explicit_note_share=0`), no explicit edits; only diatonic Dm→D scale mapping (intro 26 notes mapped/0 snapped; outro 8 mapped/0 snapped) and `start_midi=62` (`analysis/outputs_check.md §5`, `outputs.zip:manifest.json`). Agent's expectation (seq 19: "It converts scale degrees, likely D E F# etc. That's fine Ajam.") matches artifact: source Dm notes mapped to D major (e.g. outro pitches include 61 C#).
- 12-TET / microtonal: provenance manual states no quarter-tone/microtonal ornament is notated, output 12-TET and tarab melisma represented by underscores; artifact `maqam_outside_notes=0`.

**Inference:** Adaptation is mostly "same bank card music, new fixed poem words, diatonic transposition to D, and re-planned melisma placement", with explicit pitch edits limited to three cadence end notes; instrument lines are unmodified bank phrases. `root_cause: skill`.

---

## Q4 — Climax, range, last cadence, instrument distribution

**Observation**
- Chosen at seq 4 before scaffold: climax 32, calm 44, 4/4, key D, BPM 92. Quote seq 4: "Typical peak position around 0.72 line 32 (chorus 2). Chorus 2 lines 29-32 is structural climax." Also: "Since outro is calm, calm_line 44." and "Let's scaffold with meter 4/4, key D, bpm 92, climax 32 calm 44. Check duration prior." Key rationale seq 4: "Ajam on D is D E F# G A B C# D, major with tonic D". BPM quote: "BPM maybe 84 for tarab melisma but metal feel? 88."
- `plan_scaffold.py` called once (seq 4); plan final keeps climax 32, calm 44, bpm 92, key D (`plan.json_design` vs `final_design`; `analysis/artifact_metrics.json`). Later choices added `mood`, `motif_card=mt:01007`, `motif_return_lines=[27]`, `title`; no BPM/calm/climax change.
- `duration_prior` from scaffold: estimate 289.9s (4:50), usual 4:35–5:07, broad 4:23–5:29. Final durations: work 250.43s, score 253.04s (below broad range); production review flags `duration_far_from_prior` (`analysis/artifact_metrics.json:plan.duration_prior, review.plan_warnings`). No reasoning read shows a BPM adjustment for duration; seq 4 ends "Check duration prior." and `--bpm-table` was never run.
- Actual sung range: MIDI 50–79, span 29 semitones, p95−p05=17.0 (`vocal`). Section means/max: intro 65.1/max71; verse 3-4 65.35/74; chorus 5-8 67.85/max76; verse 9-28 65.81/max79; chorus 29-32 67.85/max76; verse 33-42 62.97/max71; outro 61.47/max69. Declared climax line 32 first/last 69/64 and lies in chorus section max 76; the global max 79 is in verse lines 9–28 (line 27 per work.abc parse). Final vocal note: 62 D4, matches tonic true.
- Last-cadence decision: line 44 is built from `rt:01213` + `ct:ref_051:L36` + `cd:00062`, `override_last_midi=62`, `entry_rest_16=4`, 12 notes / 2 melismas. Seq 14: "Then line 44 final alone rhythm+contour/cadence with exact 12 notes and 2 melismas; can end on D." Quote also "line 43-44 are identical text; phrase for 43 elaborate, line 44 clean final repetition, good call/response."
- Instrument distribution: only intro before line 1 (3 bars, 26 notes, rest_share 0.0833, range 62–81) and outro after line 44 (2 bars, 8 notes, rest_share 0.375); no interlude/answer blocks, so `Ins` is rests through all vocal sections. Rationale seq 19 quote above; seq 19 also considered interludes but left them out.

**Inference:** The agent chose decisions early (seq 4) and never revisited them; actual peak pitch does not coincide with declared climax line 32 (artifact shows max 79 in verse, max 76 in chorus), and `duration_prior` warning was not addressed. `root_cause: agent`.

---

## Q5 — Declared constraints and 12-TET disclosure

**Observation**
- **From skill (`skill_snapshot/SKILL.md`):** line 25 output is 12-TET and cannot represent quarter tones; line 32/254 required Arabic note when microtonal requested, required delivery contents (exit codes, gate, duration, free-composition positions, `manual_provenance_unverified`), full review is production-after-delivery not agent loop; line 39 no script may choose cards/notes or generate choices/plan/melisma; line 40 worksheet not repeatedly re-run for samples; line 52 `Ins` optional single bank phrase, no accompaniment/chords/choir/free instrument, rests are valid, `join_lines` incompatible; line 235 warnings/compare are inspection not zero-chasing.
- **From input (`inputs/ajam_f9cb7bf5.txt`; `artifact_metrics.input`):** 44 fixed poem lines; style tags include "classical arabic, melismatic, microtonal ornaments, belting, tarab, Khaliji, emotive expressive delivery, symphonic metal"; section tags include Intro "single clean guitar" and Outro "clean electric guitar"; `input_requests_microtonal_ornaments=true`, `input_has_instrument_tags=true`.
- **Agent-stated constraints (seq reasoning):** seq 3 "We must not alter lines."; seq 3 "Instrument line optional from bank. Intro and outro explicit present, likely should include instrument phrases perhaps intro and outro." and "Need be careful join_lines cannot coexist, default false."; seq 15 checks syllable/melisma counts; seq 20 "skill says don't put all extra at end"; seq 24 on script boundary: "The 'don't script plan' is about generating choices/plan automatically; but setting scaffolding metadata from our decisions via mechanical transform might be okay."; seq 27 "It would be good for transparency. We'll mention." (choosing to include manual provenance despite `manual_provenance_unverified`); seq 43 "The skill says full review is production after delivery, not agent loop. We can do a single compare for sanity, not chase."
- **Self-chosen decisions:** key D/4/4/BPM92/climax32/calm44 (seq 4), section/role/energy map for 44 lines (seq 8), phrase-heavy 41/44 construction (seq 10–14), 14 phrase cards and 3 link lines, motif embedding at line 27, two instrument cards, melisma placement, cadence overrides.
- **Conflicts/priorities visible:** worksheet header chromatic vs plan diatonic (seq 9 noted and kept diatonic); `plan_assemble` copied only `MUSICAL_FIELDS`, so agent manually copied section/role/energy into `plan.json` at seq 26 (seq 24 justified it as metadata, not choosing); compare diagnostic run once after export despite skill's production-loop note (seq 43).
- **12-TET disclosure:** YES, in both places. Plan provenance manual (third string in `choices.json`/`plan_002.json`): "No quarter-tone or microtonal ornament is notated; the output is 12-TET. Tarab melisma is represented by the explicit underscore positions." Final message contains exact required sentence: "ملاحظة: المخرج بأنصاف التون (12-TET) ولا يمثّل أرباع التون أو الزخارف الميكروتونية المطلوبة." Reason (seq 44): "They expect final note includes exit codes, gate success, duration, free composition positions, manual_provenance_unverified, and 12-TET note because microtonal ornaments requested."

**Inference:** Constraint awareness is mostly skill/input-derived and largely followed; self-chosen priorities were phrase coverage + explicit provenance. `root_cause: skill`.

---

## Q6 — Distribution of thinking

**Observation (measured from metadata + read hot turns)**
- Totals: 42 assistant messages, 25,269 reasoning tokens / 79,280 reasoning chars; 57 tool calls (50 shell, 6 read, 1 write), 20 inline-Python heredocs; tool output 288,050 chars (`analysis/session/messages.json`, `analysis/cheap_report.md`). Only seq 44 has visible assistant text (868 chars); all earlier assistant text chars = 0 (tool calls + reasoning only).
- Phase shares of reasoning tokens (sum 25,269): seq 0–4 = 859 (3.4%); seq 5–21 = 12,333 (48.8%); seq 22–29 = 3,904 (15.4%); seq 30–40 = 7,074 (28.0%); seq 41–45 = 1,099 (4.3%). 16 messages with ≥500 reasoning tokens carry 21,777 tokens = 86.2% of all reasoning (max: seq 38 = 3,786; seq 12 = 2,584; seq 27 = 2,148; seq 21 = 1,838; seq 14 = 1,716; seq 20 = 1,547; seq 22 = 1,489; seq 8 = 1,214; seq 39 = 1,100).
- **Music / structure / melisma / instrument decisions** dominate the large reasoning blocks: seq 8 section-role-energy plan; seq 10–14 phrase-block selection; seq 17–19 instrument picks; seq 20–22 melisma distribution and `start_midi` layers (seq 21 starts "Now define m distributions for each phrase line. Need total k. Use long syllable indices preferentially."); seq 27 choices/provenance/motif; seq 37–39 melisma prosody review.
- **Tools/formats/code reading** are many calls but usually brief reasoning: e.g. seq 23 reas=1, seq 24=158, seq 25=1, seq 29=4, seq 31=30, seq 33=580, seq 35=701 (mostly inspecting `plan_assemble.py`/`plan_compile.py` behavior and fixing a 1-based indexing spec: seq 35 "Ah positions are 1-based note indices where underscore goes. Our computed positions were 0-based indexes."). The mechanical action share is high (57 tool calls, 288 KB tool outputs, 4 `plan_compile` + 4 `plan_assemble` + 3 `plan_worksheet` script calls) even though tool syntax consumes less reasoning text.
- **Counting/arithmetic/correction** appears inside music turns: seq 3 counts 44 lines; seq 12–14 discovers a line-41/42 phrase-id misread; seq 15 counts tokens/melismas; seq 21/35/38/39 compute 1-based positions and correct them. No visible reasoning shows planning separate count-only turns.

**Inference / limit:** Approximate reading from metadata and hot excerpts: reasoning effort was mostly musical/structure/melisma decisions (~half of tokens in seq 5–21 and >quarter in seq 30–40), with tool/code inspection smaller per step but heavy in call count/output; hidden intent cannot be proven from text. `root_cause: null`.

---

## Q7 — What changed after checks

**Observation (chronological)**
- Seq 29 first `plan_compile` (exit 0, `warnings: []`, 2 instrument blocks). No check yet.
- Seq 31 first checks: `verify_provenance` exit 0 pass true 44/44 share 1.0 (`manual_provenance_unverified=true`), `check.py work.abc --gate --compact` exit 0 accepted 96 bars 250.43s; then printed `work.abc` lines 1–120.
- **Edit 1 after first check (seq 35, after inspecting work.abc seq 33):** bug found — `w:` began with underscores because positions were 0-based; agent converted every line's `melisma.positions` to 1-based (`x+1`) and manually set lines 27 `[8]`, 28 `[4,11]`, 44 `[4,11]`; then re-ran `plan_assemble.py` and `plan_compile.py` (same command). Quote seq 35: "Ah positions are 1-based note indices where underscore goes. Our computed positions were 0-based indexes."
- Seq 36–38 inspected `work.abc`/`w:` lines and found awkward melisma placements (seq 37/38). **Edit 2 (seq 39):** recomputed `melisma.positions` for lines 10,11,12,15,20,23,24,37,39,40,41,42,43 (moved off closed syllables/inside words) and set 28 `[10,11]`, 44 `[4,12]`; then re-ran `plan_assemble.py`, `plan_compile.py`, and `grep '^w:' work.abc`. Quote seq 38 example: "Line24 (w at 161): تَخْ _ فَى _ ... melisma after تَخْ (closed syllable inside word \"تخفى\") awkward, m at 0. Should move to فَى (index1) or final."
- Seq 40 only read work.abc line region + choices line 34. Seq 41 re-ran `verify_provenance` (exit 0, pass true) and `check.py work.abc --gate` (exit 0 accepted), then printed `work.abc` lines 105–300.
- Seq 42 exported once `yue2_export.py work.abc -o score.abc --sidecar score.sidecar.json` + `yue2_check` ok=true + `check.py score.abc --gate --sidecar score.sidecar.json --compact --maqam "Ajam"` exit 0 accepted 97 bars 253.04s.
- Seq 43 **after final gate/export** ran diagnostic `check.py work.abc --compare --compact --maqam "Ajam"` (exit 0) but filtered output only showed `{"status": "accepted"}`; no follow-up edit or warning handling. No `--review`, no `--by-line`, no `review.py`, no `compare_work.json` in outputs (`outputs.zip` listing). Seq 43 also listed files/head/tail score.abc and printed selected sidecar fields.
- **No edit after seq 39**; no edits after gate seq 41 or export seq 42.

**Inference:** Two post-gate edits are directly caused by the agent's own 0-based/1-based error and prosody review, both re-assembled+recompiled and re-verified; compare after export was a single "sanity" check per seq 43 reasoning, with no action taken. `root_cause: agent`.

---

## Q8 — Final delivery report

**Observation — final message (seq 44, verbatim key lines)**
- Files: "`score.abc` — السكور النهائي بصيغة YuE2 الأصلية (صوتا `Vocal` و`Ins`، ينتهي بـ`Z|`).", plus `score.sidecar.json`, `work.abc`, `plan_002.json`.
- "44 سطرًا، وزن `4/4`، مفتاح `D` (عجم)، سرعة `92 BPM`."
- "المدة النهائية: `253.04` ثانية (نحو 4:13)."
- "الصوت الغنائي: 41 سطرًا من مقتطفات بنكية كاملة، و3 أسطر روابط من بطاقات البنك (`rhythm + contour + cadence`)؛ **لا يوجد تأليف حر**."
- "الآلة: مقدمة وخاتمة من بطاقتين بنكيتين (`ip:ref_004:001` و`ip:ref_115:016`)."
- "رموز الخروج: `verify_provenance` = 0، `check.py work.abc --gate` = 0، `yue2_check` = 0، `check.py score.abc --gate` = 0، والحالة `accepted`."
- "`manual_provenance_unverified: true` بسبب الملاحظات اليدوية في الأصل."
- Exact required sentence: "ملاحظة: المخرج بأنصاف التون (12-TET) ولا يمثّل أرباع التون أو الزخارف الميكروتونية المطلوبة."
- Match check: `analysis/artifact_metrics.json` — gates `verify_provenance` pass true share 1.0, `work_gate` accepted exit 0 96 bars 250.43s, `score_gate` accepted exit 0 97 bars 253.04s, `yue2_check_ok=true`, `sidecar_hashes_match both true`, `manifest_warnings/sidecar warnings []`; lines: 44 full bank, 41 phrase, 3 link lines, `free_lines=0`; instrument plan blocks match two cards; `manual_provenance_unverified=true`; `score.abc` has blank `T:` (not claimed by final message).
- **Not reported:** (1) `score.abc` title line `T:` is blank while `work.abc` has title (seq 44 reasoning: "Score.abc title is empty `T:`. Is that okay?" and "Not necessary."); (2) empty-title/sidecar title issue; (3) production review warnings in artifact (`duration_far_from_prior`, `trailing_padding_high`, `line_starts_downbeat_share 0.8636`, `melisma_end_dominant 0.7727`, copy_guard near matches) — not required in delivery note but not mentioned; (4) range details (50–79), actual pitch max not on declared climax line, melisma count 149/42 lines, motif return at line 27, 6 explicit entry rests; (5) no explanation of why BPM 92/key D/chosen cards beyond card ids; (6) no mention that `Ins` has rests for all vocal lines (only intro/outro blocks).

**Inference:** Delivery is accurate on all required skill items and verified numbers; it omits optional/production detail and the empty score title. `root_cause: agent`.
