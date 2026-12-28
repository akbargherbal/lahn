# HA4 — Cross-check and open questions (single session v0.8.0)

Scope: one session only, `sessions/session_v080.json` (ses_d46d31b2affdgGdEyLibaNW6cy, model `opencode/deepseek-v4.1-flash-free (low)`). This file re-checks the numbers and quotes used in HA1/HA2 (and HA3 where relevant) against `analysis/outputs_check.md`, `analysis/artifact_metrics.json`, and `analysis/slice.py` hot-turn evidence. Convention: OBS = observation (seen in log/artifact/slice); INF = interpretation. Every claim cites seq + quote (<=300 chars) or an artifact/code number. No musical beauty judgment; no fixes proposed; inputs, `outputs.zip`, and `skill_snapshot/` were not modified.

## 1 Method (OBS)

Compared `analysis/outputs_check.md` §A against `analysis/artifact_metrics.json` field by field for H1–H9 and R2–R4. All numbers agree:
- H1: phrase blocks 15 / unique cards 15 / reused `{}`; phrase lines 40; all four chorus pairs `identical_pitches=false`, `identical_rhythm=false`; `chorus_sections_identical=false`; `explicit_phrase_edit_lines=[]`.
- H2: declared motif return lines [5,15,19,35,36,39,44]; `return_lines_all_match=true`; `manifest_motif_returns_entries=1`.
- H3: `scaffold_has_phrase_slot=false`; scaffold slots rhythm/contour/melisma = 44 each; final line sources `{"phrase":40,"parts":4}`; `phrase_line_share=0.9090909090909091` (=40/44).
- H4: repeated interval runs 8-note 62/555, 12-note 53/551; motif returns 7 matched, 5 distinct duration patterns, 1 same as first; review advisory codes [line_starts_downbeat_share, line_starts_downbeat_run, melisma_end_dominant, trailing_padding_high]; `full_check_calls=0`, `review_py_calls=0`, `copy_guard_matches=21`.
- H5: `trailing_padding_share=0.2339`, `trailing_padding_ticks_32=726`, `lines_with_padding=38`, orphan tail bars 16, at line end 16, mid 0, `cross_line_ties=0`.
- H6: melisma total 147, lines with melisma 35, last-note share 0.2381, last-two 0.3605, mean relative 0.655, quartiles [0.375, 0.714, 0.938], bin 0.8-1.0 = 67/147.
- H7: tool trace calls 14, review.py calls 0, full_check calls 0, `post_join_review=[]`, nonzero exit = plan_assemble.py exit 1 at seq 28.
- H8: Ins bars 98 / rest 98 / notes 0; refs total 177, refs with Ins notes 0.
- H9: section means/min/max as printed; global max MIDI 76 at lines [8,30]; declared climax 27; `climax_line_contains_global_max=false`; chorus max 76 vs verse max 73.
- R2: intro lines [1,2], intro bars 4, first vocal onset 1.2 s; style instrument words [guitar, oud, rhythm, choir, backing vocals].
- R3: chosen cards 15; worksheet offers 3 phrase candidates per refrain line (lines 5–8, 29–32); `memorable_requires_listening=true`.
- R4: `phrase_line_share=0.9090909090909091`, full_bank_lines 44, free_lines 0, bank_note_share 1.0.

Spot-checked `outputs.zip/work/manifest.json`: 563 notes, MIDI min 50 max 76 (seq 64 tool out), matching the session's reported range; final export duration 235.2 s (seq 65) vs nominal 232.8 s.

Re-read every session quote cited in HA1/HA2 via `python3 analysis/slice.py` on hot turns (seqs 3, 9, 11, 15, 20, 23, 24, 27–29, 33–38, 46–67): every quote below was confirmed verbatim in the bounded slice output.

## 2 Verification result for quotes used in HA1/HA2 (OBS)

All confirmed verbatim:
- seq 3: "Intro 2, verse1 2, chorus 4, verse2 10, verse3 10, chorus 4, verse4 10, outro 2 = 44 lines."
- seq 28 tool out: `بطاقة المقتطف ref_038:e19 (3 مقاطع) تحتاج كل مقاطعها [0, 1, 2] في أسطر متتالية؛ المستعمل: [0, 0, 1...]` (plan_assemble.py exit 1, invalid_input).
- seq 29: "So we cannot reuse phrase card for repeated chorus. We need use different cards for second chorus (lines 29-32)"; also "...needs all its segments [0, 1, 2] in consecutive lines; used [0, 0, 1, 1, 2, 2] on 6 lines".
- seq 48: "the plan had `motif_card: null`. Since motif brief mt:01007 was chosen but not actually used for a note-level return..."
- seq 50: "but motif_returns is empty! That's a false claim."
- seq 55: "Rhythmic variation: L5 durs 2,2,2,2,2; L15 2,2,2,1,2; L19 1,2,1,2,1; L36 1,2,1,2,1; L39 same; L44 durs 2,2,1,1,12."
- seq 59: "In D major, step of 2 semitones from D down is C natural, whereas diatonic step down from D is C# (1 semitone)."
- seq 60: "Only real bad is L8 pos 8 = 72 (C natural). Fix line 8 cadence."
- seq 67 (Arabic delivery): "صوت `Ins` سكتات فقط، ولم تُكتب ترتيبات الآلات (قيثارة/عود/كورال) في خط الغناء."
No quote used in HA1/HA2 was altered; no unsupported quote remains.

## 3 Mismatches and flags (OBS + INF)

1. HA3 §1 inspect_cards count: HA3 says "6 invocations in tool_calls.json (write seq 19, re-runs 22/23/24/30/31)" vs `cheap_report.md` §4 (`inspect_cards.py=4`). OBS: `tool_calls.json` `scripts` field has inspect_cards.py exactly 4 times — seq 19 (write) and runs at seqs 29, 30, 31. Seqs 22–24 were not inspect_cards runs (seq 23 was an inline abclib/plan_compile mapping script). INF: cheap_report and tool_calls.json agree (4); HA3's count of 6 and its seq list are wrong. The bottom-line (cards consulted throughout; no reuse succeeded) is unaffected.
2. HA3 §7: "delivery message text not retained in this export". OBS: false — seq 67 `TEXT` contains the full Arabic delivery message (files, run results, assumptions, Ins silence). INF: HA3's delivery-accuracy conclusion stands; only the "not retained" remark is wrong.
3. `artifact_metrics.json#H4.work_metrics.range_semitones` = 14.0. OBS: seq 64 manifest scan gives min 50, max 76, span 26 (563 notes). 14.0 != 76-50. INF: either `range_semitones` uses another definition (e.g., excluding outliers or a section span) or it is a metric artifact; HA3's "مدى MIDI 50–76" (seq 67 text) matches seq 64, not 14.0. Flag: do not cite 14.0 as "range".
4. HA1 §H1: "seq 23 mapped `ref_038:e19` to lines 5-7 and 29-31". OBS: seq 23's card-mapping script output was clipped by `slice.py`; lines 29–31 are not confirmed at seq 23. The 6-line use `[0,0,1,1,2,2]` is confirmed at seq 28 error + seq 29 reasoning ("Chorus A ref_038:e19 assigned 5-7; Chorus B needs another card for 29-31"), and the failing choices were written at seq 27. INF: reuse-attempt attribution to seq 23 is imprecise; the confirmed chain is seq 27 choices → seq 28 exit 1 → seq 29 concession → seqs 34–35 rework (ref_150:e71 for 31–32, parts for 29–30).
5. HA1 §H6 quote at seq 23: "reusing original melisma positions per segment is musically ideal and defensible". OBS: seq 23 bounded slice shows "Reusing them is faithful..."; exact wording clipped by the reason cap. INF: likely an accurate paraphrase, not verified verbatim; treat as near-quote.
6. Token totals differ slightly between `session_metadata.md` (info block: input 189,598 / reasoning 54,018 / cache read 5,853,440) and `cheap_report.md` §1 (message sum: 189,362 / 53,860 / 5,853,184). OBS: small deterministic differences. INF: immaterial for verdicts; cite cheap_report for run-level totals.
7. Duration estimate vs final: seq 38 says "with trailing padding 23% and final duration maybe 264s (4:24). Prior estimate 4:50"; final export is 235.2 s at seq 65 (nominal 232.8 s). OBS: both numbers exist; the agent revised its own estimate. INF: not a mismatch — an intermediate estimate superseded by the export measurement.

## 4 Top 5 quotes (seq + literal quote, <=300 chars each)

1. seq 29 — "So we cannot reuse phrase card for repeated chorus. We need use different cards for second chorus (lines 29-32)" [H1 evidence: code rule blocked card reuse]
2. seq 28 tool out — "بطاقة المقتطف ref_038:e19 (3 مقاطع) تحتاج كل مقاطعها [0, 1, 2] في أسطر متتالية؛ المستعمل: [0, 0, 1..." [PlanError in action]
3. seq 50 — "but motif_returns is empty! That's a false claim." [H2: song-level intent recorded after notes already existed]
4. seq 59 — "In D major, step of 2 semitones from D down is C natural, whereas diatonic step down from D is C# (1 semitone)." [M1 cadence semitone bypass near-miss]
5. seq 67 — "صوت `Ins` سكتات فقط، ولم تُكتب ترتيبات الآلات (قيثارة/عود/كورال) في خط الغناء." [H8: silent Ins is skill compliance]

## 5 What this single session cannot establish

- Listening / memorability (R3): whether chosen cards or the score are "memorable" or hook-like needs audition. The bank offered hook cards for refrain lines (line 5: ref_039:e04 0.861, ref_041:e61 0.835 vs chosen ref_038:e19 0.833), but no listening was done; left open per the frozen hypothesis sheet.
- Other models or inputs: one model variant, one 44-line poem (Ajam style), one run. Nothing generalizes to other sessions, scores, or groups.
- Hidden intent: why `climax_line=27` was declared while the global max (MIDI 76) is at lines 8 and 30; the agent calls it a narrative/metadata choice (seq 27). The trace states a reason but cannot prove the absence of other motives.
- Causality beyond the trace: whether H1 (card-reuse block), H5 (line-end padding), or H6 (melisma placement) actually caused any perceived musical weakness is inferred from co-occurrence; no counterfactual runs exist.
- Whether `review.py`/full check would have changed delivery: agent read the whole score structurally (seq 38/49/51) and fixed one out-of-scale note (seq 60–62) but ran no review/full check (artifact H7: 0 calls); the review's possible verdict is unknown.
- Context compaction effect (seq 47: peak 169,313 tokens → 109,654, summary 16,975 chars): compaction precedes late provenance rework and the cadence fix (seq 48–63), but causation is only temporal.
- Owner-facing acceptability of silent `Ins` (0 notes / 98 rest bars) and no instrumental intro: skill-level decision; flagged as a separate owner decision, not agent failure.

## 6 Convention

Root causes named as skill / tool / agent / harness / input where relevant. No repository code was changed; no product or skill behavior modified.