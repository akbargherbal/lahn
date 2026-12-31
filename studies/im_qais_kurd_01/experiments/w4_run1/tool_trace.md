# Tool trace — 26 calls (0 probes), 45.89s tool time, 0 failed, span 222.7s

**By script:** `check.py` 7 (0.25s) · `plan_assemble.py` 3 (1.87s) · `plan_compile.py` 3 (1.07s) · `plan_scaffold.py` 2 (0.58s) · `plan_worksheet.py` 1 (40.58s) · `verify_provenance.py` 4 (1.32s) · `yue2_check.py` 4 (0.10s) · `yue2_export.py` 2 (0.12s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.29s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 84 --title ألا أيها الليل الطويل --climax-line 21 --calm-line 13 --o... |
| 2 | 43.2 | `plan_worksheet.py` | 0 | 40.58s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 3 | 184.7 | `plan_assemble.py` | 0 | 0.86s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 4 | 186.5 | `plan_compile.py` | 0 | 0.46s | --plan --out --manifest --compact --review | --plan plan_002.json --out work.abc --manifest manifest.json --compact --review |
| 5 | 188.3 | `verify_provenance.py` | 0 | 0.27s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 6 | 188.4 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 7 | 196.4 | `plan_assemble.py` | 0 | 0.51s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 8 | 196.9 | `plan_compile.py` | 0 | 0.34s | --plan --out --manifest --compact --review | --plan plan_002.json --out work.abc --manifest manifest.json --compact --review |
| 9 | 197.5 | `verify_provenance.py` | 0 | 0.48s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 10 | 197.7 | `check.py` | 0 | 0.03s | --gate --compact | work.abc --gate --compact |
| 11 | 199.3 | `yue2_export.py` | 0 | 0.08s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 12 | 199.4 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |
| 13 | 199.6 | `check.py` | 0 | 0.06s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 14 | 207.3 | `plan_scaffold.py` | 0 | 0.29s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source poem_tagged.txt --meter 4/4 --key D Kurd --bpm 80 --title ألا أيها الليل الطويل --climax-line 21 --calm-line... |
| 15 | 210.2 | `plan_assemble.py` | 0 | 0.50s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 16 | 210.6 | `plan_compile.py` | 0 | 0.28s | --plan --out --manifest --compact --review | --plan plan_002.json --out work.abc --manifest manifest.json --compact --review |
| 17 | 210.9 | `verify_provenance.py` | 0 | 0.28s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 18 | 211.1 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 19 | 212.4 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 20 | 212.5 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 21 | 212.7 | `check.py` | 0 | 0.04s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 22 | 215.9 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |
| 23 | 216.1 | `check.py` | 0 | 0.06s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 24 | 222.4 | `verify_provenance.py` | 0 | 0.29s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 25 | 222.5 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 26 | 222.6 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×2 · `--brief` ×5 · `--calm-line` ×2 · `--choices` ×3 · `--climax-line` ×2 · `--compact` ×24 · `--gate` ×7 · `--input` ×1 · `--instrument` ×1 · `--key` ×2 · `--manifest` ×3 · `--maqam` ×3 · `--meter` ×2 · `--out` ×9 · `--plan` ×10 · `--review` ×3 · `--sidecar` ×5 · `--source` ×2 · `--summary` ×1 · `--title` ×2 · `--work` ×4

**Core scripts not seen:** `retrieve.py`
