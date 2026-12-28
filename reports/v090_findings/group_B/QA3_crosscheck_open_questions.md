# QA3 — Cross-check and open questions (session ses_d43ea3e02ffdBJjfemzCqj5Ist, v0.9.0)

## Method
Re-checked numbers and quotes in QA1_questions.md and QA2_workflow_cost.md against analysis/outputs_check.md, analysis/artifact_metrics.json, outputs.zip (plan/choices/work/score/sidecar/compare files), analysis/session/tool_calls.json, analysis/live_tool_trace.md, analysis/cheap_report.md, skill_snapshot/SKILL.md, and analysis/session/messages.json. Bounded reads only (slice.py, grep, computed aggregates); raw session file never read; no inputs, outputs.zip, or skill_snapshot modified. Every claim cites seq + literal quote (<= 300 chars) or an artifact/code number. Status: OK / minor mismatch / unsupported claim.

## Cross-check results
| # | Claim (QA1/QA2) | Checked against | Status | Note |
|---|-----------------|-----------------|--------|------|
| 1 | Read order; 3 shell failures (seq 10/16/21); 17 skill traces exit 0 | tool_calls.json, live_tool_trace.md | OK | Failures were inline Python; skill-script exits all 0 |
| 2 | Read sizes: skill-philosophy 7,747; input 2,478; مثال-كامل 10,588; bank README 10,912; cards 10,531 | tool_calls.json out_chars | OK | Input file is 3,362 bytes; 2,478 is read-tool output chars (Arabic multibyte) — unit distinction only |
| 3 | Retrieval blueprint/motif IDs + scores | artifact_metrics.json retrieval_worksheet | OK | Exact match: 0.766/0.764/0.763/0.685/0.639; 0.992/0.989/0.886/0.979/0.83 |
| 4 | Worksheet candidate totals phrase 132 / rhythm 176 / contour 175 / cadence 132 | artifact_metrics.json worksheet_line_candidate_counts | OK | Recomputed over 44 lines; contour is 43x4 + 1x3 |
| 5 | Adaptation aggregates: mean interval 0.6267, snapped 6, melisma 116/39, padding 796 ticks (0.2591) | artifact_metrics.json sources.per_line | OK | Recomputed exactly |
| 6 | Per-line table: starts/snaps/entry rests/melisma (QA1 Q3 table) | artifact_metrics.json lines 1–44 | OK | Spot-checked lines 1–4, 6, 22–24, 43–44; all match |
| 7 | Gates/exits/durations/mtimes; compare_work.json; copy_guard exit 1 / 14 matches | tool_calls.json, artifact_metrics.json gates | OK | All exits 0; mtimes match (choices 10:05:20, plan_002 10:05:21, work 10:05:24, compare 10:05:32, score 10:05:38) |
| 8 | Final message quotes (seq 45): duration 277.14 s, 97 bars, 44/44, manual flag, all exit codes | slice.py seq 45 text | OK | Quotes match verbatim |
| 9 | Reasoning total 106,031 chars across 43 assistant messages; top-5 seqs 27/18/29/19/20 = 66,817 = 63.0% | analysis/session/messages.json | OK | Recomputed exactly |
| 10 | SKILL.md line citations 21/25/26/27/29/30/37/39/40/49/50/240 | skill_snapshot/SKILL.md | OK | All line citations match wording |

## Mismatches flagged
M1 (minor, QA2 §S3): "both writing worksheet.json (334,462 B)". Run 1 (seq 10 / trace #8) wrote 334,840 B; only run 2 (seq 18 / trace #9) wrote the final 334,462 B. QA1 line 26 gives final sizes correctly. Root cause: none (reporting slip).
M2 (minor, QA2 line 28): seq-10 JSONDecodeError described as "loading worksheet.json (file empty/invalid)". Actually worksheet.json was written successfully (334,840 B); the failing parse was worksheet_summary.json, a plain-text summary (`file`: ASCII text), not JSON, and not empty. QA1 line 22 states it correctly. Root cause: none (reporting slip).
M3 (unsupported, QA2 line 30): phrases.jsonl absence attributed to "bank data omitted by design ... not an agent error ... root cause input/harness". Evidence only: phrases.jsonl absent while cards.jsonl (50 MB) exists and was used at seq 19; agent listed the bank (seq 22) and continued. No session evidence for "omitted by design" (no version_check.md in the package). Wrong filename is an agent/tool path assumption that self-corrected; root cause input/harness is NOT established from this session.
M4 (minor, cheap_report line 56): "plan_worksheet.py=4 (1 failed)". The seq-10 exit-1 belonged to inline Python that ran after plan_worksheet.py exited 0; all 17 skill-script trace calls exited 0 (artifact gates: tool_trace_nonzero_exits empty). QA1/QA2 prose handle this correctly; the cheap_report summary line mislabels if read literally.
M5 (imprecise, QA2 S0): "ajam_f9cb7bf5.txt (2478/3362 B, essentially full)". Mixes read output chars (2,478) with file bytes (3,362); "essentially full" is not verifiable from the truncated output head.

answers.json: valid JSON, keys Q1–Q8, each with answer/evidence/inference/root_cause per the schema — OK.

## Top 5 evidence quotes (seq + literal quote, each <= 300 chars)
1. seq 45: "`score.abc` — سكور YuE2 الأصلي، 97 مازورة، المدة النهائية **277.14 ثانية (4:37)**."
2. seq 5: `--source poem.txt --meter 4/4 --key D --bpm 84 --climax-line 27 --calm-line 44 --out plan.json --compact`
3. seq 16: "seg0 33 notes vs 8 syllables! That's an extreme melisma (25 extra notes on 8 syllables)"
4. seq 29: "That's too high for male belt (A5=880Hz) maybe not ideal; could shift down octave by choosing start_midi 57 (A3) -> first A3, max 69 A4."
5. seq 42: `python3 "$SK/scripts/check.py" work.abc --compare --compact --maqam "Ajam" > compare_work.json`

## What this single session cannot establish
Observation vs inference; root cause tagged where relevant (skill / tool / agent / harness / input).

- Listening/beauty. Observation: no listening turn/tool exists; SKILL line 240 forbids calling the melody excellent, and the final message does not overclaim. Inference about beauty or musical quality is not possible; that is the owner's judgment after listening. Root cause: skill (by design).
- Other models/inputs. Observation: one session file, one input (`ajam_f9cb7bf5.txt`), one model (`opencode/deepseek-v4.1-flash-free`). Cannot establish behavior on other models, inputs, style prompts, or maqams. Root cause: input/harness — single-session scope, not a session fault.
- Hidden intent. Observation: reason_chars (106,031) measures emitted text only. Inspected reasoning states reasons for some choices (melisma restraint at seq 16; register anchor at seq 29; intentional breaths at seq 38) but not others. Cannot establish why motif_card ref_040:e17 was chosen over the mt:* candidates, why calm_line 44, or whether stated reasons were the true causes. Root cause: agent — inner reasoning not visible beyond the emitted text.
- Causality beyond the visible trace. Observation: the second full worksheet run (seq 18) followed the lines.json revision (seq 18 rewritten lines.json; seq 19 "Lines 19-28 now correct verse3"); both runs were full, no --lines. Causality is inferred from content/timing, not logged. copy_guard (exit 1, 14 near matches over 44 lines) is an artifact-only check, never a session tool call or trace entry; its effect on delivery cannot be established. Root cause: tool — check outside the agent loop.
- Phrases.jsonl absence. Observation: file absent (seq 21 FileNotFoundError); cards.jsonl present and used at seq 19; agent self-corrected. Whether absence is by design, packaging, or error is not established — do not tag input/harness; treat as unknown.