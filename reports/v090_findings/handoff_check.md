# Handoff package check — v0.9.0

Built on 2026-12-28 from commit `82d5553` (`v0.9.0`).

## Packages

| File | Bytes | SHA-256 |
|---|---:|---|
| `reports/v090_handoff.zip` | 969,536 | `53c66e42a9633e6569e9d144cc485a2ba4fce8ee80d47ab7ab0870798b45c61b` |
| `reports/v090_handoff_A.zip` | 471,789 | `6f044757519cb695b63459e787d9d0a9a6ace786743f72f094dc8aeed7b06aae` |
| `reports/v090_handoff_B.zip` | 503,810 | `34550d09b9c82051aa95c0e5fe7cf101bd62942399854c62641c500df3c2b69e` |

- `v090_handoff.zip` contains `v090_handoff/README.md` (coordinator guide) plus `v090_handoff_A.zip` and `v090_handoff_B.zip`.
- Each group zip contains 54 files at package root under `v090_handoff_{A,B}/`, including:
  - `README.md`, `expected_path_v0.9.0.md`
  - `analysis/` (deterministic reports, `prepare.py`, `slice.py`, `questions_group.md`, `subagent_plan.md`, `outputs_check.md`, `artifact_metrics.json`, `used_cards.json`, `version_check.md`, `session/`, `findings/README.md`)
  - `sessions/session_v090.json`, `inputs/ajam_f9cb7bf5.txt`, `outputs.zip` (+ `MANIFEST.md` inside)
  - `skill_snapshot/` (runtime files; large `bank/*.jsonl` and `refs/` data excluded by design)
- No file is larger than 0.5MB; all are far below 20MB.

## Tests performed in a fresh directory

1. Unzipped `v090_handoff.zip`, then both group zips into separate directories.
2. In each group root ran:
   - `python3 analysis/prepare.py` → `{"status": "ok", "tool_calls": 26}` (A) / `44` (B)
   - `python3 analysis/slice.py 0 --reason 200 --out 0` → returned msg 0 for the session prompt.
3. Verified `outputs.zip` contents:
   - A: 16 entries (work files at root + final score + `.lahn` + `MANIFEST.md`).
   - B: 18 entries (same plus `poem.txt` and `compare_work.json`).
4. Isolation/leakage: no mention of B's session id/title/folder in A, and no mention of A's in B.
5. Hypothesis isolation: group-authored docs contain no H1–H18 or coordinator hypotheses; only neutral Q1–Q8.
6. Snapshot and input: `SKILL.md` md5 `a382d31f585beeb7a6397791dc29323e`, frontmatter `version: "0.9.0"`; input SHA-256 `43aa2f43d30259e9548fa5059bac26e18269fce8926849440630b158ae1401b9`.
7. Deterministic facts were generated from workspace files/journals only; no session message/thinking text was read to produce `expected_path_v0.9.0.md` or `outputs_check.md`.

## Next step

Send `v090_handoff.zip` to the other device. After both groups return their `analysis/findings/` folders, merge them here in the main session: map neutral answers Q1–Q8 to H1–H18, adapt `reports/v090_findings/`, and write `final_report.md`, `verdicts.json`, `open_questions.md`, and next-release candidates.
