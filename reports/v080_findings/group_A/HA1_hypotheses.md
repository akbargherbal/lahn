# HA1 — Hypothesis verdicts (single session v0.8.0)

Scope: only `sessions/session_v080.json` (`ses_d46d31b2affdgGdEyLibaNW6cy`, model `opencode/deepseek-v4.1-flash-free (low)`). Artifact facts from `analysis/artifact_metrics.json` / `analysis/outputs_check.md`; session facts from bounded slices. Observation and inference are separated; no musical beauty judgment.

## H1 — Phrase card cannot return; refrain cannot reuse the primary unit

- **Verdict:** confirmed · **Role:** cause · **Confidence:** high · **Refutation met:** no (agent tried to reuse a card and did use phrase cards).
- **Observation (code):** `skill_snapshot/scripts/plan_compile.py:983-1008` groups all uses by `phrase_card` and raises `PlanError` unless `len(items)==total` and `sorted(segs_used)==required`; message: `بطاقة المقتطف {pcid} ({total} مقاطع) تحتاج كل مقاطعها {required} في أسطر متتالية`.
- **Observation (artifact):** H1: `phrase_blocks=15`, `unique_phrase_cards=15`, `reused_cards={}`, `phrase_lines=40`; all four chorus pairs have `identical_pitches=false` and `identical_rhythm=false`, `chorus_sections_identical=false`.
- **Observation (session):** confirmed chain: seq 27 wrote `choices.json`; seq 28 `plan_assemble.py` exit 1 (`invalid_input`) on `ref_038:e19`: `"بطاقة المقتطف ref_038:e19 (3 مقاطع) تحتاج كل مقاطعها [0, 1, 2] في أسطر متتالية؛ المستعمل: [0, 0, 1, 1, 2, 2] على 6 أسطر (أرقام الأسطر: [5, 6, 7, 29, 30, 31])."` Seq 29 reasoning: `"Chorus A ref_038:e19 assigned 5-7; Chorus B needs another card for 29-31."` and `"So we cannot reuse phrase card for repeated chorus. We need use different cards for second chorus (lines 29-32)"`. Rework at seqs 34-35: seq 34 selects `ref_150:e71` for lines 31-32 (`"seg1 covers line32"`) and single-line parts for lines 29-30 (`"Now line30 single: rhythm rt:00964 (from line5 candidates), contour ct:ref_041:L29 start_midi 69, cadence yt_cd:00037 override 74."`; `"Line29 single: rhythm rt:01711, contour ct:ref_041:L17 start 67, cadence yt_cd:00038 override 71."`), edits choices.json at seq 34 and updates provenance at seq 35 (`"Also update provenance note about single-line links at 8, 26, 29, 30 (not 32). Let's edit."`).
- **Inference:** the code rule directly blocked returning the chorus phrase unit; the agent had to use a different card and parts, so the second chorus cannot reuse the first chorus melody. Refutation test was not met.

## H2 — Song-level decisions are intent; only line-level choices change notes

- **Verdict:** confirmed · **Role:** contributor · **Confidence:** high · **Refutation met:** no (plan was not carried into notes; return was recorded after notes existed).
- **Observation (code):** `skill_snapshot/scripts/plan_compile.py:1010-1055` says motif-return provenance is `"generated from compiled facts so it cannot go stale"` and validates `motif_returns` lines/facts; it does not bind any line's notes to another line's notes.
- **Observation (artifact):** H2: declared motif lines `[5,15,19,35,36,39,44]` all match notes (`return_lines_all_match=true`), `manifest_motif_returns_entries=1`, `explicit_phrase_edit_lines=[]`. Final `work/choices.json` has `plan.motif_card`, `plan.motif_return_lines`, and one `motif_returns` entry.
- **Observation (session):** seq 48: `"the plan had motif_card: null. Since motif brief mt:01007 was chosen but not actually used for a note-level return"`; seq 50: `"but motif_returns is empty! That's a false claim."` Agent then searched the already-compiled manifest (seq 51-55), picked the existing 5-note descent E–E–D–C♯–B, and wrote provenance/motif_returns (seq 56, 61-62).
- **Inference:** the song-level motif/return record describes notes that already existed; it did not create a melodic return. The lack of a note-binding field makes declared intent documentation only (contributor), not the immediate blocker of the chorus return (H1).

## H3 — Scaffold may steer agents away from the primary unit

- **Verdict:** refuted · **Role:** absent · **Confidence:** high · **Refutation met:** yes (score is mostly phrase lines).
- **Observation (artifact):** H3: `scaffold_has_phrase_slot=false`; scaffold slots `rhythm=44`, `contour=44`, `melisma_slot=44`; final line sources `{"phrase":40,"parts":4}`; `phrase_line_share=0.9090909090909091`.
- **Observation (session):** seq 9: `"Phrase cards cover 2-4 lines consecutive, which could reduce decisions."`; seq 11: `"Important: all segments of phrase must be used in consecutive lines."` Agent chose phrase blocks throughout choices (seq 23/27).
- **Inference:** the scaffold skeleton lacked a phrase slot, but the agent worked from worksheet phrase candidates and 90.9% of lines are phrase lines; steering away from the primary unit did not occur.

## H4 — Instructions against sameness outweigh request for cohesion

- **Verdict:** refuted · **Role:** absent · **Confidence:** medium · **Refutation met:** yes (no evidence of deliberate variation of returns).
- **Observation (code/text):** `skill_snapshot/SKILL.md:130` says `لا تعده حرفيًا بنفس المدد`, while `:41`/`:102` say repetition inside the score is wanted; `skill_snapshot/scripts/check.py:470/685` has `motif_repeat_unchanged` (advisory warning).
- **Observation (artifact):** H4: repeated interval runs `8-note=62/555`, `12-note=53/551`; motif returns matched 7 with 5 distinct duration patterns and only 1 same as first; `manifest_warnings=[]`; review advisory codes are `line_starts_downbeat_share`, `line_starts_downbeat_run`, `melisma_end_dominant`, `trailing_padding_high` (not `motif_repeat_unchanged`); `full_check_calls=0`; `copy_guard_matches=21`.
- **Observation (session):** seq 55: `"Rhythmic variation: L5 durs 2,2,2,2,2; L15 2,2,2,1,2; L19 1,2,1,2,1; L36 1,2,1,2,1; L39 same; L44 durs 2,2,1,1,12."`; seq 61: `"Let me edit choices.json top block and line 8 cadence, and add motif_returns and post_join_review."`
- **Inference:** the agent described variation already present in compiled notes; it made no edit to make a returning motif differ and did not run the full check. The anti-sameness text is present in the skill, but no session evidence shows it outweighing cohesion in the notes.

## H5 — Every line is closed into whole bars

- **Verdict:** confirmed · **Role:** cause · **Confidence:** high · **Refutation met:** no (tails are all line-end padding, not mostly mid-line/source).
- **Observation (code):** `skill_snapshot/scripts/line_helper.py:101-165` pads a partial final bar: `if cur_len > 0: remaining = bar_ticks - cur_len; add_rest(remaining); flush()`; `skill_snapshot/scripts/plan_compile.py:973` calls `line_helper._render_items(row['items'], meter, key)` once per line.
- **Observation (artifact):** H5: `trailing_padding_share=0.2339`, `trailing_padding_ticks_32=726`, `lines_with_padding=38`, `orphan_tail_bars=16`, `orphan_at_line_end=16`, `orphan_mid_line=0`, `cross_line_ties=0`.
- **Observation (session):** seq 38: `"with trailing padding 23% and final duration maybe 264s (4:24). Prior estimate 4:50. Rest share 30.9%. Gate accepted."` No partial-bar/cross-line-tie workaround appears in the inspected hot turns.
- **Inference:** per-line rendering closes every line into whole bars, directly producing all 16 orphan tails at line ends and 23.39% trailing padding; this is a mechanical cause of line-end dead space.

## H6 — Fixed note counts plus melisma example may push extensions to line ends

- **Verdict:** confirmed · **Role:** contributor · **Confidence:** medium · **Refutation met:** no (melisma is concentrated at line ends).
- **Observation (code/text):** `skill_snapshot/SKILL.md:145` gives `"melisma": {"positions": [9, 10, 11, 12]}` and `:149` requires note count = syllables + melisma, so extensions must fill a fixed remainder.
- **Observation (artifact):** H6: `melisma_total=147`, `lines_with_melisma=35`, `last_note_share=0.2381`, `last_two_notes_share=0.3605`, `mean_relative_position=0.655`, quartiles `[0.375,0.714,0.938]`, bin `0.8-1.0=67/147` (~45.6%); work metric `melisma_end_line_share=0.7955`; review advisory `melisma_end_dominant`.
- **Observation (session):** seq 24: `"if we place underscores at the end, the final syllable is spread across final several notes, including the long note. That's natural."`; seq 23 verbatim: `So reusing original melisma positions per segment is musically ideal and defensible: "preserved source melisma placement, re-syllabified to new words."` (also `"Reusing them is faithful"`).
- **Inference:** end-weighted extensions are observed and the agent deliberately placed many at line ends while also preserving source melisma positions. Fixed counts plus end-placement habit/source positions contributed; the session does not quote the SKILL example as the driver, so role is contributor.

## H7 — No whole-song musical read before delivery

- **Verdict:** refuted · **Role:** absent · **Confidence:** medium · **Refutation met:** yes (agent read the whole score and made a local musical revision).
- **Observation (artifact):** H7: `review_py_calls=0`, `full_check_calls=0`, `review_run_by_agent=false`, `full_check_run_by_agent=false`, `post_join_review=[]`.
- **Observation (session):** seq 38: `"Need inspect work.abc for quality, range, etc. Let's read it."` followed by `cat work/work.abc` (9,151 chars, full file); seq 48-49 read the score again in sections; seq 51 printed every manifest line's pitches/durations; seq 52-55 analysed repeated motifs; seq 60: `"Only real bad is L8 pos 8 = 72 (C natural). Fix line 8 cadence."`; seq 61-62 edited line 8 cadence and metadata.
- **Inference:** the narrow refutation condition is met: the agent read the assembled score and revised one local out-of-scale note. However no `review.py`, full check, `--compare`, or section-level musical revision was performed; the edit was a local diatonic pitch fix.

## H8 — Silent instrument is compliance, not agent failure

- **Verdict:** confirmed · **Role:** cause · **Confidence:** high · **Refutation met:** no (no refutation condition; compliance observed).
- **Observation (code):** `skill_snapshot/SKILL.md:50`: `Ins صوت سكتات فقط` — exporter writes full-bar rests only, no instrumental notes/chords; band/choir/instrument arrangement is outside this output.
- **Observation (artifact):** H8: `score_ins={bars:98, rest_bars:98, notes:0}`; `refs_ins={refs_total:177, refs_with_ins_notes:0}`. Final `work/choices.json` provenance: `"rhythm guitar / electric oud / choir / symphonic-metal arrangement belongs to the style and is not written into the vocal line; Ins is rests only"`.
- **Observation (session):** seq 67 final text: `"صوت Ins سكتات فقط، ولم تُكتب ترتيبات الآلات (قيثارة/عود/كورال) في خط الغناء."` R2 artifact shows style-prompt instrument words `['guitar','oud','rhythm','choir','backing vocals']`, yet no Ins notes.
- **Inference:** silence of `Ins` follows the skill rule and the agent's treatment of instrument words as style, not notes; it is skill-level compliance, not agent failure. (History: no LoRA reason recorded per frozen sheet; `Ins` melody/intro is a separate owner decision.)

## H9 — Register and climax are chosen line by line

- **Verdict:** refuted · **Role:** absent · **Confidence:** medium · **Refutation met:** yes (agent reasoned about section registers consistently).
- **Observation (artifact):** H9 section means/min/max: intro 59.25/55/64; verse 3-4 59.94/54/66; chorus 5-8 68.12/59/76; verse 9-28 64.72/50/73; chorus 29-32 67.93/61/76; verse 33-42 65.74/57/71; outro 62.22/57/67. `chorus_max=76` vs `verse_max=73`; `declared_climax_line=27`, `global_max_midi=76` at lines `[8,30]`, `climax_line_contains_global_max=false`.
- **Observation (session):** seq 15: `"Let's aim start_midi: verse 62-64, chorus 65-69, climax 69-72, intro 57-60, outro 55-60."`; seq 20: `"We should decide a consistent register plan:"`; seq 27: `"Maybe climactic line should be 27? In our design, the highest note is E5 at line 8/32; line 27 climax phrase is high B4 ending. We set --climax-line 27 per dramatic content, but line 32 may be highest. Fine, metadata."` Final `choices.json` provenance states `"register plan: intro/outro deep (A3-G4), verses middle (D3-B4), choruses high heroic (D4-E5)"`.
- **Inference:** the agent planned registers by section and the artifact follows that pattern (choruses higher than verses, intro/outro lower); the declared climax mismatch is a conscious narrative/metadata choice. The per-line `start_midi` field exists, but the refutation condition is met.
