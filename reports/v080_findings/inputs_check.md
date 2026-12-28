# Inputs check — v0.8.0 sessions (W1)

Checked on 2026-12-28 on branch `investigation/v0.9.0` (base `8bc3cf9`, version 0.8.0).

## Version and snapshots

- `local_workspace/v080/v080.zip` extracted to `local_workspace/v080/extracted/` (gitignored).
- Both session skill snapshots (`dsl_01/.opencode/skills/lahn`, `dsl_02/.opencode/skills/lahn`) contain **384 files** each (excluding `__pycache__`).
- All 384 files are byte-identical between snapshot A, snapshot B, and the repository at `8bc3cf9` (SHA-256 over every file; no differences, no missing files).
- `SKILL.md` md5 `ddadf9fea131ead01e182aabcfa05b11`; frontmatter `version: "0.8.0"` in both snapshots and in the repo.
- Repo runtime files not installed in the session snapshots (57 files: tests, dev/intake scripts, extra docs) are expected from the install allowlist and do not affect the run.

**Verdict:** both sessions ran skill v0.8.0 at commit `8bc3cf9` with identical runtime files.

## Input and session metadata

- Input poem `ajam_f9cb7bf5.txt` in both workspaces is byte-identical to `local_workspace/ajam_f9cb7bf5.txt` (the 44-line v0.6.0 trial poem, SHA-256 equal).
- Session metadata (info block only; no messages/thinking read):
  - A `dsl_01`: id `ses_d46d31b2affdgGdEyLibaNW6cy`, title `v080_dsl_01`, agent `build`, model `opencode/deepseek-v4.1-flash-free`, variant `low`, 69 messages, export 721,482 bytes.
  - B `dsl_02`: id `ses_d46bd0f3effejy8P1EHqX7wgkn`, title `v080_dsl_02`, agent `build`, model `opencode/deepseek-v4.1-flash-free`, variant `low`, 46 messages, export 530,793 bytes.

## Workspace layouts

- A (`dsl_01`): working files under `work/` (`plan.json`, `plan_002.json`, `choices.json`, `lines.json`, `worksheet.json`, `worksheet_summary.txt`, `blueprint_brief.json`, `motif_brief.json`, `manifest.json`, `work.abc`, `.lahn/tool_trace.*`, extra `inspect_cards.py`); final `score.abc` and `score.sidecar.json` at session root.
- B (`dsl_02`): working files at session root (`plan.json`, `plan_002.json`, `choices.json`, `lines.json`, `worksheet.json`, `worksheet_extra.json`, `worksheet_extra2.json`, `worksheet_summary.json`, `worksheet_extra_summary.txt`, `worksheet_extra2_summary.txt`, `blueprint_brief.json`, `motif_brief.json`, `manifest.json`, `work.abc`, `.lahn/tool_trace.*`); final `score.abc` and `score.sidecar.json` at session root.
- Packages must keep each session's original relative paths and map them in `MANIFEST.md`.

## H8 document and history check

- `SKILL.md` L50: `Ins` voice is complete-bar rests only; instrument arrangement is outside the output. `docs/خطة-تصدير-YuE2-والتحقق.md` L32: no melodic content required for `Ins`; adding an instrumental line later is optional.
- History: the rest-only `Ins` rule entered the docs in `89da6af` (2026-12-25, input/output contract) and was tightened in `1b50334` (`سكتات كاملة فقط`); no commit message or doc in history mentions `LoRA` as a reason (the only `-S LoRA` hits are unrelated old workspace imports). The other historical reason, if any, is not recorded in this repo.

## Scope reminders

- No session message body or thinking was opened in W1.
- Claude's `skill_critique.md` measurements (both sessions) stay coordinator-only; isolated group sheets are rewritten from each session's own numbers in W4.
