# تقرير SA1 — خريطة S0–S8 والبوابات والتكرار (جلسة v0.6.0 seule)

المصدر: `analysis/session/tool_calls.json` (جدول المكالمات كاملاً، 34 مكالمة)، `analysis/session/strip.md`، `analysis/cheap_report.md`، `analysis/outputs_check.md`، `expected_path_v0.6.0.md`. كل ادعاء يحمل seq + اقتباس/رقم ≤300 حرف. الملاحظة منفصلة عن الاستنتاج.

## 1) ملخص تنفيذي (ملاحظة)

الوكيل نفّذ المسار بالترتيب تقريبًا: scaffolding → retrieve (blueprint+motif) → ورقة خيارات واحدة `--summary` → اختيار يدوي وكتابة `choices.json` → `assemble` (فشل مرة ثم نجح بعد تعديل) → `compile` → `verify` → `check --gate` على العمل → التصدير → `yue2_check` → `check --gate` على السكور النهائي مع sidecar. البوابات كلها عملت بالترتيب الصحيح. الانحرافات: re-scaffold مزدوج، re-assemble بعد فشل، مسحان فاشلان لسكربت مرشحين يدوي، مخرجات كبيرة طُبعت (52KB و51KB)، وتحميل manifest كامل (110KB). استدعاءات الأدوات 34 فوق المدى المتوقع 12–22.

## 2) خريطة S0–S8: المتوقع مقابل الواقع

| المرحلة | المتوقع (v0.6.0) | الواقع في الجلسة (seq + أمر) | الحكم |
|---|---|---|---|
| S0 قراءة وتهيئة | قراءة المدخل + SKILL.md إن لزم، لا طباعة بنك/وثائق طويلة كاملة | seq 1: `ls`+`sed` على `ajam_f9cb7bf5.txt` (قراءة المدخل 3362 بايت); seq 2: `sed` على `مثال-كامل.md` (9,446 حرف) و`منهج-التكييف-والبنك.md` (22,918 حرف) + `--help` على 3 سكربتات; seq 3: `awk` لاستخراج `poem.txt` | مطابق (استكشاف أولي طبيعي) |
| S1 هيكل الخطة | `plan_scaffold.py` مرة واحدة → `plan.json` (الأسطر، المتر، المفتاح، BPM، `scale_map` دياتوني، `design_order`) | seq 4: `plan_scaffold.py --source poem.txt ... --bpm 92 --climax-line 32 --calm-line 44` (exit 0); **seq 5: `plan_scaffold.py` مرة ثانية على `poem_sections.txt`** → overwrote `plan.json`;seq 6: `--schema` فقط (ليس تنفيذاً) | انحراف: الخطة بُنيت مرتين (seq 4 وseq 5) خلاف "مرة واحدة" |
| S2 القوس والموتيف | `retrieve.py` للقوس والموتيف، 0–2 استدعاء، `--brief` مختصر | seq 7 (مكالمة 11): retrieve blueprint `--brief --out blueprint_brief.json` 8.1ث; seq 7 (مكالمة 12): retrieve motif `--brief --out motif_brief.json` 11.3ث | مطابق (استدعاءان، ردود مختصرة) |
| S3 ورقة الخيارات | `plan_worksheet.py` مرة واحدة غالباً، `--summary`/`--brief`، لا ورقة كاملة مطبوعة | seq 8: `plan_worksheet.py ... --summary --compact` → `worksheet.json` 415KB + `worksheet_summary.txt` **52,072 حرفًا طُبعت** (dur 75.5ث); seq 9–10: فحص الورقة ببايثون (استكشاف، لا إعادة إنشاء) | مطابق من ناحية `--summary` مرة واحدة؛ انحراف من ناحية حجم الطباعة (HP4) |
| S4 اختيار الموسيقى وكتابة الخطة | اختيار يدوي (مقتطفات أولًا)، `choices.json`، `plan_assemble.py` (1–3)، لا سكربت اختيار شامل | seq 11 وseq 13: مسحان بايثون **فاشلان** (exit 1) لمرشحات الورقة; seq 15: مسح ناجح (مخرج 51,243 حرف); seq 19–20: قراءة بطاقات بنك يدوية; seq 23: `write choices.json`; seq 24: `plan_assemble.py` exit:1 (`invalid_input`: contour السطر 10); seq 25: `edit choices.json`; seq 26: `plan_assemble.py` exit 0 → `plan_002.json` (44 سطر) | مطابق فعلياً للاختيار ثم t-assembly، مع إعادة تنفيذ assemble بعد فشل (تكرار مبرر بخطأ إدخال) |
| S5 الترجمة والتحقق | `plan_compile.py` مرة، `verify_provenance.py --brief --compact` مرة | seq 27: `plan_compile.py --plan plan_002.json --out work.abc --manifest manifest.json` (exit 0, مخرج 7 أحرف فقط إلى `/tmp/compile.out`) | مطابق |
| S6 البوابة البنيوية | `check.py work.abc --gate --compact` مرة، رمز 0 | seq 29 (مكالمة 33): `check.py work.abc --gate --compact` → `accepted`, `exit_code`:0; seq 29 (مكالمة 32): `verify_provenance.py ... --brief --compact` → `pass=true`, `verified_share=1.0`, 44/44 | مطابق (verify قبل التصدير؛ gate على العمل قبل التصدير) |
| S7 التصدير والتحقق النهائي | `yue2_export` + `yue2_check` + `check.py score.abc --gate --sidecar` | seq 30 (مكالمة 34): `yue2_export.py ... -o score.abc --sidecar score.sidecar.json` (exit 0); `yue2_check.py score.abc --compact` → `ok=true`; `check.py score.abc --gate --compact --sidecar ... --maqam "Ajam"` → مقبول 0 | مطابق (3 استدعاءات في رسالة واحدة) |
| S8 التسليم | رسالة عربية قصيرة: الملفان، رموز الخروج، المدة، التحذيرات المتبقية | seq 31: الرسالة الأخيرة (لا استدعاء أداة؛ ذروة السياق 156,846 عند seq 31 per `cheap_report.md`). نص الرسالة غير محفوظ في `messages.json` (المحتوى غير متاح في الملفات المحفوظة) | لا أدوات؛ لا يمكن تأكيد نص التسليم من الجلسة المحفوظة |

`post_join_review`: لم يُستدعى في أي مكالمة (غائب عن الجدول). المسار المتوقع يطلبه "قبل أول تصدير فقط إن عدّل الوكيل الوصلات"؛ الوكيل اختار لكل سطر ولم يعدل وصلات → الغياب متوافق مع الشرط، ولكن لا دليل على تشغيله.

## 3) عدد تنفيذ السكربتات (حقيقي مقابل schema/help)

| السكربت | مجموع الذِكر | تنفيذ CLI حقيقي | `--schema`/`--help` فقط | فشل داخلي | seq ذات الصلة |
|---|---:|---:|---:|---:|---|
| `plan_assemble.py` | 4 | 2 | 2 (seq 2 `--help`، seq 18 `--schema`) | 1 (seq 24 invalid_input) | 18, 24, 26 |
| `plan_scaffold.py` | 3 | 2 | 1 (seq 2 `--help`) | 0 | 4, 5 |
| `plan_worksheet.py` | 3 | 1 | 2 (seq 2 `--help`، seq 6 `--schema`) | 0 | 8 |
| `retrieve.py` | 3 | 2 | 1 (seq 6 `--schema`) | 0 | 7 ×2 |
| `plan_compile.py` | 2 | 1 | 1 (seq 21 `--schema`) | 0 | 27 |
| `check.py` | 2 | 2 | 0 | 0 | 29 (work), 30 (score) |
| `verify_provenance.py` | 1 | 1 | 0 | 0 | 29 |
| `yue2_export.py` | 1 | 1 | 0 | 0 | 30 |
| `yue2_check.py` | 1 | 1 | 0 | 0 | 30 |
| **مجموع** | **20** | **13** | **7** | **1** | |

استدعاءات بايثون heredoc: 14 (seqs 4,5,8,9,10,11,13,15,16,17,19,20,21,28)، منها فشلان seq 11 (`NameError`) وseq 13 (`KeyError: 45`). المجموع: 34 استدعاء أداة مقابل المدى المتوقع 12–22 (over by ~12).

## 4) ترتيب البوابات والنتيجة (من الشاشة، لم تُحفظ ملفات JSON)

1. seq 29: `verify_provenance.py --work work.abc --plan plan_002.json --brief --compact` → `pass=true`, `verified_share=1.0`, 44/44 (per `outputs_check.md`).
2. seq 29: `check.py work.abc --gate --compact` → `accepted`, `exit_code`:0, 92mazzoura.
3. seq 30: `yue2_export.py` → `score.abc` + `score.sidecar.json` (exit 0).
4. seq 30: `yue2_check.py score.abc --compact` → `ok=true`, 0 أخطاء/تحذيرات.
5. seq 30: `check.py score.abc --gate --compact --sidecar score.sidecar.json --maqam "Ajam"` → مقبول 0.

الترتيب مطابق للمسار: `verify` قبل التصدير، `check --gate` على العمل قبل التصدير، `yue2_check` ثم gate على السكور مع sidecar.

## 5) الملفات الكبيرة التي دخلت السياق / طُبعت (HP4)

| seq | الأمر/الملف | الحجم | ملاحظة |
|---|---|---|---|
| 8 | `sed -n '1,80p' worksheet_summary.txt` بعد `plan_worksheet --summary` | 52,072 حرف | ملخص الورقة طُبّع بالكامل (أكبر مخرج seq 8) |
| 15 | مسح مرشحات الورقة بايثون | 51,243 حرف | أكبر مخرج في الجلسة (per `cheap_report.md`) |
| 2 | `sed` على `منهج-التكييف-والبنك.md` + `مثال-كامل.md` | 22,918 + 9,446 | قراءات وثائق أولية |
| 6 | `sed` على `المكتبي-والاسترجاع.md` | 16,062 | قراءة توثيق الاسترجاع |
| 28 | `json.load(open('manifest.json'))` كاملاً + `sed work.abc` | manifest 110,103 بايت تُحمَّل بالكامل في الذاكرة (يُطبع الملخص فقط) + work.abc 10.4KB | تحميل كامل لملف البيان (HP4) |
| — | الذروة الكلية للسياق | 156,846 عند seq 31 (per `cheap_report.md`) | لا ضغط تلقائي |

ملاحظة: `worksheet.json` (415KB) أُنشئ لكنه لم يُطبع كاملاً؛ `score.sidecar.json` (77KB) لم يُطبع.

## 6) التكرار والفشل

- تكرار فعلي: `plan_scaffold.py` ran twice (seq 4, seq 5) على نفس الغرض؛ `plan_assemble.py` ran twice فعلياً (seq 24 فشل، seq 26 نجح بعد `edit` seq 25).
- فشلان غير صفريين: seq 11 (`NameError: name 'sy' is not defined`) وseq 13 (`KeyError: 45`) — سكربتات مسح مرشحين يدوية؛ fix في seq 15 (exit 0).
- الخروج غير الصفري ×2 فقط (per `cheap_report.md` exits `{"0":30,"1":2,"None":2}`). لا فشل بوابة.

## 7) أحكام الفرضيات المختبرة من SA1 (HP1, HP2, HP4, HP8)

| الفرض | الحكم | الدليل (seq + اقتباس/رقم ≤300 حرف) | سبب جذري |
|---|---|---|---|
| HP1 نقص تفاصيل المرشح يدفع لسكربتات/قراءة بنك وشيفرة | مدعوم | seq 11 exit 1 `NameError`; seq 13 exit 1 `KeyError: 45`; seq 15 exit 0 مخرج 51,243 حرف; seq 19–20 قراءة `cards.jsonl` يدوية; seq 22 `grep` شيفرة `plan_compile.py` | agent (سكربتات يدوية لتعويض نقص واجهة المرشح) + skill (تفاصيل المرشح غير كافية) |
| HP2 عدم استرجاع إضافي لكل سطر → مقتطفات + قطع غيار | مدعوم جزئياً | seq 7: استدعاء retrieve مرتين فقط (blueprint + motif) ولم يُستد `retrieve --type phrase` لاحقاً; seq 11/13/15 مسح مرشحات الورقة محلياً; النتيجة 34 مقتطف + 10 قطع غيار (per `outputs_check.md`) | skill/interface (لا استرجاع موجه للنواقص) |
| HP4 تسريب سياق كبير | مدعوم | seq 8 طباعة 52,072 حرف; seq 15 طباعة 51,243 حرف; seq 28 تحميل manifest 110KB بالكامل; الذروة 156,846 عند seq 31 | tool (حجم/تنسيق مخرجات الأداة: worksheet_summary وmanifest يُقرآن كاملاً) |
| HP8 تكلفة الزمن في الورقة/التحميل | مدعوم | seq 8 dur 75.5ث = 53% من زمن الأدوات (142.1ث per `cheap_report.md`); seq 7 dur 8.1+11.3 = 19.4ث استرجاع | tool (الورقة وتحميل البنك أكبر بند زمني) |

## 8) انحرافات مرشحة عن المسار المتوقع (لمعالجة SA4/final)

| id | المرحلة | المتوقع | الواقع | seq | التكلفة التقديرية | السبب |
|---|---|---|---|---|---|---|
| D1 | S1 | `plan_scaffold.py` مرة واحدة | نُفّذ مرتين (seq 4, seq 5) | 4, 5 | ~2.6ث + overwriting `plan.json` | agent/تخطيط |
| D2 | S4 | `plan_assemble.py` تنفيذ واحد ناجح | فشل seq 24 ثم نجاح seq 26 بعد `edit` | 24–26 | ~9ث + تعديل يدوي | agent (اختيار يدوي) |
| D3 | S4 | لا سكربت اختيار شامل | مسحان فاشلان seq 11/13 ثم seq 15 (51KB مخرج) | 11,13,15 | ~3.6ث + 51KB سياق | skill/agent (تفاصيل المرشح ناقصة) |
| D4 | S3/S5/S7 | لا مخرجات كبيرة كاملة | seq 8 (52KB)، seq 15 (51KB)، seq 28 manifest 110KB محمل كاملاً | 8,15,28 | ضغط سياق إلى 156,846 | tool (حجم المخرجات) |
| D5 | الإجمالي | 12–22 استدعاء | 34 استدعاء (13 حقيقي + 7 schema/help + 14 بايثون) | — | +12 عن المدى | agent/skill |

تكلفة أكبر بند: seq 8 الورقة 75.5ث (53% من زمن الأدوات). لا فشل بوابة؛ البوابات بالترتيب الصحيح.
