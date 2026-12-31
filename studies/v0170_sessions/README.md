# v0.17.0 agent sessions (frozen archive)

These are the six DeepSeek/OpenCode sessions analyzed in `reports/post-v0170-review.md`, copied unchanged from `/tmp/v0170` on 2026-12-31 because the virtual machine may be replaced.

Directories:

- `antara_kurd_01/`
- `antara_kurd_02/`
- `dsl_ajam_01/`
- `dsl_hijaz_01/`
- `im_qais_kurd_01/` — the canary case for `study/im-qais-kurd-01`
- `im_qais_kurd_02/`

Each folder keeps the poem/style input, `lines.json`, `worksheet` output, plans, `choices.json`, `work.abc`, `score.abc`, `manifest.json`, `sidecar`, gate/review outputs where present, and `.lahn/tool_trace.*`. The exact model string and original prompt are not stored in these files; the report identifies them as v0.17.0 DeepSeek/OpenCode sessions.

Do not edit these frozen files. New runs for the study belong under `studies/im_qais_kurd_01/`.
