# Inputs check — v0.9.0 sessions (W1)

Checked on 2026-12-28 at commit `82d5553` (tag `v0.9.0`, version `0.9.0`, working tree empty before staging).

## Version and snapshots

- Source archive: `local_workspace/V090/v090.zip`, extracted to `/tmp/opencode/v090` for checks (not committed).
- Both session skill snapshots (`dsl_01/.opencode/skills/lahn`, `dsl_02/.opencode/skills/lahn`) contain **384 files** each (excluding `__pycache__`).
- All 384 files are byte-identical between snapshot A, snapshot B, and the repository at `82d5553` (SHA-256 over every file; no differences, no missing files).
- `SKILL.md` md5 `a382d31f585beeb7a6397791dc29323e`; frontmatter `version: "0.9.0"` in both snapshots and in the repo.
- Handoff packages include the runtime files of the snapshot (`SKILL.md`, `thresholds.json`, `docs/`, `scripts/`, `bank/README.md`, `refs/README.md`, `VERSION.txt`). Large bank data (`bank/*.jsonl`, ~112MB each snapshot) and `refs/` data are excluded by design; READMEs are included.
- Repo runtime files not installed in the session snapshots (tests, dev/intake scripts, extra docs) are expected from the install allowlist and do not affect the run.

**Verdict:** both sessions ran skill v0.9.0 at commit `82d5553` with identical runtime files.

## Input and session metadata

- Input poem `ajam_f9cb7bf5.txt` in both workspaces is byte-identical to `local_workspace/ajam_f9cb7bf5.txt` (44 verse lines in 63 physical lines, SHA-256 `43aa2f43d30259e9548fa5059bac26e18269fce8926849440630b158ae1401b9`).
- Session metadata (info block only; no messages/thinking read in staging):
  - A `dsl_01`: id `ses_d43fc656affdOPwQDfpjV7GHsw`, title `v090_dsl_01`, agent `build`, model `opencode/deepseek-v4.1-flash-free`, variant `low`, 29 messages, export 438,462 bytes.
  - B `dsl_02`: id `ses_d43ea3e02ffdBJjfemzCqj5Ist`, title `v090_dsl_02`, agent `build`, model `opencode/deepseek-v4.1-flash-free`, variant `low`, 47 messages, export 495,977 bytes.

## Workspace layouts

- Both sessions write all working files at session/workspace root (no `work/` subfolder): `plan.json`, `plan_002.json`, `choices.json`, `lines.json`, `worksheet.json`, `worksheet_summary.txt` (A) / `worksheet_summary.json` (B), `blueprint_brief.json`, `motif_brief.json`, `manifest.json`, `work.abc`, `.lahn/tool_trace.*`, plus `score.abc` and `score.sidecar.json`.
- B also has `poem.txt` (input copy) and `compare_work.json` (16,044 bytes; created before export per session trace).
- `outputs.zip` preserves each session's original relative paths (root-level files) and maps them in `MANIFEST.md`.

## Scope reminders

- No session message body or thinking was opened while writing the expected path or neutral artifacts check.
- Group packages contain only the neutral Q1–Q8 question sheet and session-specific artifacts; hypotheses H1–H18 remain coordinator-only.
- Deliverables for the external groups: `reports/v090_handoff_A.zip`, `reports/v090_handoff_B.zip`, and coordinator bundle `reports/v090_handoff.zip`.
