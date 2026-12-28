# فحص المدخلات والمواد — v0.11.0

**آخر تحديث:** 2026-12-28، بعد تنفيذ مجموعتي الرصد A/B واستلام تقاريرهما.
**الالتزام المرجعي:** `9ef3a00` (`v0.11.0`) على `main`.

## ما هو متوفر

| العنصر | الحالة |
|---|---|
| مخرجات الجلستين (`plan.json`، `plan_002.json`، `choices.json`، `lines.json`، `worksheet.json`، `worksheet_summary.json`، `manifest.json`، `work.abc`، `score.abc`، `score.sidecar.json`، الموجزات إن وُجدت) | متوفرة في الاثنتين |
| سجل أدوات المهارة المحلي `.lahn/tool_trace.jsonl` و`.lahn/tool_trace.md` | متوفر: 26 سطرًا (`dsl_01`) و19 سطرًا (`dsl_02`) |
| المدخل `ajam_f9cb7bf5.txt` و`poem.txt` | متوفران في الاثنتين |
| تصدير الجلسة الخام JSON (`info` + `messages`/التفكير/الأوامر الكاملة) | متوفر للجلستين خارج git (`/content/v0110_sessions/v0110_dsl_01.json` و`v0110_dsl_02.json`) وداخل حزم الرصد `sessions/session_v0110.json` |
| اسم النموذج/variant وعدد الرسائل/التوكنز/السياق ونص رسالة التسليم | متوفرة في تصدير الجلسة: `opencode/deepseek-v4.1-flash-free (low)`، 46/47 رسالة، والتسليم في seq 44 (A) وseq 45 (B) |
| لقطة مهارة (`skill_snapshot`) | **غير مضمّنة في تصدير الجلسة**؛ الحزم تحمل نسخة مرجعية من المستودع عند `9ef3a00` (30 ملفًا، `SKILL.md` md5 `98f7b36937c452d40a8fde0724620bf9`) موثّقة في `version_check.md` داخل كل حزمة |

## تطابق الإصدار والمدخل

- تصدير الجلسة لا يحمل لقطة المهارة ولا `VERSION.txt`، لذلك لا يمكن تأكيد تطابق نسخة التشغيل بالبايت من التصدير وحده؛ لقطة الحزم مرجعية من `9ef3a00` (v0.11.0) وأنتجت المخرجات متسقة مع سكربتاتها.
- المدخل `ajam_f9cb7bf5.txt` متطابق بالبايت في الجلستين: SHA-256 `43aa2f43d30259e9548fa5059bac26e18269fce8926849440630b158ae1401b9` (3,362 بايت، 44 بيتًا في 63 سطرًا فعليًا). وهو نفس مدخل v0.9.0.
- `poem.txt` متطابق في الجلستين: SHA-256 `428cb40f32c8c4cc77d8ef614648016f3e7ae480a6a39ce794939da6a5c5d579` (2,537 بايت، 44 بيتًا غير فارغ في 44 سطرًا).
- كلمات الخطة النهائية `plan_002.json` مطابقة لأسطر القصيدة 44/44 في الاثنتين.
- المدخل يحمل 8 وسوم أقسام (Intro, Verse 1, Chorus, Verse 2, Verse 3, Chorus, Verse 4, Outro) ووصف أسلوب يذكر `microtonal ornaments` و`tarab` وآلات متعددة، ووسوم مقدمة/خاتمة بآلة نظيفة. هذا يجعل طلب الإفصاح عن 12-TET متوقعًا، وخيار كتل `instrument` متاحًا لا ملزمًا.

## بنية ملفات الإخراج

- **`dsl_01`** (14 ملفًا في الجذر + `.lahn/`): `ajam_f9cb7bf5.txt`، `poem.txt`، `lines.json`، `blueprint_brief.json`، `motif_brief.json`، `plan.json`، `choices.json`، `worksheet.json`، `worksheet_summary.json`، `plan_002.json`، `manifest.json`، `work.abc`، `score.abc`، `score.sidecar.json`، `.lahn/tool_trace.{jsonl,md}`.
- **`dsl_02`** (20 ملفًا في الجذر + `.lahn/`): إضافة إلى أعلاه: `ins_intro.json`، `ins_outro.json`، `lines_extra.json`، `worksheet_extra.json`، `worksheet_extra_summary.json`، `melisma_positions.json`. لا يوجد `compare_work.json` في أي منهما.

## توزيع الرصد

- نُفّذت مجموعتان معزولتان تمامًا: A على `dsl_01` فقط وB على `dsl_02` فقط، باستخدام `reports/v0110_handoff_A.zip` و`reports/v0110_handoff_B.zip`.
- النماذج: QA1 والتقرير النهائي `opencode/deepseek-v4.1-flash-free#high`؛ QA2 وQA3 `nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b`. الاستخراج الحتمي بلا نموذج.
- تقارير كل مجموعة الخام منسوخة كما هي في `group_A/` و`group_B/`.
- الجلسات الخام بقيت خارج git؛ لا يُرفع أي تصدير خام إلى المستودع.

## حدود الفحص

- الوقائع الحتمية في `outputs_check.md` و`artifact_metrics.json` بنيت من الملفات والسجلات قبل فتح الجلسات.
- أسباب القرارات والتكلفة والتوزيع والتسليم موثقة الآن في `final_report.md` و`verdicts.json` وتقارير المجموعتين.
- لا سماع ولا حكم على جمال اللحن؛ الجلستان على نموذج ومدخل واحدين فلا تعميم.
