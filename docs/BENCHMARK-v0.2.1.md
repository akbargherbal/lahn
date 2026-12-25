# Benchmark v0.2.1 — 44-line retrieval and worksheet

**Date:** 2026-12-25 · **Machine:** this workspace · **Workload:** the 44 Arabic lines of the local Ajam sample (`local_workspace/ajam_f9cb7bf5.txt`), not committed.
No musical-quality conclusion is drawn here; quality remains with the owner's Suno listening/A-B.

| Run | Wall-clock | Bank loads | Output |
|---|---:|---:|---:|
| 44 separate `retrieve.py --need ... --brief --compact` CLI calls | 30.51 s | 44 | 67,187 bytes total stdout |
| One `retrieve.py --needs-file bench_needs.jsonl --brief --compact --out full.json` | 5.34 s | 1 | 84,324 bytes brief stdout; 266,341 bytes full file |
| One `plan_worksheet.py --input bench_ws_in.json --compact --brief --out worksheet.json` (3 queries per line, all lines) | 8.85 s | 1 | 156,929 bytes worksheet |

The one-load needs path is about 5.7× faster than per-call CLI on this workload and avoids 43 of 44 bank loads. The worksheet gives compatible options and legal register/cadence previews for all 44 lines in one load.
