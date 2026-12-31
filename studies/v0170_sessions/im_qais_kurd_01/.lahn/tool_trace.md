# Tool trace — 19 calls (0 probes), 71.03s tool time, 0 failed, span 52296.4s

**By script:** `check.py` 5 (0.21s) · `plan_assemble.py` 2 (1.49s) · `plan_compile.py` 2 (0.77s) · `plan_scaffold.py` 2 (1.46s) · `plan_worksheet.py` 1 (62.69s) · `review.py` 1 (2.92s) · `verify_provenance.py` 3 (1.26s) · `yue2_check.py` 2 (0.07s) · `yue2_export.py` 1 (0.16s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.52s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 76 --title وليل كموج البحر --climax-line 17 --calm-line 3 --out plan... |
| 2 | 5.5 | `plan_scaffold.py` | 0 | 0.94s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source kurd_im_qais_night_wolf.txt --meter 4/4 --key D Kurd --bpm 76 --title وليل كموج البحر --climax-line 17 --cal... |
| 3 | 73.5 | `plan_worksheet.py` | 0 | 62.69s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 4 | 218.9 | `plan_assemble.py` | 0 | 0.96s | --plan --choices --out | --plan plan.json --choices choices.json --out plan_002.json |
| 5 | 221.5 | `plan_compile.py` | 0 | 0.48s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 6 | 222.1 | `verify_provenance.py` | 0 | 0.46s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 7 | 222.4 | `check.py` | 0 | 0.04s | --gate --compact | work.abc --gate --compact |
| 8 | 232.1 | `plan_assemble.py` | 0 | 0.53s | --plan --choices --out | --plan plan.json --choices choices.json --out plan_002.json |
| 9 | 232.5 | `plan_compile.py` | 0 | 0.29s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 10 | 232.9 | `verify_provenance.py` | 0 | 0.31s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 11 | 233.0 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 12 | 236.2 | `yue2_export.py` | 0 | 0.16s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 13 | 236.4 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |
| 14 | 236.6 | `check.py` | 0 | 0.06s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 15 | 52269.9 | `verify_provenance.py` | 0 | 0.49s | --work --plan --brief --compact | --work /tmp/v0170/im_qais_kurd_01//work.abc --plan /tmp/v0170/im_qais_kurd_01//plan_002.json --brief --compact |
| 16 | 52270.1 | `check.py` | 0 | 0.04s | --gate --compact | /tmp/v0170/im_qais_kurd_01//work.abc --gate --compact |
| 17 | 52270.4 | `check.py` | 0 | 0.05s | --gate --compact | /tmp/v0170/im_qais_kurd_01//score.abc --gate --compact |
| 18 | 52270.6 | `yue2_check.py` | 0 | 0.04s | --compact | /tmp/v0170/im_qais_kurd_01//score.abc --compact |
| 19 | 52296.4 | `review.py` | 0 | 2.92s | --work --score --sidecar --plan --out | --work /tmp/v0170/im_qais_kurd_01//work.abc --score /tmp/v0170/im_qais_kurd_01//score.abc --sidecar /tmp/v0170/im_qai... |

**Flags used:** `--bpm` ×2 · `--brief` ×4 · `--calm-line` ×2 · `--choices` ×2 · `--climax-line` ×2 · `--compact` ×15 · `--gate` ×5 · `--input` ×1 · `--instrument` ×1 · `--key` ×2 · `--manifest` ×2 · `--maqam` ×1 · `--meter` ×2 · `--out` ×8 · `--plan` ×8 · `--score` ×1 · `--sidecar` ×3 · `--source` ×2 · `--summary` ×1 · `--title` ×2 · `--work` ×4

**Core scripts not seen:** `retrieve.py`
