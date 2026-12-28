# QA2 — Workflow, gates, cost sanity (session dsl_02 / ses_d43ea3e02ffdBJjfemzCqj5Ist, v0.9.0)

Method: compare actual S0–S8 against expected_path_v0.9.0.md. Evidence: analysis/cheap_report.md, analysis/outputs_check.md, analysis/artifact_metrics.json, analysis/session/tool_calls.json, analysis/live_tool_trace.md (skill trace), slice.py hot turns. `seq` = message seq in messages.json. Observation vs inference marked; root cause tagged where relevant. Numbers are observations; stage attribution and "root cause" labels are inference.

## S0–S8 actual vs expected

| Stage | Expected v0.9.0 | Actual (this session) | Deviation |
|---|---|---|---|
| S0 read/init | few reads: input + SKILL (+1 doc) | seq 1 ls/find input; seq 2 read skill-philosophy.md, ajam_f9cb7bf5.txt (2478/3362 B, essentially full), مثال-كامل.md; seq 3–4 inline parse of poem; seq 9 read bank/README.md | None material. Input read once. |
| S1 plan | plan_scaffold.py once | seq 5 plan_scaffold.py --climax-line 27 --calm-line 44 --out plan.json --compact; duration_prior.py once | None. Plan built once. |
| S2 retrieve | retrieve.py 0–2 brief | seq 6 retrieve.py blueprint + retrieve.py motif, both --brief (blueprint_brief.json, motif_brief.json) | None. Two brief retrievals. |
| S3 worksheet | plan_worksheet.py once (1–2 calls max), summary ≤24KB | plan_worksheet.py full generation TWICE (live_tool_trace #8 53548 ms, #9 51704 ms), both writing worksheet.json (334,462 B). worksheet_summary.json (23,311 B) read verbatim 3× (seq 12, 13, 14) + head (seq 11). cheap_report: plan_worksheet.py = 4 executions; "أوامر مكررة حرفيًا: 3× worksheet_summary.json" | **Repeat deviation**: full worksheet regenerated without a failing line set; expected 1–2 calls max. Root cause: agent. |
| S4 choices/assemble | manual choice + plan_assemble.py 1–3 | seq 29–39 inline Python builds manual phrase map (line/card/seg/start/melisma/entry_rest); seq 39 calls plan_assemble.py → plan_002.json ("choices lines 44", complete true). choices.json mtime 10:05:20, plan_002.json 10:05:21 | Inline Python did selection/building work (beyond mechanical plan_assemble). Root cause: agent. |
| S5 compile/verify | plan_compile.py once, verify_provenance.py once | seq 40 plan_compile.py → work.abc (44/44 phrase), verify_provenance.py --brief --compact; both exit 0 | None. |
| S6 gate | check.py work.abc --gate --compact once | seq 40 check.py work.abc --gate --compact → gate_exit=0. PLUS seq 42 check.py work.abc --compare --compact --maqam Ajam > compare_work.json (exit 0) | **Red flag**: --compare inside agent loop (expected: none). Created compare_work.json (16,044 B). |
| S7 export/final gate | yue2_export + yue2_check + check.py score.abc --gate --sidecar | seq 43 yue2_export.py (exit 0), yue2_check.py (ok true), check.py score.abc --gate --sidecar (score_gate_exit=0) | None. Order correct. |
| S8 delivery | short message: files, exits, gates, duration, free composition, manual_provenance_unverified | seq 45 final Arabic message reports all five exit codes, 44/44, manual_provenance_unverified true, duration 277.14 s, 97 bars, no free lines, climax 27–28, calm 44, no post_join_review edits | Matches artifacts (nominal 274.29 s, sidecar 97 bars, phrase 44/44). Accurate. |

## Gate order
Observation: verify_provenance (seq 40) → check.py work.abc --gate (seq 40, exit 0) → [seq 42 check.py --compare, extra] → yue2_export (seq 43) → yue2_check (seq 43) → check.py score.abc --gate --sidecar (seq 43, exit 0). All five gates/checks exit 0. No gate skipped. Order matches expected S5→S7; the only addition is --compare.

## Repeats
- plan_worksheet.py full generation ×2 (live_tool_trace #8/#9) — red flag per expected_path §5 ("تشغيل plan_worksheet.py كاملة أكثر من مرة بلا سبب").
- worksheet_summary.json read verbatim 3× (seq 12, 13, 14) plus head (seq 11).
- No re-compile/re-check after any gate (seq 44 is read-only ls/tail; seq 45 delivery). No post_join_review edit: plan.json join_lines=null, post_join_review=[] (artifact_metrics); seq 45 confirms "لم تُجرَ تعديلات post_join_review".

## Failures (file reads / commands)
- seq 10 inline Python exit 1: JSONDecodeError loading worksheet.json (file empty/invalid at that moment); recovered by reading worksheet_summary.json (seq 11–14). Root cause: tool/input timing.
- seq 16 inline Python exit 1: "unsupported format string passed to NoneType" iterating worksheet.json phrase candidates; recovered. Root cause: tool/agent.
- seq 21 inline Python exit 1: FileNotFoundError .opencode/skills/lahn/bank/phrases.jsonl — bank data omitted by design in this package (version_check.md); not an agent error. Root cause: input/harness.
- cheap_report non-zero exits total = 3 (msg 10, 16, 21), all inline Python; skill-script exits all 0 (live_tool_trace).

## Large inputs / context / compaction
- Large files present but not read in full by the model: worksheet.json 334,462 B, manifest.json 109,913 B, score.sidecar.json 82,060 B. Per-call tool output stayed small (max single output 12,228 chars at seq 17; cheap_report top-5 all ≤12,228). work.abc read at seq 41 (10,509 chars); sidecar read as keys only at seq 44.
- Context: peak prompt 161,119 at seq 45; total prompt 4,081,904; new input 114,672; output 11,936; wall 475 s, tool time 180 s. No automatic compaction declared (cheap_report "الضغط التلقائي: لا شيء معلن").
- Tool count: 44 calls (shell=36, read=8) vs expected 12–22 — above budget. Inline Python calls: 18 (cheap_report). Expected new context 30–90 KB; actual new input 114,672 (~114 KB) — above estimate.

## Custom scripts / inline Python
- 18 inline Python calls (cheap_report). Inline Python parsed the poem (seq 3), built line meta/phrase map (seq 18, 29), chose phrases (seq 19, 25–26, 28), and produced plan_002 via plan_assemble (seq 39). Expected path: no comprehensive selection/building scripts; only mechanical plan_assemble/line_helper. Deviation: agent used inline Python for selection/building. Root cause: agent.

## post_join_review / post-check edits
- No post_join_review edits (plan post_join_review=[], seq 45). compare_work.json created at seq 42 (after the work.abc gate, before export) by the --compare call; it is a comparison artifact, not an edit to score.abc/work.abc. No file modified after the final gate (seq 43); seq 44 is read-only inspection.

## Final delivery accuracy (seq 45)
- Reports: score.abc (97 bars, 277.14 s / 4:37), score.sidecar.json, work.abc, plan_002.json, choices.json; verify_provenance exit 0, 44/44, manual_provenance_unverified true; check work gate exit 0 accepted; yue2_export exit 0; yue2_check exit 0 ok true; check score gate exit 0 accepted; config 4/4 D Ajam 84 BPM; 44 phrase lines, repeated card ref_040:e17 at 5–8 and 29–32, 0 free lines; climax 27–28, calm 44; no post_join_review.
- Cross-check vs artifacts: delivery 277.14 s matches yue2_check nominal_duration_seconds 277.14; sidecar 97 bars / 532 note events matches; phrase 44/44 matches; manual_provenance_unverified true matches. Delivery accurate; no beauty overclaim (reasoning: "The final note should not overclaim beauty"). Nothing material omitted.

## Cost verdict
- Gates: all present, all exit 0, correct order — PASS.
- Deviations relevant to Q1–Q8: (a) extra check.py --compare creating compare_work.json (Q7/post-check); (b) plan_worksheet.py full regenerated twice + worksheet_summary.json re-read 3× (Q2 worksheet use); (c) 18 inline Python calls doing selection/building (Q1 custom scripts); (d) 3 inline-Python failures recovered (seq 10/16/21; Q1 failures); (e) tool count 44 vs 12–22 and new input ~114 KB vs 30–90 KB estimate (cost above budget); (f) no compaction declared.
- No skipped gate, no post-check edit to the delivered score, final reporting matches artifacts.
