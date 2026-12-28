# QA2 — workflow, gates, cost sanity — session dsl_02 (ses_d42124774ffdfsHcvFNgIiLG5z)

Basis: expected_path_v0.11.0.md; analysis/cheap_report.md; analysis/outputs_check.md; analysis/artifact_metrics.json; analysis/live_tool_trace.md; analysis/session/tool_calls.json (50 calls); slice.py reads of msg 41/43/44/45. One session only; no code or skill changes. Every claim cites seq + quote/number or an artifact number; observation vs inference marked; root cause named where relevant.

## 1) Verdict

Actual S0–S8 follows the expected order: verify_provenance -> check --gate (work.abc) -> yue2_export -> yue2_check -> final check --gate (score.abc). All gates exit 0, none repeated, none skipped. No whole-file dumps, no post_join_review (none needed), 12-TET disclosed verbatim in the delivery, manual_provenance_unverified: true declared. Items O1–O9 below are observations only; none changes a Q1–Q8 answer.

## 2) Phase comparison vs expected path

S0–S1: reads skill-philosophy.md (msg 1), ajam input + مثال-كامل.md (msg 2), bank README + script schemas (msg 4), duration_prior.py once (msg 8), plan_scaffold first run msg 8 (live trace line 1: --calm-line 39). [observation]
S2: retrieve blueprint + motif --brief; retrieve instrument intro + outro --compact (trace lines 5, 6, 11, 12); worksheet instrument groups inspected msg 26–27. [observation]
S3: plan_worksheet x3 (schema, full, lines_extra extra); no per-line loop. worksheet.json = 304,733 B inspected only via snippets (msg 14/15/18 print keys/first lines/all-line summary); never catted whole. manifest.json 146,835 B never read. [observation]
S4: choices.json hand-written (msg 38 write), plan_assemble -> plan_002.json (msg 39); inline ref/duration checks (msg 23/24/27/28/33/34). [observation]
S5: plan_compile -> work.abc + manifest (msg 40). [observation]
S6: check.py work.abc --gate exit 0, 237.5 s, 95 maqam (msg 41).
Gate order: tool_calls.json records verify_provenance (msg 41, t=385.96 s, exit 0) immediately before check.py work.abc (t=386.16 s, exit 0) — matches expected S5->S6. [observation] Note: live_tool_trace timestamps list check.py (1798483189.012) marginally before verify_provenance (1798483189.303): sub-second conflict between the two normalized logs; both gates ran once, exit 0, no skip — inference: trace normalization artifact, not a path deviation. Root cause: harness/tool trace.
S7: msg 43 chains yue2_export (exit 0) -> yue2_check (ok: true) -> check.py score.abc --gate --sidecar --maqam Ajam (exit 0, 96 maqam, 240.0 s). Agent reasoning msg 43: "No post_join_review changes." — consistent with plan join_lines=null / post_join_review=[] (artifact_metrics plan). score.abc tail ends Z| (msg 44). [observation]
S8: delivery msg 45 (Arabic): names score.abc + score.sidecar.json; reports all five exit codes 0 (verify_provenance pass: true 44/44 lines; check work.abc accepted; yue2_export 0; yue2_check ok: true no errors/warnings; check score.abc accepted); final duration 240.0 s; 44/44 full_bank lines, 0 free lines; 2 bank Ins phrases (55 notes); manual_provenance_unverified: true; exact 12-TET sentence: "ملاحظة: المخرج بأنصاف التون (12-TET) ولا يمثّل أرباع التون أو الزخارف الميكروتونية المطلوبة." [observation] Matches expected S8 evidence list.

## 3) Deviations and observations (Q1–Q8 relevant)

O1 plan_scaffold repeated (calm_line 39 -> 42; trace lines 1 and 4). Allowed by expected path ("إعادة عند تغيير قرار موثق فقط"); final plan calm_line=42 (artifact_metrics plan_json_design). No stated reason for 39->42 in sampled turns; msg 13 ran inline energy analysis of plan.json (46.7 s, longest call). [observation] Root cause: agent decision.
O2 one non-zero exit: msg 31 inline Python (abclib syllable groups) exit 1 at t=298.24 s; retried msg 32 exit 0 at t=316.38 s (tool_calls.json entries 36–37). Not a repeated failed command; cheap_report §4: no verbatim duplicate commands. [observation] Root cause: agent inline snippet.
O3 inline Python heavy: 21 inline Python calls (cheap_report §4), incl. importing skill libs abclib/plan_compile for targeted checks; no comprehensive selection/build script written; choices.json written by hand then plan_assemble. Within expected ("بلا سكربتات اختيار/بناء شاملة"), but drives the high shell count. [observation] Root cause: agent.
O4 cost vs budget: skill-script calls = 19 (trace: 16 non-probe, 3 probes, 0 failed; skill time 89.64 s) — inside expected 15–26 for instrument path. Total tool calls = 50 (shell 46, read 3, write 1) above the 12–22 skill-call estimate; cheap_report §6 flags it. Cause: 21 inline Python calls + doc/script reads (shell 46). Context stayed small: max single tool output 20,159 chars (msg 11, retrieval doc) <= ~30 KB guideline; worksheet.json 304,733 B and manifest.json 146,835 B never dumped; sidecar 92,002 B read keys-only (msg 44). Peak prompt 139,272 at seq 45; no compaction declared (cheap_report §2). Totals: prompt 3,872,159; new input 157,855; output 13,955; reasoning 25,624 tokens; wall 405 s. [observation/numbers]
O5 no post_join_review executed (none required: join_lines null, no joins edited; instrument blocks do not combine with join_lines). Agent checked plan_compile for post_join_review/provenance hooks (msg 36) and acted on none. [observation] Consistent with expected.
O6 final delivery did not disclose that 240.0 s is below the duration_prior estimate (289.9 s; usual 4:35–5:07; broad 4:23–5:29) nor the advisory warning duration_far_from_prior [237.5, [262.8,328.8]] (outputs_check §7). Advisory only, not a gate failure; not required by expected S8. [observation] Minor omission note.
O7 worksheet header scale_map=chromatic while plan/plan_002=diatonic (outputs_check §7; artifact_metrics scale_map_worksheet_header). Not referenced by agent in sampled turns; harmless metadata mismatch. [observation]
O8 instrument blocks: 2 bank cards (ip:ref_004:001 intro before line 1; ip:ref_004:010 outro after line 44), bank_note_share=1.0, adapted 0.0; verify_provenance: instrument blocks 2/2, bar_alignment=True (outputs_check §5–6). Justified by input's explicit Intro/Outro instrument tags (artifact_metrics input). No join_lines with instrument. Ins ends Z| (msg 44 tail). [observation] Consistent with expected instrument path.
O9 gate-order sub-second log conflict (see S6): observation across artifacts; inference: normalization artifact, not a skipped/repeated gate. Root cause: harness/tool trace.

## 4) Cost/context summary

| metric | value | source |
|---|---|---|
| tool calls total | 50 (shell 46, read 3, write 1) | cheap_report §4 / tool_calls.json |
| skill-script calls | 19 (16 non-probe, 3 probes, 0 failed) | outputs_check §8 / live_tool_trace |
| wall time / tool time | 405 s / 150 s | cheap_report §1 |
| skill time / span (trace) | 89.64 s / 369.0 s | outputs_check §8 |
| peak prompt | 139,272 at seq 45 | cheap_report §2 |
| prompt / cache read / new input / output / reasoning tokens | 3,872,159 / 3,714,304 / 157,855 / 13,955 / 25,624 | cheap_report §1 |
| largest single tool output | 20,159 chars (msg 11) | cheap_report §5 |
| compaction | none declared | cheap_report §2 |
| repeats | plan_scaffold x2 (calm 39->42); check x2 (work.abc + score.abc); no verbatim duplicates | cheap_report §4 / trace |

## 5) Conclusion

Path conforms to expected v0.11.0 order with all gates passing once; no large-input or custom-script violations; post_join_review correctly unused; final delivery accurate and complete, including the 12-TET disclosure and manual_provenance_unverified flag. O1–O9 are observations only; none changes Q1–Q8.
