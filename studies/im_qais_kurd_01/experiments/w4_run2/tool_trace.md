# Tool trace — 14 calls (0 probes), 55.55s tool time, 0 failed, span 270.3s

**By script:** `check.py` 3 (0.08s) · `plan_assemble.py` 1 (0.48s) · `plan_compile.py` 1 (0.28s) · `plan_scaffold.py` 1 (0.31s) · `plan_worksheet.py` 1 (43.29s) · `retrieve.py` 1 (8.33s) · `review.py` 1 (2.15s) · `verify_provenance.py` 2 (0.56s) · `yue2_check.py` 2 (0.04s) · `yue2_export.py` 1 (0.04s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.31s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 76 --climax-line 21 --calm-line 11 --title وليل كموج البحر --out pla... |
| 2 | 47.0 | `plan_worksheet.py` | 0 | 43.29s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 3 | 138.7 | `retrieve.py` | 0 | 8.33s | --needs-file --brief --compact --out | --needs-file needs_ins.jsonl --brief --compact --out ins_retrieve.json |
| 4 | 221.9 | `plan_assemble.py` | 0 | 0.48s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 5 | 223.5 | `plan_compile.py` | 0 | 0.28s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 6 | 223.9 | `verify_provenance.py` | 0 | 0.27s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 7 | 224.0 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 8 | 240.8 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 9 | 240.9 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 10 | 241.0 | `check.py` | 0 | 0.03s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 11 | 244.9 | `review.py` | 0 | 2.15s | --work --score --sidecar --plan --out --compact | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json --compact |
| 12 | 270.0 | `verify_provenance.py` | 0 | 0.30s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 13 | 270.2 | `check.py` | 0 | 0.03s | --gate --compact | work.abc --gate --compact |
| 14 | 270.3 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×1 · `--brief` ×4 · `--calm-line` ×1 · `--choices` ×1 · `--climax-line` ×1 · `--compact` ×13 · `--gate` ×3 · `--input` ×1 · `--instrument` ×1 · `--key` ×1 · `--manifest` ×1 · `--maqam` ×1 · `--meter` ×1 · `--needs-file` ×1 · `--out` ×6 · `--plan` ×5 · `--score` ×1 · `--sidecar` ×3 · `--source` ×1 · `--summary` ×1 · `--title` ×1 · `--work` ×3
