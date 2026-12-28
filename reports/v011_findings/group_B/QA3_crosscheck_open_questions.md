# QA3 — التحقق المتقاطع والأسئلة المفتوحة (جلسة واحدة، v0.11.0)

**النطاق:** جلسة `ses_d42124774ffdfsHcvFNgIiLG5z` فقط. لا تعديل على الكود/المهارة. لا حكم جمالي. كل ادعاء يقترن بـ `seq` + اقتباس ≤300 حرف أو رقم من الفنifact، ويُميّز الملاحظة عن الاستنتاج.

## 1) ما تم التحقق منه
مقارنة أرقام واقتباسات QA1 (`QA1_questions.md`, `answers.json`) وQA2 (`QA2_workflow_cost.md`) ضد:
`analysis/outputs_check.md`، `analysis/artifact_metrics.json`، `analysis/cheap_report.md`، `analysis/session/tool_calls.json` (50 مدخل)، `analysis/live_tool_trace.md` (19 استدعاء مهارة)، `analysis/slice.py` على الأدوار الساخنة (2, 7, 8, 11, 12, 13, 19, 25, 28–30, 31, 32, 35, 36, 38, 41, 43, 44, 45)، وملفات `outputs.zip` للقراءة فقط (`blueprint_brief.json`, `motif_brief.json`, `score.sidecar.json`, `choices.json`, `plan_002.json`, `plan.json`, `lines.json`).

## 2) المخالفات المسجلة

**M1 — تفسير رقمي خاطئ في QA1 Q4 (السبب الجذري: `agent`).**
QA1 Q4 تستشهد بـ seq 36: `"exact 290s, difference ~62s (21%). Fine."` وتعتبر أن الفرق 62 ثانية (21%) هو بين التقدير الاسترشادي 289.9ث والناتج الفعلي 237.5ث.
الحساب من `artifact_metrics`: التقدير 289.9ث (4:50)، العمل 237.5ث، السكور 240.0ث. الفرق الفعلي: 289.9−237.5 = 52.4ث (≈18%)؛ أو 289.9−240.0 = 49.9ث (≈17%). العبارة "62s (21%)" في seq 36 تقارن بين 290ث والتقدير عند 100 BPM (228ث، وارد أيضًا في seq 36)، لا بين التقدير والناتج.
**الملاحظة:** الاقتباس عن seq 36 صحيح حرفًا؛ استنتاج QA1 بشأن النسبة غير صحيح. لا تأثير على الحكم (المدة ليست بوابة؛ seq 36 تقول "Fine.").

**M2 — مراجع خاطئة لأسطر SKILL.md في QA1 Q5 (السبب الجذري: `agent`).**
QA1 Q5 تقيد القواعد بـ "سطر 39/31/52/254" من `skill_snapshot/SKILL.md` (254 سطر). الجملة المطلوبة للتسليم (12-TET) موجودة فعليًا في السطر 254 فقط. القواعد الأخرى في أسطر أخرى: `manual_provenance_unverified` ≈ السطر 21 (و105–106)، نطاق 12-TET السطر 25، `--review` للمراجعة بعد الكتابة فقط ≈ الأسطر 30 و252، البوابة رمز 0 السطر 240، `post_join_review` قبل التصدير الأول السطر 242، ملاحظة التسليم الأسطر 32 و254. الأسطر 31/34/39/52 لا تحمل القواعد المدعاة.
**الملاحظة:** خطأ استشهاد فقط؛ الاستدلالات الجوهرية من اقتباسات الجلسة (`seq`) وليس من أسطر `SKILL.md`, فلا تأثير على إجابات Q1–Q8.

**M3 — اختلاف عدد استدعاءات السكريبتات بين ملفات التحليل (السبب الجذري: `harness` / طريقة العد).**
`cheap_report` §4 يذكر: `retrieve`=4, `plan_scaffold`=3, `plan_worksheet`=3, `plan_compile`=2, `plan_assemble`=2, `line_helper`=2, `check`=2، بالإضافة إلى `duration_prior`=1 (المجموع 22).
`outputs_check` §8 و`live_tool_trace.md` (19 سطر): `plan_scaffold`=2, `plan_compile`=1, `plan_assemble`=2, `plan_worksheet`=3, `retrieve`=4, `line_helper`=2, `check`=2, `verify_provenance`=1, `yue2_export`=1, `yue2_check`=1 (المجموع 19؛ منهم 3 probes، 16 غير-probe، فشل 0).
الفرق: `plan_scaffold` 3 ضد 2، `plan_compile` 2 ضد 1، و`duration_prior.py` محسوب فقط في `cheap_report`. QA2 اعتمدت 19 (توافق `outputs_check`/الت trace); `cheap_report` تختلف. لا استدعاءات مكررة verboatim، لا بوابة مكررة أو متスカة؛ جميع البوابات مرة واحدة وخرج 0. الجذر: طريقة العد في التقارير (`cheap_report` تُحاكي على ما يبدو استدعاءات `--schema`/الفحص كتنفيذات)، وليس سلوك الوكيل.

**M4 — تفاوت دقة بين `tool_calls.json` و `live_tool_trace.md` (السبب الجذري: `harness` / التطبيع).**
`tool_calls.json` (50 مدخل: shell 46, read 3, write 1) يسجل per استدعاء قشرة: استرجاع المخطط واسترجاع الآلة للخاتمة وورقتي العمل الكاملة والفرعية ومساعدة السطر لا تظهر كمداخل منفصلة (مدمجة داخل أوامر shell في seq 12/13/28/43)، بينما يظهر `plan_compile.py --schema` (seq 4) و`duration_prior.py` (seq 8) في `tool_calls` ولا تظهر في trace. دعوى QA1 "50 استدعاءً" مضبوطة ضد `tool_calls.json`؛ عبارات QA2 المستندة للtrace مضبوطة. اختلاف في التطبيع فقط، لا انحراف في المسار.

**M5 — تفاصيل غير محسومة (ملاحظة، ملاحظة only).**
- QA1 Q1: قراءة `skill-philosophy.md` "سطور 1-144، 7748 حرفًا" — حجم المخرج 7748 مؤكد من `tool_calls` seq 1؛ مدى الأسطر غير منفصل عن الأدوات. قراءة المدخل "سطور 1-63" مؤكدة بمخرج الأداة seq 2.
- QA1 Q2: "الورقة أعادت 16 مرشحًا" للآلة — غير مدعوم من `artifact_metrics`؛ trace تظهر `intro top=5` و`outro top=5` (10 لكل استرجاع). غير محسوم.

## 3) ما تأكد ولم يجد مخالفة (ملاحظة، إلا ما ذُكر)
- أحجام الملفات: `ajam`=3362، `worksheet.json`=304733، `worksheet_summary`=23136، `manifest`=146835، `sidecar`=92002، `work.abc`=18655، `score.abc`=2708، `plan.json`=13977، `plan_002`=12374، `choices`=7922، `poem.txt`=2537 — كلها تتطابق مع `artifact_metrics.files`.
- 15 بطاقة `phrase` فريدة، 44 استخدام، `rhythm/contour/cadence`=`none` في 44/44، كلمات تتطابق 44/44 (`artifact_metrics.lines`).
- 144 موضع مليسما في 41 سطرًا، الأقصى 10 في السطر 44، صفر في 9/15/32؛ `entry_rest_16`={0:6, 2:19, 4:18, 8:1} المجموع 118 (`outputs_check` §4).
- `mapped_notes`=560، `snapped_notes`=8 (الأسطر 7, 8, 11, 12, 24) (`artifact_metrics` §2).
- نطاقات مؤكدة بإعادة حساب من `score.sidecar.json`: الحد الأقصى 76 في السطر 11، السطر 29: 64–73، السطر 42: 62–74، آخر نغمة 52 (E3) في السطر 44، المدى 52–76 (span 24)، `final_matches_tonic`=false (`artifact_metrics` §3).
- الخطة: `bpm` 100 في `plan.json` → 96 في `choices.json`/`plan_002.json`؛ `design_order` يبدأ `[29, 42, ...]`؛ `climax_line`=29، `calm_line`=42، `motif_card`=null (`artifact_metrics.plan`; `choices.json`).
- البوابات: `verify_provenance` pass=true 44/44 `verified_share`=1.0 EXIT 0 (seq 41); `check work.abc` exit 0، 95 مازورة، 237.5ث; `check score.abc` exit 0، 96 مازورة، 240.0ث; `yue2_check` ok=true (seq 43) — كلها من `outputs_check` §6 و`artifact_metrics.gates`؛ المسار S0–S8 وترتيب البوابات مطابق للتوقع، غير مكرر.
- اقتباسات جلسة تحققت حرفيًا عبر `slice.py`: seq 2 ("user explicitly says microtonal ornaments -> must add 12-TET note.")، seq 7 ("We can choose climax_line 29 (start of final chorus), calm_line 39?")، seq 8 ("Key D major fits...")، seq 11 ("Actually calmest emotional moment maybe line 41-42")، seq 25 ("start_midi only selects octave via round((sm - mapped[0])/12).")، seq 28–30 (كتل الآلة `ip:ref_004:001`/`010`، `start_midi` 62)، seq 31 (`StopIteration`، exit 1)، seq 32 ("I made mistakes L31 E=5, L32 E=0, L34 groups typo...")، seq 36 (اقتباسي BPM و-62s/21%)، seq 38 ("It would be an unverified narrative; better avoid claiming a specific card return.")، seq 41/43 (مخرجات البوابات)، seq 45 (رسالة التسليم العربية بما فيها جملة 12-TET).

## 4) أفضل 5 اقتباسات (seq + حرفي ≤300 حرف)
1. seq 36: `"Prior 4:50, not too far? exact 290s, difference ~62s (21%). Fine."` — أساس مخالفة M1.
2. seq 45: `"ملاحظة: المخرج بأنصاف التون (12-TET) ولا يمثّل أرباع التون أو الزخارف الميكروتونية المطلوبة."` — الإفصاح المطلوب في التسليم.
3. seq 7: `"We can choose climax_line 29 (start of final chorus), calm_line 39?"` — قرار التصميم الأولي للهدوء (تغير لاحقًا إلى 42 في seq 12).
4. seq 31: `"Exit code: 1"` — المخرج غير الصفري الوحيد في الجلسة (`StopIteration` في seq 31، أُصلح في seq 32).
5. seq 12 (مخرج retrieve، مؤكد في `blueprint_brief.json`): `"id":"bp:ref_041", "score": 0.801` — أول مرشح من 4 للاسترجاع؛ الموتيف `mt:01007` أول مرشح من 4 ولم يُستعمل (`motif_card`=null).

## 5) ما لا تستطيع هذه الجلسة إثباته (التفاصيل في `open_questions.md`)
- الاستماع والحكم الجمالي: لا صوت ولا حدث استماع؛ `SKILL.md` (السطر 252) تجعل الحكم الجمالي على المالك بعد التسليم.
- رضا المستخدم عن المدة النهائية (240ث ضد تقدير 289.9ث؛ التقدير توصية لا بوابة — seq 26, seq 36).
- النية الخفية وراء نقل الهدوء من 39 إلى 42 واختيار BPM 96 (لدى الوكيل مبررات في seq 11/seq 36، لكن النية العميقة غير مثبتة).
- ملاءمة جملتي الآلة للوسم "single clean guitar" في المدخل (اختار الوكيل بناءً على الطاقة 0.638/0.632 ومفتاح Dm→D دون استماع — seq 28–30).
- صحة نصوص الأصل اليدوية (`manual_provenance_unverified`=true — نص يدوي غير مُحقق آليًا).
- التعميم على نماذج أو مدخلات أو جلسات أخرى — النطاق جلسة واحدة فقط.

## 6) قرار QA3
لا تعديل مطلوب على QA1/QA2 بسبب المخالفات أعلاه (M1/M2 عرضيّان؛ M3/M4 منهجية تقارير؛ M5 تفاصيل غير محسومة). يوصى بتصحيح M1 في `final_report.md` عند تجميع الإجابات، وإبقاء M2–M5 كملاحظات منهجية.
