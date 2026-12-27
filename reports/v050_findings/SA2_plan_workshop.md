# SA2 — ورشة الخطة والسكربتات الخاصة (v0.5.0)

**المصادر:** `analysis/tool_calls.json`، `analysis/cheap_timeline.md`، ومقاطع محدودة بـ`slice.py` للرسائل 5–53. كل استنتاج أدناه يفصل «ملاحظة» (في السجل) من «استنتاج» (تفسير)، ويذكر السبب: مهارة/أداة/وكيل/منفّذ.

## 1) دور كل أمر بايثون/شل خاص كتبه الوكيل

| seq | الأمر | ملاحظة (ما فعله) | حكم |
|---|---|---|---|
| 5 | `plan_scaffold.py ... --bpm 108 ... && cp plan.json plan_001_v1.json` | scaffold فارغ 44 سطرًا + `duration_prior`: `estimate_seconds: 289.9`, `broad_range_seconds: [262.8, 328.8]` | أداة مهارة مسموحة (S1) |
| 9 | سكربت يبني `needs.json` من `plan.json` + يشغّل `plan_worksheet.py` | استخدم قواعد ثابتة في السكربت: `energy_by_sec={'intro':0.35,...}`, `role_by_sec`, `shapes={...}`, `entry='offbeat' if n%4 in (2,4) else 'onbeat'` ثم `plan_worksheet.py --input needs.json` | إعداد مدخل الورقة مسموح (S3)، لكن قيم `energy/role/shape/entry` قواعد سكربت لا اختيار بطاقات. فشل بخطأ قراءة `AttributeError: 'str' object...` (seq9، خروج 1). السبب: وكيل + عائق أداة بسيط |
| 10–11, 13–16, 20 | قراءة `worksheet_summary.json`/`worksheet_full.json` وطباعة مفاتيح/رموز/أفضل 3 مرشحين | قراءة وتلخيص فقط؛ seq20 طبع 30,771 حرفًا (كلفة سياق) | مساعد قراءة، لا يختار؛ يفسّر كلفة SA4 |
| 19 | سكربت يضيف `melisma` من قاموس `mel` اليدوي إلى `needs_melisma.json` ثم `plan_worksheet.py --lines "2,5,..."` | المواضع مختارة يدويًا في تفكير seq17 (مثل `L2 ... pos5`)؛ السكربت ينقلها فقط | مساعد ميكانيكي مسموح؛ المليسما قرار وكيل |
| 24 | سكربت كبير: قاموس `sel` حرفي 44 صفًا + `mel` + provenance + `plan` + `motif_returns`، يكتب `plan.json` و`plan_002_selected.json` ثم `plan_compile.py` | تعليق السكربت: `# explicit, hand-curated musical decisions`؛ لا حلقة اختيار/ترتيب من المرشحين: كل بطاقة/بداية/قفلة/سكتة قيمة حرفية كتبها الوكيل | القرار للوكيل؛ لكن السكربت «يبني/يكتب» كل الأسطر دفعة واحدة، وهي منطقة رمادية مع `SKILL.md` سطور 38–39 |
| 26–27, 32–35, 38–39, 44, 51–52 | قراءة `manifest.json`/`check_*`/`sidecar` وحسابات عدّ | تلخيص وتدقيق أرقام (وحدات، قفزات، توزيع pitch classes، تطابق lyrics) | مساعدات قراءة/حساب مسموحة؛ لم تختر بطاقة |
| 36 | (أ) `swaps={...19 بطاقة...}`, `p['bpm']=45`, يكتب `plan_003_rhythm_variation.json`؛ (ب) compile مؤقت ثم حلقة تحسب لكل سطر `entry_rest_16=(16-u)+(16 if n in boundary else 0)` وتضبط `join_breaths` وتستبدل `BPM 108→45`، يكتب `plan_004_bar_filled.json` | تبقي البطاقات الـ19 قيمًا حرفية من الوكيل؛ لكن **كل** سكتات الدخول الـ44 حُسبت بقاعدة سكربت | إصلاح «ميكانيكي» بادعاء الوكيل: `entries based on filling bars, not selecting cards`؛ يخالف روح الإصلاح الموضعي ويكتب الخطة كلها بسكربت (مهارة + وكيل) |
| 42 | تعديل سطر 7 و27 + `post_join_review` + provenance، يكتب `plan_005_reviewed.json` | قيم مختارة يدويًا من تشخيص `--compare` (seq42: `This is a local adjustment`) | إصلاح موضعي مسموح؛ القرار للوكيل |
| 45 | نسخ إلى `/tmp/plan_before_entry5.json` وكتابة `/tmp/plan_entry5.json` واختبار `entry=5` | تجربة مؤقتة في `/tmp` بدل نسخة مرقّمة | مخالفة إرشاد المهارة (بيانات خطة في `/tmp`)، أثرها محدود لأنها تجربة |
| 47 | تثبيت سطر 27 `entry=5`، تحديث `post_join_review`، يكتب `plan_006_final.json` | قرار محلي | مسموح؛ القرار للوكيل |

**خلاصة Q1 (استنتاج):** لا يوجد سكربت اختار بطاقة/كنتور/قفلة/بداية `start_midi` أو قفلة من درجات المرشحين آليًا؛ الاختيار البشري في تفكير seq21 وكتابته الحرفية في `sel` (seq24). الوكيل نفسه قرر في seq13: `The skill prohibits writing script to reselect/build all lines, but we as agent can review worksheet and make selections ... not fully automated.` لكن الاستخدام الحرفي للسكربت في seq24 (بناء 44 سطرًا من جدول) وseq36 (حساب سكتات الدخول الـ44 بقاعدة) يتجاوز «المساعد الحسابي» إلى كتابة الخطة كلها بسكربت؛ السبب مشترك: **مهارة** (قاعدة 38–39 غير محددة بدقة لتحرير الخطة المبرمج) + **وكيل** (اختار السرعة/الكتابة الدفعية).

## 2) لماذا تغيّرت نسخ الخطة

| النسخة | seq | التغيير (ملاحظة) | سبب الوكيل بالحرف/المعنى | السبب الجذري |
|---|---|---|---|---|
| `plan_001_v1` | 5 | scaffold فقط: 44 سطرًا، D، 4/4، BPM 108 | `bpm choose 108? Epic and heroic` | وكيل (قرار موسيقي/تقدير خام) |
| `plan_002_selected` | 24 | تعبئة كل البطاقات/`start_midi`/القفلات/المليسما/`entry_rest_16` + provenance/`plan`/`motif_returns`؛ BPM بقي 108 | `# explicit, hand-curated musical decisions`؛ seq24 يختار القيم من مرشحي الورقة | وكيل (قرارات يدوية) |
| `plan_003_rhythm_variation` | 36 (الجزء أ) | تبديل 19 بطاقة إيقاع + `p['bpm']=45` | بعد تحذير المدة/الحشو: fill bars، وتقليل `downbeat_line_share`؛ الوكيل: `BPM45 slow but less than 40` و`mechanical` | مهارة/أداة (تحذير `duration_far_from_prior` و`trailing_padding_high` و`line_starts_downbeat_share`) + وكيل |
| `plan_004_bar_filled` | 36 (الجزء ب) | إعادة حساب `entry_rest_16` لكل الأسطر من `units` + سكتات مازورة كاملة عند 6 حدود + تحديث `join_breaths` | `entries based on filling bars, not selecting cards`؛ الهدف إزالة الحشو=0 وخفض السكتات؛ الناتج `trailing_padding_share: 0.0`, `nominal_duration_s`: 272.0 في seq36 | وكيل (قاعدة حسابية في سكربت)؛ لم يُستخدم `--bpm-table` |
| `plan_005_reviewed` | 42 | سطر 7 `start_midi 65→69`؛ سطر 27 `entry_rest_16 0→8`؛ إضافة `post_join_review` (سطران) وتحديث provenance | سبب الوكيل المسجل: سطر 7 `إزالة قفزة -8 عبر الوصل من السطر 6`؛ سطر 27 `فك ثلاث بدايات متجاورة ... ونَفَس درامي قبل «هم ينذرون دمي»`؛ وفي التفكير: `This is a local adjustment` | وكيل استجابةً لتشخيص `check --compare` (أداة) |
| `plan_006_final` | 47 | سطر 27 `entry_rest_16 8→5`؛ تحديث سبب `post_join_review` بإضافة `ربطة تعبر المازورة داخل المليسما` | seq44: `This is not just zeroing; barline ties add rhythmic fluidity/syncopation`؛ seq47: `Now zero warnings` | وكيل استجابةً لتحذير `no_barline_ties` (أداة/مهارة «التحذيرات ليست هدف صفر») |

**ملاحظة ترتيب:** `plan_003` و`plan_004` كُتبتا في استدعاء shell واحد (seq36) بينهما compile مؤقت؛ أي أن «تغيير 19 بطاقة + BPM» ثم «ملء المازورات» قرار واحد عمليًا وليس جولتين مستقلتين. **استنتاج:** مسار v0.5.0 المتوقع كان إصلاحًا موضعيًا واحدًا بعد `duration_far_from_prior`/`trailing_padding_high`، أما هنا فأعاد الوكيل كتابة 19 بطاقة وكل سكتات الدخول (seq36)، ثم أجرى إصلاحين لاحقين لتصفير تحذيرات الفحص (seq42/47). السبب: **مهارة** (تحذيرات إرشادية كثيرة + أداة لا تقدّم جدول BPM دائمًا) + **وكيل** (ميل للتصفير وإعادة البناء الدفعي).

## 3) H3 — BPM 108 ثم 45

- **ملاحظة:** BPM 108 اختير في seq5 قبل أي تشغيل compile: `bpm choose 108? Epic and heroic` وبسبب تقدير خام `44 lines * 2 bars ... at 108 ~195 sec ~3.3 min. plausible`. لم يستند إلى `duration_prior` الذي ظهر بعد ذلك في مخرجات seq5 (`estimate_seconds: 289.9`).
- **ملاحظة:** في seq7 أدرك الفرق: `Our 44 lines ... at 108 = 138 sec, far from prior`، وفي seq21 (قبل أول compile) فكّر: `Hmm maybe BPM should be 45? At BPM 48, 858 units -> 268 sec, inside prior! But BPM 48 for epic classical metal feels slow.` وقال أيضًا `We can use bpm-table to see duration vs BPM`.
- **ملاحظة:** أول compile فعلي في seq24 (BPM 108) أعطى `nominal_duration_s: 151.11` وتحذير `duration_far_from_prior` (المدى 262.8–328.8، ويقترح BPM 49.6–62.1) وتحذير `trailing_padding_high` 0.2895. بعدها في seq26 لاحظ `nominal 151s at 108`. في seq31 تردد: `Could leave and mention reason ... prior overestimates`، ثم قرر لاحقًا (seq34) `adjust BPM to match duration prior`.
- **ملاحظة:** BPM 45 لم يُكتب في الخطة إلا في seq36، بعد القياس والتحذير، وبعد إضافة 6 سكتات مازورة كاملة: `That's 6*16=96 units, total 800 units=200 beats; at BPM45=266.7s inside prior. BPM45 slow but less than 40`. النتيجة في seq36: `bpm: 45.0`, `nominal_duration_s: 272.0`, تحذيرات manifest فارغة (`warnings []` seq42/47). المدة النهائية seq53: `277.33s = 4:37 at BPM 45`.
- **ملاحظة:** لا يوجد أي استدعاء لـ`--bpm-table` بين 47 استدعاء (فحص `tool_calls.json`: صفر مطابقة)؛ حسب الوكيل بنفسه يدويًا/بسكربت.

**حكم H3 (جزئي–مؤكد):** التحذير ظهر فعلًا عند 108 (seq24) وأثر في القرار؛ لكن 45 طُرحت فكريًا قبل أي تحذير/قياس من `duration_prior` (seq21)، وثُبّتت فقط بعد القياس/التحذير (seq36) لحساب المدة داخل المدى مع سكتات الحدود. السبب ليس موسيقيًا خالصًا (108 اختير للموسيقى، و45 اختير لحساب المدة؛ اعترض الوكيل أن الأبطأ 40 «too slow»). لم يستخدم `--bpm-table`. **السبب الجذري:** مهارة (تحذير استشاري + إرشاد `--bpm-table`) + وكيل (قرار حسابي يدوي بدل الأداة). الثقة: عالية.

## 4) H4 — التنويع والموتيف والمقتطفات

- **ملاحظة (قواعد):** `SKILL.md` يطلب التنويع: `لا تختر الأسهل المتكرر` (سطر 93)، ويمرّر `used`/`avoid_templates` للاسترجاع (سطر 129). **لكن** استدعاءات retrieve في seq7 سجّلت `used_count: 0`، و`needs.json` في seq9 لا يحمل `used`، ولا يوجد أي أمر فيه `--used`/`avoid_templates` (فحص `tool_calls.json`).
- **ملاحظة (تجنّب يدوي):** الوكيل تجنّب التكرار بنفسه: seq21 `used L11 same card, avoid? Could use rt:01245`، `same as L12; avoid repeat`، `same as L36? Avoid repeat`؛ seq24 راجع التكرار: `same as L16; maybe use rt:01398 ... to avoid duplicate` (وغيّر L31 إلى `rt:01386` وL39 إلى `rt:01398`). seq24 برّر استثناءً: `33 rt:01711 (same as L1, different section okay...)`.
- **ملاحظة (العتبات):** تحذيرات `check.py` في seq33/39 كانت `line_starts_downbeat_share 0.432`, `leap_gt4_high`, `trailing_padding_high`، ثم `line_starts_downbeat_run` و`no_barline_ties`؛ لم يظهر تحذير تكرار قالب/قفلة/موتيف. التبديلات الـ19 في seq36 سببها المباشر `downbeat`/ملء المازورات والمدة (`we can choose cards to vary`, `line_starts_downbeat_share...`) مع مراعاة التكرار (`duplicate with L4 ... maybe not ideal`).
- **ملاحظة (الموتيف):** الوكيل خطط لعودته منذ seq8: `motif card mt:01270, returns lines? Maybe ... line 29 ... line 41`. في seq21 كتب: `line 29 ... use ct:ref_040:L20 start 70` وبرّر التنويع: `لا تعده حرفيًا بنفس المدد — rhythm differs (line5 rt:00922, line29 rt:01259). Higher register.` في seq24: الأسطر 5 و29 و41 استخدمت نفس بطاقة الكنتور `ct:ref_040:L20` ببدايات 64 و70 و59، مع إيقاعات وقفلات مختلفة (`cd:00010` / `yt_cd:00013` / `yt_cd:00092`)، وسُجّل `motif_returns` (seq24). **استنتاج:** عاد الموتيف موسيقيًا على مستوى الخطة (نفس تسلسل الخطوات [5,2,1] ظاهر في `ct:ref_040:L20`) لا توثيقًا فقط؛ واختير التنويع في المدة/القفلة/الطبقة عمدًا التزامًا بقاعدة المهارة «لا موتيف يعود كما هو».
- **ملاحظة (phrase):** لا يعطي أي أمر `phrase` في `tool_calls.json` (سوى نصوص provenance في seq24/42 فيها `no phrase-bank excerpts used`)؛ لا تفكير يبحث أو يرفض مقتطفات phrase (seq53 يذكر فقط `no phrase excerpts`). **استنتاج:** لم تُجرَّب مقتطفات phrase أصلًا؛ الوكيل التزم ببطاقات البنك الكاملة (43/44 و`partial_bank_lines:1` حسب seq24) وسجّل عدم استخدامها كحقيقة في provenance بلا نقاش سبب.

**حكم H4 (جزئي–مؤكد):** التجنّب جاء من قواعد التنويع في **المهارة** ومن مراجعة **الوكيل** اليدوية، لا من `used`/`avoid_templates` ولا من عتبات تكرار في الفاحص. الموتيف أُعيد عمدًا بشكل متنوّع (نفس الكنتور، سجل/إيقاع/قفلة مختلفة). المقتطفات لم تُستعمل ولم تُناقش. الثقة: عالية.

## 5) H9 — الإجراء مقابل الحكم

- **ملاحظة (من اختار):** `start_midi`: كل الـ44 قيمة يدوية في `sel` (seq24) ومكتوبة بعد تفكير seq21 (`set start_midi so line pitch averages in reasonable range ...`). المليسما: مواضع مختارة يدويًا في seq17 ثم قائمة `mel` (seq17/19/24)؛ السكربت ينقلها فقط. القفلات: بطاقات `cadence` + `override_last_midi` قيمة يدوية لكل سطر في `sel` (seq24)؛ 4 أسطر بلا قفلة (`None`) وقرار الـ override يدوي (seq21: `cadence override ... vary final pitches`).
- **ملاحظة (ما جاء من قاعدة/سكربت):** (أ) `needs.json` seq9: `role/energy/shape/entry` قواعد ثابتة في سكربت (تغذّي الورقة فقط، لا تختار البطاقة)؛ (ب) `plan_004` seq36: كل `entry_rest_16` الـ44 = `(16-u)+(16 if boundary)` من manifest مؤقت + حدود `{5,9,19,29,33,43}` مختارة بالاسم من الوكيل؛ (ج) `join_breaths` وprovenance استبدلا نصيًا في seq36؛ (د) كتابة الخطة/النسخ عبر `json.dump` في سكربتات seq24/36/42/47 بدل `--out` الذرّي.
- **ملاحظة (مراجعة الحدود):** seq13 يُظهر أن الوكيل قرأ التحذير: `The skill prohibits writing script to reselect/build all lines, but we as agent can review worksheet and make selections ... We must deliberately choose ... not fully automated.` ومع ذلك استخدم seq24 سكربتًا لكتابة الخطة كلها من جدول حرفي، وseq36 سكربتًا أعاد كتابة كل الأسطر بحساب سكتات الدخول. **استنتاج:** لا يوجد «اختيار آلي» للبطاقات/القفلات/المليسما (`اختيار الوكيل 100%`)، لكن **حجمًا كبيرًا من الحقول الميكانيكية** (سكتات الدخول لكل الأسطر، بيانات الورقة، كتابة النسخ) جاء من قواعد سكربت، والسكربتات خالفت حرفيًا/روحيًا قاعدة المهارة `لا تكتب سكربتًا يعيد اختيار/بناء كل الأسطر`. السبب: **مهارة** (حدود «المساعدات المسموحة» عدّدت أدوات ولم تحسم تحرير JSON البرمجي) + **وكيل** (كتب سكربتات دفعية بدل تعديلات جزئية).

**حكم H9 (جزئي–مؤكد):** جزء من الخطة (سكتات الدخول الـ44، بيانات `needs`، الكتابة الدفعية) جاء من قاعدة/سكربت؛ أما القرارات الموسيقية الأساسية (`start_midi`، المليسما، القفلات، بطاقات الإيقاع/الكنتور) فمن وكيل بشري وليست اختيارًا آليًا. لا يوجد سكربت ولّد الخطة/المليسما آليًا من مرشحين. الثقة: عالية.

## 6) ملخص الأحكام

| الفرضية | الحكم | الدليل المختصر |
|---|---|---|
| H3 | **جزئي–مؤكد** | 108 موسيقي seq5؛ تحذير `duration_far_from_prior` seq24 (151.11s)؛ 45 مُقترح فكريًا seq21 قبل التحذير وثُبّت seq36 بعد القياس لحساب المدة؛ لا `--bpm-table` |
| H4 | **جزئي–مؤكد** | تنويع يدوي من قاعدة المهارة (seq13/21/24)، بلا `used`/`avoid_templates` ولا عتبات تكرار؛ الموتيف أُعيد بنفس الكنتور `ct:ref_040:L20` بطبقة/إيقاع/قفلة مختلفة (seq21/24)؛ phrase لم تُجرَّب (لا أمر/تفكير) |
| H9 | **جزئي–مؤكد** | الاختيار الموسيقي (بطاقات/`start_midi`/مليسما/قفلات) يدوي حرفي (seq17/21/24)؛ لكن سكتات الدخول الـ44 حُسبت بقاعدة سكربت (seq36) والخطة كُتبت بسكربتات دفعية (seq24/36/42/47) رغم تحذير المهارة (seq13) |

**ما لا تحكمه الجلسة:** الجودة السمعية أو دقة نسبة الموتيف في الصوت النهائي؛ الحكم أعلاه على النية والخطة والسجل فقط.
