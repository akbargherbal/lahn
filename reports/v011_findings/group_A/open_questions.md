# Open questions — what session dsl_01 alone cannot establish

**Scope:** one session only (ses_d42197884ffdhW4eo52KjSTp30, model opencode/deepseek-v4.1-flash-free low, one input ajam_f9cb7bf5.txt, 44 lines). Every item below cites seq + quote or artifact/code number; observation vs inference marked. These are limits of the evidence, not faults. No musical beauty judgment; no listening.

## 1) Listening / sound — cannot be established from this session (observation)

- The session produced no audio and the agent never listened. SKILL.md line 252: "الحكم الجمالي النهائي («هل اللحن جميل أو مؤثر؟») لا يستطيع الوكيل سماعه؛ يبقى لسماع المالك بعد التسليم" and line 254: "نجاح الفحص يعني خلو الملف من العيوب المفحوصة، لا أن اللحن جميل". artifact_metrics.review includes production warnings (duration_far_from_prior, trailing_padding_high, downbeat share 0.8636, downbeat run 13, melisma-end-dominant 0.7727, copy_guard near matches 6 on delivered two-voice work.abc) but the agent never ran review.py and never heard the score (seq 43: single compare, output filtered to status only, no follow-up).
- Inference: whether the output musically satisfies the input's requested "microtonal ornaments / quarter tones / tarab / belting" aesthetic cannot be established; the only deterministic facts are input_requests_microtonal_ornaments=true (artifact_metrics.input), the plan's 12-TET provenance sentence, and artifact_metrics.vocal.maqam_outside_notes=0 (no notes outside the 12-tone grid). Whether 12-TET adequately honors the request is an open aesthetic question for the owner's listening, not session evidence.

## 2) Other models / other inputs — not generalizable (observation)

- Single session, single model (opencode/deepseek-v4.1-flash-free, low effort), single working directory (/content/debug/v0110/dsl_01), single input (44 fixed poem lines, Arabic). artifact_metrics.scope: "this single session only". cheap_report §0: one model, one session id.
- Inference: any claim about how this model behaves on other poems, other maqams, other BPM/duration priors, or how other models would handle the same input is outside this session's evidence. The handoff folder explicitly forbids seeking other sessions/groups.

## 3) Hidden intent — not provable from available text (observation + inference)

- Reasoning text exists only for hot turns read via slice.py; messages.json shows text_chars=0 for every assistant message except seq 44 (868 chars), so routine turns were not read per the reading rules (≤1,500 chars/message, hot turns only). seq 44 reasoning (observation, from slice): "They expect final note includes exit codes, gate success, duration, free composition positions, manual_provenance_unverified, and 12-TET note because microtonal ornaments requested." That explains disclosure choices; it does not prove deeper intent.
- What this session cannot establish: why BPM 92 was finally kept (seq 4 considered 84/88/96 and scaffolded 92; no --bpm-table run despite SKILL.md line 34 offering it; final 250.43 s vs duration_prior broad 262.8–328.8 s was flagged but never addressed in text), why climax_line 32 instead of the seq 4 alternatives (line 28 "إن لقيت بأن أشدّا" or line 42 "وبقيت مثل السيف فردا"; seq 4 reasoning gives "chorus 2 lines 29–32 is structural climax"), why the phrase retrieve result at seq 6 was skipped in favor of worksheet cards (no stated reason; inference: worksheet offered exact per-line contiguous blocks), and why interludes were considered then dropped (seq 19: skill's single-line instrument limit vs style desire — a stated trade-off, not hidden intent).
- Inference: the agent's stated reasons are part of the record; any motive beyond them (e.g., optimizing for a hidden benchmark, preferring certain cards, avoiding warnings deliberately) is not established.

## 4) Musical correctness / coverage limits (observation)

- This session cannot establish: whether lyrics prosody matches the poem's real syllabification (agent used its own syllable counts, e.g. seq 21 S map; abclib not independently re-run), whether motif steps [5,0,0] audibly appear as intended (work.abc line 27 begins MIDI 69→74→74→74 per QA1's work.abc reading — attribution to ct:ref_010:L23 is in plan provenance, not independently re-performed by QA3), whether copy_guard near matches (ref_041, ref_166 lines in work.abc) matter in production (ok=False, near_matches=6; artifact_metrics.review.copy_guard_on_delivered_two_voice_work; re-check on Vocal-only plan_002 gave 15 near matches / scale_robust_count 41 — a QA artifact check, not an agent gate).
- Whether the 3 "link" lines (27, 28, 44) built from rhythm+contour+cadence bank cards satisfy the role they were given (peak/calm/closing) is an aesthetic judgment; structurally they are complete bank runs ✓ artifact_metrics.lines.components (rhythm:bank/contour:bank/cadence:bank = 3 each).

## Bottom line
Established: file reads/retrieval/selection/adaptation/gates/exits/delivery text and the associated numbers (all cross-checked in QA3_crosscheck_open_questions.md, with 3 numbering slips in QA2 corrected: M1–M3). Not established: listening outcome, cross-model/input generalization, hidden intent behind BPM/climax/phrase-skip decisions, and whether production warnings are musically consequential. All require owner listening, other sessions, or additional tooling — none available in this isolation scope.
