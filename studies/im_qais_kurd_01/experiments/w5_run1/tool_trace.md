# Tool trace — 18 calls (0 probes), 60.87s tool time, 0 failed, span 210.4s

**By script:** `check.py` 3 (0.09s) · `plan_assemble.py` 1 (0.82s) · `plan_compile.py` 1 (0.46s) · `plan_scaffold.py` 2 (0.60s) · `plan_worksheet.py` 1 (42.79s) · `retrieve.py` 4 (13.17s) · `review.py` 1 (2.15s) · `verify_provenance.py` 2 (0.72s) · `yue2_check.py` 2 (0.04s) · `yue2_export.py` 1 (0.04s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.30s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 76 --climax-line 22 --calm-line 1 --title وليل كموج البحر --out plan... |
| 2 | 5.1 | `plan_scaffold.py` | 0 | 0.29s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source kurd_im_qais_night_wolf.txt --meter 4/4 --key D Kurd --bpm 76 --climax-line 22 --calm-line 1 --title وليل كم... |
| 3 | 50.5 | `plan_worksheet.py` | 0 | 42.79s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 4 | 129.7 | `retrieve.py` | 0 | 2.42s | --need --brief --compact | --need {"type":"instrument","role":"intro","n_bars":2,"key":"D Kurd","meter":"4/4","... --brief --compact |
| 5 | 133.4 | `retrieve.py` | 0 | 3.61s | --need --brief --compact | --need {"type":"instrument","role":"interlude","n_bars":2,"key":"D Kurd","meter":"4/... --brief --compact |
| 6 | 137.5 | `retrieve.py` | 0 | 3.91s | --need --brief --compact | --need {"type":"instrument","role":"outro","n_bars":2,"key":"D Kurd","meter":"4/4","... --brief --compact |
| 7 | 141.0 | `retrieve.py` | 0 | 3.23s | --need --brief --compact | --need {"type":"instrument","role":"answer","n_bars":2,"key":"D Kurd","meter":"4/4",... --brief --compact |
| 8 | 186.6 | `plan_assemble.py` | 0 | 0.82s | --plan --choices --out | --plan plan.json --choices choices.json --out plan_002.json |
| 9 | 188.5 | `plan_compile.py` | 0 | 0.46s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 10 | 189.0 | `verify_provenance.py` | 0 | 0.45s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 11 | 189.2 | `check.py` | 0 | 0.03s | --gate --compact | work.abc --gate --compact |
| 12 | 191.2 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 13 | 191.3 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 14 | 191.4 | `check.py` | 0 | 0.03s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 15 | 195.2 | `review.py` | 0 | 2.15s | --work --score --sidecar --plan --out | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json |
| 16 | 210.1 | `verify_provenance.py` | 0 | 0.28s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 17 | 210.3 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 18 | 210.4 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×2 · `--brief` ×7 · `--calm-line` ×2 · `--choices` ×1 · `--climax-line` ×2 · `--compact` ×15 · `--gate` ×3 · `--input` ×1 · `--instrument` ×1 · `--key` ×2 · `--manifest` ×1 · `--maqam` ×1 · `--meter` ×2 · `--need` ×4 · `--out` ×6 · `--plan` ×5 · `--score` ×1 · `--sidecar` ×3 · `--source` ×2 · `--summary` ×1 · `--title` ×2 · `--work` ×3
