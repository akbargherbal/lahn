# Tool trace — 20 calls (0 probes), 16.92s tool time, 2 failed, span 279.6s

**By script:** `check.py` 6 (0.05s) · `plan_assemble.py` 2 (0.42s) · `plan_compile.py` 2 (0.25s) · `plan_scaffold.py` 1 (0.14s) · `plan_worksheet.py` 3 (15.68s, 2 fail) · `verify_provenance.py` 3 (0.35s) · `yue2_check.py` 2 (0.01s) · `yue2_export.py` 1 (0.01s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.14s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source poem.txt --meter 4/4 --key Dm --bpm 72 --title وليل كموج البحر --climax-line 22 --calm-line 1 --out plan.jso... |
| 2 | 6.1 | `plan_worksheet.py` | 1 | 2.69s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 3 | 8.5 | `plan_worksheet.py` | 1 | 0.81s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 4 | 22.4 | `plan_worksheet.py` | 0 | 12.18s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 5 | 198.4 | `plan_assemble.py` | 0 | 0.20s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 6 | 200.1 | `plan_compile.py` | 0 | 0.13s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 7 | 202.1 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 8 | 202.2 | `verify_provenance.py` | 0 | 0.12s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 9 | 211.5 | `check.py` | 0 | 0.01s | --compact | work.abc --compact |
| 10 | 262.0 | `plan_assemble.py` | 0 | 0.22s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 11 | 262.2 | `plan_compile.py` | 0 | 0.12s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 12 | 262.3 | `verify_provenance.py` | 0 | 0.11s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 13 | 262.4 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 14 | 264.5 | `check.py` | 0 | 0.01s | --compact | work.abc --compact |
| 15 | 266.2 | `yue2_export.py` | 0 | 0.01s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 16 | 266.3 | `yue2_check.py` | 0 | 0.01s | --compact | score.abc --compact |
| 17 | 266.3 | `check.py` | 0 | 0.01s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 18 | 279.5 | `verify_provenance.py` | 0 | 0.12s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 19 | 279.6 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 20 | 279.6 | `yue2_check.py` | 0 | 0.01s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×1 · `--brief` ×6 · `--calm-line` ×1 · `--choices` ×2 · `--climax-line` ×1 · `--compact` ×19 · `--gate` ×4 · `--input` ×3 · `--instrument` ×3 · `--key` ×1 · `--manifest` ×2 · `--maqam` ×1 · `--meter` ×1 · `--out` ×8 · `--plan` ×7 · `--sidecar` ×2 · `--source` ×1 · `--summary` ×3 · `--title` ×1 · `--work` ×3

**Failed calls:**
- 6.1s `plan_worksheet.py` exit 1: line 1: energy يجب أن يكون رقمًا.
- 8.5s `plan_worksheet.py` exit 1: line 1: energy يجب أن يكون بين 0 و1.

**Core scripts not seen:** `retrieve.py`
