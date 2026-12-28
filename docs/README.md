# فهرس الوثائق

**الإصدار الحالي:** v0.9.0 (2026-12-28) — التفاصيل في `CHANGELOG.md` و`docs/archive/PLAN-v0.9.0.md`.
**البداية السريعة للوكيل:** اقرأ `docs/skill-philosophy.md` أولًا (الميزان غير الرسمي والأهداف)، ثم `SKILL.md` (المصدر التشغيلي الوحيد)؛ ولرصد جلسة بقائمة الفلسفة استعمل `docs/قائمة-فحص-الفلسفة.md`.
**قاعدة بقاء الوثائق طازجة:** كل إصدار يحدّث سطر الإصدار الحالي هنا وفي `README.md`، ويضيف خطته إلى الأرشيف، ويحذف النص القديم بدل ترك نسختين، وتتحقق اختبارات `tests/test_skill_docs.py` من الإصدار والروابط والعبارات القديمة.

## الوثائق الأساسية السارية

| الملف | ماذا فيه |
|---|---|
| `docs/منهج-التكييف-والبنك.md` | المنهج المعتمد: المقتطف الكامل وحدة أساسية، التكييف قبل التأليف، حدود الوحدات، دورة المكتبي والبنك، و`plan_worksheet`/`plan_assemble`/`plan_compile` |
| `docs/المكتبي-والاسترجاع.md` | مرجع `retrieve.py`: صيغة الحاجة/الرد، الترتيب والتنويع، الطبقات A/C، خريطة الإصلاح، والحدود |
| `docs/الفاحص-والعتبات.md` | مرجع `check.py`/`review.py` و`thresholds.json`: بوابة الوكيل `--gate`، المراجعة الكاملة و`--by-line`/`--compare` وحارس النسخ، المقام الناعم، ونتائج الاختبار |
| `docs/خطة-تصدير-YuE2-والتحقق.md` | عقد التصدير إلى YuE2 الأصلي، `yue2_export`/`yue2_check`، ودور الفاحص في الوضع الأصلي |
| `docs/مثال-كامل.md` | مثال عملي مصغّر: قصيدة → ورقة خيارات → خطة → `work.abc` → تصدير وبوابة `--gate` ومراجعة `--compare` |
| `docs/data-tiers.md` | طبقات البيانات A (177 قدوة) وB (438) وC (YT500) وسياسة استخدامها |
| `docs/data-inventory.md` | جرد البيانات والأرقام المقيسة ومصادرها |
| `docs/DECISIONS.md` | سجل القرارات المعتمدة |
| `docs/abc_score_fundamentals.md` | مصطلحات اللحن الأساسية |
| `docs/skill-philosophy.md` | **القراءة الأولى في كل جلسة:** فلسفة المهارة والبنك والتكييف، ومن يقرر ماذا، وميزان الحكم على أي تغيير، ومحطة التوقف v0.6.0 |
| `docs/قائمة-فحص-الفلسفة.md` | **قائمة فحص جلسة:** أسئلة نعم/لا مبنية على الفلسفة (هل وصلت للوكيل مادة كاملة أم صواميل؟ هل اختار وكيّف أم كرر قالبًا؟) لتحويل سلوك الجلسة إلى أولويات إصلاح |
| `docs/BENCHMARK-v0.2.1.md` | قياس أداء استرجاع 44 سطرًا بتحميل بنك واحد (خلفية تاريخية للقياس) |
| `docs/PLAN.example.md` | قالب كتابة خطط الإصدارات |
| `docs/feasibility-study-improving-the-lahn-skill.md` | دراسة جدوى تحسين مهارة لحن (قراراتها نُفّذت في v0.3.0) |
| `docs/دليل-رصد-الجلسات.md` | دليل اختيار طريقة رصد جلسة OpenCode: مسح مختصر لسؤال محدد، أو تحقيق شامل للجلسات المعقدة والأعراض المتعددة؛ يستعمل `tools/session_strip.py` للاستخراج الحتمي الرخيص |

## الأرشيف

خطط المشروع والإصدارات المنفذة في `docs/archive/`:

- الخطة الأصلية للمشروع: `docs/archive/PLAN-master.md` (مؤرشفة؛ تحتوي قرارات قديمة).
- خطط الإصدارات: `PLAN-v0.1.1.md`، `PLAN-v0.2.0.md`، `PLAN-v0.2.1.md`، `PLAN-v0.2.2.md`، `PLAN-v0.2.3.md`، `PLAN-v0.3.0.md`، `PLAN-v0.3.1.md`، `PLAN-v0.4.0.md`، `PLAN-v0.5.0.md`، `PLAN-v0.6.0.md`، `PLAN-v0.7.0.md`، `PLAN-v0.8.0.md`، `PLAN-v0.9.0.md`، `PLAN-v0.10.0.md`.
- موجز دراسة الجدوى الأصلي: `feasibility-study-brief-improving-the-lahn-skill.md`.
- الوثيقة الفلسفية السابقة: `لماذا-يصعب-على-النماذج-اللغوية-كتابة-سكور-ممتاز.md` (أُرشفت وحلّت محلها `docs/skill-philosophy.md`).

## أدوات مساندة

- `scripts/tool_trace.py` — يسجّل استدعاءات أدوات المهارة تلقائيًا في `.lahn/tool_trace.jsonl` ويحدّث شريط `.lahn/tool_trace.md` (يبدأه `plan_scaffold.py --out` في جذر تشغيل الجلسة): الزمن والخروج، رسالة فشل مختصرة ≤300 حرف، الخيارات و`probe`، وملخص بالفجوة والاستدعاءات الفاشلة والسكربتات التي لم تظهر.
- `tools/session_strip.py` — استخراج حتمي رخيص من تصدير جلسة OpenCode (أدوات/سكربتات + زمن/توكنز) بلا نموذج ولا وكلاء.

## تقارير الاختبار

تكتبها الاختبارات في `reports/`:

- `reports/check_test_report.json`
- `reports/retrieve_test_report.json`
- `reports/phase4b_test_report.json`

## تقارير التحقيق

- `reports/v031_handoff.zip` — **تحقيق شامل لجلسة lahn v0.3.1 (2026-12-27)**: حزمة موثقة (الجلسة الخام، التحليل الرخيص، تقارير `SA1`–`SA4`، `final_report.md`، `deviations.json`، `open_questions.md`، وتوزيع النماذج حسب الجهد). كلفت كثيرًا (62 استدعاءً، ~560s، ~307KB مخرجات أدوات، ذروة سياق 170k) وتُحفظ مرجعًا لأي تحسين لاحق للمهارة.
- `reports/v050_findings/` — تقارير رصد جلسة v0.5.0 (SA1–SA4، `final_report.md`، `deviations.json`، `open_questions.md`).
- `reports/v060_findings/` — **خط أساس v0.6.0 لتقليل تكلفة v0.8.0**: فيه `reports/v060_findings/expected_path_v0.6.0.md` (كُتبت قبل فتح الجلستين)، `reports/v060_findings/outputs_check.md`، وتقرير الدمج `reports/v060_findings/final_report.md`، و`reports/v060_findings/deviations.json`، و`reports/v060_findings/v080_candidates.md`، و`reports/v060_findings/philosophy_checklist_review.md` (تعبئة قائمة فحص الفلسفة وترتيب الإصلاحات بميزانها)، و`reports/v060_findings/open_questions.md`، وتقارير المجموعتين المستقلتين كاملتين في `reports/v060_findings/group_A/` و`reports/v060_findings/group_B/`. كل مجموعة رأت جلسة واحدة فقط؛ الأنماط المتكررة في الجلستين موسومة `both` وما ظهر في واحدة `single`.
- `reports/v060_handoff.zip` — **حزمة المنسّق لرصد جلستي v0.6.0 على جهاز آخر** (مثل `reports/v050_handoff.zip`) وفيها `reports/v060_handoff_A.zip` و`reports/v060_handoff_B.zip` منفصلتان تمامًا: كل مجموعة وكلاء ترى جلسة واحدة فقط ولا تعرف الأخرى؛ لكل حزمة جلستها ومخرجاتها والتقرير الرخيص الحتمي وفحص مخرجاتها وخطة SA1–SA4/HP1–HP8 (تفكير عالٍ: DeepSeek V4.1 Flash المجاني من OpenCode؛ متوسط: NVIDIA super). اكتمل التحقيق المستقل للمجموعتين ودُمجت النتائج في `reports/v060_findings/`.
- `reports/v080_validation.md` — **تحقق v0.8.0:** إعادة تشغيل حتمية على مخارج جلستي v0.6.0 المحفوظة (تساوي `worksheet.json` الكامل، تطابق `work.abc`/manifest بالبايت، أحجام ملخص الاختيار/compile، قياسات زمن استرشادية، وحدود عدم ادعاء توفير الجلسة قبل تجربة المالك).
- `reports/v080_findings/` — **اختبار فرضيات v0.9.0 على جلستي v0.8.0:** تحقيق فقط بمجموعتين مستقلتين A/B (كل مجموعة رأت جلسة واحدة)، مع `inputs_check.md`، `expected_path_v0.8.0.md`، `hypotheses_v0.9.0.md`، `outputs_check.md`، `artifact_metrics.json`، `final_report.md`، `verdicts.json`، `v090_candidates.md`، `open_questions.md`، وتقارير المجموعتين كاملة في `group_A/` و`group_B/`. الأنماط المشتركة موسومة `both` والمنفردة `single`؛ لا متوسط أرقام ولا تغيير على المهارة/البنك/العتبات.
- `reports/v080_handoff.zip` — **حزمة المنسّق لاختبار فرضيات v0.9.0 على الجهاز الآخر** (ومعها `reports/v080_handoff_A.zip` و`reports/v080_handoff_B.zip` المستقلتان): لكل مجموعة جلستها ومخرجاتها وفحص مخرجاتها والأدوات الحتمية وخطة HA1–HA4 (جهد عالٍ: DeepSeek 4.1 Flash؛ متوسط/منخفض: NVIDIA Nemotron 3.5 Super). اكتمل التحقيق المستقل ودُمجت النتائج في `reports/v080_findings/`.
- `reports/v090_validation.md` — **تحقق v0.9.0:** إعادة تشغيل حتمية لمخططات v0.6.0/v0.8.0 المحفوظة (المخططات بلا قفلات تبقى مطابقة بالبايت؛ مخططات ذات قفلات تسجّل تحويل السلّم فقط مع بقاء البوابات خضراء)، وفخاخ W1–W5، دون أي ادعاء توفير توكنز/وقت قبل تجربة المالك.
