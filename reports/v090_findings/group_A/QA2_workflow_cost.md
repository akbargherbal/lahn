# QA2 — المسار والتكلفة (v0.9.0، الجلسة ses_d43fc656)

**النطاق:** مقابلة المسار الفعلي S0–S8 مع `expected_path_v0.9.0.md` لهذه الجلسة فقط. الأرقام من `cheap_report.md` و`outputs_check.md`/`artifact_metrics.json`؛ الإسناد بـ`seq` من `slice.py`. كل ادعاء مدعوم برقم أو اقتباس ≤300 حرف. ملاحظة vs استنتاج مفسحان.

## حكم موجز

ترتيب البوابات مطابق للمتوقع: `verify_provenance` ثم `check --gate` على `work.abc` (seq 23)، ثم `yue2_export` و`yue2_check` وبوابة نهائية على `score.abc` مع sidecar (seq 26). كل مخرج رمز خروج 0، لا إعادة تشغيل بعد خطأ، لا تعديل بعد الفحص، لا `--compare`/`--by-line` في حلقة الوكيل. الانحراف الجوهري الوحيد: التكلفة — 26 استدعاء أداة فوق الميزانية التقديرية 12–22 بسبب 11 نداء بايثون مضمن (تفتيش) وإعادة كتابة `plan` مرة واحدة.

## S0–S8 حسب السطر (الاستدعاءات الفعلية)

| المرحلة | الأمر الفعلي | seq | الاستدعاءات | المخرج | الخروج |
|---|---|---|---|---|---|
| S0 استكشاف | `ls`، `cat` المدخل، قراءة `skill-philosophy.md` + `مثال-كامل.md` | 1, 2 | 2 shell | خرج 7643 / 11811 حرف | 0 |
| S1 هيكل (مسودة) | `plan_scaffold` bpm=80، لا عنوان/ذروة/هدوء | 3 | 1 shell | `plan.json` bpm=80 | 0 |
| S1/S2 الخطة النهائية | `plan_scaffold` bpm=84 `--climax-line 42 --calm-line 44` + retrieve blueprint + retrieve motif + طباعة الموجزات | 6 | 3 نصوص shell | `plan.json` bpm=84، `blueprint_brief.json`، `motif_brief.json` | 0 |
| S3 ورقة | `lines.json` عبر بايثون مضمن (44 سطر) + `plan_worksheet --summary --brief` | 7 | 1 shell | `worksheet.json` 508,216 بايت، الملخص 23,348 بايت | 0 |
| S3 قراءة الملخص | `sed` مقاطع من `worksheet_summary.txt` | 8, 9, 10 | 3 shell | مقاطع من الملخص فقط | 0 |
| S3–S4 تفتيش الورقة | بايثون مضمن يفحص بطاقات/إيقاع/كنتور/قفلة لكل سطر | 11–14, 16–20 | 7 shell | أكبر خرج seq 14 = 25,252 حرف | 0 |
| S4 مخططات | `plan_assemble --schema` + `plan_compile --schema` | 15 | 2 shell | مخططان قصيران | 0 |
| S4 تجميع | `plan_assemble --plan plan.json --choices choices.json --out plan_002.json` | 22 | 1 shell | `plan_002.json` | 0 |
| S5 ترجمة | `plan_compile --plan plan_002.json --out work.abc --manifest manifest.json --compact` | 23 | 1 shell | `work.abc` 9,779 بايت | 0 |
| S5 أصل | `verify_provenance.py --work work.abc --plan plan_002.json --brief --compact` | 23 | 1 shell | `pass: true` 44/44 | 0 |
| S6 بوابة | `check.py work.abc --gate --compact` | 23 | 1 shell | `accepted`، `GATE:0` | 0 |
| S7 تصدير | `yue2_export.py work.abc -o score.abc --sidecar score.sidecar.json` | 26 | 1 shell | `score.abc` 2,618 بايت | 0 |
| S7 تحقق | `yue2_check.py score.abc --compact` | 26 | 1 shell | `ok: true`، أخطاء 0، تحذيرات 0 | 0 |
| S7 بوابة نهائية | `check.py score.abc --gate --compact --sidecar score.sidecar.json --maqam Ajam` | 26 | 1 shell | `accepted`، 0 أخطاء مانعة، `FINALGATE:0` | 0 |
| S8 تسليم | رسالة عربية بنص فقط | 27 | 0 | delivered | — |

## الانحرافات المرتبطة بـ Q1–Q8

**1. إعادة كتابة `plan` مرة واحدة (ليست إعادة بعد خطأ).** seq 3 كتب `plan.json` عند bpm=80 بلا عنوان/ذروة/هدوء؛ seq 6 كتبها مرة أخرى عند bpm=84 مع `--climax-line 42 --calm-line 44` والعنوان. جميع المخارج 0، ولا يوجد أمر مكرر حرفيًا ("أوامر مكررة حرفيًا: لا شيء" في `cheap_report.md` §4). السبب: `agent` (قرار موسيقي، bpm)، لا فشل أداة.

**2. التكلفة أعلى من الميزانية التقديرية.** 26 استدعاء أداة مقابل المتوقع 12–22 (`cheap_report.md` §1، تنبيه §6). التفسير: 11 نداء بايثون مضمن (`adhoc_python_calls=11`) كلها تفتيش وتوليد `lines.json`، لا سكريبت اختيار/مليسما تلقائي؛ 3 نداءات `--help/--schema` (seq 4، 5، 15)؛ قراءة الملخص على 3 أجزاء (seq 8–10) وملف `work.abc` على جزأين (seq 24–25). مخرجات الأدوات 188,765 حرفًا؛ أكبر خرج واحد 25,252 حرفًا عند seq 14 (تفاصيل بطاقات المرشح); الذروة 142,252 توكن عند seq 27، لا ضغط تلقائي ("لا شيء معلن" `cheap_report.md` §2). وقت الحائط 293.8ث، الأدوات 97.2ث.

**3. المدخلات الكبيرة تعامل بحذر.** `worksheet.json` 508,216 بايت لم يُطبع كاملًا؛ استُخدم `--summary --brief` ومقاطع من `worksheet_summary.txt` (23,348 بايت). `work.abc` 9,779 بايت قُرأ مقطعين (seq 24، 25). السبب: `agent`/`tool`.

**4. `post_join_review` غير مستخدم.** `post_join_review=[]` في `plan` و`plan_002`، `join_lines=null`، `join_breaths=[]` (`outputs_check.md` §1، `artifact_metrics.json` السطر 114). لم تُعدل وصلات قبل التصدير الأول، فلم تُجرَ مراجعة وصلات — مطابق للمتوقع ("قبل أول تصدير فقط إن عُدّلت وصلات"). السبب: `skill`/`agent`.

**5. لا سكريبت اختيار/بناء مخصص.** 11 نداء بايثون مضمن كلها تفتيش وتوليد `lines.json` (seq 7، 11–14، 17–20). الاختيارات بُنيت يدويًا (استدلال من ت reasoning seq 21: مواقع المليسما والبطاقات تُختار يدويًا) وكتبت عبر أداة `write` عند seq 21 → `choices.json`. مطابق للتوقع ("بلا سكريبتات اختيار/بناء شاملة"). السبب: `agent`/`tool`.

**6. لا تعديل بعد الفحص، لا `compare_work.json`.** بعد بوابة seq 23/26 لم يُكتب أو يُعدل شيء سوى رسالة التسليم seq 27. `compare_work.json` غير موجود (`outputs_check.md` §6: `exists=false`). لا أوامر `--compare/--by-line` في حلقة الوكيل. السبب: `agent`.

**7. دقة التسليم (seq 27).** الرسالة تبلغ: `verify_provenance` pass true 44/44 خروج 0؛ `check work.abc` accepted خروج 0؛ `yue2_export` خروج 0؛ `yue2_check` ok أخطاء 0 تحذيرات 0؛ `check score.abc` accepted 0 أخطاء مانعة خروج 0؛ المدة نحو 4:31 (271.43 ثانية)، 95 مازورة؛ 44 سطرًا من بطاقات البنك (`full_bank_lines: 44`، `phrase_line_share: 0.886`); لا أسطر تأليفه حر؛ الأسطر 9، 14، 15، 37، 42 بإيقاع وكنتور من البنك؛ `manual_provenance_unverified: true` بسبب ملاحظات أصل يدوية في رأس الخطة. يتوافق مع `outputs_check.md`/`artifact_metrics.json`. غير مذكور صراحة: مسودة bpm=80 الأولى (seq 3)، 5 أسطر غير phrase، `motif_return_lines` موثقة لكن 0 إدخالات motif في البيان (`outputs_check.md` §1)، و`climax_line`=42/`calm_line`=44 اختيرت يدويًا في seq 6.

## أرقام التكلفة والسياق (من التقارير الحتمية)

- الاستدعاءات 26 (`shell`=25، `write`=1). السكربتات: `plan_scaffold`=3، `plan_worksheet`=3، `retrieve`=3، `plan_assemble`=2، `plan_compile`=2، `check`=2، `verify_provenance`=1، `yue2_export`=1، `yue2_check`=1.
- بايثون مضمن=11، خروج غير صفري: لا شيء، أوامر مكررة: لا شيء.
- مخرجات الأدوات 188,765 حرفًا؛ أكبرها seq 14 (25,252)، seq 6 (20,173)، seq 3 (15,210).
- الذروة السياقية seq 27 = 142,252 توكن؛ لا ضغط؛ جدار 293.8ث؛ أدوات 97.2ث.
- الملفات: `worksheet.json`=508,216 بايت (لم يُقرأ كاملًا)، `work.abc`=9,779، `score.abc`=2,618، sidecar=83,166، `manifest.json`=108,459.

## الاستنتاج

المسار S0–S8 وتسلسل البوابات (`verify_provenance` → `check --gate` → `yue2_export` → `yue2_check` → بوابة نهائية على `score.abc`) مطابقان للمتوقع v0.9.0، ولا فشل ولا تعديل بعد الفحص. الانحراف الوحيد الجوهري هو التكلفة (26 استدعاء، 11 تفتيش بايثون، إعادة كتابة `plan` مرة)، جميعها ضمن ما لا يُعد خروجًا جوهريًا باستثناء تجاوز ميزانية الاستدعاءات التقديرية.
