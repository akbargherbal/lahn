# Tool trace — 39 calls (2 probes), 0.75s tool time, 0 failed, span 183.3s

**By script:** `check.py` 2 (0.02s) · `line_helper.py` 30 (0.05s) · `plan_assemble.py` 2 (0.20s) · `plan_compile.py` 1 (0.12s) · `plan_scaffold.py` 1 (0.24s) · `verify_provenance.py` 1 (0.10s) · `yue2_check.py` 1 (0.01s) · `yue2_export.py` 1 (0.01s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.24s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 84 --climax-line 24 --calm-line 28 --title تحت لواء آل محلم --out pl... |
| 2 | 54.7 | `line_helper.py` | 0 | 0.00s | --help [probe] | syllabify --help |
| 3 | 67.4 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ |
| 4 | 67.5 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَالْمَوْتُ تَحْتَ لِوَاءِ آلِ مُحَلِّمِ... |
| 5 | 67.5 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ |
| 6 | 67.5 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَالْمَوْتُ تَحْتَ لِوَاءِ آلِ مُحَلِّمِ... |
| 7 | 67.6 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text أَيْقَنْتُ أَنْ سَيَكُونُ عِنْدَ لِقَائِهِمْ |
| 8 | 67.6 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text ضَرْبٌ يَطِيرُ عَنِ الْفِرَاخِ الْجُثَّمِ... |
| 9 | 67.6 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text لَمَّا رَأَيْتُ الْقَوْمَ أَقْبَلَ جَمْعُهُمْ |
| 10 | 67.6 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text يَتَذَامَرُونَ كَرَرْتُ غَيْرَ مُذَمَّمِ... |
| 11 | 67.7 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَلَقَدْ هَمَمْتُ بِغَارَةٍ فِي لَيْلَةٍ |
| 12 | 67.7 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text سَوْدَاءَ حَالِكَةٍ كَلَوْنِ الْأَدْلَمِ... |
| 13 | 67.7 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text يَدْعُونَ عَنْتَرَ وَالرِّمَاحُ كَأَنَّهَا |
| 14 | 67.8 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text أَشْطَانُ بِئْرٍ فِي لَبَانِ الْأَدْهَمِ... |
| 15 | 67.8 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text كَيْفَ التَّقَدُّمُ وَالرِّمَاحُ كَأَنَّهَا |
| 16 | 67.8 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text بَرْقٌ تَلَأْلَأَ فِي السَّحَابِ الْأَرْكَمِ... |
| 17 | 67.9 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text كَيْفَ التَّقَدُّمُ وَالسُّيُوفُ كَأَنَّهَا |
| 18 | 67.9 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text غَوْغَاءُ جَرَادٍ فِي كَثِيبٍ أَهْيَمِ... |
| 19 | 67.9 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text فَإِذَا اشْتَكَى وَقْعَ الْقَنَا بِلَبَانِهِ |
| 20 | 68.0 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text أَدْنَيْتُهُ مِنْ سَلِّ عَضْبٍ مِخْذَمِ... |
| 21 | 68.0 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text مَا زِلْتُ أَرْمِيهِمْ بِغُرَّةِ وَجْهِهِ |
| 22 | 68.0 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَلَبَانِهِ حَتَّى تَسَرْبَلَ بِالدَّمِ... |
| 23 | 68.1 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text فَازْوَرَّ مِنْ وَقْعِ الْقَنَا بِلَبَانِهِ |
| 24 | 68.1 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَشَكَا إِلَيَّ بِعَبْرَةٍ وَتَحَمْحُمِ... |
| 25 | 68.1 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text لَوْ كَانَ يَدْرِي مَا الْمُحَاوَرَةُ اشْتَكَى |
| 26 | 68.2 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَلَكَانَ لَوْ عَلِمَ الْكَلَامَ مُكَلِّمِي... |
| 27 | 68.2 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text آسَيْتُهُ فِي كُلِّ أَمْرٍ نَابَنَا |
| 28 | 68.2 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text هَلْ بَعْدَ أُسْوَةِ صَاحِبٍ مِنْ مَذْمَمِ... |
| 29 | 68.3 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text آسَيْتُهُ فِي كُلِّ أَمْرٍ نَابَنَا |
| 30 | 68.3 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text هَلْ بَعْدَ أُسْوَةِ صَاحِبٍ مِنْ مَذْمَمِ... |
| 31 | 89.9 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text فَإِذَا اشْتَكَى وَقْعَ الْقَنَا بِلَبَانِهِ --json |
| 32 | 138.9 | `plan_assemble.py` | 0 | 0.00s | --schema [probe] | --schema |
| 33 | 167.3 | `plan_assemble.py` | 0 | 0.20s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_final.json --compact |
| 34 | 169.8 | `plan_compile.py` | 0 | 0.12s | --plan --out --manifest --compact | --plan plan_final.json --out work.abc --manifest manifest.json --compact |
| 35 | 172.4 | `verify_provenance.py` | 0 | 0.10s | --work --plan --brief --compact | --work work.abc --plan plan_final.json --brief --compact |
| 36 | 175.2 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 37 | 178.3 | `yue2_export.py` | 0 | 0.01s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 38 | 180.5 | `yue2_check.py` | 0 | 0.01s | --compact | score.abc --compact |
| 39 | 183.3 | `check.py` | 0 | 0.01s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam kurd |

**Flags used:** `--bpm` ×1 · `--brief` ×1 · `--calm-line` ×1 · `--choices` ×1 · `--climax-line` ×1 · `--compact` ×7 · `--gate` ×2 · `--help` ×1 · `--json` ×1 · `--key` ×1 · `--manifest` ×1 · `--maqam` ×1 · `--meter` ×1 · `--out` ×3 · `--plan` ×3 · `--schema` ×1 · `--sidecar` ×2 · `--source` ×1 · `--text` ×29 · `--title` ×1 · `--work` ×1

**Core scripts not seen:** `plan_worksheet.py`, `retrieve.py`
