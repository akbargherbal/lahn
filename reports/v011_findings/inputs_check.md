# فحص المدخلات والمواد — v0.11.0

**تاريخ الفحص:** 2026-12-28، عند الالتزام `9ef3a00` (`v0.11.0`) على `main`.
**المصدر:** `local_workspace/v0110.zip` (42 مدخلًا، 1,399,696 بايت غير مضغوط)، استُخرج إلى `local_workspace/v0110/{dsl_01,dsl_02}` وبقي خارج git (مجلد `local_workspace/` مستثنى في `.gitignore`).

## ما هو متوفر وما هو ناقص

| العنصر | الحالة |
|---|---|
| مخرجات الجلستين (`plan.json`، `plan_002.json`، `choices.json`، `lines.json`، `worksheet.json`، `worksheet_summary.json`، `manifest.json`، `work.abc`، `score.abc`، `score.sidecar.json`، الموجزات إن وُجدت) | متوفرة في الاثنتين |
| سجل أدوات المهارة المحلي `.lahn/tool_trace.jsonl` و`.lahn/tool_trace.md` | متوفر: 26 سطرًا (`dsl_01`) و19 سطرًا (`dsl_02`) |
| المدخل `ajam_f9cb7bf5.txt` و`poem.txt` | متوفران في الاثنتين |
| **تصدير الجلسة الخام JSON (`info` + `messages`/التفكير/الأوامر الكاملة)** | **غير موجود في الأرشيف** |
| **لقطة مهارة (`skill_snapshot`)** | **غير موجودة** |
| **نص رسالة التسليم النهائية للوكيل** | **غير موجود** (لا يمكن مطابقته من الأرشيف) |
| اسم النموذج/variant وعدد الرسائل/التوكنز/السياق | غير موجودة خارج الجلسة الخام |

## تطابق الإصدار والمدخل

- لا يمكن تأكيد أن الجلستين استعملتا لقطة v0.11.0 بالبايت لأن اللقطة غير مضمّنة؛ فحص المخرجات جرى بأدوات المستودع الحالي v0.11.0 (`9ef3a00`)، وهذه هي النسخة التي تعقب نشر v0.11.0 مباشرة.
- المدخل `ajam_f9cb7bf5.txt` متطابق بالبايت في الجلستين: SHA-256 `43aa2f43d30259e9548fa5059bac26e18269fce8926849440630b158ae1401b9` (3,362 بايت). وهو نفس مدخل v0.9.0.
- `poem.txt` متطابق في الجلستين: SHA-256 `428cb40f32c8c4cc77d8ef614648016f3e7ae480a6a39ce794939da6a5c5d579` (2,537 بايت، 44 بيتًا غير فارغ في 44 سطرًا).
- كلمات الخطة النهائية `plan_002.json` مطابقة لأسطر القصيدة 44/44 في الاثنتين.
- المدخل يحمل 8 وسوم أقسام (Intro, Verse 1, Chorus, Verse 2, Verse 3, Chorus, Verse 4, Outro) ووصف أسلوب يذكر `microtonal ornaments` و`tarab` وآلات متعددة، ووسوم مقدمة/خاتمة بآلة نظيفة. هذا يجعل طلب الإفصاح عن 12-TET متوقعًا، وخيار كتل `instrument` متاحًا لا ملزمًا.

## بنية ملفات الإخراج

- **`dsl_01`** (14 ملفًا في الجذر + `.lahn/`): `ajam_f9cb7bf5.txt`، `poem.txt`، `lines.json`، `blueprint_brief.json`، `motif_brief.json`، `plan.json`، `choices.json`، `worksheet.json`، `worksheet_summary.json`، `plan_002.json`، `manifest.json`، `work.abc`، `score.abc`، `score.sidecar.json`، `.lahn/tool_trace.{jsonl,md}`.
- **`dsl_02`** (20 ملفًا في الجذر + `.lahn/`): إضافة إلى أعلاه: `ins_intro.json`، `ins_outro.json`، `lines_extra.json`، `worksheet_extra.json`، `worksheet_extra_summary.json`، `melisma_positions.json`. لا يوجد `compare_work.json` في أي منهما.

## حدود الفحص

- جُميع الاستنتاجات في `outputs_check.md` و`artifact_metrics.json` حتمية من الملفات والسجلات أعلاه، بلا قراءة تفكير أو رسائل (غير متوفرة أصلًا).
- أسباب القرارات (لماذا BPM معين، لماذا إعادة التوليد/الترجمة، كيف نُفّذت التعديلات، التكلفة/التوكنز، صياغة التسليم) تحتاج تصدير الجلستين الخام أو حزم رصد معزولة A/B وفق `docs/دليل-رصد-الجلسات.md`.
