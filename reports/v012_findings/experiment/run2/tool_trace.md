# Tool trace — 71 calls (3 probes), 0.95s tool time, 2 failed, span 755.9s

**By script:** `check.py` 3 (0.03s) · `line_helper.py` 58 (0.08s) · `plan_assemble.py` 4 (0.51s, 1 fail) · `plan_compile.py` 2 (0.22s) · `plan_scaffold.py` 1 (0.00s, 1 fail) · `verify_provenance.py` 1 (0.10s) · `yue2_check.py` 1 (0.01s) · `yue2_export.py` 1 (0.01s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 2 | 0.00s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D --bpm 84 --climax-line 24 --calm-line 28 --title تجربة مخزن الحياة --out plan.j... |
| 2 | 315.5 | `plan_assemble.py` | 1 | 0.11s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_final.json --compact |
| 3 | 320.7 | `plan_assemble.py` | 0 | 0.19s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_final.json --compact |
| 4 | 320.8 | `plan_compile.py` | 0 | 0.11s | --plan --out --manifest --compact | --plan plan_final.json --out work.abc --manifest manifest.json --compact |
| 5 | 320.9 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 6 | 672.1 | `plan_assemble.py` | 0 | 0.00s | --schema [probe] | --schema |
| 7 | 672.1 | `line_helper.py` | 0 | 0.00s | --help [probe] | --help |
| 8 | 672.1 | `line_helper.py` | 0 | 0.00s | --help [probe] | syllabify --help |
| 9 | 674.2 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ |
| 10 | 674.2 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَالْمَوْتُ تَحْتَ لِوَاءِ آلِ مُحَلِّمِ... |
| 11 | 674.3 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ |
| 12 | 674.3 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَالْمَوْتُ تَحْتَ لِوَاءِ آلِ مُحَلِّمِ... |
| 13 | 674.3 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text أَيْقَنْتُ أَنْ سَيَكُونُ عِنْدَ لِقَائِهِمْ |
| 14 | 674.4 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text ضَرْبٌ يَطِيرُ عَنِ الْفِرَاخِ الْجُثَّمِ... |
| 15 | 674.4 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text لَمَّا رَأَيْتُ الْقَوْمَ أَقْبَلَ جَمْعُهُمْ |
| 16 | 674.4 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text يَتَذَامَرُونَ كَرَرْتُ غَيْرَ مُذَمَّمِ... |
| 17 | 674.5 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَلَقَدْ هَمَمْتُ بِغَارَةٍ فِي لَيْلَةٍ |
| 18 | 674.5 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text سَوْدَاءَ حَالِكَةٍ كَلَوْنِ الْأَدْلَمِ... |
| 19 | 674.5 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text يَدْعُونَ عَنْتَرَ وَالرِّمَاحُ كَأَنَّهَا |
| 20 | 674.6 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text أَشْطَانُ بِئْرٍ فِي لَبَانِ الْأَدْهَمِ... |
| 21 | 674.6 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text كَيْفَ التَّقَدُّمُ وَالرِّمَاحُ كَأَنَّهَا |
| 22 | 674.6 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text بَرْقٌ تَلَأْلَأَ فِي السَّحَابِ الْأَرْكَمِ... |
| 23 | 674.7 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text كَيْفَ التَّقَدُّمُ وَالسُّيُوفُ كَأَنَّهَا |
| 24 | 674.7 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text غَوْغَاءُ جَرَادٍ فِي كَثِيبٍ أَهْيَمِ... |
| 25 | 674.7 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text فَإِذَا اشْتَكَى وَقْعَ الْقَنَا بِلَبَانِهِ |
| 26 | 674.8 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text أَدْنَيْتُهُ مِنْ سَلِّ عَضْبٍ مِخْذَمِ... |
| 27 | 674.8 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text مَا زِلْتُ أَرْمِيهِمْ بِغُرَّةِ وَجْهِهِ |
| 28 | 674.8 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَلَبَانِهِ حَتَّى تَسَرْبَلَ بِالدَّمِ... |
| 29 | 674.8 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text فَازْوَرَّ مِنْ وَقْعِ الْقَنَا بِلَبَانِهِ |
| 30 | 674.9 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَشَكَا إِلَيَّ بِعَبْرَةٍ وَتَحَمْحُمِ... |
| 31 | 674.9 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text لَوْ كَانَ يَدْرِي مَا الْمُحَاوَرَةُ اشْتَكَى |
| 32 | 674.9 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَلَكَانَ لَوْ عَلِمَ الْكَلَامَ مُكَلِّمِي... |
| 33 | 675.0 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text آسَيْتُهُ فِي كُلِّ أَمْرٍ نَابَنَا |
| 34 | 675.0 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text هَلْ بَعْدَ أُسْوَةِ صَاحِبٍ مِنْ مَذْمَمِ... |
| 35 | 675.0 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text آسَيْتُهُ فِي كُلِّ أَمْرٍ نَابَنَا |
| 36 | 675.1 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text هَلْ بَعْدَ أُسْوَةِ صَاحِبٍ مِنْ مَذْمَمِ... |
| 37 | 707.2 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ |
| 38 | 707.3 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَالْمَوْتُ تَحْتَ لِوَاءِ آلِ مُحَلِّمِ... |
| 39 | 707.3 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ |
| 40 | 707.3 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَالْمَوْتُ تَحْتَ لِوَاءِ آلِ مُحَلِّمِ... |
| 41 | 707.3 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text أَيْقَنْتُ أَنْ سَيَكُونُ عِنْدَ لِقَائِهِمْ |
| 42 | 707.4 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text ضَرْبٌ يَطِيرُ عَنِ الْفِرَاخِ الْجُثَّمِ... |
| 43 | 707.4 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text لَمَّا رَأَيْتُ الْقَوْمَ أَقْبَلَ جَمْعُهُمْ |
| 44 | 707.4 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text يَتَذَامَرُونَ كَرَرْتُ غَيْرَ مُذَمَّمِ... |
| 45 | 707.5 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَلَقَدْ هَمَمْتُ بِغَارَةٍ فِي لَيْلَةٍ |
| 46 | 707.5 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text سَوْدَاءَ حَالِكَةٍ كَلَوْنِ الْأَدْلَمِ... |
| 47 | 707.5 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text يَدْعُونَ عَنْتَرَ وَالرِّمَاحُ كَأَنَّهَا |
| 48 | 707.6 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text أَشْطَانُ بِئْرٍ فِي لَبَانِ الْأَدْهَمِ... |
| 49 | 707.6 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text كَيْفَ التَّقَدُّمُ وَالرِّمَاحُ كَأَنَّهَا |
| 50 | 707.6 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text بَرْقٌ تَلَأْلَأَ فِي السَّحَابِ الْأَرْكَمِ... |
| 51 | 707.7 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text كَيْفَ التَّقَدُّمُ وَالسُّيُوفُ كَأَنَّهَا |
| 52 | 707.7 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text غَوْغَاءُ جَرَادٍ فِي كَثِيبٍ أَهْيَمِ... |
| 53 | 707.7 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text فَإِذَا اشْتَكَى وَقْعَ الْقَنَا بِلَبَانِهِ |
| 54 | 707.8 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text أَدْنَيْتُهُ مِنْ سَلِّ عَضْبٍ مِخْذَمِ... |
| 55 | 707.8 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text مَا زِلْتُ أَرْمِيهِمْ بِغُرَّةِ وَجْهِهِ |
| 56 | 707.8 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَلَبَانِهِ حَتَّى تَسَرْبَلَ بِالدَّمِ... |
| 57 | 707.9 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text فَازْوَرَّ مِنْ وَقْعِ الْقَنَا بِلَبَانِهِ |
| 58 | 707.9 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَشَكَا إِلَيَّ بِعَبْرَةٍ وَتَحَمْحُمِ... |
| 59 | 707.9 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text لَوْ كَانَ يَدْرِي مَا الْمُحَاوَرَةُ اشْتَكَى |
| 60 | 708.0 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text وَلَكَانَ لَوْ عَلِمَ الْكَلَامَ مُكَلِّمِي... |
| 61 | 708.0 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text آسَيْتُهُ فِي كُلِّ أَمْرٍ نَابَنَا |
| 62 | 708.0 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text هَلْ بَعْدَ أُسْوَةِ صَاحِبٍ مِنْ مَذْمَمِ... |
| 63 | 708.1 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text آسَيْتُهُ فِي كُلِّ أَمْرٍ نَابَنَا |
| 64 | 708.1 | `line_helper.py` | 0 | 0.00s | --text | syllabify --text هَلْ بَعْدَ أُسْوَةِ صَاحِبٍ مِنْ مَذْمَمِ... |
| 65 | 748.2 | `plan_assemble.py` | 0 | 0.20s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_final.json --compact |
| 66 | 750.3 | `plan_compile.py` | 0 | 0.11s | --plan --out --manifest --compact | --plan plan_final.json --out work.abc --manifest manifest.json --compact |
| 67 | 750.9 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 68 | 751.0 | `verify_provenance.py` | 0 | 0.10s | --work --plan --brief --compact | --work work.abc --plan plan_final.json --brief --compact |
| 69 | 753.1 | `yue2_export.py` | 0 | 0.01s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 70 | 755.9 | `yue2_check.py` | 0 | 0.01s | --compact | score.abc --compact |
| 71 | 755.9 | `check.py` | 0 | 0.01s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam kurd |

**Flags used:** `--bpm` ×1 · `--brief` ×1 · `--calm-line` ×1 · `--choices` ×3 · `--climax-line` ×1 · `--compact` ×11 · `--gate` ×3 · `--help` ×2 · `--key` ×1 · `--manifest` ×2 · `--maqam` ×1 · `--meter` ×1 · `--out` ×6 · `--plan` ×6 · `--schema` ×1 · `--sidecar` ×2 · `--source` ×1 · `--text` ×56 · `--title` ×1 · `--work` ×1

**Failed calls:**
- 0.0s `plan_scaffold.py` exit 2: تعذّر قراءة ملف القصيدة: [Errno 2] No such file or directory: 'poem.txt'
- 315.5s `plan_assemble.py` exit 1: instrument[8] (answer, after_line=28): يتعارض مع instrument[6] (after_line=28) في نفس موضع الإدراج (بعد 28 أسطر).

**Core scripts not seen:** `plan_worksheet.py`, `retrieve.py`
