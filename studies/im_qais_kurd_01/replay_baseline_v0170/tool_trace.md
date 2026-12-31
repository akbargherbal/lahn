# Tool trace — 15 calls (0 probes), 78.76s tool time, 0 failed, span 346.1s

**By script:** `check.py` 4 (0.19s) · `plan_assemble.py` 1 (0.69s) · `plan_compile.py` 1 (0.75s) · `plan_scaffold.py` 3 (3.99s) · `plan_worksheet.py` 1 (71.84s) · `verify_provenance.py` 2 (1.20s) · `yue2_check.py` 2 (0.05s) · `yue2_export.py` 1 (0.06s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 1.26s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 76 --climax-line 21 --calm-line 9 --title وليل كموج البحر --out plan... |
| 2 | 6.8 | `plan_scaffold.py` | 0 | 1.57s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem_sections.txt --meter 4/4 --key D Kurd --bpm 76 --climax-line 21 --calm-line 9 --title وليل كموج البحر -... |
| 3 | 83.2 | `plan_worksheet.py` | 0 | 71.84s | --input --out --summary --brief --compact --seed --instrument | --input lines.json --out worksheet.json --summary --brief --compact --seed 20261231 --instrument intro,interlude,outr... |
| 4 | 296.0 | `plan_scaffold.py` | 0 | 1.15s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem_sections.txt --meter 4/4 --key D Kurd --bpm 76 --climax-line 21 --calm-line 1 --title وليل كموج البحر -... |
| 5 | 306.8 | `plan_assemble.py` | 0 | 0.69s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 6 | 309.7 | `plan_compile.py` | 0 | 0.75s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 7 | 310.8 | `verify_provenance.py` | 0 | 0.92s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 8 | 311.2 | `check.py` | 0 | 0.07s | --gate --compact | work.abc --gate --compact |
| 9 | 319.0 | `yue2_export.py` | 0 | 0.06s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 10 | 319.2 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |
| 11 | 319.4 | `check.py` | 0 | 0.05s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 12 | 345.7 | `verify_provenance.py` | 0 | 0.28s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 13 | 345.8 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 14 | 345.9 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 15 | 346.1 | `check.py` | 0 | 0.04s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |

**Flags used:** `--bpm` ×3 · `--brief` ×3 · `--calm-line` ×3 · `--choices` ×1 · `--climax-line` ×3 · `--compact` ×14 · `--gate` ×4 · `--input` ×1 · `--instrument` ×1 · `--key` ×3 · `--manifest` ×1 · `--maqam` ×2 · `--meter` ×3 · `--out` ×6 · `--plan` ×4 · `--seed` ×1 · `--sidecar` ×3 · `--source` ×3 · `--summary` ×1 · `--title` ×3 · `--work` ×2

**Core scripts not seen:** `retrieve.py`
