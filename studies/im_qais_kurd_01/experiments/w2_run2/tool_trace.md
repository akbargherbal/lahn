# Tool trace — 18 calls (1 probes), 89.42s tool time, 0 failed, span 692.0s

**By script:** `check.py` 4 (0.16s) · `plan_assemble.py` 2 (0.79s) · `plan_compile.py` 1 (0.40s) · `plan_scaffold.py` 1 (0.62s) · `plan_worksheet.py` 1 (39.03s) · `retrieve.py` 4 (47.51s) · `verify_provenance.py` 2 (0.84s) · `yue2_check.py` 2 (0.05s) · `yue2_export.py` 1 (0.04s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.62s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 72 --climax-line 22 --calm-line 13 --title وليل كموج البحر --out pla... |
| 2 | 31.7 | `retrieve.py` | 0 | 17.76s | --need --brief --compact --out | --need {"type":"blueprint","n_lines":26,"n_sections":7,"bpm":72,"peak_position":0.85... --brief --compact --out bluep... |
| 3 | 33.6 | `retrieve.py` | 0 | 19.64s | --need --brief --compact --out | --need {"type":"motif","role":"hook","n_notes":4,"top":4} --brief --compact --out motif_brief.json |
| 4 | 79.5 | `plan_worksheet.py` | 0 | 39.03s | --input --out --summary --brief --compact --seed --instrument | --input lines.json --out worksheet.json --summary --brief --compact --seed 417 --instrument intro,interlude,outro,answer |
| 5 | 107.6 | `plan_assemble.py` | 0 | 0.00s | --schema [probe] | --schema |
| 6 | 199.1 | `retrieve.py` | 0 | 3.62s | --needs-file --brief --compact --out | --needs-file inst_needs.jsonl --brief --compact --out inst_full.json |
| 7 | 492.7 | `retrieve.py` | 0 | 6.48s | --needs-file --brief --compact --out | --needs-file inst_needs2.jsonl --brief --compact --out inst_full2.json |
| 8 | 665.9 | `plan_assemble.py` | 0 | 0.78s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 9 | 667.7 | `plan_compile.py` | 0 | 0.40s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 10 | 669.8 | `check.py` | 0 | 0.07s | --gate --compact | work.abc --gate --compact |
| 11 | 670.1 | `verify_provenance.py` | 0 | 0.55s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 12 | 671.8 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 13 | 673.3 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |
| 14 | 673.4 | `check.py` | 0 | 0.03s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 15 | 691.6 | `verify_provenance.py` | 0 | 0.29s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 16 | 691.8 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 17 | 691.9 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 18 | 692.0 | `check.py` | 0 | 0.03s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |

**Flags used:** `--bpm` ×1 · `--brief` ×7 · `--calm-line` ×1 · `--choices` ×1 · `--climax-line` ×1 · `--compact` ×16 · `--gate` ×4 · `--input` ×1 · `--instrument` ×1 · `--key` ×1 · `--manifest` ×1 · `--maqam` ×2 · `--meter` ×1 · `--need` ×2 · `--needs-file` ×2 · `--out` ×8 · `--plan` ×4 · `--schema` ×1 · `--seed` ×1 · `--sidecar` ×3 · `--source` ×1 · `--summary` ×1 · `--title` ×1 · `--work` ×2
