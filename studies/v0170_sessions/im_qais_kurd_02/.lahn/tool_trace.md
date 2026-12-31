# Tool trace — 26 calls (0 probes), 103.08s tool time, 0 failed, span 52242.4s

**By script:** `check.py` 8 (0.31s) · `plan_assemble.py` 2 (1.33s) · `plan_compile.py` 2 (0.55s) · `plan_scaffold.py` 3 (1.42s) · `plan_worksheet.py` 2 (95.72s) · `review.py` 1 (2.31s) · `verify_provenance.py` 3 (1.28s) · `yue2_check.py` 3 (0.07s) · `yue2_export.py` 2 (0.08s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.53s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key Dm --bpm 72 --climax-line 21 --calm-line 1 --title وليلٍ كموج البحر --out plan.js... |
| 2 | 5.8 | `plan_scaffold.py` | 0 | 0.54s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key Dm --bpm 72 --climax-line 21 --calm-line 1 --title وليلٍ كموج البحر --out plan.js... |
| 3 | 64.2 | `plan_worksheet.py` | 0 | 52.87s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 4 | 115.2 | `plan_scaffold.py` | 0 | 0.36s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 72 --climax-line 21 --calm-line 1 --title وليلٍ كموج البحر --out pla... |
| 5 | 158.2 | `plan_worksheet.py` | 0 | 42.85s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 6 | 297.8 | `plan_assemble.py` | 0 | 0.81s | --plan --choices --out | --plan plan.json --choices choices.json --out plan_002.json |
| 7 | 300.6 | `plan_compile.py` | 0 | 0.28s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 8 | 301.0 | `verify_provenance.py` | 0 | 0.32s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 9 | 301.1 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 10 | 306.5 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 11 | 306.6 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 12 | 306.8 | `check.py` | 0 | 0.03s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 13 | 309.9 | `check.py` | 0 | 0.03s | --compact --sidecar --maqam | score.abc --compact --sidecar score.sidecar.json --maqam Kurd |
| 14 | 337.3 | `plan_assemble.py` | 0 | 0.52s | --plan --choices --out | --plan plan.json --choices choices.json --out plan_002.json |
| 15 | 337.7 | `plan_compile.py` | 0 | 0.28s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 16 | 338.2 | `verify_provenance.py` | 0 | 0.38s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 17 | 338.3 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 18 | 341.9 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 19 | 342.0 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 20 | 342.2 | `check.py` | 0 | 0.07s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 21 | 342.5 | `check.py` | 0 | 0.06s | --compact --sidecar --maqam | score.abc --compact --sidecar score.sidecar.json --maqam Kurd |
| 22 | 52215.0 | `verify_provenance.py` | 0 | 0.58s | --work --plan --brief --compact | --work /tmp/v0170/im_qais_kurd_02//work.abc --plan /tmp/v0170/im_qais_kurd_02//plan_002.json --brief --compact |
| 23 | 52215.3 | `check.py` | 0 | 0.03s | --gate --compact | /tmp/v0170/im_qais_kurd_02//work.abc --gate --compact |
| 24 | 52215.5 | `check.py` | 0 | 0.04s | --gate --compact | /tmp/v0170/im_qais_kurd_02//score.abc --gate --compact |
| 25 | 52215.7 | `yue2_check.py` | 0 | 0.03s | --compact | /tmp/v0170/im_qais_kurd_02//score.abc --compact |
| 26 | 52242.4 | `review.py` | 0 | 2.31s | --work --score --sidecar --plan --out | --work /tmp/v0170/im_qais_kurd_02//work.abc --score /tmp/v0170/im_qais_kurd_02//score.abc --sidecar /tmp/v0170/im_qai... |

**Flags used:** `--bpm` ×3 · `--brief` ×5 · `--calm-line` ×3 · `--choices` ×2 · `--climax-line` ×3 · `--compact` ×21 · `--gate` ×6 · `--input` ×2 · `--instrument` ×2 · `--key` ×3 · `--manifest` ×2 · `--maqam` ×4 · `--meter` ×3 · `--out` ×10 · `--plan` ×8 · `--score` ×1 · `--sidecar` ×7 · `--source` ×3 · `--summary` ×2 · `--title` ×3 · `--work` ×4

**Core scripts not seen:** `retrieve.py`
