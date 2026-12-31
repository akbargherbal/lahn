# Tool trace — 16 calls (0 probes), 95.65s tool time, 0 failed, span 50659.0s

**By script:** `check.py` 4 (0.14s) · `plan_assemble.py` 1 (0.96s) · `plan_compile.py` 1 (0.44s) · `plan_scaffold.py` 2 (0.74s) · `plan_worksheet.py` 2 (88.47s) · `review.py` 1 (3.99s) · `verify_provenance.py` 2 (0.79s) · `yue2_check.py` 2 (0.07s) · `yue2_export.py` 1 (0.06s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.42s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source poem.txt --meter 4/4 --key D Hijaz --bpm 84 --title ألا ليت شعري --climax-line 24 --calm-line 7 --out plan.j... |
| 2 | 11.7 | `plan_scaffold.py` | 0 | 0.32s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source hijaz_05ded404.txt --meter 4/4 --key D Hijaz --bpm 84 --title ألا ليت شعري --climax-line 24 --calm-line 7 --... |
| 3 | 61.2 | `plan_worksheet.py` | 0 | 45.17s | --input --out --summary --brief --compact | --input lines.json --out worksheet.json --summary --brief --compact |
| 4 | 125.8 | `plan_worksheet.py` | 0 | 43.30s | --input --out --instrument --summary --brief --compact | --input lines.json --out worksheet_inst.json --instrument intro,interlude,outro,answer --summary --brief --compact |
| 5 | 254.2 | `plan_assemble.py` | 0 | 0.96s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 6 | 257.0 | `plan_compile.py` | 0 | 0.44s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 7 | 259.5 | `verify_provenance.py` | 0 | 0.30s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 8 | 259.6 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 9 | 268.5 | `yue2_export.py` | 0 | 0.06s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 10 | 268.6 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |
| 11 | 268.8 | `check.py` | 0 | 0.03s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Hijaz |
| 12 | 50634.1 | `verify_provenance.py` | 0 | 0.49s | --work --plan --brief --compact | --work /tmp/v0170/dsl_hijaz_01//work.abc --plan /tmp/v0170/dsl_hijaz_01//plan_002.json --brief --compact |
| 13 | 50634.3 | `check.py` | 0 | 0.04s | --gate --compact | /tmp/v0170/dsl_hijaz_01//work.abc --gate --compact |
| 14 | 50634.7 | `check.py` | 0 | 0.05s | --gate --compact | /tmp/v0170/dsl_hijaz_01//score.abc --gate --compact |
| 15 | 50634.9 | `yue2_check.py` | 0 | 0.03s | --compact | /tmp/v0170/dsl_hijaz_01//score.abc --compact |
| 16 | 50659.0 | `review.py` | 0 | 3.99s | --work --score --sidecar --plan --out | --work /tmp/v0170/dsl_hijaz_01//work.abc --score /tmp/v0170/dsl_hijaz_01//score.abc --sidecar /tmp/v0170/dsl_hijaz_01... |

**Flags used:** `--bpm` ×2 · `--brief` ×4 · `--calm-line` ×2 · `--choices` ×1 · `--climax-line` ×2 · `--compact` ×14 · `--gate` ×4 · `--input` ×2 · `--instrument` ×1 · `--key` ×2 · `--manifest` ×1 · `--maqam` ×1 · `--meter` ×2 · `--out` ×7 · `--plan` ×5 · `--score` ×1 · `--sidecar` ×3 · `--source` ×2 · `--summary` ×2 · `--title` ×2 · `--work` ×3

**Core scripts not seen:** `retrieve.py`
