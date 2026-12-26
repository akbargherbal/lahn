# فهرس الوثائق

**الإصدار الحالي:** v0.3.1 (2026-12-26) — التفاصيل في `CHANGELOG.md` و`docs/archive/PLAN-v0.3.1.md`.
**البداية السريعة للوكيل:** `SKILL.md` (المصدر التشغيلي الوحيد).

## الوثائق الأساسية السارية

| الملف | ماذا فيه |
|---|---|
| `docs/منهج-التكييف-والبنك.md` | المنهج المعتمد: التكييف قبل التأليف، حدود الوحدات، دورة المكتبي والبنك، و`plan_compile`/`plan_worksheet` |
| `docs/المكتبي-والاسترجاع.md` | مرجع `retrieve.py`: صيغة الحاجة/الرد، الترتيب والتنويع، الطبقات A/C، خريطة الإصلاح، والحدود |
| `docs/الفاحص-والعتبات.md` | مرجع `check.py` و`thresholds.json`: ما يرفض وما يحذّر، `--by-line`/`--compare`، المقام الناعم، ونتائج الاختبار |
| `docs/خطة-تصدير-YuE2-والتحقق.md` | عقد التصدير إلى YuE2 الأصلي، `yue2_export`/`yue2_check`، ودور الفاحص في الوضع الأصلي |
| `docs/مثال-كامل.md` | مثال عملي مصغّر: قصيدة → ورقة خيارات → خطة → `work.abc` → تصدير وفحص `--compare` |
| `docs/data-tiers.md` | طبقات البيانات A (177 قدوة) وB (438) وC (YT500) وسياسة استخدامها |
| `docs/data-inventory.md` | جرد البيانات والأرقام المقيسة ومصادرها |
| `docs/DECISIONS.md` | سجل القرارات المعتمدة |
| `docs/abc_score_fundamentals.md` | مصطلحات اللحن الأساسية |
| `docs/لماذا-يصعب-على-النماذج-اللغوية-كتابة-سكور-ممتاز.md` | خلفية المشكلة وحدود النماذج |
| `docs/BENCHMARK-v0.2.1.md` | قياس أداء استرجاع 44 سطرًا بتحميل بنك واحد (خلفية تاريخية للقياس) |
| `docs/PLAN.example.md` | قالب كتابة خطط الإصدارات |
| `docs/feasibility-study-improving-the-lahn-skill.md` | دراسة جدوى تحسين مهارة لحن (قراراتها نُفّذت في v0.3.0) |

## الأرشيف

خطط المشروع والإصدارات المنفذة في `docs/archive/`:

- الخطة الأصلية للمشروع: `docs/archive/PLAN-master.md` (مؤرشفة؛ تحتوي قرارات قديمة).
- خطط الإصدارات: `PLAN-v0.1.1.md`، `PLAN-v0.2.0.md`، `PLAN-v0.2.1.md`، `PLAN-v0.2.2.md`، `PLAN-v0.2.3.md`، `PLAN-v0.3.0.md`، `PLAN-v0.3.1.md`.
- موجز دراسة الجدوى الأصلي: `feasibility-study-brief-improving-the-lahn-skill.md`.

## تقارير الاختبار

تكتبها الاختبارات في `reports/`:

- `reports/check_test_report.json`
- `reports/retrieve_test_report.json`
- `reports/phase4b_test_report.json`
