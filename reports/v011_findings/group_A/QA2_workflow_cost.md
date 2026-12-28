# QA2 — Workflow, gates, and cost sanity — session dsl_01 (ses_d42197884ffdhW4eo52KjSTp30)

Basis: analysis/cheap_report.md (sections 1–4), analysis/live_tool_trace.md (skill trace), analysis/session/tool_calls.json (msg_seq), analysis/artifact_metrics.json (files, plan, gates, instrument blocks), analysis/session/messages.json via slice.py seq 44 (final delivery). One session only. Every claim: observation vs inference marked; root cause tagged agent/tool/skill/harness/input.

## 1) S0–S8 actual vs expected_path_v0.11.0.md

| Stage | Expected v0.11.0 | Actual this session | Verdict |
|---|---|---|---|
| S0–S1 Read/init, plan.json | Few reads (input + SKILL.md), plan_scaffold once | seq 1: SKILL.md (34,676 chars, largest single read); seq 2: skill docs + input; seq 4: plan_scaffold -> plan.json (bpm=92, key=D, climax=32, calm=44) | OK |
| S2 Retrieval/instrument | retrieve 0–2 for score; instrument blocks only if input asks | 6 retrieve calls: blueprint + motif (seq 4), peak phrase + intro instrument (seq 6), outro instrument x2 (seq 16). Input has explicit instrument tags, so 2 bank blocks chosen: ip:ref_004:001 (intro before line 1) and ip:ref_115:016 (outro after line 44) | OK (instrument optional, driven by input) |
| S3 Options sheet | plan_worksheet once, summary only, partial re-sheet only if lines missing | seq 5 --help, seq 6 --schema, seq 7 full run -> worksheet.json 336,161 bytes; then the sheet re-opened via json.load 9 times across seq 9–18 | Deviation D3 |
| S4 Choices/plan | plan_assemble 1–3, plan_compile once, no comprehensive custom build scripts | choices.json written seq 25; plan_assemble ran 3 real times + schema probe; plan_compile ran 3 real times + schema probe (trace rows 13–20; cheap_report §4: assemble=4, compile=4 incl. schema probes) | Deviations D1, D4 |
| S5 Compile/verify | compile once, verify once, check work.abc once; re-run only on actual error | seq 31: verify_provenance then check.py work.abc --gate (both exit 0, same turn, correct order); re-run at seq 41 after post-gate edits | Deviation D1 (gate order itself correct) |
| S6/S7 Export/final gate | yue2_export + yue2_check + check score.abc --gate (3 calls), no --compare/--review in loop | seq 42: one &&-chained command with all three (all exit 0, same result); then seq 43: check.py work.abc --compare after the final gate | Deviations D2 (form), D2 (compare) |
| post_join_review | Before first export only if joins edited (join_lines never with instrument) | plan.join_lines=null, post_join_review=[] — never invoked | OK |
| S8 Delivery | Short message: both files, exit codes, gate success, duration, free composition, manual_provenance_unverified, 12-TET sentence | seq 44: score.abc + score.sidecar.json (+ work.abc, plan_002 internal), 44 lines, 4/4, key D, 92 BPM, duration 253.04s, 41 bank lines + 3 bank-card links, no free composition, instrument cards named, all exit codes 0 / status accepted, manual_provenance_unverified: true, exact prescribed 12-TET Arabic sentence | OK |

## 2) Deviations (observation -> inference -> root cause)

D1 — Pipeline re-runs after the gate passed, caused by post-gate edits.
- Observation: seq 31 ran verify_provenance.py (exit 0) then check.py work.abc --gate (exit 0) in the same message; seq 41 re-ran verify_provenance (#2) and check.py --gate (#2), both exit 0. Between them, seq 35 edited choices.json melisma positions via Python (`l['melisma']['positions']=[x+1 for x in ...]`, `fix={27:[8],28:[4,11],44:[4,11]}`) and seq 39 edited choices.json again (S/M dictionaries). Trace rows 13–20 show plan_assemble and plan_compile each ran 3 real times.
- Inference: re-runs were caused by musical edits to choices.json made after the gate, not by a gate failure (both exits were 0). expected_path §5: no re-compile/re-check without a change.
- Root cause: agent.

D2 — `--compare` run after the final gate.
- Observation: seq 42 chained yue2_export -> yue2_check -> check.py score.abc --gate --sidecar ... --maqam Ajam (all exit 0). seq 43 ran `check.py work.abc --compare --compact --maqam Ajam` after the final score gate.
- Inference: expected_path §5 flags `--compare` inside the agent loop as a red flag; it occurred after final delivery here. It did not change the delivery message (seq 44 does not mention it), but it is a path deviation.
- Root cause: agent.

D3 — Full options sheet re-read repeatedly in a loop.
- Observation: worksheet.json = 336,161 bytes (artifact_metrics/files), opened with json.load 9 times across seq 9–18; largest model-visible excerpt 17,593 chars (seq 9). worksheet_summary.json (23,442 bytes) read whole once (seq 8, within the ~30KB guidance).
- Inference: repeated full-file scans instead of one summary-based pass; expected_path §5 warns against printing/looping the full sheet.
- Root cause: agent.

D4 — Hand-written inline Python for selection/adaptation.
- Observation: cheap_report §4: 20 inline Python calls. Used to build line metadata (seq 7), edit melisma positions post-gate (seq 35, 39), compute syllable counts (seq 19).
- Inference: expected_path §4/S4 rule out comprehensive custom selection/build scripts; custom Python replaced mechanical skill scripts in parts of the path.
- Root cause: agent.

D5 — One failed command, recovered.
- Observation: cheap_report §4 exits {"None":7,"0":49,"1":1}; seq 11 inline Python reading worksheet.json exited 1; seq 12 retried a smaller targeted read (lines 41–44 phrase ids, exit 0).
- Inference: agent script error, recovered with a smaller read. No skill/input file read failed (all read calls completed).
- Root cause: agent (error and recovery).

D6 — Cost/context above estimate.
- Observation: 57 tool calls (shell=50, read=6, write=1) vs expected 12–22 vocal / 15–26 with instrument (expected_path §4) — about double the top estimate. Tool time 217s of 362s wall (>50%); retrieve.py 74.58s and plan_worksheet.py 63.75s dominate (trace). New input 148,197 tokens vs estimate ~10–25k tokens (30–90KB) — about 6x the top estimate. Peak prompt 170,020 at seq 44; no compaction declared (cheap_report §1–2).
- Inference: repeats (D1–D3) and repeated file reads drive the overrun.
- Root cause: agent.

## 3) Compliant items (no deviation)
- Gate order: verify_provenance precedes check.py --gate at both passes (seq 31, seq 41; tool_calls log shows verify listed before check in the same seq 31 message), matching S5->S6 in expected_path.
- Instrument blocks: two bank blocks, ip:ref_004:001 and ip:ref_115:016, bank_note_share=1.0, verified 2/2, bar_alignment=True (artifact_metrics §5). Input instrument tags justify enabling instrument; join_lines=null so join_lines+instrument never combined.
- 12-TET disclosure: plan.provenance_manual states "No quarter-tone or microtonal ornament is notated; the output is 12-TET" (artifact_metrics); seq 44 repeats the exact prescribed Arabic 12-TET sentence and discloses manual_provenance_unverified: true.
- Delivery accuracy (seq 44): all required elements present and consistent with facts (exit codes 0, accepted, score duration 253.04s vs 250.43s nominal work, 44/44 lyrics match poem per artifact_metrics).

## 4) Cost summary
- 46 messages, 42 assistant responses, 57 tool calls (above the 12–26 expected range), wall 362s, tool time 217s, total prompt 4,901,093 tokens, new input 148,197 tokens, output 12,781, reasoning 25,269 (cheap_report §1). Largest single tool output 34,676 chars (SKILL.md, seq 1). Total tool output chars 288,050. One non-zero exit (seq 11), recovered.
- Literally repeated commands: 2x verify_provenance and 2x check.py work.abc --gate (cheap_report §4).

**Verdict:** The S0–S8 skeleton, gate order, instrument decision, post_join_review non-use, 12-TET disclosure, and final delivery all conform to expected_path v0.11.0. Material deviations: re-runs of compile/verify/check after post-gate choices edits, `--compare` after the final gate, repeated full-sheet reads, and custom inline Python in selection/adaptation; cost is about double the estimate. All root causes trace to the session's agent, not to tool/skill/input.
