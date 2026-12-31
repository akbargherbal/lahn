# Tool trace — 21 calls (0 probes), 61.21s tool time, 0 failed, span 236.0s

**By script:** `check.py` 4 (0.11s) · `plan_assemble.py` 2 (1.21s) · `plan_compile.py` 2 (0.68s) · `plan_scaffold.py` 1 (0.55s) · `plan_worksheet.py` 1 (43.45s) · `retrieve.py` 4 (12.05s) · `review.py` 1 (2.10s) · `verify_provenance.py` 3 (1.00s) · `yue2_check.py` 2 (0.04s) · `yue2_export.py` 1 (0.04s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.55s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 72 --climax-line 9 --calm-line 16 --title وليل كموج البحر --out plan... |
| 2 | 46.5 | `plan_worksheet.py` | 0 | 43.45s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 3 | 68.5 | `retrieve.py` | 0 | 2.57s | --need --brief --compact | --need {"type":"instrument","role":"intro","meter":"4/4","key":"D Kurd","top":5} --brief --compact |
| 4 | 71.1 | `retrieve.py` | 0 | 2.54s | --need --brief --compact | --need {"type":"instrument","role":"interlude","meter":"4/4","key":"D Kurd","top":5} --brief --compact |
| 5 | 73.9 | `retrieve.py` | 0 | 2.64s | --need --brief --compact | --need {"type":"instrument","role":"outro","meter":"4/4","key":"D Kurd","top":5} --brief --compact |
| 6 | 78.4 | `retrieve.py` | 0 | 4.30s | --need --brief --compact | --need {"type":"instrument","role":"answer","meter":"4/4","key":"D Kurd","top":5} --brief --compact |
| 7 | 199.5 | `plan_assemble.py` | 0 | 0.45s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 8 | 201.0 | `plan_compile.py` | 0 | 0.24s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 9 | 202.8 | `check.py` | 0 | 0.03s | --gate --compact | work.abc --gate --compact |
| 10 | 202.9 | `verify_provenance.py` | 0 | 0.33s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 11 | 212.0 | `plan_assemble.py` | 0 | 0.76s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 12 | 212.6 | `plan_compile.py` | 0 | 0.44s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 13 | 213.1 | `verify_provenance.py` | 0 | 0.39s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 14 | 213.2 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 15 | 216.7 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 16 | 216.8 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 17 | 216.9 | `check.py` | 0 | 0.03s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 18 | 222.4 | `review.py` | 0 | 2.10s | --work --score --sidecar --plan --out --compact | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json --compact |
| 19 | 235.8 | `verify_provenance.py` | 0 | 0.28s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 20 | 235.9 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 21 | 236.0 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×1 · `--brief` ×8 · `--calm-line` ×1 · `--choices` ×2 · `--climax-line` ×1 · `--compact` ×20 · `--gate` ×4 · `--input` ×1 · `--instrument` ×1 · `--key` ×1 · `--manifest` ×2 · `--maqam` ×1 · `--meter` ×1 · `--need` ×4 · `--out` ×7 · `--plan` ×8 · `--score` ×1 · `--sidecar` ×3 · `--source` ×1 · `--summary` ×1 · `--title` ×1 · `--work` ×4
