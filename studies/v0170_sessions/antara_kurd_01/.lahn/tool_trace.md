# Tool trace — 17 calls (2 probes), 56.56s tool time, 0 failed, span 52395.2s

**By script:** `check.py` 4 (0.23s) · `plan_assemble.py` 2 (1.75s) · `plan_compile.py` 1 (1.39s) · `plan_scaffold.py` 2 (0.83s) · `plan_worksheet.py` 1 (39.62s) · `review.py` 2 (10.49s) · `verify_provenance.py` 2 (2.13s) · `yue2_check.py` 2 (0.07s) · `yue2_export.py` 1 (0.06s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.29s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 84 --climax-line 22 --calm-line 26 --title أعز مكان في الدنا سرج ساب... |
| 2 | 5.5 | `plan_scaffold.py` | 0 | 0.54s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem_clean.txt --meter 4/4 --key D Kurd --bpm 84 --climax-line 22 --calm-line 26 --title أعز مكان في الدنا س... |
| 3 | 45.5 | `plan_worksheet.py` | 0 | 39.62s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,answer,outro |
| 4 | 74.6 | `plan_assemble.py` | 0 | 0.00s | --schema [probe] | --schema |
| 5 | 177.4 | `plan_assemble.py` | 0 | 1.74s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 6 | 181.9 | `plan_compile.py` | 0 | 1.39s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 7 | 183.8 | `verify_provenance.py` | 0 | 1.54s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 8 | 184.2 | `check.py` | 0 | 0.09s | --gate --compact | work.abc --gate --compact |
| 9 | 187.2 | `yue2_export.py` | 0 | 0.06s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 10 | 187.3 | `yue2_check.py` | 0 | 0.04s | --compact | score.abc --compact |
| 11 | 187.6 | `check.py` | 0 | 0.06s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 12 | 192.8 | `review.py` | 0 | 0.02s | --help [probe] | --help |
| 13 | 205.5 | `review.py` | 0 | 10.47s | --work --score --sidecar --plan --maqam --out --compact | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --maqam Kurd --out review.json --... |
| 14 | 52394.6 | `verify_provenance.py` | 0 | 0.59s | --work --plan --brief --compact | --work /tmp/v0170/antara_kurd_01//work.abc --plan /tmp/v0170/antara_kurd_01//plan_002.json --brief --compact |
| 15 | 52394.8 | `check.py` | 0 | 0.03s | --gate --compact | /tmp/v0170/antara_kurd_01//work.abc --gate --compact |
| 16 | 52395.0 | `check.py` | 0 | 0.05s | --gate --compact | /tmp/v0170/antara_kurd_01//score.abc --gate --compact |
| 17 | 52395.2 | `yue2_check.py` | 0 | 0.04s | --compact | /tmp/v0170/antara_kurd_01//score.abc --compact |

**Flags used:** `--bpm` ×2 · `--brief` ×3 · `--calm-line` ×2 · `--choices` ×1 · `--climax-line` ×2 · `--compact` ×14 · `--gate` ×4 · `--help` ×1 · `--input` ×1 · `--instrument` ×1 · `--key` ×2 · `--manifest` ×1 · `--maqam` ×2 · `--meter` ×2 · `--out` ×6 · `--plan` ×5 · `--schema` ×1 · `--score` ×1 · `--sidecar` ×3 · `--source` ×2 · `--summary` ×1 · `--title` ×2 · `--work` ×3

**Core scripts not seen:** `retrieve.py`
