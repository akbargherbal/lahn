# Tool trace — 28 calls (3 probes), 80.76s tool time, 1 failed, span 50710.5s

**By script:** `check.py` 6 (0.32s) · `line_helper.py` 2 (0.01s) · `plan_assemble.py` 4 (2.44s, 1 fail) · `plan_compile.py` 3 (3.89s) · `plan_scaffold.py` 1 (0.29s) · `plan_worksheet.py` 2 (66.12s) · `review.py` 2 (5.46s) · `verify_provenance.py` 3 (1.96s) · `yue2_check.py` 3 (0.12s) · `yue2_export.py` 2 (0.15s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.29s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source poem.txt --meter 4/4 --key D --bpm 84 --title ليس الجمال بمئزر --climax-line 27 --calm-line 43 --out plan.js... |
| 2 | 3.7 | `plan_assemble.py` | 0 | 0.01s | --schema [probe] | --schema |
| 3 | 3.8 | `plan_worksheet.py` | 0 | 0.01s | --schema [probe] | --schema |
| 4 | 74.5 | `plan_worksheet.py` | 0 | 66.11s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 5 | 89.5 | `line_helper.py` | 0 | 0.01s | --help [probe] | --help |
| 6 | 89.6 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text لَيْسَ الْجَمَالُ بِمِئْزَرٍ --json |
| 7 | 221.0 | `plan_assemble.py` | 2 | 0.00s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 8 | 232.1 | `plan_assemble.py` | 0 | 1.20s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 9 | 236.5 | `plan_compile.py` | 0 | 1.58s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 10 | 236.6 | `plan_compile.py` | 0 | 1.61s | --plan --out --manifest --compact --bpm-table | --plan plan_002.json --out /tmp/opencode/work_preview.abc --manifest /tmp/opencode/manifest_preview.json --compact --... |
| 11 | 237.1 | `verify_provenance.py` | 0 | 0.40s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 12 | 239.5 | `check.py` | 0 | 0.03s | --gate --compact | work.abc --gate --compact |
| 13 | 242.2 | `yue2_export.py` | 0 | 0.05s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 14 | 242.3 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |
| 15 | 242.4 | `check.py` | 0 | 0.06s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Ajam |
| 16 | 248.1 | `review.py` | 0 | 2.98s | --work --score --sidecar --plan --out --compact | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json --compact |
| 17 | 268.2 | `plan_assemble.py` | 0 | 1.23s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 18 | 269.1 | `plan_compile.py` | 0 | 0.70s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 19 | 270.0 | `verify_provenance.py` | 0 | 0.79s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 20 | 270.2 | `check.py` | 0 | 0.05s | --gate --compact | work.abc --gate --compact |
| 21 | 273.1 | `yue2_export.py` | 0 | 0.10s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 22 | 273.2 | `yue2_check.py` | 0 | 0.05s | --compact | score.abc --compact |
| 23 | 273.4 | `check.py` | 0 | 0.05s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Ajam |
| 24 | 279.4 | `review.py` | 0 | 2.48s | --work --score --sidecar --plan --out | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json |
| 25 | 50709.7 | `verify_provenance.py` | 0 | 0.76s | --work --plan --brief --compact | --work /tmp/v0170/dsl_ajam_01//work.abc --plan /tmp/v0170/dsl_ajam_01//plan_002.json --brief --compact |
| 26 | 50710.0 | `check.py` | 0 | 0.05s | --gate --compact | /tmp/v0170/dsl_ajam_01//work.abc --gate --compact |
| 27 | 50710.3 | `check.py` | 0 | 0.07s | --gate --compact | /tmp/v0170/dsl_ajam_01//score.abc --gate --compact |
| 28 | 50710.5 | `yue2_check.py` | 0 | 0.05s | --compact | /tmp/v0170/dsl_ajam_01//score.abc --compact |

**Flags used:** `--bpm` ×1 · `--bpm-table` ×1 · `--brief` ×4 · `--calm-line` ×1 · `--choices` ×3 · `--climax-line` ×1 · `--compact` ×21 · `--gate` ×6 · `--help` ×1 · `--input` ×1 · `--instrument` ×1 · `--json` ×1 · `--key` ×1 · `--manifest` ×3 · `--maqam` ×2 · `--meter` ×1 · `--out` ×10 · `--plan` ×11 · `--schema` ×2 · `--score` ×2 · `--sidecar` ×6 · `--source` ×1 · `--summary` ×1 · `--text` ×1 · `--title` ×1 · `--work` ×5

**Failed calls:**
- 221.0s `plan_assemble.py` exit 2: تعذّر قراءة choices: [Errno 2] No such file or directory: 'choices.json'

**Core scripts not seen:** `retrieve.py`
