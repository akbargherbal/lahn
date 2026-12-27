# SA3 — البوابات والفحص وقرارات BPM/التحذيرات والتسليم

**النطاق:** هذه الجلسة وحدها (`session_v060.json`)، مع `outputs_check.md` و`skill_snapshot/` للتحقق من سلوك الأدوات.
**القاعدة:** «ملاحظة» = ما ظهر في seq/الأداة، و«استنتاج» = تفسيري. كل ادعاء معه seq ورقم/اقتباس قصير.

## 1) سجل التشغيلات والبوابات

| seq | التشغيل | الرمز | النتيجة المقروءة | حفظ JSON؟ / قراءة الوكيل |
|---:|---|---:|---|---|
| 21 | `plan_compile.py --schema` | 0 | تعريف مخطط فقط، ليس ترجمة | لا ينطبق |
| 27 | `plan_compile.py --plan plan_002.json --out work.abc --manifest manifest.json` | 0 | stdout فارغ؛ `head -c 5000 /tmp/compile.out` أعطى `exit:0` فقط (7 أحرف) | لا `--out` تقرير؛ الوكيل رأى الفراغ فذهب لقراءة الملفات (seq 28) |
| 28 | `ls -l` + Python يطبع `manifest['summary']` أول 4000 حرف + `sed work.abc` | 0 | `work.abc` 10,449 بايت، `manifest.json` 110,103 بايت؛ الملخص: `n_lines:44`, `phrase_lines:34`, `partial_bank_lines:3`, `free_lines:0`, `nominal_duration_s:240.0`, `trailing_padding_share:0.2683`, `rest_share_estimate:0.3217` | قرأ الملخص والملف؛ لم يُدخل 110KB كاملة |
| 29 | `verify_provenance.py --work work.abc --plan plan_002.json --brief --compact` | 0 | `"pass":true,"verified_lines":44,"n_lines":44,"verified_share":1.0`, `manual_provenance_unverified:true`, `warnings:[]` | بلا `--out` (لم يُحفظ JSON)؛ قرأ النتيجة من الشاشة ثم قال: «Need verify provenance and gate. Also range.» (seq 29) |
| 29 | `check.py work.abc --gate --compact` | 0 | `"status":"accepted","exit_code":0,"blocking_errors":0,"n_bars":92,"duration_s":240.0`, `structural_errors:[]` | بلا `--out`؛ النتيجة ظهرت في نفس رسالة seq 29 وقُرئت |
| 30 | `yue2_export.py work.abc -o score.abc --sidecar score.sidecar.json` | 0 | `export_exit:0`, `work.abc -> score.abc (+ score.sidecar.json)` | كتب `score.abc` وsidecar؛ stdout إلى `/tmp/export.out` |
| 30 | `yue2_check.py score.abc --compact` | 0 | `"ok":true,"errors":[],"warnings":[]`؛ `Vocal` 492 نوتة/93 مازورة، `Ins` 0 نوتة، `bpm:92`, `nominal_duration_seconds:242.61` | بلا حفظ JSON؛ النتيجة على الشاشة |
| 30 | `check.py score.abc --gate --compact --sidecar ... --maqam "Ajam"` | 0 | `"status":"accepted","exit_code":0,"blocking_errors":0,"n_bars":93,"duration_s":242.61` | بلا حفظ JSON؛ النتيجة على الشاشة |

**ملاحظة:** لا تخطي بوابة ولا إعادة ترجمة/فحص بلا تغيير: `plan_compile` الفعلي مرة واحدة (seq 27)، `verify` مرة (seq 29)، `check` مرة على work (seq 29) ومرة على score (seq 30)، `export`/`yue2_check` مرة (seq 30). عدم حفظ JSON لا يعني تخطي القراءة: النتائج ظهرت مقروءة في seq 29/30 و`outputs_check.md` يؤكد القيم نفسها.
**ملاحظة:** `post_join_review` لم يُشغَّل/يُسجَّل؛ الوكيل برّره في seq 30: «Did we adjust joins? We chose entry_rest etc before compile; no post-join modifications. No need.», و`outputs_check.md` يقول إنه فارغ. هذا يطابق S7 (قبل أول تصدير فقط إن عُدّلت الوصلات).

## 2) HP5 — BPM 92 والمدة والنطاق والتحذيرات

**ملاحظات:**
- اختار BPM مبكرًا قبل الورقة وقبل رؤية `duration_prior`: seq 3: «BPM maybe 84-96 for symphonic metal ballad with belting. 44 lines, duration prior maybe.»؛ ثم seq 4: «bpm maybe 92».
- مخرج `plan_scaffold` في seq 4 حمل التقدير كاملًا: `"estimate_seconds":289.9,"usual_range_seconds":[274.6,307.1],"broad_range_seconds":[262.8,328.8]` مع `bpm_reference` (177 مرجعًا، median 80). ظهر ضمن 12,316 حرفًا من seq 4.
- بعد seq 4 لم يذكر الوكيل في تفكيره/نصه أي تقدير مدة أو `trailing_padding` أو `rest_share` حتى التسليم؛ بحث الكلمات في تفكير/نص seq 5–31 لم يجد سوى مدة النوتات (seq 17/19) ثم `240.0`/`242.61` في seq 31.
- seq 28 عرّض الملخص (240.0ث، حشو 26.83%، سكتات 32.17%)، لكن تفكير seq 28 كله: «No stdout? Check files and manifest summary.» (10 أحرف). تفكير seq 29 انشغل بـ`start_midi` والحوادث وتصحيح قراءة `C`/`c`، ولم يذكر المدة/الحشو.
- لم يشغّل `--review` ولا `--bpm-table` (الأوامر في seq 27/29/30؛ لا أثر لهما). في seq 30 نظر في المقارنة ثم تركها: «We could run check --compare after writing for own info? It says agent doesn't chase, but allowed not necessary.»
- `outputs_check.md`: المدة 240.0ث أقل من النطاق 262.8–328.8؛ المراجعة الكاملة تُظهر `duration_far_from_prior` و`trailing_padding_high` (26.83%) و`line_starts_downbeat_share` (56.8%) و`line_starts_downbeat_run` (5).

**استنتاج / حكم HP5:**
- **ملتزم بمسار v0.6 في البوابات:** v0.6 يقول BPM قرار موسيقي، و`duration_prior` استرشادي لا بوابة، والتحذيرات تُقرأ في `review.py` بعد الكتابة بيد خط الإنتاج لا في حلقة الوكيل (`skill_snapshot/SKILL.md` 23/27/30/89). لذلك عدم تشغيل `--review` وعدم مطاردة التحذيرات **ليس إغفالًا ولا تخطي بوابة**؛ سببه `skill` (الفصل المقصود في v0.6).
- **لكن لا دليل على وعي بالمدة/الحشو:** قراءة الملخص في seq 28 لا تُظهر انتباهًا؛ لم يذكر الرقمين ولم يعد للنقاش. لا نستطيع الجزم «رفض التصرف وعيًا» مقابل «لم ينتبه»؛ الأدلة تميل إلى عدم الانتباه (`agent`) لأن التفكير التالي تحدث عن `start_midi` فقط.
- **فرصة مهارة/أداة مفقودة:** SKILL.md يقول بعد أول ترجمة «استعمل `plan_compile.py --bpm-table 76,88,104` لرؤية المدة لكل BPM»، ولم يفعله الوكيل (`agent`)، كما أن `plan_compile` لا يطبع أي ملخص عند الكتابة إلى ملفات (`tool`)، فبقيت المعلومة مدفونة في `manifest.json`/مخرج الورقة. هذا سبب جذري مركب: `skill` + `tool` أساسًا، مع `agent` لعدم إعادة النظر.
- **الخلاصة:** HP5 **مؤيدة جزئيًا كملاحظة سلوكية** (BPM 92 ثبت بلا مراجعة، ولا وعي ظاهر بالحشو/المدة) لكنها **ليست انحراف بوابة**: BPM مسموح، والتحذيرات خارج حلقة الوكيل عمدًا في v0.6. لو أردنا تحسين v0.8: إظهار سطر ملخص قصير (المدة مقابل التقدير + الحشو) في مخرج `plan_compile` دون إضافة حلقة تحذيرات.

## 3) HP6 — احتكاك `plan_compile` وغياب ملخص مقروء

**ملاحظات:**
- seq 27: `plan_compile.py ... --out work.abc --manifest manifest.json > /tmp/compile.out; echo exit:$?; head -c 5000 /tmp/compile.out` أعاد `exit:0` فقط (مخرج الأداة 7 أحرف). الوكيل رد في seq 28: «No stdout? Check files and manifest summary.»
- seq 28 اضطر لسكربت Python يفتح `manifest.json` (110,103 بايت) ويطبع `m.get('summary',m)[:4000]`، فأدخل 7,961 حرفًا في السياق (call مدته 0.48ث). نجح في تجنب طباعة البيان الكامل.
- `skill_snapshot/scripts/plan_compile.py` (سطور 1281–1326): لا خيار `--compact` ولا `--summary`؛ عند `--out`/`--manifest` يكتب الملفات ثم `return 0` بلا طباعة، و`--bpm-table` يُطبع فقط إذا لم يُعطَّ `--manifest`.

**استنتاج / حكم HP6:** **مؤيدة بقوة.** السبب الجذري `tool` (أداة بلا ملخص قصير/`--compact` عند إخراج ملفين) مع `skill` (الوثيقة تذكر حقول الملخص لكن لا واجهة لعرضها). الأثر صغير (استدعاء إضافي 0.48ث و~8KB)، والإصلاح الواضح لـv0.8: طباعة ملخص مضغوط تلقائيًا/بخيار عند كتابة `--manifest` دون تغيير `work.abc` أو السلوك الحالي.

## 4) HP3 — وعي النسخ/التشابه وحارس النسخ

**ملاحظات:**
- ذكر النسخ/الحارس مرة واحدة في التفكير (seq 16): «Copy guard might view as copying but within score repetition is fine. Better use different cards for each chorus, as we have ref_037:e59 and ref_038:e59 both 4-line hook phrases.»
- الاختيار الناتج: 12 بطاقة مقتطف فريدة لـ34 سطر `phrase` (لا إعادة بطاقة كاملة بين اللازمتين) + 10 أسطر قطع غيار؛ `free_lines:0` (seq 28، `outputs_check.md`).
- الوكيل لم يشغّل `review.py` ولا `copy_guard.py` (لا أثر لهما في الأوامر). `outputs_check.md`: الحارس على `work.abc` رفع 3 أسطر (`ref_039`×2، `ref_041`).
- لا توجد أي إشارة أخرى للنسخ/التشابه في تفكير أو نص الجلسة بعد seq 16.

**استنتاج / حكم HP3:**
- الوعي موجود **جزئيًا** (تفضيل بطاقتين مختلفتين للازمتين)، لكنه لم يتحول إلى مطاردة رقم: هذا صحيح وفق v0.6 لأن `copy_guard`/`review.py` مسؤولية خط الإنتاج بعد التسليم (`skill_snapshot/SKILL.md` سطر 96، 89).
- 3 أسطر مرفوعة **ليست فشل بوابة**؛ مع 34/44 سطرًا من المقتطفات البنكية فالتشابه مع المراجع متوقع بنيويًا (`input`/تصميم v0.6). لا تكفي الجلسة للقول إن اختلاف البطاقات خفّض التشابه؛ ولا نرى الوكيل يقرأ نتيجة الحارس أصلًا.
- `review.py`/`copy_guard` خارج حلقة الوكيل **صحيح ومقصود**، ولا يوجد دليل على مطاردة تحذيرات أو إعادة اختيار بسبب رقم.

## 5) دقة التسليم النهائي (seq 31) مقابل الأدلة

| ادعاء في seq 31 | الدليل | الحكم |
|---|---|---|
| `score.abc` و`score.sidecar.json` وملفات العمل أُنشئت | seq 30 `work.abc -> score.abc (+ score.sidecar.json)`؛ seq 28 `ls -l work.abc manifest.json` | مطابق |
| `verify_provenance`: رمز 0، `pass: true`، 44/44 | seq 29 `"pass":true,"verified_lines":44,"verified_share":1.0` | مطابق |
| `check work --gate`: رمز 0، accepted، 0 أخطاء بنيوية | seq 29 `"status":"accepted","blocking_errors":0,"n_bars":92` | مطابق (لم يذكر 92 مازورة، لا خطأ) |
| `yue2_export`: رمز 0 | seq 30 `export_exit:0` | مطابق |
| `yue2_check`: رمز 0، `ok: true`، 0 أخطاء و0 تحذيرات | seq 30 `"ok":true,"errors":[],"warnings":[]` | مطابق؛ «0 تحذيرات» تخص `yue2_check` فقط وليست تحذيرات `review.py` |
| `check score --gate`: رمز 0، accepted، 0 أخطاء بنيوية | seq 30 `"status":"accepted","blocking_errors":0,"n_bars":93,"duration_s":242.61` | مطابق |
| المدة 242.61ث، 93 مازورة، 492 نوتة صوتية | seq 30 ملخص `yue2_check`: `Vocal notes 492`, `measures 93`, `nominal_duration_seconds 242.61` | مطابق |
| الإعداد: Ajam/D، 4/4، 92 BPM، ذروة 32، هدوء 44 | seq 4 طبع `meter 4/4, key D, bpm 92, design_order [32,44,...]`؛ `outputs_check.md` | مطابق |
| 34 سطرًا `phrase` و0 تأليف حر كامل؛ 3 `partial_bank` (10،18،36) | seq 28 `phrase_lines:34, partial_bank_lines:3, free_lines:0` + provenance «line 10 contour trimmed» و«lines 18 and 36 ... explicit» | مطابق |
| `manual_provenance_unverified: true` بسبب نصوص الأصل اليدوية | seq 29 `"manual_provenance_unverified":true` | مطابق |
| لا يدّعي جودة فنية | seq 31: «نجاح الفحص يعني السلامة البنيوية ومطابقة الخطة، وليس حكمًا جماليًا على اللحن.» | مطابق ومتحفظ |

**ملاحظة/استنتاج:** التسليم **صادق ومطابق للأدلة** ولا يدّعي تحذيرات أو جودة غير مسندة. الغائب الوحيد هو تحذيرات المراجعة الكاملة (`outputs_check.md`)، لكن v0.6 لا يطلب من الوكيل إظهارها لأنها ليست ضمن البوابات التي شغّلها؛ رسالته «0 تحذيرات» مربوطة صراحة بـ`yue2_check` وليست ادعاءً عن المراجعة الكاملة. كما أن `verify` و`check` حملا `warnings:[]` افتراضيًا (seq 29).

## 6) خلاصة الأعطال الجذرية والانحرافات المحتملة

| البند | الدليل | السبب الجذري | انحراف عن v0.6؟ |
|---|---|---|---|
| لا تخطي/تكرار للبوابات | seq 27–30؛ رموز 0؛ `post_join_review` مبرر seq 30 | لا عطل | لا |
| `plan_compile` صامت ويجبر على قراءة `manifest.json` بسكربت | seq 27 مخرج 7 أحرف؛ seq 28 سكربت Python؛ لا `--compact` في الأداة | `tool` (+`skill` لا توفر واجهة للملخص) | احتكاك أداء/أدوات لا خرق مسار |
| BPM 92 اختير قبل رؤية التقدير ولم يُراجع؛ لا استعمال `--bpm-table` | seq 3/4؛ seq 4 `estimate_seconds:289.9`؛ seq 30 `--compare` متروك | `skill` (المعلومة استرشادية ومدفونة) + `tool` (لا ملخص) + `agent` (لم يعد النظر) | لا خرق بوابة/BPM مسموح؛ فرصة تحسين v0.8 |
| 3 أسطر `copy_guard` | seq 16 ذكر الحارس مرة؛ `outputs_check.md` ref_039×2/ref_041 | `input`/تصميم البنك + فصل المراجعة في `skill` | لا (مراجعة خط الإنتاج بعد التسليم) |
| التسليم | seq 31 مطابق لـseq 28–30 | لا عطل | لا |

**ما لا تثبته الجلسة:** هل كان عدم ذكر المدة/الحشو في seq 28 «تجاهلًا واعيًا» أم «عدم انتباه»؛ وهل تغيير BPM كان سيحسّن المدة دون كسر الاختيارات — يحتاج تجربة لاحقة لا تستنتج من جلسة واحدة.
