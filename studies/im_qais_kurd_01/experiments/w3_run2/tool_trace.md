# Tool trace — 16 calls (0 probes), 66.67s tool time, 0 failed, span 354.4s

**By script:** `check.py` 3 (0.10s) · `plan_assemble.py` 2 (2.41s) · `plan_compile.py` 2 (1.30s) · `plan_scaffold.py` 1 (0.36s) · `plan_worksheet.py` 1 (43.93s) · `retrieve.py` 1 (8.03s) · `review.py` 1 (9.55s) · `verify_provenance.py` 2 (0.91s) · `yue2_check.py` 2 (0.05s) · `yue2_export.py` 1 (0.04s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.36s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source kurd_im_qais_night_wolf.txt --meter 4/4 --key D Kurd --bpm 84 --climax-line 21 --calm-line 15 --title وليل ك... |
| 2 | 11.0 | `retrieve.py` | 0 | 8.03s | --need --brief --compact --out | --need {"type":"blueprint","n_lines":26,"n_sections":7,"peak_position":0.81,"calm_po... --brief --compact --out bluep... |
| 3 | 60.0 | `plan_worksheet.py` | 0 | 43.93s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 4 | 248.6 | `plan_assemble.py` | 0 | 1.03s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 5 | 250.9 | `plan_compile.py` | 0 | 0.64s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 6 | 257.4 | `plan_assemble.py` | 0 | 1.38s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 7 | 258.4 | `plan_compile.py` | 0 | 0.66s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 8 | 260.0 | `check.py` | 0 | 0.04s | --gate --compact | work.abc --gate --compact |
| 9 | 260.4 | `verify_provenance.py` | 0 | 0.47s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 10 | 263.5 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 11 | 263.6 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 12 | 263.7 | `check.py` | 0 | 0.03s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 13 | 275.6 | `review.py` | 0 | 9.55s | --work --score --sidecar --plan --out --compact | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json --compact |
| 14 | 354.0 | `verify_provenance.py` | 0 | 0.44s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 15 | 354.3 | `check.py` | 0 | 0.03s | --gate --compact | work.abc --gate --compact |
| 16 | 354.5 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×1 · `--brief` ×4 · `--calm-line` ×1 · `--choices` ×2 · `--climax-line` ×1 · `--compact` ×15 · `--gate` ×3 · `--input` ×1 · `--instrument` ×1 · `--key` ×1 · `--manifest` ×2 · `--maqam` ×1 · `--meter` ×1 · `--need` ×1 · `--out` ×8 · `--plan` ×7 · `--score` ×1 · `--sidecar` ×3 · `--source` ×1 · `--summary` ×1 · `--title` ×1 · `--work` ×3
