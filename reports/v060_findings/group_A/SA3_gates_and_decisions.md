# SA3 — البوابات والفحص وقرارات المدة والنسخ والتسليم

**النطاق:** جلسة v0.6.0 وحدها (`session_v060.json`) مع `outputs_check.md` للتحقق من النتائج. لا قراءة للجلسة الخام كاملة؛ المقتطفات من `slice.py` ومن البحث المحدود في نص الرسائل. كل ادعاء يحمل seq واقتباسًا/رقمًا قصيرًا.

## 1) سجل تشغيلات البوابات والأدوات

**ملاحظة (وقائع من الأوامر والمخارج):**

| seq | الأمر | الخروج | ما قرأه الوكيل | النتيجة |
|---|---:|---:|---|---|
| 45 | `plan_compile.py ... --compact > compile_summary.json` ثم قراءة الملف كـJSON | shell=1؛ CLI=`EXIT:2` | `unrecognized arguments: --compact` ثم JSONDecodeError | **فشل**: العلم غير مدعوم؛ `compile_summary.json` بقي 0 بايت (seq48: `0 compile_summary.json`). |
| 46 | `plan_compile.py --plan plan_002.json --out work.abc --manifest manifest.json > compile_summary.json` ثم قراءة الملف كـJSON | shell=1؛ CLI=`EXIT:0` | `EXIT:0` ثم JSONDecodeError | **الترجمة نجحت فعلًا** (`work.abc` 11121B، `manifest.json` 108196B في seq48)، لكن غلاف الوكيل فشل لأن stdout فارغ. |
| 48 | `head -c 1500 compile_summary.json; wc -c ...; ls -la ...` | 0 | 0 بايت؛ وجود `work.abc` و`manifest.json` | تشخيص؛ لا إعادة ترجمة. |
| 49 | Python يفتح `manifest.json` ويطبع `summary`/`warnings` فقط | 0 | 587 حرفًا فقط (لم يطبع 108KB): `full_bank_lines:44`, `free_lines:0`, `bpm:80.0`, `nominal_duration_s:270.0`, `rest_share_estimate:0.261`, `trailing_padding_share` (seq55=0.1069), `warnings []` | قراءة موفرة للسياق. |
| 50 | `verify_provenance.py --work work.abc --plan plan_002.json --brief --compact` | 0 (`VERIFY_EXIT:0`) | 306 حرفًا: `pass:true`, `verified_lines:44/44`, `verified_share:1.0`, `issues:[]`, `manual_provenance_unverified:true`, `fit_cycle_counts` كله 0، `warnings:[]` | ناجح؛ مرة واحدة. |
| 51 | `check.py work.abc --gate --compact` | 0 (`CHECK_EXIT:0`) | 272 حرفًا: `status:"accepted"`, `blocking_errors:0`, `n_bars:90`, `duration_s:270.0` | ناجح؛ مرة واحدة. |
| 52 | `yue2_export.py work.abc -o score.abc --sidecar score.sidecar.json` | 0 (`EXPORT_EXIT:0`) | 172 حرفًا: `work.abc -> score.abc (+ score.sidecar.json)`؛ الأحجام 2413B و80316B | ناجح؛ مرة واحدة. |
| 53 | `yue2_check.py score.abc --compact` | 0 (`YUE2_EXIT:0`) | 890 حرفًا للمجموع: `ok:true`, `errors:[]`, `warnings:[]`, `bpm:80`, `nominal_duration_seconds:273.0`, Vocal 520/91، Ins 0/91، `K:D`، 24 `section_labels` | ناجح؛ مرة واحدة. |
| 53 | `check.py score.abc --gate --compact --sidecar score.sidecar.json` | 0 (`SCORE_CHECK_EXIT:0`) | `accepted`, `blocking_errors:0`, `n_bars:91`, `duration_s:273.0` | ناجح؛ مرة واحدة. |

**ملاحظات ترتيب وحدود:**
- الترتيب مطابق للمسار: compile (seq46) → verify (seq50) → check work (seq51) → export (seq52) → yue2_check + check score (seq53). لا `plan_compile` ثانٍ بعد النجاح ولا إعادة فحص بلا تغيير.
- `post_join_review` فارغ في `choices.json` و`plan_002.json` (seq44/المخرجات). لا دليل على تعديل وصلات بعد مراجعة موسيقية؛ `join_breaths` وصفية فقط (seq44: `line 3 enters after an 8-unit rest...`). متوافق مع نص v0.6.0: يسجَّل قبل أول تصدير فقط إن عُدّلت وصلات بسبب ملاحظة.
- لم يُشغَّل في حلقة الوكيل: `review.py`، `--review`، `--by-line`، `--compare`، `copy_guard`، `--copy-guard`، `--ledger` (عدد الأوامر المطابقة = 0 لكل منها). يوافق فصل المراجعة بعد الكتابة في v0.6.0.
- seq47 ضغط تلقائي (harness) عند 169,935 توكنًا بين فشل seq46 وقراءة seq49؛ لم يفقد متطلبات البوابات (نُفذت كلها بعده بنجاح).

## 2) HP6 — فشل `plan_compile` وغياب الملخص المقروء

**وقائع:**
- seq45: `plan_compile.py: error: unrecognized arguments: --compact` مع `EXIT:2`؛ seq46: `EXIT:0` لكن `compile_summary.json` 0 بايت لأن المترجم لا يطبع ملخصًا إلى stdout (الملخص داخل `manifest.json`).
- السبب ليس توثيق المهارة: `SKILL.md` سطر 26/68 يعرض `plan_compile.py --plan plan.json --out work.abc --manifest manifest.json` بلا `--compact`، ولا يوجد في `docs/` مثال `plan_compile --compact`.
- الأدوات الأخرى (`plan_assemble`, `verify_provenance`, `plan_worksheet`, `check`, `yue2_check`) تقبل `--compact`؛ الوكيل افترضها هنا بلا فحص `--schema`/`--help` (لم يشغّل `plan_compile --schema`).

**استنتاج:** HP6 **مؤيدة** مع سببين: `agent` (افتراض علم غير موجود وقراءة stdout كـJSON) و`tool` (عدم دعم `--compact` وعدم إخراج ملخص مختصر/إرشاد لمكان الملخص؛ تفاوت واجهات السكربتات). **الجولات القابلة للتوفير:** seq45 كاملة (فشل علم)، وseq48 (فحص ملف 0 بايت)، وجزء من seq49 لو طُبع ملخص مختصر أو أُرشد إلى `manifest.json → summary`. الجولة الإلزامية الوحيدة كانت seq46.

## 3) HP5 — المدة وBPM والسكتات

**وقائع المدة/الـBPM:**
- seq4 (ناتج `plan_scaffold`): `estimate_seconds:289.9`, `usual_range_seconds:[274.6,307.1]`, `broad_range_seconds:[262.8,328.8]`, وتوزيع BPM المرجعي `median:80.0`.
- seq5 (تفكير مبكر): «Duration prior ~4:50 at reference median. At 96 BPM, if ~2 bars/line ... 220s=3:40, less than prior. If 3 bars per line average, ~5:30. We can decide later.»
- seq38 (قرار BPM 80): «At 80 BPM => 264s=4:24, within broad range 4:23-5:29. Choose BPM 80. ... BPM 80 is median prior.» (تقدير 88 مازورة قبل التعديلات النهائية).
- seq44 (الاختيار النهائي): `bpm: 80` مع سبب موسيقي معلن في `provenance`: «BPM 96→80 for a heavier symphonic-metal/tarab pulse».
- seq45 (تفكير): «90 bars*4*60/80 = 270s = 4:30. ... Great within prior.» النهائي: 270.0s ترجمة، 273.0s تصدير (seq51/53).
- **هل ظهر تحذير قبل القرار؟** لا. لم يُشغَّل `--review`، ولم يجرِ `plan_compile` قبل seq45 (بعد قرار seq38)، ولا تحذير في مخرجات seq4/seq38. لم يُستعمل `--bpm-table` إطلاقًا (0 أوامر)؛ حسب الوكيل المدة ذهنيًا.
- **استنتاج:** BPM 80 قرار تخطيط مبكر مزج بين سبب موسيقي معلن ومطابقة النطاق/الوسيط الاسترشادي لـ`duration_prior`. لا دليل على مطاردة تحذير فعلي (لا تحذير ظهر)؛ لكنه استعمل قيمة استرشادية كمعيار اختيار رغم أن النص يقول «توصية لا بوابة». السبب الجذري: `agent` (مع توتر في `skill`: تقديم النطاق/الوسيط في ناتج scaffold يوحي بهدف). ليس انحرافًا عن v0.6.0 لأن BPM ليس خروجًا في المسار المتوقع.

**وقائع السكتات/الحشو:**
- seq37: «Entry rests. ... Use rests for breath/phrasing» ثم أمثلة موضعية («3: 8? verse1 after intro; ... Good for section transition»).
- seq38 فكّر تقريبًا: «Rest share ... might be ~45-55% ... might exceed 50% rest_share warning ... Let's sum exactly after compile»؛ الحساب الفعلي أعطى 92 مازورة و`rest share 0.267`.
- seq39: «Rest share 26.7%, good» ثم قائمة `entry_rest_16` النهائية؛ seq44 عدّل بطاقات/أسطر (90 مازورة)؛ النهائي: `rest_share_estimate:0.261`، `entry_rest_16` في 44 سطرًا مجموعه 224، `trailing_padding_share:0.1069`، ولا تحذير مدة/حشو في مراجعة المخرجات.
- **استنتاج:** السكتات قرار موسيقي (نَفَس/انتقالات/خاتمة منخفضة) مع فحص ذاتي لاحق للنطاق، وليست مطاردة تحذير (لم يظهر تحذير؛ الحشو 10.69% تحت عتبة 15%). السبب الجذري: لا انحراف؛ `agent` التزم إرشاد «اختر السكتات للموسيقى».

## 4) HP3 — النسخ والتشابه و`full_bank`

**وقائع:**
- لا ذكر في تفكير/نص الوكيل لـ`copy_guard` أو «نسخ/تشابه/plagiarism» أو خطر التشابه؛ كلمة "similar" ظهرت فقط بمعنى الشكل الملحن (seq14 «chorus2 similar»؛ seq25 «lines similarly»).
- seq25: «All phrase, no free composition, great» — رضا عن تغطية المقتطفات، بلا ذكر `full_bank` كهدف (البحث في تفكير/نص الوكيل عن `full_bank` = لا نتيجة؛ ظهر فقط في جدول التسليم seq56).
- المخرجات: 44/44 `phrase`، 20 بطاقة فريدة؛ `review.py` بعد الكتابة (غير مشغّل في الحلقة) رفع `copy_guard` 14/44 سطرًا تشبه مراجع، وتحذير `melisma_end_dominant` 68.2%.
- نص v0.6.0 يفصل الفحص: «النسخ والتشابه ... يُفحصان بعد الكتابة عبر review.py/حارس النسخ ... لا بحراسة يدك أثناء العمل» (`SKILL.md` سطر 96)، و`full_bank` «وسم أصل لا هدف» (سطر 25). `copy_guard`/`review.py` لم يُشغّلا (0).

**استنتاج:** HP3 **مؤيدة كملاحظة** (لا وعي بالنسخ، ولا استهداف صريح لـ`full_bank`)، لكنها **ليست خرقًا لمسار v0.6.0**: الوكيل التزم الفصل المعلن (الفحص لخط الإنتاج بعد الكتابة). السبب الجذري لظهور 14 سطرًا شبه نسخ: `skill` (اختيار `phrase` كامل دون فحص تشابه داخل الحلقة + الفحص مؤجل بعد الكتابة) وليس إهمال بوابة من الوكيل. لا حكم جمالي.

## 5) مطابقة التسليم (seq56) بالأدلة

| ادعاء التسليم | الدليل | الحكم |
|---|---|---|
| «All gates passed» | verify pass=true (seq50)، check work/score accepted (seq51/53)، yue2 ok=true (seq53) | مطابق |
| جدول رموز الخروج كلها 0 | seq50–53 مخارج 0؛ لكن seq45 CLI=2 وseq46 shell=1 وفشلا قبل النجاح | مطابق للجولة النهائية؛ **حذف ضمني لمحاولتي الفشل** وملف 0 بايت (لا تضليل في نتيجة البوابة) |
| `plan_compile.py` 44 full-bank، 0 free، 0 warnings | manifest `full_bank_lines:44`, `free_lines:0`, `warnings:[]` (seq49) | مطابق (تحذير `melisma_end_dominant` من مراجعة ما بعد الكتابة لم تظهر للوكيل أصلًا) |
| المدة 270s ترجمة و273s تصدير | seq51 270.0؛ seq53 273.0 و`duration_quarters 364` | مطابق |
| 24 مقطعًا معنونًا | `section_labels` 24 عنصرًا (seq53) | مطابق |
| تغطية 100% مقتطفات/إيقاع/نغمة/نوتة | manifest: `phrase_line_share/bank_*_share = 1.0` | مطابق |
| الموتيف/الذروة/الهدوء/الخاتمة | seq44 choices: e35 للأسطر 5–8، e65 للأسطر 29–32؛ ذروة 28 `ref_006:e53`؛ هدوء 42 `ref_041:e08`؛ خاتمة 43–44 `ref_043:e39` | مطابق |
| `manual_provenance_unverified: true` | seq50 true | العلم مطابق؛ **تفسير السبب غير دقيق**: قال «because phrase choices and melisma positions were manually selected»، والنص يقول إنه يعني نص الأصل اليدوي في رأس الخطة غير مفحوص آليًا لا عدم مطابقة الأسطر |
| «0 warnings» | manifest `warnings:[]` افتراضيًا؛ لكن `review.py` رفع تحذيرًا واحدًا بعد الكتابة | صحيح لـplan_compile الافتراضي؛ لم يذكر «التحذيرات المتبقية» كما في صياغة المسار المتوقع S8 (غير معروف للوكيل ضمن الحلقة) |
| لا ادعاء جمال/جودة غير مسند | لا توجد عبارة «ممتاز/جميل» | سليم |

## 6) خلاصة الأحكام والأسباب الجذرية

| البند | الحكم | seq/دليل قصير | السبب الجذري |
|---|---|---|---|
| ترتيب البوابات والتزام `--gate` بلا مطاردة | سليم | seq50–53 مخارج 0؛ لا `--review/--compare/--by-line` | `agent` (التزام) / `skill` |
| HP6 فشل `--compact` وقراءة stdout | مؤيدة | seq45 `unrecognized arguments: --compact`؛ seq46 `EXIT:0` ثم JSONDecodeError؛ seq48 «0 compile_summary.json» | `agent` + `tool` (لا `skill`) |
| HP5 BPM 96→80 | مؤيدة جزئيًا | seq38 «within broad range ... Choose BPM 80»؛ seq44 سبب موسيقي معلن؛ لا تحذير سابق ولا `--bpm-table` | `agent` مع توتر `skill` (قيمة استرشادية بارزة) |
| HP5 السكتات/الحشو | غير مؤيدة كمطاردة | seq37 «Use rests for breath/phrasing»؛ seq39 «Rest share 26.7%, good»؛ نهائي 26.1% وحشو 10.69% | قرار موسيقي؛ لا انحراف |
| HP3 غياب وعي النسخ | مؤيدة كملاحظة، ليست خرقًا | seq25 «All phrase, no free composition, great»؛ لا ذكر نسخ؛ 14/44 في `copy_guard` بعديًا | `skill` (فحص بعد الكتابة) |
| التسليم | مطابق للأرقام؛ ملاحظتان لفظيتان | seq56 مقابل seq49–53 | `agent` (سبب العلم، حذف المحاولات الفاشلة) |
| `post_join_review` | فارغ بلا دليل تعديل وصلات | seq44/plan_002 `[]` | لا انحراف |
