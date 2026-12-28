# HA3 — Workflow, gates, and cost: actual S0–S8 vs expected v0.8.0

Session ses_d46d31b2affdgGdEyLibaNW6cy, model deepseek-v4.1-flash-free (low), 69 messages, 72 tool calls, wall 514s, tool time 174s (cheap_report §1). One session only.

Sources: analysis/cheap_report.md, analysis/session/tool_calls.json (72 calls), analysis/outputs_check.md, analysis/artifact_metrics.json, expected_path_v0.8.0.md.
Convention: seq = message seq in messages.json. Every claim gives seq + short quote or number. OBS = observation; INF = inference.

## 1 Actual sequence S0–S8 (observed)

- S0 exploration: read skill docs seq 1–2 (skill-philosophy.md 7,747 chars; مثال-كامل.md 10,416 chars) and bank README seq 2 (10,837 chars); `ls` + `plan_scaffold.py --help` seq 4; `plan_scaffold.py --source ajam_f9cb7bf5.txt ...` ran seq 3, exited 1 (cheap_report §4).
- S1 plan: plan.json consumed at seq 9 (per-line energy map over lines 1–44, inline Python). No separate scaffold success logged in tool_calls.json.
- S2 blueprint/motif: `retrieve.py` blueprint + motif in one shell call seq 4 (16.9s, out 11,321 chars); retrieve ×2 total (cheap_report §4). Within expected 0–2.
- S3 worksheet: `plan_worksheet.py` real run seq 9 (56.8s, longest call; cheap_report §4); worksheet ×2 total; inline-Python row reviews seq 9, 10, 11, 15, 30, 31, 32, 58. Within expected 1–2.
- S4 choices: `work/choices.json` written once seq 27 (44 chars), edited 6 times seq 34, 35, 61, 62 (cheap_report §4: edit=6, write=1). Custom script `work/inspect_cards.py`: written seq 19; re-run seq 29, 30, 31 — 4 invocations total in tool_calls.json (matches cheap_report §4).
- S5/S6 gate pass 1: seq 37 chains `plan_compile.py --compact; verify_provenance.py --brief --compact; check.py work/work.abc --gate --compact` — exit 0, out 964 chars, t=383.65s.
- Between passes: `cat work/work.abc` whole file seq 38 (out 9,151 chars); chunks seq 48–49; manifest dump seq 51; repeated-interval n-gram hunts seq 52 (exit 1, incomplete), 53, 54; motif check seq 55.
- Pitch audit seq 59, 61, 64 (bad_count; manifest span 50–76 = 26 semitones per seq 64 audit; artifact_metrics H4.work_metrics.range_semitones reports 14.0 under a different definition).
- Choices read seq 60, edited seq 61–62.
- S5/S6 gate pass 2: seq 63 chains assemble + compile + verify + check --gate — exit 0, out 1,227 chars, t=489.93s. Re-run although pass 1 already passed (no gate error).
- S7 export: seq 65 chains `yue2_export.py ... score.abc --sidecar score.sidecar.json; yue2_check.py score.abc --compact; check.py score.abc --gate --compact --sidecar score.sidecar.json` — exit 0 (seq 65). yue2_check ok:true, errors []; n_bars 98; gate GATE_EXIT=0, structural_errors [].
- S8 delivery: 0 tool calls (cheap_report §3); seq 67 TEXT gives the full Arabic delivery message.
- Delivery confirmed (seq 67): `score.abc` + `score.sidecar.json` delivered; all runs exit 0 — assemble 44 lines complete; compile 44 lines, 563 notes, no warnings; verify_provenance pass:true 44/44; work.abc gate accepted.
- Delivery confirmed (seq 67): yue2_export once; yue2_check ok:true; score.abc gate accepted, yue2-native; final duration 235.2 s (3:55) at 100 BPM, 4/4.
- Delivery details from seq 67: full bank 44 lines, 40 full-phrase, 4 joins (lines 8, 26, 29, 30), 0 free composition; MIDI span 50–76 (D3–E5); Ins silence only; `post_join_review` empty — no join adjustments after translation.

## 2 Gate order vs expected

| Stage | Expected v0.8.0 | Actual this session |
|---|---|---|
| S5 | `plan_compile.py --compact` once, `verify_provenance.py --brief --compact` once (retry only on real error) | Pass 1 seq 37: compile + verify + check --gate chained, all exit 0. Pass 2 seq 63 after pass 1 passed |
| S6 | `check.py work.abc --gate --compact` once | check inside chains seq 37, 63, 65 (×3 total; cheap_report §4: check.py=3) |
| S7 | `yue2_export.py` once, `yue2_check.py`, final gate on score.abc with sidecar | seq 65: export + yue2_check + `check.py score.abc --gate --compact --sidecar score.sidecar.json`, all exit 0 |
| S8 | short Arabic message, exit codes, duration, no tools | 0 tool calls |

OBS: gate order preserved in every pass (compile → verify_provenance → check --gate → ... → yue2_export → yue2_check → final gate on score.abc). INF: chaining three scripts in one shell call compresses the expected separate calls; outcome (all exit 0) matches, granularity does not.

## 3 Repeats (OBS; numbers from cheap_report §4 and tool_calls.json)

- plan_assemble.py ×4 (1 failure: seq 28 exit 1; retry seq 36 succeeded after fixing choices — one local retry after a real error, allowed); re-run again inside pass 2 seq 63.
- plan_compile.py ×3 (seq 4 --schema probe, seq 37, seq 63); verify_provenance.py ×2 (seq 37, seq 63); check.py ×3 (seq 37, 63, 65).
- plan_worksheet.py ×2, retrieve.py ×2, plan_scaffold.py ×2 (1 failure seq 3), inspect_cards.py ×4, yue2_export.py ×1, yue2_check.py ×1.
- No re-compile to zero warnings: work review stayed advisory, work_status accepted, work_exit 0 (outputs_check §A H4; artifact_metrics H4).
- Non-zero exits ×3: seq 3 scaffold exit 1, seq 28 assemble exit 1, seq 52 inline Python exit 1 (incomplete repeated-interval hunt). INF: repeat count is elevated vs budget but each repeat has a trigger (fix after failure, choice edits, score inspection); no blind loop.

## 4 Large inputs, context, compaction

- Peak prompt 169,313 tokens at seq 46; top-5 prompts seq 46/44/43/41/40 (~167K–169K); auto-compaction at seq 47 → 109,654 tokens, summary 16,975 chars (cheap_report §2).
- Largest single tool output 16,926 chars seq 10; then 16,423 chars seq 15; whole-score `cat work/work.abc` 9,151 chars seq 38 (cheap_report §4).
- Prompt total 6,042,546; new input 189,362; output 23,464; thinking 53,860; tool output chars 290,157 (cheap_report §1).
- Sidecar is 66,790 chars but only keys were printed seq 66 (file not dumped to context). INF: context stayed within range thanks to compaction at seq 47; peak 169K tokens is high vs the ~10–25K token context estimate in expected_path §4 but that estimate covers new text, not cached prompt.

## 5 Custom scripts / inline Python

- 26 inline Python calls (cheap_report §4): per-line energy map seq 9; worksheet row reviews seq 10, 11, 15, 30, 31, 32, 58; card excerpt dumps seq 21, 39; manifest dumps seq 51; repeated-interval n-gram hunts seq 52, 53, 54; pitch-class audits seq 59, 61, 64.
- Custom script `work/inspect_cards.py` written seq 19 (write+run with 14 card ids); re-run seq 29, 30, 31 — 4 invocations total in tool_calls.json (matches cheap_report §4) — agent-built selection/inspection tool, mechanical, not a score builder.
- No custom generation script; no `/tmp` work data (work/ kept beside plan). INF: inline Python is the agent's main analysis instrument; used for card attempts (H1) and repeat/motif checks (H4), not for rebuilding the score.

## 6 post_join_review

- Never called: artifact_metrics H7 `post_join_review: []`, `review_py_calls: 0`, `full_check_calls: 0`. OBS.
- Choices read seq 60 and edited seq 61–62; pass 2 re-ran assemble+compile+verify+check (seq 63) without post_join_review. Expected path: post_join_review before first export only if joins adjusted. INF: deviation from expected S7; not a listed red flag.

## 7 Final delivery accuracy (OBS)

- Deliverables `score.abc` + `score.sidecar.json` produced once, seq 65: `work/work.abc -> score.abc (+ score.sidecar.json)`, EXPORT_EXIT=0 (slice seq 65).
- yue2_check ok:true, errors []; summary n_bars 98, duration_s 235.2 (nominal 232.8s per artifact_metrics summary); final gate GATE_EXIT=0, structural_errors [] (seq 65).
- Ins: 0 notes, 98 bars, 98 rest bars (outputs_check §A H8) — matches skill-mandated silent Ins.
- Line sources: phrase 40 / parts 4; 15 phrase blocks, 15 unique cards, reused {} (outputs_check §A H1/H3).
- Final score structure read head+tail seq 66 (Vocal + Ins(Z| rest bars)); sidecar keys printed.
- INF: delivery complete, all gates green; seq 67 TEXT confirms exit codes, duration 235.2 s, provenance pass:true, 44/44 lines documented.

## 8 Deviations relevant to hypotheses

- H4 (warning-chasing): repeat-hunting via Python seq 52 (exit 1, incomplete), 53, 54; motif check seq 55 — all after gate pass 1. No review.py/--compare/--full-check runs (artifact_metrics H7: 0 calls), no recompile to zero warnings. INF: light repetition inspection, not warning-chasing.
- H7 (whole-score read/revision): whole-score structural read seq 38/49/51 and manifest pitch audit seq 64, but review_py_calls=0, post_join_review=[], no --review/--compare anywhere. INF: structural read happened; musical whole-song revision before delivery: no evidence.
- H1 (card attempts): card consultation via inspect_cards.py (seq 19 write; runs seq 29, 30, 31 — 4 invocations total) and excerpt dumps seq 21, 39; outcome 15 unique cards, 0 reused (outputs_check H1). INF: cards were attempted; no reuse attempt recorded.
- H3 (worksheet): scaffold pre-fills rhythm/contour/melisma per line with no phrase slot (artifact_metrics H3: no phrase slot); per-line energy seq 9; result 40 phrase / 4 parts lines (outputs_check H3). INF: skeleton-first workflow, mostly phrase outcome — H3 not borne out in delivered score.

## 9 Cost bottom line

- Tool calls 72 vs expected 12–22 (cheap_report §4, §6); wall 514s, tool 174s (cheap_report §1).
- Longest calls: seq 9 56.8s (plan_worksheet), seq 4 16.9s, seq 27 11.1s, seq 19 7.9s, seq 30 7.6s (cheap_report §4).
- Exits 0×58 / None×11 / 1×3 (seq 3, 28, 52). INF: effort is ~3× the expected call budget; context was controlled by one compaction at seq 47; cost is driven by exploration and repeated gate passes, not by warning-chasing loops.
