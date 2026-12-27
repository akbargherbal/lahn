# SA2 — ورشة الخطة والاختيار والسكربتات (جلسة v0.6.0 وحدها)

**النطاق:** جلسة واحدة فقط داخل هذا المجلد. المصادر: `cheap_report.md`، `summary.json`/`messages.json`/`tool_calls.json`، ومقتطفات محدودة من `slice.py` وفهرس كلمات مفتاحية للتفكير (≤1,500 حرف/رسالة ساخنة). لا حكم جمالي.
**الخلاصة:** الخطة بُنيت مرتين (تجاهل الوسوم أولًا)، والورقة مرة واحدة، ثم أغرق ملخصها السياق (50.6KB)، فكتب الوكيل 14 سكربت/فحص Python ليقرأها ويحسب ملاءمة المقتطفات؛ الاختيار نفسه يدوي (12 بطاقة فريدة لـ34 سطرًا + 8 قطع غيار + سطران كنتور صريح للموتيف)، وكُتب `choices.json` بـ`write`/`edit` لا بسكربت. `plan_assemble` فشل مرة على `fit:"trim"` ثم نجح بعد تعديل يدوي. أكبر تكلفة تخطيط: الورقة 75.5ث (53% من زمن الأدوات) وتسريبان نصيان (seq 8 = 50,631 حرفًا؛ seq 15 = 51,243).

## 1) جرد كل استدعاء Python inline (14 استدعاءً) والقراءات/الكتابات

| seq | ماذا فعل | الدور | هل بنى/اختار؟ |
|---:|---|---|---|
| 4 | `plan_scaffold` ثم Python يطبع `plan.json` (meta + أسطر)؛ الخرج 12,316 حرفًا | إنشاء خطة + فحص | لا؛ سكربت الطبع فقط |
| 5 | يستخرج نصًا مع الوسوم، يعيد `plan_scaffold` فوق `plan.json`، ثم Python يطبع 44 سطرًا | إصلاح خطة | لا؛ فحص |
| 8 | Python يبني `lines_input.json` من `plan.json` + جدول `role`/`energy` ثابت لكل سطر؛ ثم يشغّل الورقة | تجهيز مدخل | تعيين أدوار/طاقات يدوي مكتوب في السكربت (ليس اختيار بطاقات) |
| 9 | Python يطبع مفاتيح أول سطر من `worksheet.json`؛ لاحظ `scale_map:"chromatic"` | فحص | لا |
| 10 | Python يطبع مرشحي `phrase` لكل الأسطر باختصار (10,578 حرفًا) | فحص | لا |
| 11 | Python يمسح كل بطاقات `phrase` ويطبع النطاقات الملائمة؛ فشل `NameError: sy` (exit 1) | حساب ملاءمة | لا يكتب اختيارًا؛ حسب فقط |
| 13 | إعادة المحاولة؛ فشل `KeyError: 45` (exit 1) | حساب ملاءمة | لا |
| 15 | إعادة المحاولة؛ طبع 51,243 حرفًا من كل النطاقات الملائمة | حساب ملاءمة | لا يكتب اختيارًا؛ أغرقه الخرج |
| 16 | Python يطبع مرشحي الإيقاع/الكنتور/القفلة لـ10 أسطر (13,220 حرفًا) | فحص قطع غيار | لا |
| 17 | Python يطبع `tokens` لكل سطر وعددها (1,908 أحرف) | فحص للمليسما | لا |
| 19 | Python يقرأ `bank/cards.jsonl` و`cards_c.jsonl` لـ12 معرف بطاقة (6,708 أحرف) | قراءة بنك | لا؛ جلب ميزات/مقاطع |
| 20 | Python يطبع `excerpt` الخام للبطاقات الـ12 (6,485 أحرف) | قراءة بنك | لا؛ لفهم النغمات و`start_midi` |
| 21 | `plan_compile --schema` عبر Python pipe (1,671 حرفًا) | فحص شيفرة | لا |
| 28 | Python يطبع `manifest.summary[:4000]` بعد الترجمة | فحص مخرج | لا |

**قراءات/كتابات غير Python (ملخص):** seq 1 مدخل و`ls`؛ seq 2 ثلاثة مستندات/مساعدة (`مثال` 9,446؛ `منهج` 22,918؛ 3,653 للـhelp)؛ seq 6 مخططا `retrieve`/`worksheet` + `المكتبي` 16,062؛ seq 7 استرجاع `blueprint` (8,124ms/2,792 حرفًا) و`motif` (11,328ms/1,192) وحفظ الموجزين؛ seq 18 `plan_assemble --schema`؛ seq 22 `grep` على شيفرة `plan_compile.py` (4,490 حرفًا)؛ seq 23 `write` لـ`choices.json` (9,533ms)؛ seq 24 ثم 26 `plan_assemble` كتب `plan_002.json`؛ seq 25 `edit` سطرًا واحدًا في `choices.json`؛ seq 27 `plan_compile` كتب `work.abc`/`manifest.json`؛ seq 29–30 التحقق والتصدير (SA3).
**جرد مهم:** الورقة الفعلية مرة واحدة (seq 8؛ عدّ `summary.json`=3 يشمل help seq 2 وschema seq 6)؛ `plan_scaffold` فعلي مرتين (seq 4/5؛ الثالث help seq 2)؛ `plan_assemble` فعلي مرتين (seq 24 خطأ/seq 26 نجاح؛ عدّ 4 يشمل help/schema)؛ `retrieve` فعلي مرتين، بلا أي `retrieve --type phrase`.

## 2) الخطة والاختيار: خطوة/قرار → seq → سبب الوكيل → سبب جذري

| الخطوة/القرار | seq | سبب الوكيل (اقتباس/رقم) | السبب الجذري |
|---|---:|---|---|
| `plan_scaffold` أولًا بـ`poem.txt` بلا وسوم | 3–4 | seq 5: «Scaffold didn't recognize section tags because our poem.txt stripped tags and all section verse» | `agent` (الـawk حذف الوسوم) + `input` يحمل وسومًا |
| إعادة `plan_scaffold` بـ`poem_sections.txt` | 5 | «n 44» وظهرت `intro/verse/chorus`؛ كتب فوق `plan.json` | `agent` (إصلاح ذاتي) |
| BPM 92 والمفتاح D والذروة/الهدوء | 3–4 | seq 3: «BPM maybe 84-96»؛ seq 4: «bpm maybe 92»؛ خرج seq 4 يحمل `estimate_seconds:289.9` و`broad_range_seconds:[262.8,328.8]` | `agent`؛ v0.6 يجعل `duration_prior` استرشاديًا لا بوابة |
| بناء `lines_input.json` بالأدوار/الطاقات | 8 | «Is that "writes script to auto choose"? No, we're assigning dramatic energy per line» | `agent` + غموض `skill`؛ نسي `scale_map` فظهر `chromatic` في الورقة (seq 9) |
| ورقة واحدة `--top 4 --summary --compact` | 8 | ملف الملخص 52,072 حرفًا؛ الخرج 50,631؛ seq 9: «The summary output is huge, truncated. Need parse worksheet.json programmatically» | `tool` (الملخص ضخم/سطر JSON واحد) + `agent` (`sed 1,80p`) |
| مسح المرشحين الثلاثي (فشلان ثم خرج 51KB) | 11–15 | seq 11: «8-10 phrases covering 24-30 lines, then fillers rhythm+contour for remaining»؛ seq 16: «Output huge. Need strategic selection» | `agent` (سكربت بلا حد للخرج)؛ الحاجة أصلها `tool` |
| اختيار 12 بطاقة مقتطف لـ34 سطرًا | 16 | «Better use different cards for each chorus»؛ «we have ref_037:e59 and ref_038:e59»؛ ورقة/مخرجات: 12 بطاقة فريدة، 34 سطر `phrase` | `agent` (اختيار يدوي بالتفكير) |
| تركيب 8 أسطر قطع غيار + سطرين كنتور صريح (18،36) | 11، 17، 19، 23 | seq 19: «We have free lines 9,10,18,27,28,36,41,42»؛ seq 23: «For line18 and line36 explicit steps with motif adaptation» | `agent` (ملء فراغ بعد حصر المقتطفات) + `skill` (عودة الموتيف تحتاج نغمات) |
| قراءة `cards.jsonl` و`excerpt` | 19–20 | seq 20: «Card excerpt contains original ABC with notes»؛ seq 21 لاحظ «excerpt lines for cards mismatch» | `tool`/`skill` (الورقة لا تعطي تسلسل نغمات البطاقة) + `agent` |
| فحص `plan_compile`/`fit:"trim"` | 21–23 | seq 22: «we can use card with fit:"trim" and no steps; then compiler might trim automatically» | `agent` (فهم سلوك الأداة قبل الكتابة) |
| كتابة `choices.json` بـ`write` لا سكربت | 23 | «a script generating choices from a data literal could be considered auto generation? Better use `write` tool» | `skill` (صياغة الملاحظة تسبب ترددًا) + `agent` |
| فشل `plan_assemble` ثم تعديل ثم نجاح | 24–26 | seq 24 رسالة `line 10: طول contour.steps (15) لا يساوي المطلوب (6)`؛ seq 25: «fit trim maybe only compile, assemble doesn't handle?»؛ seq 26 «exit:0» و`status:"ok"` | `tool` (تحقق `plan_assemble` لا يقبل `trim` بينما `plan_compile` يشرحه) + `skill` (توثيق غير واضح) |
| قراءة `manifest` بسكربت بعد `plan_compile` | 27–28 | seq 27 خرج 7 أحرف (`exit:0` فقط)؛ seq 28: «No stdout? Check files and manifest summary»؛ طبع 7,961 حرفًا | `tool` (لا ملخص بشري من `plan_compile`) |

## 3) أحكام HP1–HP8 (المتعلقة بالتخطيط؛ ملاحظة مفصولة عن استنتاج)

| الفرضية | الحكم | ملاحظة (seq + اقتباس/رقم ≤300) | استنتاج وسبب جذري |
|---|---|---|---|
| **HP1** نقص تفاصيل المرشح يدفع لسكربتات/قراءة بنك/شيفرة | **مؤيدة** | seq 8 خرج الملخص 50,631 حرفًا وملف 52,072؛ seq 9 «The summary output is huge, truncated. Need parse worksheet.json programmatically»؛ ثم 10 استدعاءات فحص/مسح seq 9–21، وقراءة بنك seq 19/20، وشيفرة seq 21/22 | الحاجة حقيقية لأن الملخص/الورقة لا يعطيان جدول ملاءمة جاهزًا؛ السبب الجذري `tool` أولًا ثم `agent` (سكربتات طويلة). ليست مشكلة اختيار آلي |
| **HP2** التغطية 34+10 بسبب عدم استرجاع إضافي/قيود المطابقة | **مؤيدة جزئيًا** | seq 7 استرجع blueprint+motif فقط؛ seq 9 «phrase candidates are per line top 4»؛ seq 11 «8-10 phrases ... then fillers rhythm+contour»؛ خرج/فحص: لا `retrieve --type phrase` | ملاحظة تؤكد الاستراتيجية وعدم السؤال عن مرشحات إضافية. استنتاج: القطع الغيار ملء فراغ تحت قيد المطابقة وليس حكم جودة معلن؛ لا تثبت الجلسة وجود مرشحات مناسبة لم تُسأل. السبب `skill` (المسار لا يطلب استرجاع phrase) + `agent` |
| **HP3** وعي النسخ والتنويع | **مؤيدة جزئيًا** | seq 16: «Copy guard might view as copying but within score repetition is fine. Better use different cards for each chorus»؛ النتيجة 12 بطاقة فريدة؛ `copy_guard` (outputs_check) 3 أسطر | ملاحظة: الوعي ظاهر مرة واحدة في seq 16 ودفع لبطاقات مختلفة. استنتاج: لا يمكن إثبات أن التشابه انخفض مقابل بديل كله مقتطفات دون تشغيل بديل. السبب `agent`؛ v0.6 تضع حارس النسخ بعد الكتابة لا داخل الحلقة |
| **HP4** تسريب سياق كبير | **مؤيدة** | seq 8: 50,631 حرفًا (`sed 1,80p` على ملخص بسطر واحد)؛ seq 15: 51,243 حرفًا من سكربت المسح؛ seq 2/6 قراءة وثائق 22,918+16,062 | ملاحظة: seq 9 prompt 72,046 وseq 16 prompt 107,319 وذروة seq 31 = 156,846؛ seq 8+15 = 101,874 من 239,047 حرفًا (42.6%). استنتاج: seq 8 `tool`+`agent`، seq 15 `agent`، قراءات الوثائق `agent` |
| **HP5** BPM والمدة والتحذيرات | **غير كافية للحكم على النية؛ الملاحظة تدعم الإغفال** | seq 3 «BPM maybe 84-96»؛ seq 4 خرج يحمل `estimate_seconds:289.9` و`broad_range_seconds:[262.8,328.8]`؛ seq 28 «No stdout? Check files and manifest summary»؛ seq 31 يذكر 240.0ث/242.61ث بلا تحذير | ملاحظة: لا يظهر ذكر للنطاق/المدة في تفكير seq 29 بعد قراءة الملخص. استنتاج: لم ينتبه أو لم يعتبره إلزاميًا؛ v0.6 تقول إنه استرشادي، والتحذير لا يظهر إلا بـ`--review` (SA3)؛ السبب `agent`/`skill` |
| **HP6** غياب ملخص مقروء من `plan_compile` | **مؤيدة** | seq 27 خرج 7 أحرف (`exit:0`)؛ seq 28: «No stdout? Check files and manifest summary» ثم سكربت طبع `manifest.summary[:4000]` + `work.abc` | استنتاج: الأداة لا تطبع ملخصًا بشريًا والوكيل احتاج سكربتًا؛ السبب `tool`؛ يضاف احتكاك `/tmp` (seq 24/26/27) |
| **HP7** السكربتات بين المسموح والممنوع | **مؤيدة للغموض؛ السلوك ملتزم ظاهريًا** | seq 6 «Scripts shouldn't be used to choose, but preparing input is okay»؛ seq 8 «writes script to auto choose? No»؛ seq 23 «could be considered auto generation? Better use write tool»؛ 14 استدعاء Python inline | ملاحظة: لا سكربت كتب `choices`/`plan_002`؛ سكربت seq 15 حسب الملاءمة فقط والاختيار في التفكير. استنتاج: الغموض في `skill` سبب التردد، و`agent` أكثر من السكربتات رغم «لا تحتاج» في SKILL؛ السبب `skill`+`agent` |
| **HP8** تكلفة الزمن في تحميل البنك/الورقة | **مؤيدة** | seq 8 = 75,523ms؛ seq 7 = 8,124+11,328=19,452ms؛ seq 23=9,533ms؛ seq 24+26=9,064ms؛ seq 27=4,172ms | ملاحظة: الورقة 53% من زمن الأدوات (142.1ث) والورقة+الاسترجاع 94.9ث (66.8%)؛ خطوات seq 3–26 = 131ث (92%). استنتاج: أكبر بند بنية الأداة، لا إعادة تشغيل؛ التوفير النظري من إزالة إعادة scaffold/assemble (~6.7ث) صغير، والتوفير الأكبر يحتاج تسريع/دمج تحميل البنك في `tool` |

## 4) كلفة التخطيط والتضخيم (أرقام للمقارنة مع SA4)

- **زمن:** إجمالي أدوات الجلسة 142.1ث؛ seq 3–26 (التخطيط S1–S4) = 131.0ث؛ seq 8 وحده 75.5ث؛ seq 7 19.5ث.
- **مخرجات:** seq 9–22 وحدها 101,490 حرفًا (أكبر بند: seq 15 51,243؛ seq 16 13,220؛ seq 10 10,578؛ seq 19+20 13,193)؛ seq 8 50,631. مجموع seq 8+15 = 101,874 حرفًا.
- **تفكير:** seq 9–22 = 61,169 حرفًا من 74,892 (82%)؛ الأثقل: seq 16 17,247؛ seq 17 11,496؛ seq 19 10,911؛ seq 21 9,566؛ seq 18 6,480.
- **قرار مقابل كلفة:** 34 سطر مقتطف بلا إعادة ورقة (جيد)، مقابل 14 سكربت/فحص inline، وفشلين برمجيين (seq 11/13)، وفشل `plan_assemble` مخفي داخل shell exit 0 (seq 24 `exit:1`)، وقراءات وثائق 48KB.
- **توفير نظري (استنتاج):** إصلاح ملخص `plan_worksheet --summary` وتحديد خرج السكربتات قد يمنع معظم 102KB؛ تبسيط توثيق `fit:"trim"` يمنع جولة seq 24؛ إعلام `plan_compile` بملخص قصير يمنع سكربت seq 28. لا يمكن تقدير نسبة التوكنز بدقة من جلسة واحدة.

## 5) حدود

- لا نعرف هل كانت مرشحات `phrase` إضافية مناسبة للأسطر الثمانية موجودة في البنك؛ لم يُشغّل `retrieve --type phrase` ولم يُستقصَ البنك.
- لا نعرف سبب عدم تغيير BPM/المدة: إغفال أم التزام بأن `duration_prior` استرشادي؛ التحقق الكامل لـHP5 عند SA3.
- لا نقارن بجلسة أخرى ولا نحكم على جودة الاختيار الموسيقي؛ كل ما فوق ملاحظة جلسة واحدة + استنتاج موسوم.
