# SA3 — البوابات والفحص والقرارات الموسيقية (جلسة lahn v0.5.0)

**النطاق:** 47 استدعاء shell ورسائل البوابات/القرار (seq 1–53)، بمقاطع محدودة من `slice.py` وقراءة موجّهة للحقول المطلوبة. لا حكم على جمال اللحن ولا على النية غير المذكورة. الرموز: **ملاحظة** = ما ظهر في السجل؛ **استنتاج** = تفسير؛ **السبب** = مهارة/أداة/وكيل/منفذ.

## 1) جدول البوابات والفحص (ملاحظة)

| seq | الأمر/المخرج | النتيجة كما ظهرت | الإصلاح/الخطوة التالية |
|---:|---|---|---|
| 24 | `plan_compile` (BPM 108) | `compile_exit=0`؛ `nominal_duration_s: 151.11`، `rest_share_estimate: 0.3624`، `trailing_padding_share: 0.2895`؛ تحذيران في البيان: `duration_far_from_prior` (151.11 خارج 262.8–328.8، مقترح BPM 49.6–62.1) و`trailing_padding_high` | seq26 يحلل الحشو/السكتات؛ لا تغيير BPM فورًا |
| 31 | `verify_provenance` + `check.py --by-line --maqam Ajam` | `verify_exit=0`، `verified_share=1.0`، `manual_provenance_unverified=true`؛ تحذيرا المدة/الحشو ظهرا في مخرج verify؛ check: `accepted`, `advisory_warnings: 3` (`line_starts_downbeat_share` 0.4318، `leap_gt4_high` 0.1014، `trailing_padding_high` 0.289) | seq32–35 تقرأ التحذيرات/المقاييس/الحشو |
| 36 | تعديل خطة + `plan_compile` | أعاد 19 بطاقة إيقاع، ضبط `entry_rest_16` لكل الأسطر، وBPM 45؛ `compile_exit=0`، `nominal_duration_s: 266.67`، `rest_share_estimate: 0.183`، `trailing_padding_share: 0.0` | `plan_003_rhythm_variation` ثم `plan_004_bar_filled` |
| 37 | `verify` + `check.py --by-line --compare` | `verify_exit=0`، `warnings: []`؛ check `accepted`, 3 تحذيرات: `line_starts_downbeat_run` (الأسطر 25–27)، `leap_gt4_high` 0.101، `no_barline_ties` 0؛ المقاييس: `downbeat_line_starts: 0.2273`، `rest_share: 0.183`، `duration_s: 266.67`، `n_bars: 50` | seq38–39 يقرآن `comparison` والتحذيرات |
| 42 | تعديل سطر 7 (`start_midi` 65→69) وسطر 27 (`entry_rest_16` 0→8) + compile/verify/check `--compare` | `compile_exit=0`، `manifest warnings []`؛ check `accepted`, تحذير واحد `no_barline_ties`؛ `downbeat_line_starts: 0.2045`، `leap_gt4_share: 0.0991`، `trailing_padding_share: 0.0098`، `rest_share: 0.199`، `duration_s: 272.0`، `n_bars: 51` | `plan_005_reviewed`؛ يقرأ peak/highest/range |
| 45 | تجربة `/tmp/plan_entry5.json` (سطر 27 `entry_rest_16` 8→5) | `accepted`، `advisory_warnings: 0`، `barline_tie_count: 1`، `duration_s: 272.0`، `trailing_padding_share: 0.0135` | لا يعدّل الخطة بعد |
| 47 | تطبيق سطر 27=5 + compile/verify/check `--by-line --compare` | `compile_exit=0`، `verify_exit=0`، `check_work_exit=0`، `manifest warnings []`، `warnings []`، `مقبول بنيويًا — بلا تحذيرات` | `plan_006_final`؛ يجهز التصدير |
| 49 | `yue2_export` + `yue2_check` + `check.py score.abc --compare` | `export_exit=0`، `yue2_check_exit=0` (`ok:true`, `errors:[]`, `warnings:[]`)، `final_check_exit=0`، `advisory_warnings: 0`، `duration_s: 277.33`، `n_bars: 52`، maqam `n_outside: 126` (`0.2897`) | التسليم seq53 |
| 50–52 | فحص `score.abc`/sidecar | `score.sidecar.json` 70K، 44 سطرًا؛ `manual? None` (ليس في الـsidecar)؛ `sidecar lyrics match plan: False` لأن الحقول ليست `lyrics` كما يتوقع السكربت ثم يطبع seq52 بنية `tokens` | لا تغيير |

**ملاحظة إضافية:** `seq9` هو الاستدعاء الوحيد ذو `exit 1` (خطأ بايثون في سكربت خاص ببناء `needs.json`)؛ لا علاقة له ببوابات المخرجات. **استنتاج:** لا عائق أداة في البوابات نفسها؛ كل رموز الخروج المذكورة 0.

## 2) H3 — أول BPM والمدة والتحذير

**ملاحظة (أول BPM):** seq5 scaffold بالأمر `--bpm 108`؛ تفكيره: "BPM maybe 104 or 108? ... choose 108? Epic and heroic." و"Duration prior based 44 lines likely several minutes." ثم seq7 يحسب: "At BPM 108 total beats = 522 -> ~130 bars... At BPM 76 6:50. Hmm duration prior derived from chars and reference 177, not BPM."

**ملاحظة (قبل التحذير):** seq21 (قبل أول ترجمة في seq24) يتوقع التحذير ويذكر 45/48: "We would be ~2 minutes, far outside prior (warning duration_far_from_prior). Skill says tutorial warning is advisory..." و"Hmm maybe BPM should be 45? At BPM 48, 858 units -> 268 sec, inside prior! But BPM 48 for epic classical metal feels slow." وذكر `--bpm-table` مرة واحدة كفكرة: "We can use bpm-table to see duration vs BPM."

**ملاحظة (أول تحذير فعلي وماذا قال بعده):** أول ظهور فعلي في مخرج seq24: `"code": "duration_far_from_prior"`, `"value": 151.11`, `"threshold": [262.8, 328.8]`, `"suggested_bpm_range": [49.6, 62.1]`. رد الوكيل التالي seq26 يبدأ: "Compile succeeded... nominal 151s at 108. Rest share estimate 0.36 very high?... trailing_padding 630 ticks..." ثم ينشغل بالحشو/السكتات، ولم يقل صراحة إنه سيخفض BPM لهذا التحذير في seq26. لاحقًا seq31 يعيد الربط: "This is tension: prior wants longer duration, padding adds dead silence... Wait total 272 beats at BPM60=272s (4:32) inside broad! Ah yes at 108 272 beats =151s; at 60 =272s=4:32... So BPM 60 fixes duration prior without touching padding." ثم seq34: "adjust BPM to match duration prior." ثم seq36 يختار 45 مع نَفَس: "BPM45 with 6 full-bar breaths. Duration within prior, padding zero" وينفذ `p['bpm']=45`.

**ملاحظة (هل استعمل `--bpm-table` أو معادلة؟):** لا يوجد `--bpm-table` في أي من 47 أمرًا (فحص `tool_calls.json`)؛ استعمل حسابًا يدويًا: seq31 "272 beats at BPM60=272s"، seq36 "800 units=200 beats; at BPM45=266.7s inside prior." (يوافق معادلة المهارة لكن بلا تشغيل `--bpm-table`). **ملاحظة (هل غيّر أسطرًا/سكتات لاحقًا؟):** نعم؛ seq36 غيّر 19 بطاقة إيقاع (مفاتيح `swaps={4,7,8,9,11,15,16,18,20,24,30,32,33,34,35,36,37,38,42}`)، وأعاد ضبط `entry_rest_16` لكل سطر بصيغة `(16-u)+(16 if boundary else 0)` مع `join_breaths=[5,9,19,29,33,43]`، وغيّر BPM إلى 45. لاحقًا seq42/45/47 غيّر سطر 27 (0→8→5) لتحذير البدايات/الربطة، فصارت المدة 272.0 في work ثم 277.33 في score (seq49).

**حكم H3:** **مؤكد جزئيًا / partly confirmed**. التحذير ظهر فعلًا عند 108 (seq24) وربط الوكيل لاحقًا خفض BPM بالمدة (seq31/34/36)؛ لكن فكرة 45/48 سبقت أول تحذير آلي (seq21)، والقرار النهائي 45 جاء مع إعادة بناء 19 بطاقة إيقاع + سكتات دخول + نَفَسات كاملة (seq36)، لا عبر `--bpm-table` ولا تعديل BPM موضعي. **السبب:** قرار وكيل أساسًا (المهارة كانت صريحة: `SKILL.md:30/38` تستعمل `--bpm-table` أو معادلة/تعديلًا موضعيًا ولا تعيد بناء الخطة كلها لتغيير BPM)، مع إشارة استشارية من الأداة (تقرير `plan_compile` أعطى المدى والمقترح 49.6–62.1).

## 3) H8 — التحذيرات: هدف أم إشارة؟

**ملاحظة (ما رآه في كل مرة):**
- seq24 (`manifest.warnings`): تحذيرا `duration_far_from_prior` و`trailing_padding_high` (`value 0.2895`, `trailing_padding_ticks_32: 630`).
- seq31–33 (`check --by-line`): 3 تحذيرات إرشادية: `line_starts_downbeat_share` 0.432 (19/44، الحد 0.4)، `leap_gt4_high` 0.101 (الحد 0.1)، `trailing_padding_high` 0.289 (الحد 0.15). `maqam` طُبع: `n_notes 435`, `n_outside 132`, `outside_share 0.3034`.
- seq37/39 (`check --by-line --compare`): 3 تحذيرات مختلفة: `line_starts_downbeat_run` (الأسطر 25–27)، `leap_gt4_high` 0.101، `no_barline_ties` 0 (50 مازورة)؛ المقاييس بعد seq36: `downbeat_line_starts 0.2273`, trailing 0.0، duration 266.67. `comparison` أظهر `highest_block` لللازمة الثانية (الأسطر 29–32) `mean_midi 72.61` مقابل `65.89`، و`vocal_range` span 27 / p95-p05 14.3.
- seq42 (`check --compare`): تحذير واحد `no_barline_ties` 0؛ `downbeat_line_starts 0.2045`, `leap_gt4_share 0.0991`, `rest_share 0.199`, `trailing_padding_share 0.0098`, `duration_s 272.0`؛ `peak_mean 71.99` مقابل `rest_mean 65.27`؛ `manifest warnings []`.
- seq45 (تجربة): `advisory_warnings 0`, `barline_tie_count 1`؛ seq47 (نهائي work): `manifest warnings []`, `warnings []`. seq49 (score): `warnings []`, duration 277.33.

**ملاحظة (هل عدّل أسطرًا سليمة/أضاف سكتات/مليسما/غيّر `start_midi`؟):**
- seq36: تعديل واسع قبل قراءة `--by-line`؟ لا، `--by-line` في seq31 سبق seq36. غيّر 19 بطاقة إيقاع (منها أسطر ليست في قائمة `line_starts_downbeat_share` الأصلية مثل 11 و30) وأعاد ضبط سكتات الدخول لكل الأسطر، وأضاف نَفَسات مازورة كاملة في حدود `{5,9,19,29,33,43}`. تفكيره: "We need not zero warning; it's advisory. Current downbeat 43.2% barely over 40..." و"trailing_padding... We can optimize musically: some breath but..." و"45 BPM with 6 full-bar breaths. Duration within prior, padding zero, rest share...".
- seq42: تغيير `start_midi` للسطر 7 من 65 إلى 69 ("رفع start_midi من 65 إلى 69"؛ سبب `--compare`: إزالة قفزة -8 عبر الوصل من السطر 6) وسكتة السطر 27 0→8 ("فك ثلاث بدايات متجاورة على أول مازورة (25-27) ونَفَس درامي").
- seq44/45/47: خفض سكتة السطر 27 من 8 إلى 5 لصنع ربطة تعبر المازورة وإزالة `no_barline_ties`؛ seq44: "This is not just zeroing; barline ties add rhythmic fluidity/syncopation" لكن seq47 يقول: "Great! Now zero warnings."
- **المليسما:** لم أجد إضافة/تغيير مليسما ردًا على تحذير؛ مواضعها اختيرت في seq19 قبل الترجمة/التحذيرات (أوامر seq19/24 تحتوي `melisma`).

**حكم H8:** **مؤكد جزئيًا / partly confirmed**. التحذيرات كانت في البداية **إشارة** مع وعي صريح أنها استشارية (seq36 "need not zero warning؛ seq39 "We don't need zero warnings but can improve localized")، ثم أصبحت **هدفًا** في النهاية ("Now zero warnings" seq47) عبر تعديلات موضعية (سطر 7 و27) بعد إصلاح واسع في seq36 (19 بطاقة + سكتات + BPM). نعم عدّل أسطرًا واسعة/ليست كلها في قوائم التحذير وغيّر سكتات وBPM و`start_midi`؛ لم يضف مليسما لتصفير رقم. **السبب:** قرار وكيل (اقتبس قاعدة "أصلح الأسطر المساهمة فقط" seq39 لكن seq36 سبقها بتعديل عام؛ المهارة تقول إصلاحًا موضعيًا)، مع أرقام العتبات من الأداة.

## 4) H2 — نية اختيار `start_midi` والكنتور والمقام

**ملاحظة (أثناء الاختيار):** seq21 يذكر السلّم/المقام في بداية التخطيط: "set start_midi so line pitch averages in reasonable range and ends on varied scale tones, avoiding out of range." ويفكر في سلّم D: "Need think about key D major... If using key D, Bb and C natural are chromatic. Could still be tarab ornaments but maybe avoid cadence final 70 and 72?" ثم يضبط `override_last_midi` لبعض القفلات لدرجات السلّم. لكن اختيار `start_midi` نفسه غالبًا بمنطق الطبقة/المتوسط/المدى: "climax chorus line 29-32 mean 78-84," وseq24 يسرد اختياراته بلا تحليل نغمات خارج السلّم لكل كنتور.

**ملاحظة (قراءة تنبيه المقام):** `check.py` طبع `maqam_note` في seq32 عن seq31، وقرأه الوكيل في seq34: "Maqam outside 30%, but soft note... 'Maqam Ajam, Major Scale (Ionian)' style but tinny soft note okay? It says Maqam Ajam color soft; no need rewrite." ثم seq44 أجرى توزيع pitch classes وفحص إمكانية transposition: "Could consider transposition? ... changing key..." ولم يغيّر الخطة. seq53 يذكر: "ملاحظة المقام الناعمة: 126 من 435 نغمة خارج سلم عجم التقديري (28.97%)... غير مانعة".

**حكم H2:** **مؤكد جزئيًا / partly confirmed**. لم يفكر في الطبقة/المدى فقط؛ ذكر السلّم/المقام درجات القفلات والفروق الكروماتية (seq21)، وقرأ تنبيه المقام من الفاحص (seq32/34) واعتبره ملاحظة ناعمة مقبولة (seq34/44/53). لكن `start_midi`/اختيار الكنتور لم يُبنَ على فلترة منهجية لنغمات خارج السلّم؛ لذلك بقي 29% خارج السلّم في النهائي (seq49). **السبب:** قرار وكيل متسق مع وصف المهارة أن المقام لون ناعم لا بوابة (مع أداة `check.py` التي تعرض النسبة كملاحظة).

## 5) H7 — ترتيب اختيار `start_midi` للأسطر 29–32 والذروة

**ملاحظة (الاختيار):** في seq21 يخطط دفعة واحدة بترتيب الأقسام/الأسطر من البداية: يبدأ "Let's design each line: Sections/roles/energies: 1-2 intro..." ثم يصل إلى "Chorus2 lines 29-32 peak: L29 same text as L5, use different rhythm and contour, high energy. ... start 68 ..." ويحدد metadata الذروة لاحقًا في نفس التفكير: "climax_line 30, calm_line 44" (نهاية seq21). في seq24 (جدول `sel`) تظهر قيم `start_midi` للأسطر 29–32: `29:70`، `30:68`، `31:71`، `32:70` مع `override_last_midi` 74/74/69/74. لم أجد في seq21/24 اختيارًا مبكرًا لسطر 30 ثم 44 قبل بقية الأسطر؛ أول تصميم للسطور يبدأ من intro.

**ملاحظة (بعد التعديلات):** seq36 غيّر بطاقات إيقاع 30 و32 (وبعض الأسطر) لكن أبقى `start_midi` 68/70؛ seq42 أظهر `highest_block` الأسطر 29–32 `mean_midi 72.61` مقابل `65.89` لبقية السكور (seq42/49).

**حكم H7:** **مدحوض / refuted** لفرض "بدأ بالذروة (30) وأهدأ سطر (44) أولًا". **ملاحظة:** جمع القرارات لجميع الأسطر في تفكير/تطبيق واحد (seq21/24) بترتيب الأقسام، وحدد الذروة كنتور/طبقة عليا للأسطر 29–32 قيمها 70/68/71/70؛ مسار الذروة ظهر في مقاييس `--compare` لاحقًا (seq42/49). **السبب:** قرار وكيل؛ الأداة لا تفرض ترتيب الاختيار.

## 6) `copy_guard` و`usage_log --ledger`

**ملاحظة:** لا يوجد `copy_guard` ولا `usage_log` في أوامر الجلسة الـ47 ولا في أي رسالة مساعد/تفكير (بحث نصي كامل). كلمة `ledger` ظهرت في مساعدة `retrieve.py` seq2 (`--ledger LEDGER`) وفي seq39 كلمة عابرة غير مرتبطة بأمر ("They advise ledger subtle" ضمن حديث عن التحذيرات/الربطات)؛ لا سكربت تشغيل ولا سبب معلن للتخطي. `SKILL.md:85` يصف `copy_guard.py` و`usage_log.py` بأنهما "اختياريان للفحص" (موجودان في `skill_snapshot/scripts`).

**استنتاج:** لم يشغّلهما الوكيل ولا ذكر سببًا للتخطي؛ كونهما اختياريين في المهارة يفسر عدم إلزامهما، لكن لا جلسة تشير إلى تعمّد التخطي. **السبب:** صياغة المهارة (اختياري) + قرار وكيل بعدم الاستعمال.

## 7) مطابقة التسليم النهائي (seq53) بالأدلة

| ادعاء seq53 | الدليل | مطابقة؟ |
|---|---|---|
| `plan_compile.py: 0`، `verify_provenance.py: 0`، `yue2_export.py: 0`، `yue2_check.py score.abc: 0`، `check.py score.abc --compare: 0` | seq47 `compile_exit=0`, `verify_exit=0`, `check_work_exit=0`؛ seq49 `export_exit=0`, `yue2_check_exit=0`, `final_check_exit=0` | نعم |
| `verify_provenance` 44/44 مطابق | seq31/37/47 `"verified_lines":44, "verified_share":1.0` | نعم |
| `check.py work.abc --compare: 0 — مقبول بلا تحذيرات` | seq47 `warnings []`؛ `مقبول بنيويًا — بلا تحذيرات` | نعم |
| `check.py score.abc --compare: 0 — 0 أخطاء مانعة، 0 تحذيرات` | seq49 `status accepted`, `advisory_warnings 0`, `warnings []` | نعم |
| المدة `277.33 ثانية (4:37)` عند BPM 45، 52 مازورة | seq49 `duration_s: 277.33`, `n_bars: 52`, `bpm: 45` | نعم |
| `manual_provenance_unverified: true` لأن ملاحظات الأصل في رأس الخطة غير مفحوصة آليًا | seq31/37/47 `manual_provenance_unverified: true`؛ seq53 استنتاج الوكيل عن ملاحظات الأصل | نعم للراية؛ السبب تفسير وكيل (لا يفحصه `verify` نصيًا) |
| ملاحظة المقام الناعمة 126/435 (28.97%) | seq49 `n_outside: 126`, `outside_share: 0.2897` | نعم (ويذكر سببًا مقبولًا: زخارف بطاقات الكنتور) |
| تنبيه المدى 27 نصف تون / p95−p05 14.3 | seq42/49 `pitch_span_semitones: 27`, `range_semitones/p95_p05: 14.3` | الأرقام نعم؛ لا يذكر سببًا للمدى العريض |
| «لا مقتطفات جملة» و«السطر 10 وحده بكنتور مكيَّف» | seq24 `full_bank_lines 43`, `partial_bank_lines 1`, `fit_cycle_counts 0`؛ seq53 تفكير يذكر ذلك | نعم وفق البيان (المصادر ليست موضوع هذه الجلسة) |

**ملاحظة أخيرة:** seq53 يقول "0 تحذيرات" بعد أن كانت التحذيرات موجودة؛ هذا يطابق `check` النهائي (seq47/49) لكنه لا يذكر تاريخ التحذيرات أو أن سطر 7 و27 غُيّرا (مسجلان في `post_join_review` seq42/47). **استنتاج:** التسليم مطابق للأدلة في الرموز/التحذيرات المتبقية/المدة/`manual_provenance_unverified`؛ النقص الطفيف: لا يشرح سبب تنبيه المدى، ولا يذكر التغييرات المحلية التي أزالت التحذيرات. **السبب:** قرار وكيل في صياغة التسليم.

## 8) حدود الاستنتاج

- كل الأدلة أعلاه من رسائل الجلسة ومخرجات الأدوات المطبوعة فيها؛ لا حكم على جودة اللحن أو الصوت (جلسة واحدة).
- «السبب» هنا تصنيف سببي مبني على الاقتباس: مهارة (نص استشاري/اختياري)، أداة (تقارير/عتبات)، وكيل (اختيار/تنفيذ)، منفذ (لا أثر واضح في هذه البوابات؛ seq9 خطأ سكربت خاص فقط).
