# HA3 — workflow, gates, cost sanity (session v0.8.0)

**Session:** `ses_d46bd0f3effejy8P1EHqX7wgkn`, model `opencode/deepseek-v4.1-flash-free (low)`, agent `build`. All numbers below are from `analysis/cheap_report.md`, `analysis/session/summary.json`, `analysis/live_tool_trace.md`, `analysis/outputs_check.md` and `analysis/artifact_metrics.json`, each cited with `seq`. Observation vs inference is labeled per claim.

## 1) Budget totals (observation, cheap_report §1 + summary.json)

- 46 messages, 41 assistant replies, 45 tool calls; wall 366.7 s, tool duration 139.4 s.
- prompt-sum 3,707,178 tokens; new input 191,786; cache read 3,515,392; output 18,862; reasoning 42,986 tokens / 110,987 chars; tool output chars 207,337.
- Tool distribution: `shell`=41, `read`=3, `write`=1. Script invocations: `plan_worksheet.py`=5 (1 failure), `plan_scaffold.py`=3, `plan_assemble.py`=3, `retrieve.py`=2, `check.py`=2, `plan_compile.py`=1, `verify_provenance.py`=1, `yue2_export.py`=1, `yue2_check.py`=1 (summary.json `scripts`). Ad-hoc inline Python calls: 22 (summary.json `adhoc_python_calls`).
- Exits: `{"0": 40, "None": 4, "1": 1}`; exactly one non-zero exit, msg `seq 6` (`shell` exit 1 — inline Python failed while reading `plan.json`/building the energy dict; `worksheet_summary.json` (23,190 bytes) itself was read at `seq 7`). No command repeated literally (cheap_report §4).
- Compaction: automatic at `seq 38` (t_rel 353.31 s), summary 12,482 chars, prompt 112,424 tokens → cache (summary.json `compaction`). Context peak 165,863 prompt tokens at `seq 36` (cheap_report §2).

**Inference:** the session spent ~2.6× the top of the expected 12–22 tool-call budget (45 calls) and produced 207,337 tool-output chars, mostly in S0–S4 reading/inspection and ad-hoc Python audits of cards and the compiler, not in repeated gates.

## 2) S0–S8 actual vs expected (cheap_report §3 stage table; tool_calls.json; live_tool_trace)

| stage | expected v0.8.0 | actual this session | seq | match? |
|---|---|---|---|---|
| S0 read/init | 1–4 light reads; no bank dump | 18 calls, 87,886 out chars, 8.3 s; reads skill docs + input + bank README | 1–5 | broad |
| S1 plan scaffold | `plan_scaffold.py` once | `plan_scaffold.py` run once (+2 `--help`/schema probes in S0) | 2–3 | yes |
| S2 arc/motif | 0–2 `retrieve.py --brief` | 2 `retrieve.py --brief` (blueprint, motif) | 4 | yes |
| S3 worksheet | 1–2 calls, ≤24 KB summary | 5 calls incl. 1 failure (`seq 2, 5, 6, 10, 23`); full `worksheet.json` 332,821 bytes existed by `seq 7` but was not printed whole; summary print failed at `seq 6` | 2, 5, 6, 10, 23 | partial |
| S4 choices/assemble | manual choices + `plan_assemble.py` 1–3 | choices written inline (`write` at `seq 36`); `plan_assemble.py` ×3 (schema ×2, run once) | 29–39 | yes |
| S5 compile + verify | `plan_compile.py --compact` once, `verify_provenance.py --brief --compact` once | exactly once each, exit 0 | 40–41 | yes |
| S6 structural gate | `check.py --gate --compact` once | once, exit 0 | 41 | yes |
| S7 export + final gate | `yue2_export.py`, `yue2_check.py`, `check.py score.abc --gate --sidecar` | all once, exit 0 | 42 | yes |
| S8 delivery | short Arabic note, no tools | final assistant `seq 44`, 711 text chars, 0 tools, t_rel 364.2 s | 43–44 | yes |

**Gate order (observation, tool_calls.json `seq 40–42` + live trace #10–15):** `plan_compile` (`seq 40`) → `verify_provenance --brief --compact` (`seq 41`) → `check.py work.abc --gate --compact` (`seq 41`) → `yue2_export.py` → `yue2_check.py` → `check.py score.abc --gate --compact --sidecar score.sidecar.json --maqam Ajam` (`seq 42`). This is exactly the expected order: provenance, work-gate, export, yue2_check, final gate. All exit 0; no re-run of any gate (live trace #10–15, each script once; `check.py` total 2 = work-gate + final gate). `verify_provenance` output at `seq 41`: `"pass":true,"verified_lines":44,"verified_share":1.0` (tool output in tool_calls.json). `yue2_check` at `seq 42`: `"ok":true,"errors":[],"warnings":[]`. Final gate exit 0.

**score.abc (observation from outputs.zip):** ends with `Z|` in both `V: Vocal` and `V: Ins` voices; `V: Ins` carries only rests (0 notes of 101 bars; artifact_metrics H8). Final artifacts at root: `score.abc`, `score.sidecar.json` (MANIFEST.md).

## 3) Repeats, large inputs, custom scripts (observation + numbers)

- No literal repeated command (cheap_report §4). One re-attempt after a real failure: `seq 6` exit 1 (inline Python reading `plan.json`), then `seq 7` `head -c 1500 worksheet_summary.json` and `seq 8–9` direct reads of `worksheet.json`; `seq 9` output 15,954 chars (largest single tool output, cheap_report §4).
- Largest tool outputs: `seq 9` 15,954 chars (worksheet dump via inline Python), `seq 14` 15,921 chars (reading `plan_compile.py` source lines 220–540 — skill-code inspection, permitted), `seq 21` 13,332 chars, `seq 3` 11,918, `seq 4` 11,363 (cheap_report §4). Full `worksheet.json` (332,821 bytes) existed by `seq 7` but was never printed whole; only the capped `--summary --brief` was intended (≤24 KB expected; the summary file itself was 23,190 bytes).
- `seq 36`: `write` of `choices.json` (9,741 bytes) — hand-written choices, no custom builder script. 22 inline Python calls were audits/mapping (card audits, pitch mapping, melisma/duration checks), not plan/melisma builders.

**Inference:** no "custom script that builds the plan/melisma automatically" red flag; the heavy lifting was inline Python auditing of skill outputs. One failed worksheet summary print (not a gate/check loop) recovered by direct read.

## 4) Hypothesis-relevant deviations

### H4 — full-check / warning-chasing (refuted on this session's evidence)
**Observation:** `review.py` calls = 0, full-check calls = 0, `post_join_review` = [] (artifact_metrics H7; live_tool_trace #1–15 has no `review.py`). No `--compare`, `--by-line`, or `--review` in any call (tool_calls.json). Gate is structural only: `check.py --gate --compact` twice (work + score), both exit 0. Advisory review codes exist in artifacts (`line_starts_downbeat_share`, `line_starts_downbeat_run`, `trailing_padding_high`; outputs_check §1) but the agent never ran a full check to chase them; `trailing_padding_share=0.2263` remained as an unresolved advisory (artifact_metrics H5). The single exit-1 (`seq 6`) was a summary-parse failure, not number-chasing; no recompile/re-check loop followed (only one `plan_compile` call, `seq 40`; only one `check.py` per target).
**Inference:** H4's mechanism (agent chases warnings / runs full checks to zero metrics) does not appear in this session; the agent stopped at the structural gate despite remaining advisories.

### H7 — no whole-score read/revision (confirmed as absence)
**Observation:** after `work.abc` was written once (`seq 40`) there is no agent-side full-score musical read or revision: `review.py` calls = 0, `full_check_calls` = 0, `post_join_review` = [] (artifact_metrics H7). Compile→gate→export→final gate runs once each with no edits between (tool_calls.json `seq 40–42`). `seq 43` inspects `score.abc` head/tail and sidecar keys (verification read, not a revision; no write followed).
**Inference:** the agent delivered on the structural gate only; no whole-song musical read or musical revision appears in the trace. Matches expected path (gate is structural by design) and matches H7's stated mechanism.

### H1 — card attempts / reuse
**Observation:** final sources `{"phrase": 44}`; 16 phrase blocks / 16 unique cards / reused `{}`; chorus pairs all non-identical; explicit phrase edit lines = 0 (outputs_check H1; artifact_metrics H1). Worksheet consultation happened (`seq 2, 5, 6, 10, 23`; 5 calls, candidates for lines incl. 29–32 refrain area), but no attempt to reuse a card across lines and no workaround by repeated explicit notes.
**Inference:** H1's card-reuse conflict never arose; the mechanism is present in the skill but unused here (present only, not a cause). Workflow-wise, cards were consulted via worksheet, not ignored.

### H3 — worksheet usage
**Observation:** `plan_scaffold.py` pre-fills `rhythm`/`contour`/`melisma` slots with no `phrase` slot (artifact_metrics H3: `scaffold_has_phrase_slot=false`); the agent still used the worksheet for phrase candidates (`seq 2, 5, 6, 10, 23`; 5 calls, 1 failure at `seq 6`), then chose phrase cards for all 44 lines (final `phrase_line_share=1.0`, outputs_check H3/R4). One full worksheet (332,821 bytes) existed by `seq 7` but only the capped summary was meant to enter context; the failed summary print forced a direct 15,954-char read at `seq 9`.
**Inference:** the scaffold steered toward non-phrase slots, but the agent worked from phrase candidates anyway; the only H3-adjacent deviation is the one failed/large worksheet interaction at `seq 6–9`.

### Other checks
- `post_join_review`: none (artifact_metrics H7 `post_join_review=[]`); expected only "before first export if joins adjusted" — no joins were adjusted, so none is consistent.
- Final delivery accuracy: delivery message `seq 44` (711 chars, no tools) cannot be quoted from the metadata-only files; observable state at delivery: gates 0/0, `verified_share=1.0`, `yue2_check ok`, `score.abc`+`score.sidecar.json` at root, `Z|` endings in both voices, `Ins` silent (0 notes), trailing-padding advisory 0.2263 unresolved. Whether the note enumerated exit codes/duration/warnings is undetermined from the allowed files (message text not in `messages.json` metadata; raw session off-limits).

## 5) Cost/context verdict

- Tool calls 45 vs expected 12–22 (above range); tool output chars 207,337; largest single context input peak 165,863 tokens at `seq 36`; one automatic compaction at `seq 38`. Concentrated in S0–S4 (reads, card audits, inline Python mapping), not in gates (S5–S7 = 3 calls total, ~2.6 s tool time).
- No whole-file bank/manifest/sidecar dump into context; no full worksheet print; no repeated full runs.
- Delivery: all required gates ran once each in expected order, all exit 0; score ends `Z|` in both voices; sidecar present.
