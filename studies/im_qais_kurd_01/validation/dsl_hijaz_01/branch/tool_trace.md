# Tool trace — 19 calls (2 probes), 19.31s tool time, 0 failed, span 201.2s

**By script:** `check.py` 4 (0.04s) · `plan_assemble.py` 2 (0.21s) · `plan_compile.py` 2 (0.16s) · `plan_scaffold.py` 2 (0.29s) · `plan_worksheet.py` 1 (14.39s) · `retrieve.py` 2 (3.10s) · `review.py` 1 (0.87s) · `verify_provenance.py` 2 (0.22s) · `yue2_check.py` 2 (0.01s) · `yue2_export.py` 1 (0.01s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.15s | --source --meter --key --bpm --title --out --compact | --source hijaz_05ded404.txt --meter 4/4 --key D Hijaz --bpm 72 --title ألا ليت شعري --out plan0.json --compact |
| 2 | 4.1 | `plan_scaffold.py` | 0 | 0.14s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source hijaz_05ded404.txt --meter 4/4 --key D Hijaz --bpm 72 --title ألا ليت شعري --climax-line 23 --calm-line 27 -... |
| 3 | 21.9 | `plan_worksheet.py` | 0 | 14.39s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 4 | 66.1 | `retrieve.py` | 0 | 1.18s | --need --out --compact | --need {"type":"instrument","role":"intro","n_bars":4,"meter":"4/4","key":"D Hijaz",... --out inst_intro.json --compact |
| 5 | 70.9 | `retrieve.py` | 0 | 1.92s | --needs-file --out --compact | --needs-file needs_inst.jsonl --out inst_more.json --compact |
| 6 | 108.6 | `plan_assemble.py` | 0 | 0.00s | --schema [probe] | --schema |
| 7 | 108.7 | `plan_compile.py` | 0 | 0.00s | --schema [probe] | --schema |
| 8 | 158.7 | `plan_assemble.py` | 0 | 0.21s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 9 | 160.4 | `plan_compile.py` | 0 | 0.16s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 10 | 160.5 | `verify_provenance.py` | 0 | 0.11s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 11 | 160.6 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 12 | 166.6 | `yue2_export.py` | 0 | 0.01s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 13 | 166.6 | `yue2_check.py` | 0 | 0.01s | --compact | score.abc --compact |
| 14 | 166.7 | `check.py` | 0 | 0.01s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Hijaz |
| 15 | 169.8 | `review.py` | 0 | 0.87s | --work --score --sidecar --plan --out --compact | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json --compact |
| 16 | 201.0 | `verify_provenance.py` | 0 | 0.11s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 17 | 201.1 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 18 | 201.1 | `yue2_check.py` | 0 | 0.01s | --compact | score.abc --compact |
| 19 | 201.2 | `check.py` | 0 | 0.01s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Hijaz |

**Flags used:** `--bpm` ×2 · `--brief` ×3 · `--calm-line` ×1 · `--choices` ×1 · `--climax-line` ×1 · `--compact` ×16 · `--gate` ×4 · `--input` ×1 · `--instrument` ×1 · `--key` ×2 · `--manifest` ×1 · `--maqam` ×2 · `--meter` ×2 · `--need` ×1 · `--needs-file` ×1 · `--out` ×8 · `--plan` ×5 · `--schema` ×2 · `--score` ×1 · `--sidecar` ×4 · `--source` ×2 · `--summary` ×1 · `--title` ×2 · `--work` ×3
