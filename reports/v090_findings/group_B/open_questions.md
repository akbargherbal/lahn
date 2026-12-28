# Open questions — session ses_d43ea3e02ffdBJjfemzCqj5Ist (v0.9.0)

Questions this single session cannot establish. Observation = what trace/artifacts show; inference = what is not shown. Root cause tags: skill / tool / agent / harness / input. Deviations already established inside the session (worksheet run twice, --compare in the loop, 18 inline Python calls, 3 recovered failures, tool count 44 vs 12–22 budget) are answered in QA1/QA2 and are not re-listed here.

1. Why motif_card ref_040:e17 was chosen (and not one of the mt:* candidates)?
   Observation: provenance names ref_040:e17; it was reused whole-card at lines 5–8 and 29–32. artifact_metrics.json retrieval_worksheet lists 5 mt:* candidates (mt:01007 0.992 … mt:03820 0.83); no inspected reasoning states a choice reason. Inference: none available. Root cause: agent (choice rationale not recorded).

2. Why calm_line 44? Why plan range bounds 40–96? Why does line 44 end on MIDI 64 (E4) while provenance calls the outro an "A3 ending" (line 44 starts at MIDI 57/A3)?
   Observation: scaffold fixed climax 27 / calm 44 / bounds 40–96; artifact: actual range 50–71 (21 semitones), line 44 ends MIDI 64 E4. Design text (seq 10) explains peak 27–28 but not calm 44 or the bounds. Inference: none stated. Root cause: agent (design decision, rationale absent).

3. Did the lines.json metadata revision cause the second full worksheet run (seq 18)?
   Observation: run 1 at seq 10; run 2 at seq 18 after lines.json was rewritten (roles/energy/melisma changed; seq 19 "Lines 19-28 now correct verse3"); both were full runs with no --lines. Inference: likely yes, but the trace does not log causality. Root cause: agent (process deviation vs SKILL "worksheet once").

4. Would copy_guard (exit 1, 14 near matches across 44 lines) have changed anything before delivery?
   Observation: artifact-only check; not a session tool call and not in the live trace; never run in the loop. Cannot establish effect or intent. Root cause: tool (check outside the agent loop).

5. Do the workflow and result generalize to other models, inputs, or style prompts (electric oud, backing vocals, choir, microtonal ornaments)?
   Observation: one session, one Arabic input; style prompt requests instruments/choir/microtonal rendering; output has Vocal only (532 notes) and Ins rests (0 notes) per SKILL line 50. Cannot establish other cases. Root cause: input/harness (single-session scope).

6. Is the melody beautiful or effective?
   Observation: no listening; SKILL forbids beauty claims; final message does not call it excellent. Cannot establish; owner's judgment after listening. Root cause: skill (by design — no listening in this investigation).

7. Why is bank/phrases.jsonl absent while bank/cards.jsonl exists (50 MB)?
   Observation: phrases.jsonl missing (seq 21 FileNotFoundError); cards.jsonl present and used at seq 19; agent self-corrected by listing the bank (seq 22). Not established whether absence is by design, packaging, or error. Root cause: not established (unknown).