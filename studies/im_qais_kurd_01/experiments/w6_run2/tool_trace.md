# Tool trace — 32 calls (0 probes), 118.77s tool time, 1 failed, span 510.1s

**By script:** `check.py` 5 (0.18s) · `plan_assemble.py` 2 (1.54s) · `plan_compile.py` 2 (1.27s) · `plan_scaffold.py` 3 (0.86s, 1 fail) · `plan_worksheet.py` 2 (82.78s) · `retrieve.py` 8 (26.64s) · `review.py` 2 (4.33s) · `verify_provenance.py` 3 (0.98s) · `yue2_check.py` 3 (0.08s) · `yue2_export.py` 2 (0.11s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 1 | 0.01s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source kurd_im_qais_night_wolf.txt --meter 4/4 --key D Kurd --bpm 72 --climax-line 30 --calm-line 44 --title وليل ك... |
| 2 | 1.8 | `plan_scaffold.py` | 0 | 0.31s | --source --meter --key --bpm --title --out --compact | --source kurd_im_qais_night_wolf.txt --meter 4/4 --key D Kurd --bpm 72 --title وليل كموج البحر --out plan0.json --com... |
| 3 | 10.4 | `plan_scaffold.py` | 0 | 0.55s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source kurd_im_qais_night_wolf.txt --meter 4/4 --key D Kurd --bpm 72 --climax-line 15 --calm-line 25 --title وليل ك... |
| 4 | 54.2 | `plan_worksheet.py` | 0 | 43.41s | --input --out --instrument --compact | --input lines.json --out worksheet.json --instrument intro,interlude,outro,answer --compact |
| 5 | 97.9 | `plan_worksheet.py` | 0 | 39.37s | --input --out --instrument --compact | --input lines.json --out worksheet.json --instrument intro,interlude,outro,answer --compact |
| 6 | 187.5 | `retrieve.py` | 0 | 3.76s | --need --brief --compact --out | --need {"type":"instrument","role":"intro","tiers":"A,C","top":5} --brief --compact --out ins_intro.json |
| 7 | 191.1 | `retrieve.py` | 0 | 3.38s | --need --brief --compact --out | --need {"type":"instrument","role":"interlude","tiers":"A,C","top":5} --brief --compact --out ins_interlude.json |
| 8 | 193.6 | `retrieve.py` | 0 | 2.42s | --need --brief --compact --out | --need {"type":"instrument","role":"outro","tiers":"A,C","top":5} --brief --compact --out ins_outro.json |
| 9 | 196.2 | `retrieve.py` | 0 | 2.46s | --need --brief --compact --out | --need {"type":"instrument","role":"answer","tiers":"A,C","top":5} --brief --compact --out ins_answer.json |
| 10 | 310.5 | `retrieve.py` | 0 | 5.62s | --need --brief --compact --out | --need {"type":"instrument","role":"intro","meter":"4/4","tiers":"A","top":5} --brief --compact --out ins44_intro.json |
| 11 | 314.5 | `retrieve.py` | 0 | 3.80s | --need --brief --compact --out | --need {"type":"instrument","role":"interlude","meter":"4/4","tiers":"A","top":5} --brief --compact --out ins44_inter... |
| 12 | 317.4 | `retrieve.py` | 0 | 2.70s | --need --brief --compact --out | --need {"type":"instrument","role":"outro","meter":"4/4","tiers":"A","top":5} --brief --compact --out ins44_outro.json |
| 13 | 320.0 | `retrieve.py` | 0 | 2.50s | --need --brief --compact --out | --need {"type":"instrument","role":"answer","meter":"4/4","tiers":"A","top":5} --brief --compact --out ins44_answer.json |
| 14 | 362.0 | `plan_assemble.py` | 0 | 0.79s | --plan --choices --out | --plan plan.json --choices choices.json --out plan_002.json |
| 15 | 364.4 | `plan_compile.py` | 0 | 0.87s | --plan --out --manifest --compact --bpm-table | --plan plan_002.json --out work.abc --manifest manifest.json --compact --bpm-table 76,80,84 |
| 16 | 367.4 | `verify_provenance.py` | 0 | 0.27s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 17 | 367.6 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 18 | 379.8 | `yue2_export.py` | 0 | 0.07s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 19 | 380.0 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |
| 20 | 380.2 | `check.py` | 0 | 0.06s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 21 | 384.7 | `review.py` | 0 | 2.16s | --work --score --sidecar --plan --out | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json |
| 22 | 480.2 | `plan_assemble.py` | 0 | 0.76s | --plan --choices --out | --plan plan.json --choices choices.json --out plan_002.json |
| 23 | 480.7 | `plan_compile.py` | 0 | 0.40s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 24 | 481.2 | `verify_provenance.py` | 0 | 0.30s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 25 | 481.3 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 26 | 483.3 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 27 | 483.4 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 28 | 483.6 | `check.py` | 0 | 0.04s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 29 | 488.3 | `review.py` | 0 | 2.17s | --work --score --sidecar --plan --out | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json |
| 30 | 509.7 | `verify_provenance.py` | 0 | 0.41s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 31 | 509.9 | `check.py` | 0 | 0.05s | --gate --compact | work.abc --gate --compact |
| 32 | 510.1 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×3 · `--bpm-table` ×1 · `--brief` ×11 · `--calm-line` ×2 · `--choices` ×2 · `--climax-line` ×2 · `--compact` ×26 · `--gate` ×5 · `--input` ×2 · `--instrument` ×2 · `--key` ×3 · `--manifest` ×2 · `--maqam` ×2 · `--meter` ×3 · `--need` ×8 · `--out` ×19 · `--plan` ×9 · `--score` ×2 · `--sidecar` ×6 · `--source` ×3 · `--title` ×3 · `--work` ×5

**Failed calls:**
- 0.0s `plan_scaffold.py` exit 1: climax_line خارج الأسطر 1..26.
