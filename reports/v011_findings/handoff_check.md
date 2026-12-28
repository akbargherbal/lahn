# Handoff package check — v0.11.0

Built on 2026-12-28 from commit `9ef3a00` (`v0.11.0`).

## Packages

| File | Bytes | SHA-256 |
|---|---:|---|
| `reports/v0110_handoff.zip` | 1,134,695 | `c58366d1dbde13510146b3611cff9c8b02019750bd00d79154fb48982df31db4` |
| `reports/v0110_handoff_A.zip` | 562,188 | `c0f89808b475a8436303c08f1c720c9ed2af478b7c524223ba77ff91cd095039` |
| `reports/v0110_handoff_B.zip` | 569,255 | `0fc53bc9ce834c197eaca89b4b5e5c579b107ccce9a31f5859f7ea9a7b795775` |

- `v0110_handoff.zip` contains `v0110_handoff/README.md` (coordinator guide) plus `v0110_handoff_A.zip` and `v0110_handoff_B.zip`.
- Each group zip contains 68 files under `v0110_handoff_{A,B}/`:
  - `README.md`, `expected_path_v0.11.0.md`
  - `analysis/` (deterministic reports, `prepare.py`, `slice.py`, `questions_group.md`, `subagent_plan.md`, `outputs_check.md`, `artifact_metrics.json`, `used_cards.json`, `live_tool_trace.md`, `version_check.md`, `cheap_report.md`, `session/`, `findings/README.md`)
  - `sessions/session_v0110.json`, `inputs/ajam_f9cb7bf5.txt`, `outputs.zip`, `tools/session_strip.py`
  - `skill_snapshot/` (runtime files from the repo at `9ef3a00`; large `bank/*.jsonl` and `refs/` data omitted by design, `VERSION.txt` included)
- No file is larger than 1.2 MB packed; all are far below 20 MB.

## Checks performed

1. Unzipped `v0110_handoff.zip`, then both group zips into separate directories (`/tmp/opencode/v0110_run2/A` and `B`).
2. In each group root ran:
   - `python3 analysis/prepare.py` → deterministic JSON produced successfully.
   - `python3 analysis/slice.py 0 --reason 200 --out 0` → returned msg 0 for the session prompt.
3. Verified `outputs.zip` contents: A 17 entries, B 23 entries (work files at archive root, final score, `.lahn`, and `MANIFEST.md`).
4. Isolation/leakage check on extracted packages: no mention of B's session id/folder (`ses_d42124774ffdfsHcvFNgIiLG5z`, `dsl_02`, `v0110_handoff_B`) in A, and no mention of A's (`ses_d42197884ffdhW4eo52KjSTp30`, `dsl_01`, `v0110_handoff_A`) in B. Returned group findings also contain no cross-session references and no H1–H10 labels.
5. Hypothesis isolation: group-authored docs contain only neutral Q1–Q8; H1–H10 and the merged verdicts exist only in the root findings files.
6. Snapshot and input: `SKILL.md` md5 `98f7b36937c452d40a8fde0724620bf9`, frontmatter `version: "0.11.0"`, 30 reference files; input SHA-256 `43aa2f43d30259e9548fa5059bac26e18269fce8926849440630b158ae1401b9`. The session export contains no embedded skill snapshot, so `skill_snapshot/` is the repo reference at `9ef3a00` as stated in each `version_check.md`.
7. Deterministic facts were generated from workspace files/journals only; no session message/thinking text was read to produce `expected_path_v0.11.0.md`, `outputs_check.md`, or `artifact_metrics.json`.
8. Returned group deliverables (`QA1_questions.md`, `answers.json`, `QA2_workflow_cost.md`, `QA3_crosscheck_open_questions.md`, `final_report.md`, `open_questions.md`, `README.md`) were copied byte-for-byte from each run into `group_A/` and `group_B/` (`cmp` clean). Both `answers.json` files parse as valid JSON.

## Next step

Both groups returned complete findings. The merged report, verdicts, deviations, open questions, and next-release candidates are in this folder (`final_report.md`, `verdicts.json`, `deviations.json`, `open_questions.md`, `v012_candidates.md`). No code or skill change was made during the investigation.
