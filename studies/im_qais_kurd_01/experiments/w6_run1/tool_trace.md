# Tool trace — 12 calls (0 probes), 46.81s tool time, 0 failed, span 240.3s

**By script:** `check.py` 3 (0.10s) · `plan_assemble.py` 1 (0.53s) · `plan_compile.py` 1 (0.30s) · `plan_scaffold.py` 1 (0.33s) · `plan_worksheet.py` 1 (44.91s) · `verify_provenance.py` 2 (0.56s) · `yue2_check.py` 2 (0.04s) · `yue2_export.py` 1 (0.04s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.33s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key Dm --bpm 74 --climax-line 23 --calm-line 25 --title وليل كموج البحر --out plan.js... |
| 2 | 48.7 | `plan_worksheet.py` | 0 | 44.91s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 3 | 215.2 | `plan_assemble.py` | 0 | 0.53s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 4 | 217.6 | `plan_compile.py` | 0 | 0.30s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 5 | 218.0 | `verify_provenance.py` | 0 | 0.27s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 6 | 218.1 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 7 | 223.3 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 8 | 223.4 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 9 | 223.6 | `check.py` | 0 | 0.05s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 10 | 240.0 | `verify_provenance.py` | 0 | 0.29s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 11 | 240.1 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 12 | 240.3 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×1 · `--brief` ×3 · `--calm-line` ×1 · `--choices` ×1 · `--climax-line` ×1 · `--compact` ×11 · `--gate` ×3 · `--input` ×1 · `--instrument` ×1 · `--key` ×1 · `--manifest` ×1 · `--maqam` ×1 · `--meter` ×1 · `--out` ×4 · `--plan` ×4 · `--sidecar` ×2 · `--source` ×1 · `--summary` ×1 · `--title` ×1 · `--work` ×2

**Core scripts not seen:** `retrieve.py`
