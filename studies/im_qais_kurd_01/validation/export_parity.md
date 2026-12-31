# W9 plain vs compressed export parity (2026-12-31)

Commands:
- Plain OpenCode install: `bash install.sh --project /tmp/opencode/w9_parity/plain` → `/tmp/opencode/w9_parity/plain/.opencode/skills/lahn/` (plain `bank/*.jsonl`, `refs/ref_*`).
- claude.ai package: `bash install.sh --claude --out /tmp/opencode/w9_parity/lahn.zip`, extracted to `/tmp/opencode/w9_parity/extracted/` (compressed `bank/*.jsonl.gz` and `refs.jsonl.gz` only, no `refs/` directory).
- Shared inputs: the W9 branch `plan_002.json` for `dsl_hijaz_01`, a `retrieve.py` need, and a minimal instrument-free plan; `PYTHONDONTWRITEBYTECODE=1 LAHN_BANK_CACHE=0`.
- Compared: return codes and stdout bytes (or parsed JSON equality for compact JSON outputs; `work.abc`, `manifest.json`, `score.abc`, `score.sidecar.json` compared byte-for-byte).

| Check | Plain rc | Compressed rc | Equal | Output bytes (plain / compressed) |
|---|---:|---:|---|---:|
| retrieve | 0 | 0 | yes | 6016 / 6016 |
| plan_compile work.abc | 0 | 0 | yes | 14429 / 14429 |
| plan_compile manifest | 0 | 0 | yes | 89851 / 89851 |
| verify_provenance | 0 | 0 | yes | 1574 / 1574 |
| check gate work | 0 | 0 | yes | 259 / 259 |
| yue2_export score.abc | 0 | 0 | yes | 2662 / 2662 |
| yue2_export sidecar | 0 | 0 | yes | 74496 / 74496 |
| yue2_check | 0 | 0 | yes | 620 / 620 |
| check gate score | 0 | 0 | yes | 261 / 261 |
| review | 0 | 0 | yes | 50957 / 50957 |
| instrument-free compile | 0 | 0 | yes | 433 / 433 |

**Result:** 11/11 checks equal; ALL_OK = True. The extracted package wrote no `__pycache__` and needed no plain files.
