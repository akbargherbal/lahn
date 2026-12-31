# Tool trace — 13 calls (0 probes), 50.85s tool time, 0 failed, span 191.1s

**By script:** `check.py` 3 (0.12s) · `plan_assemble.py` 1 (1.79s) · `plan_compile.py` 1 (1.25s) · `plan_scaffold.py` 2 (0.90s) · `plan_worksheet.py` 1 (45.69s) · `verify_provenance.py` 2 (1.01s) · `yue2_check.py` 2 (0.05s) · `yue2_export.py` 1 (0.04s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.60s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 84 --climax-line 21 --calm-line 2 --title ليل الذئب --out plan.json ... |
| 2 | 3.3 | `plan_scaffold.py` | 0 | 0.30s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 84 --climax-line 21 --calm-line 2 --title ليل الذئب --out plan.json ... |
| 3 | 52.5 | `plan_worksheet.py` | 0 | 45.69s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 4 | 172.5 | `plan_assemble.py` | 0 | 1.79s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 5 | 176.5 | `plan_compile.py` | 0 | 1.25s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 6 | 178.5 | `check.py` | 0 | 0.04s | --gate --compact | work.abc --gate --compact |
| 7 | 178.8 | `verify_provenance.py` | 0 | 0.44s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 8 | 180.5 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 9 | 180.6 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 10 | 180.8 | `check.py` | 0 | 0.04s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 11 | 190.2 | `verify_provenance.py` | 0 | 0.56s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 12 | 190.9 | `check.py` | 0 | 0.04s | --gate --compact | work.abc --gate --compact |
| 13 | 191.1 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×2 · `--brief` ×3 · `--calm-line` ×2 · `--choices` ×1 · `--climax-line` ×2 · `--compact` ×12 · `--gate` ×3 · `--input` ×1 · `--instrument` ×1 · `--key` ×2 · `--manifest` ×1 · `--maqam` ×1 · `--meter` ×2 · `--out` ×5 · `--plan` ×4 · `--sidecar` ×2 · `--source` ×2 · `--summary` ×1 · `--title` ×2 · `--work` ×2

**Core scripts not seen:** `retrieve.py`
