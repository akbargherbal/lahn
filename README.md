# لحن — مستودع العمل

**تاريخ التجميع:** 2026-12-24 · **آخر تحديث:** 2026-12-30
**المستودع:** `https://github.com/akbargherbal/lahn` (خاص، `main`) — انسخه على أي VM جديدة.
**الهدف:** مهارة/خط إنتاج يخرج منه الوكيل **سكور غناء حيّ** (ABC + `w:`) لا بليدًا — ثم لاحقًا قاعدة بيانات تدريب لنموذج لغوي يكتب السكور.
**الحالة الحالية:** الإصدار **v0.17.0** (ورقة الخيارات تعطي كل تشغيل بذرة `header.seed` عشوائية افتراضيًا لكسر تساوي الترتيب فقط مع تثبيتها بـ`--seed`/`seed`، وتستبعد تلقائيًا مراجع القصيدة نفسها بعد تطبيع النص العربي وتسجّل `header.excluded_refs`؛ أُزيلت معرّفات البطاقات الحقيقية من المثال والوثائق الإنتاجية واستُبدلت بمعرّفات `P1`…`P9`/`I1`…`I4` مع حارس اختبارات؛ ووُحّد قراءة/تصدير المفاتيح المقامية فصار `D Kurd`/`D Nahawand`/`D Hijaz`/`Dphr` إلى قياسي صغير و`D Ajam` إلى كبير مع حفظ `K:` الكامل وإظهار النقل في الـsidecar؛ لا تغيير في البنك أو العتبات أو البوابة أو المنطق الموسيقي أو محطتَي v0.15.0/v0.6.0). الإصدار **v0.16.0** أضاف تصدير claude.ai المنفصل بحزمة `lahn.zip` المضغوطة؛ و**v0.15.0** أضاف مثال «قمر بغداد» بمقارنة الطريق الجيد مقابل الضعيف؛ و**v0.14.0** أضاف لوحات الإعادة والجواب المرفق وحقائق المدد وحزمة وثائق الإنتاج، و**v0.13.0** أضاف ورقة الخيارات الحية، و**v0.12.0** نظّف تعفن التثبيت وأصلح خللَي الصدق، و**v0.11.0** أضاف خط الآلة الاختياري، و**v0.6.0** أول محطة توقف (تقييم المالك 7.5–8/10 بعد تجربتين).

**ابدأ من هنا:** للقارئ الجديد الذي لا يعرف المهارة: `docs/ai_agent_workflow.md` (كيف ينتج الوكيل السكور من برومبت المستخدم حتى التسليم). وللعامل على المشروع: `docs/skill-philosophy.md` (الميزان غير الرسمي وأهداف المهارة — يُقرأ في كل جلسة) ثم `SKILL.md` (المصدر التشغيلي الوحيد) ثم `docs/README.md` (فهرس الوثائق)؛ ولرصد جلسة بقائمة الفلسفة استعمل `docs/قائمة-فحص-الفلسفة.md`.
**الخطوة القادمة بعد v0.17.0:** تبقى أسئلة قرار المالك/خط الإنتاج في سياسة `copy_guard` وموضع توثيق سبب تغيير `start_midi` وربط سجل الاستعمال بالورقة؛ ولم تُجرَّب بعد جلسة كتابة/سماع حقيقية على v0.17.0؛ محطة v0.15.0 الحالية محفوظة مع مكاسب v0.6.0.

---

## ١) وش داخل المستودع

| المسار | المحتوى |
|---|---|
| `SKILL.md` | **مهارة «لحن» المثبَّتة:** مسار واحد من ست خطوات (هيكل → ورقة خيارات للقراءة فقط → اختيار يدوي عبر `plan_assemble.py` → ترجمة/تحقق → بوابة `check.py --gate` → تصدير)؛ مع تحويل السلّم `scale_map`، وفصل مراجعة خط الإنتاج `review.py` عن حلقة الوكيل |
| `docs/skill/` | **حزمة الإنتاج المثبتة:** `دليل-الكتابة.md`، `مرجع-الأدوات.md`، `بطاقات-البنك.md`، و`مثال-كامل.md`؛ بقية وثائق `docs/` و`bank/README.md` و`refs/README.md` مراجع تطوير في المستودع فقط |
| `docs/README.md` | **فهرس الوثائق السارية**: من أين تبدأ، الوثائق الأساسية، الأرشيف، وتقارير الاختبار والتحقيق |
| `docs/ai_agent_workflow.md` | **شرح مبسّط للقارئ الجديد:** رحلة الوكيل من استلام برومبت `@@lahn` حتى التسليم، مرحلة بمرحلة مع السكربتات والمخرجات (مرجع مستودع فقط) |
| `docs/skill-philosophy.md` | **القراءة الأولى:** فلسفة البنك والتكييف، التشبيهات، من يقرر ماذا، ميزان أي تغيير، ومحطة التوقف v0.15.0 الحالية الحافظة لمكاسب v0.6.0 |
| `docs/قائمة-فحص-الفلسفة.md` | **قائمة فحص جلسة بميزان الفلسفة:** هل وصلت للوكيل مادة كاملة أم صواميل؟ هل اختار وكيّف أم كرر قالبًا؟ وكيف تترتب الإصلاحات على الإجابات |
| `docs/منهج-التكييف-والبنك.md` | المنهج المعتمد: المقتطف الكامل وحدة أساسية، التكييف قبل التأليف، حدود الوحدات، دورة المكتبي والبنك، `plan_scaffold`/`worksheet`/`assemble`/`compile` |
| `docs/المكتبي-والاسترجاع.md` | مرجع `retrieve.py`: صيغة الحاجة/الرد، الترتيب والتنويع، الطبقات A/C، خريطة الإصلاح، والحدود |
| `docs/الفاحص-والعتبات.md` | مرجع `check.py`/`review.py` و`thresholds.json`: بوابة الوكيل `--gate`، المراجعة الكاملة و`--by-line`/`--compare` وحارس النسخ، المقام الناعم، ونتائج الاختبار |
| `docs/خطة-تصدير-YuE2-والتحقق.md` | عقد التصدير إلى YuE2 الأصلي، `yue2_export`/`yue2_check`، ودور الفاحص في الوضع الأصلي |
| `docs/مثال-كامل.md` | مثال «قمر بغداد» الكامل (24 سطرًا): مقارنة الطريق الجيد بالطريق الضعيف من القصيدة → الورقة → `choices.json` → `work.abc` → التصدير/البوابة/المراجعة، مع الأدلة والحدود |
| `docs/دليل-رصد-الجلسات.md` | دليل رصد جلسة OpenCode (مسح مختصر أو تحقيق شامل) مع `tools/session_strip.py` للاستخراج الحتمي وسجل `.lahn/tool_trace.*` للجلسات الجديدة |
| `docs/data-tiers.md` | طبقات البيانات A (177 قدوة) وB (438) وC (YT500) وسياسة استخدامها |
| `docs/data-inventory.md` | جرد البيانات والأرقام المقيسة ومصادرها |
| `docs/DECISIONS.md` · `CHANGELOG.md` · `PROGRESS.md` | سجل القرارات، تغييرات الإصدارات، وحالة التنفيذ الحالية |
| `docs/abc_score_fundamentals.md` | مصطلحات اللحن الأساسية |
| `docs/BENCHMARK-v0.2.1.md` · `docs/feasibility-study-improving-the-lahn-skill.md` | قياس أداء قديم (خلفية تاريخية)، ودراسة الجدوى التي نُفّذت قراراتها في v0.3.0 |
| `docs/PLAN.example.md` | قالب كتابة خطط الإصدارات |
| `docs/مشكلة-مفتوحة-Ins-الآلة.md` | **مغلقة في v0.11.0:** كيف حُجب صوت الآلة `Ins` منذ v0.1.1 حتى v0.10.0، وأثره مقابل `REF.abc`، ومعايير إغلاقه، وملخص الحل المنفذ |
| `docs/archive/` | خطة المشروع الأصلية وخطط الإصدارات المنفذة (`PLAN-v0.1.1.md` … `PLAN-v0.17.0.md`) والوثيقة الفلسفية السابقة |
| `scripts/` | أدوات التشغيل والبناء والاختبار: `abclib.py` (قراءة/كتابة ABC + تقطيع + مزايا)، `retrieve.py` (المكتبي)، `plan_scaffold.py`، `duration_prior.py`، `plan_worksheet.py`، `plan_assemble.py`، `plan_compile.py`، `verify_provenance.py`، `check.py`، `line_helper.py`، `yue2_export.py`/`yue2_check.py`/`yue2_abc.py`، `copy_guard.py`، `usage_log.py`، `tool_trace.py` (سجل الأدوات المحلي)، و`review.py` (مراجعة خط الإنتاج بعد الكتابة). وأدوات البناء `intake.py`/`bank.py`/`stats.py`/`intake_c.py`/`bank_c.py`/`instrument_bank.py`/`yt500_lyrics.py`/`corrupt.py`/`phase4b_*.py` مع اختباراتها |
| `tools/session_strip.py` · `tools/package_claude.py` | استخراج حتمي رخيص من تصدير جلسة OpenCode؛ وباني حزمة claude.ai المضغوطة من شجرة التشغيل المنسوخة (أداة مستودع فقط) |
| `thresholds.json` | عتبات الحيوية من مجموعة البناء فقط (تقسيم 80/20 حسب `lyric_group_id`: 90 قصيدة/148 مرجعًا بناء، 22/29 اختبار) — لا مقام ولا B/C |
| `reports/` | تقارير الاختبار (`check_test_report.json`، `retrieve_test_report.json`، `phase4b_test_report.json`) وتقارير رصد الجلسات (`v031_handoff.zip`، `v050_findings/`، و`v060_findings/` مع تقريرَي المجموعتين المستقلتين والدمج ومرشحات v0.8.0) و`v080_validation.md` و`v090_validation.md` و`v010_validation.md` و`v011_validation.md` و`v012_validation.md` و`v013_validation.md` و`v014_validation.md` و`v015_validation.md` و`v016_validation.md` و`v017_validation.md` (إعادة التشغيل الحتمية لتحقق v0.8.0 وv0.9.0 وv0.10.0 وv0.11.0 وv0.12.0 وv0.13.0 وv0.14.0 وv0.15.0 وv0.16.0 وv0.17.0) و`v011_skill_audit.md` (جرد ما يُثبَّت في المهارة) |
| `install.sh` | **تنصيب المهارة في مشروع OpenCode:** `--project DIR` أو `--global` أو `--list` أو `--force`؛ ينسخ ملفات التشغيل فقط. و**`--claude [--out FILE]`** يبني حزمة `lahn.zip` مضغوطة لـclaude.ai |
| `tests/` | اختبارات التنصيب والتوثيق ومحطة التوقف واستخراج الجلسة (`test_install.py`، `test_skill_docs.py`، `test_checkpoint_v060.py`، `test_session_strip.py`) |
| `refs/` | **مراجع طبقة A:** 177 سكور ABC غنائي مع `w:` + json لكل مرجع + `excerpts.jsonl` (9,204) + `intake_report.json` + `README.md` |
| `bank/` | **بنك الوحدات المفهرس:** 38,547 بطاقة طبقة A (`cards.jsonl`: أقواس/قوالب إيقاع/كنتور/مقتطفات/موتيفات/قفلات) + 54,084 بطاقة طبقة C من YT500 (`cards_c.jsonl`: موتيف/قفلة/إيقاع/مقتطف بكلمات موثوقة) + 8,837 بطاقة `instrument_phrase` (`instrument_cards.jsonl` من A وC لخط الآلة الاختياري) + `bank_report*.json` و`instrument_bank_report.json` و`README.md` |
| `scores/phase4b/` | **مخرجات المرحلة 4ب + طقم A/B:** 5 قصائد جديدة، نسخ جديدة/قديمة، سجلات المكتبي، تقارير الفحص والأصل، ومعاينات A/B العمياء (`ab/` — 10 mp3 + كلمات + نموذج إجابات + `blind_map.json`) |
| `data/177_abc_lyrics_dataset_enriched.pkl` | الداتاست المخصّب: 177 تراك (كلمات + محاذاة + نوتات + كوردات + أقسام) — 8.6MB |
| `data/snapshots/` | لقطات فهارس GCS وقت الجلسة: `yt500_index.json`، `v3_arabmaqamrock_index.json` |
| `track/` · `db/` · `analysis/` | تراكنا المرجعي الكامل، قاعدة المحاذاة وسكربتاتها، وسكربتات الاستكشاف والمخرجات |

---

## ٢) تنبيه مهم: فيه تشغيلان لـ SheetSage2 لتراكنا

| | `track/` (المجلد المحلي) = v3 zip على GCS | الـpkl (الصف 106) = `five_stars/v1/transcripts/982e3dca…/` |
|---|---:|---:|
| نوتات الغناء (`melody_vocal.lab`) | **493** | **467** |
| `beat.lab` / `downbeat.lab` | 511 / 133 | 490 / 126 |
| `chord.lab` / `structure.lab` | 156 / 18 | 146 / 17 |
| `score.abc` | Q=104 | Q=100 (126 مازورة) |

- المحاذاة في الـpkl (`alignment_lines/words`) محسوبة على تشغيل الـ**467**، لذلك قارنّا `db/` (المبني على تشغيل الـ493) بالـpkl وطلع الفرق في **التوقيت فقط** (MAE 1.18 ثانية عند بدايات الكلمات، 34% ضمن 0.5 ثانية، ينمو الفرق إلى ~3 ثوانٍ في الـOutro؛ الربط الدلالي 100% نفسه: 28 سطرًا و134 كلمة). السبب توقيت `melody_vocal.lab` نفسه مو خوارزمية المحاذاة.
- `kurd_antara_mullaq_21072026_007_982e3dca.zip` (6.8MB) نسخة أصلية مضغوطة لنفس محتوى `track/` → لم نكررها.

---

## ٣) ملخص الاكتشافات المهمة (تفاصيلها في `docs/data-inventory.md`)

1. **المقامات في الـ177 أسماء برومبت لا قياس**: 177/177 سكورات مينور، 0/177 ثالثة كبيرة أقوى من الصغيرة، b2 ≈ 0% حتى في 49 تراك «هجاز». فحص الصوت بـCQT لخمسة تراكات طلع كله مينور كذلك → Suno ما التزم بالمقام، وSheetSage2 نقل ما سمعه. **القرار:** المقام ملاحظة ناعمة فقط، لا يرفض سكورًا؛ لا ثوابت مقامية في الفحص.
2. **الـ177 = 4,992 سطرًا، 84,609 نوتة غناء، 24,292 كلمة، 112 قصيدة**: تصلح بنك لحن بغض النظر عن الوسم.
3. **`TRANSCRIPTS/v3_arabmaqamrock_dataset`**: 438 تراك zip من نفس أغاني Suno، بدون كلمات/محاذاة؛ الـ177 عندنا مجموعة فرعية مخصّبة منها بتشغيل SheetSage2 مختلف.
4. **`TRANSCRIPTS/YT500/YT500`**: 495 أغنية بوب عربية حقيقية (30 فنانًا)؛ الترانسكربشن: **491 ABC**، 25 shard JSON، **266,971 نوتة غناء**، سرعة وسيط 90 (70–133). **لكن ما فيها كلمات ولا `w:`** → يُستخرج صوت الغناء وتُحاذى الكلمات من `lyrics/latest/lyrics.db.gz` أو ASR.
5. **قاعدة الكلمات** `gs://akbar-december-2024-backup/lyrics/latest/lyrics.db.gz`: 2,645 أغنية، 1,651 بكلمات، 1,111 متزامنة.

---

## ٤) مصادر GCS (لإعادة التحميل)

```
gs://akbar-december-2024-backup/
├── TRANSCRIPTS/
│   ├── five_stars/v1/                             ← نسخة موحّدة (2026-12-25) للـ177 كاملة
│   │   ├── transcripts/<uuid>/                    (المطابق للـpkl: 467 نوتة لتراكنا)
│   │   ├── derived/a1/<uuid>/words.json           (محاذاة 177 تراك)
│   │   ├── corpus/{lyrics.jsonl, manifest.jsonl, audit.json}
│   │   ├── audio/{Ajam,Hijaz,Kurd,Nahawand}.tar
│   │   └── transcripts.zip
│   ├── v3_arabmaqamrock_dataset/                  (438 zip + _index.json)
│   └── YT500/
│       ├── _index.json, _manifest.jsonl
│       └── YT500/abc/shard-01..25.json            (ABC + ميتاداتا 495 تراك)
│           YT500/shard-01..25/<id>.tar.gz
├── OSTRIS_Arabic_Suno_Finetuning/
│   └── v3_arabmaqamrock_dataset.zip               (2.36GiB؛ 438 mp3 + 438 txt = كلمات طبقة B)
├── arabmaqamrock/datasets/five_stars/v1/
├── yt_top_500_music_playlist/{audio,metadata,transcripts}/
└── lyrics/latest/lyrics.db.gz
```

**الطبقات (تفصيلها في `docs/data-tiers.md`):** A = 177 تراكًا (قدوة، `refs/` والعتبات)؛ B = 438 (تشمل الـ177، توسيع البنك؛ كلماتها في OSTRIS ومحاذاتها للـ177 فقط)؛ C = YT500 (491 ABC بشرية؛ بطاقات في `bank/*_c.jsonl` تُقرأ بجانب A ولا تمسّ `refs/` أو العتبات).

أمثلة إعادة تحميل:

```bash
# YT500: ملفات ABC المجمّعة (4.7MB)
gcloud storage cp 'gs://akbar-december-2024-backup/TRANSCRIPTS/YT500/YT500/abc/shard-*.json' yt_abc/
# فهرس YT500 + فهرس v3
gcloud storage cp 'gs://akbar-december-2024-backup/TRANSCRIPTS/YT500/_index.json' .
gcloud storage cp 'gs://akbar-december-2024-backup/TRANSCRIPTS/v3_arabmaqamrock_dataset/_index.json' .
# قاعدة الكلمات
gcloud storage cp 'gs://akbar-december-2024-backup/lyrics/latest/lyrics.db.gz' . && gunzip lyrics.db.gz
# ترانزكربت تراكنا (النسخة المطابقة للـpkl — من النسخة الموحّدة)
gcloud storage cp -r 'gs://akbar-december-2024-backup/TRANSCRIPTS/five_stars/v1/transcripts/982e3dca-3146-43b6-9c73-e2a810c128a6/' transcript_467/
# zips v3 لأي تراك
gcloud storage cp 'gs://akbar-december-2024-backup/TRANSCRIPTS/v3_arabmaqamrock_dataset/<name>.zip' .
```

---

## ٥) مستودع خارجي

`/content/arabmaqamrock` مستودع git قائم بذاته (remote: `https://github.com/akbargherbal/arabmaqamrock.git`، آخر commit وقت التجميع `2d84f43`، شجرة العمل نظيفة). لم ننسخه هنا. ملفاته المهمة:
- `check_abc.py` — فاحص البنية/الملمس/الأصالة الحالي.
- `docs/plans/five-stars-abc-corpus.md` و`docs/plans/v3-arabmaqamrock-transcription.md`.
- `scores/llm_score_writer/` — سكورات قديمة كتبها الوكيل (للاختبار).

---

## ٦) وين وقفنا والخطوة الجاية

- **المراحل 1–4 مكتملة:** `refs/` (177 مرجعًا، 84,609 نوتة، 4,992 سطرًا، 9,204 مقتطفًا)، `bank/` (38,547 بطاقة A + 54,084 بطاقة C)، `thresholds.json` من البناء فقط، `check.py` (29/29 مرجعًا مقبول بنيويًا، 203/203 عيبًا مرفوض، 12/12 بذرة رتابة مُلتقطة)، `retrieve.py` (71/71 + 25 CLI)، `scores/phase4b/` (طقم A/B بشري جاهز؛ 108/108 اختبار).
- **الإصدارات (التفاصيل في `CHANGELOG.md` و`docs/archive/PLAN-v*.md`):**
  - `v0.1.1`–`v0.2.3`: إصلاح العقد والفحص، طبقة C، تقدير المدة/الـBPM، `--compare`، المثال الكامل، والتحقق من الأصل.
  - `v0.3.0`–`v0.4.0`: pilots اختيارية، تفضيل الطول المطابق، حصص بنك صادقة، `--lines`/`--summary`/`--brief`، `--schema`، وقواعد المدة/السكتات.
  - `v0.5.0`: تحذيرا `duration_far_from_prior` و`trailing_padding_high` الاستشاريان، ووضوح أن `full_bank` وسم أصل لا هدف.
  - `v0.6.0`: المقتطف الكامل وحدة أساسية، تحويل السلّم `scale_map`، فصل بوابة الوكيل `check.py --gate` عن مراجعة خط الإنتاج `review.py`، حذف قاعدة التنويع داخل السكور، موجزات اختيارية، `plan_assemble.py` و`design_order` — **محطة التوقف**.
  - `v0.7.0`: تأصيل `docs/skill-philosophy.md` كقراءة أولى، تسجيل محطة v0.6.0 واختبار حراسة، سجل أدوات محلي `.lahn/tool_trace.*` + `tools/session_strip.py`، رصد جلستي v0.6.0 بمجموعتين مستقلتين ثم دمجهما (`reports/v060_findings/`)، وتنظيف الوثائق.
  - `v0.8.0`: ملخص ورقة اختيار مهيكل محدود (`--summary --brief` سقف 24KB) مع بقاء الورقة الكاملة كما هي، كاش البنك/مصادر وتسريع الحساب، ملخص `plan_compile --compact` عند الكتابة، رسائل assemble/compile عملية وعقد fit (`strict`/`cycle` فقط؛ `trim`/`tile` معاينات)، مرجع سريع وحقول البنك (`unit_type`)، و`reports/v080_validation.md`.
  - `v0.9.0`: إعادة استعمال بطاقة المقتطف كاملة (بلا إلزام)، خيار `join_lines` الاختياري لضمّ الأسطر داخل المازورة (الافتراضي محفوظ)، توضيح الموتيف/العودة كتوثيق لا توليد، تحويل سلّم القفلة مع رفض واضح للخارج و`chromatic` صريح، وتحسين سجل `.lahn` (جذر الجلسة، خطأ مختصر، flags/probes، ملخص failed/not_seen/span)، مع `reports/v090_validation.md`.
  - `v0.10.0`: أصل من عمليات الترجمة فقط مع وسم الأصل اليدوي `manual_provenance_unverified`، مقارنة نسخ حساسة للسلّم استشارية `scale_robust_matches` (بلا تغيير `ok`/الرموز/البوابة)، توضيح 12-TET وأرباع التون وجملة تنبيه شرطية، ملاحظة `final_cadence` و`cadence_context` استشارية، مثال كامل مطابق لترجمته (`rest_share_estimate: 0.1875`)، تثبيت `review.py`/`docs/الفاحص-والعتبات.md` مع حد المستودع فقط وفحص تثبيت، وتنظيف نص `1–3` من المكتبي والمولّد وبطاقات المقتطف مع ثبات الترتيب، مع `reports/v010_validation.md`.
  - `v0.11.0`: خط آلة اختياري من البنك (`Ins`) بكتل مستقلة ومقدمة/فاصل/خاتمة/ردّ، استرجاع وورقة خيارات اختياريان، ملف عمل ثنائي الصوت وتصدير وفحص بنيوي للصوتين، وحل مشكلة `Ins` المفتوحة، مع بقاء المسار الغنائي الافتراضي مطابقًا، و`reports/v011_validation.md`.
  - `v0.12.0`: تنظيف تعفن التثبيت حسب جرد `reports/v011_skill_audit.md` (حذف `lines_pilot.py`، تحديث `refs/README.md`، إزالة سطور حالة متقادمة، توضيح مواضع المليسما 1-based)، إصلاح قراءة `copy_guard` لصوت `Vocal` في السكور ثنائي الصوت، وجعل `scale_map` في ورقة الخيارات يحمل مصدره ويعلّم الغياب كافتراضي قديم، وتحديث المثال الكامل لمقتطف بنكي حقيقي، مع `reports/v012_validation.md`.
  - `v0.13.0`: ورقة خيارات حية للقراءة فقط (`phrase_cards` ببطاقات كاملة ووصف موسيقي وقيم خام وترشيح مختلط معلّل و`--more`، بدايات طبيعية من تحويل السلّم، أجوبة نفس المسار والوزن مرفقة واختيارية، وقراءة وفرص إعادة استعمال)، مع إعادة كتابة وثائق الورقة بحجم مماثل أو أقل وحرّاس ضد الذوق الخفي والقواعد المفروضة، وتقرير `reports/v013_validation.md`.
  - `v0.14.0`: لوحات إعادة واعرة بفترة التكرار مع خيارات إعادة اختيارية، جواب مرفق جاهز للنسخ إلى `instrument` بدون كتابة آلية، حقائق مدد خام (`duration_profile`) للعرض، سقف ملخص صارم 24,000 حرف مع حفظ كل المعرّفات وتفاصيل كاملة في `worksheet.json`، حزمة وثائق إنتاج مثبتة تحت `docs/skill/` مع إبقاء وثائق التطوير في المستودع فقط، وإعادة كتابة `SKILL.md` كمسار واحد لقارئ جديد، وتقرير `reports/v014_validation.md`.
  - `v0.15.0`: استبدال المثال القديم بمثال «قمر بغداد» الكامل بمقارنة الطريق الجيد مقابل الضعيف (بقي السكور الجيد طريقًا جيدًا لا معيارًا، مع حدوده)، توضيح وصف الأسلوب/الوسوم/الكلمات الثابتة وإضافة موسيقى بين الأبيات، تقديم البطاقات مادة خام والورقة مكتبة خيارات، إعادة كتابة `SKILL.md` كدليل واحد، تنسيق الوثائق الإنتاجية، تحسين قراءة الملخص الطويل داخل سقف 24,000 حرف، وتقرير `reports/v015_validation.md`.
  - `v0.16.0`: تصدير claude.ai منفصل (`install.sh --claude`) بحزمة `lahn.zip` فيها ملفات البنك الثلاثة `.gz` والمراجع في `refs.jsonl.gz` مع قراءة السكربتات للشكلين عبر قارئ مشترك دون فكّ؛ تثبيت OpenCode والبنك المصدر يبقيان عاديَّين كما في v0.15.0، و`version` ينتقل إلى `metadata`، مع تقرير `reports/v016_validation.md`.
  - `v0.17.0`: بذرة حتمية للورقة (`--seed`/`seed`) لكسر تساوي الترتيب فقط في لوحات المقتطفات وقوائم الآلة مع تسجيلها في `header.seed`، واستبعاد مراجع القصيدة نفسها بعد تطبيع النص العربي وتسجيلها في `header.excluded_refs`، وإخفاء معرّفات البطاقات الحقيقية من المثال والوثائق الإنتاجية بمعرّفات مستبدلة مع حارس اختبارات، وتوحيد قراءة/تصدير المفاتيح المقامية (`D Kurd`→`Dm` صغيرًا و`D Ajam`→`D` كبيرًا، حفظ `K:` الكامل وإظهار النقل في الـsidecar)، مع تقرير `reports/v017_validation.md` — **الإصدار الحالي**.
- **المتبقي:** اختبار A/B البشري للمرحلة 5 (طقم `scores/phase4b/ab/` جاهز)، وأسئلة المالك/خط الإنتاج المفتوحة في `docs/ملاحظات-الإصدار-القادم.md`، ثم **هدف الإصدارات القادمة: تكلفة أقل وسرعة أكثر** مع الحفاظ على محطة v0.15.0.
- **مصنع البيانات (الاتجاه الأكبر):** توليد أزواج (كلمات → سكور) بدورة البنك والتكييف + سجل أصل + فاحص كبوابة + عينة سماع صغيرة.

---

## ٧) ملاحظات تشغيل

- حساب GCS: `ghurbal.akbar@gmail.com` — استخدم `gcloud storage` (لا `gsutil`). الجهاز CPU فقط (لا GPU)؛ التدريب لاحقًا يحتاج GPU خارجه.
- أرقام المحاذاة/الـpkl في `docs/data-inventory.md` مقيسة في جلسة 2026-12-24.
- تشغيل الاختبارات: `python3 -m unittest discover -s scripts -p 'test_*.py'` و`python3 -m unittest discover -s tests -p 'test_*.py'` (بعض اختبارات الفحص/المرحلة 4ب أطول).

---

## ٨) تنصيب المهارة (`install.sh`)

ملف `install.sh` واحد ينسخ **ملفات التشغيل فقط** إلى مجلد مهارة OpenCode:

```bash
bash install.sh --project path/to/a/project   # ينشئ المشروع إن لم يوجد، ثم يثبّت في .opencode/skills/lahn/
bash install.sh --global                      # يثبّت في ~/.config/opencode/skills/lahn/
bash install.sh --list                        # يعرض ملفات التشغيل ولا ينسخ شيئًا
bash install.sh --project path/to/a/project --force   # يستبدل تثبيتًا سابقًا غير فارغ
bash install.sh --claude [--out lahn.zip] [--force]   # يبني حزمة claude.ai مضغوطة (الافتراضي ./lahn.zip)
```

- **ماذا ينسخ؟** `SKILL.md`، حزمة وثائق الإنتاج `docs/skill/*.md` (`دليل-الكتابة.md`، `مرجع-الأدوات.md`، `بطاقات-البنك.md`، `مثال-كامل.md`)، أدوات التشغيل (`scripts/abclib.py`، `retrieve.py`، `check.py`، `review.py`، `line_helper.py`، `plan_scaffold.py`، `duration_prior.py`، `plan_worksheet.py`، `plan_assemble.py`، `plan_compile.py`، `verify_provenance.py`، `tool_trace.py`، `copy_guard.py`، `usage_log.py`، `yue2_*.py`)، `thresholds.json`، `bank/cards.jsonl` + `bank/cards_c.jsonl` + `bank/blueprints.jsonl` + `bank/instrument_cards.jsonl`، و`refs/ref_*.abc` + `refs/ref_*.json` (177 مرجعًا). لا تُنسخ وثائق التطوير (`docs/*.md` خارج `docs/skill/`، `docs/skill-philosophy.md`، `bank/README.md`، `refs/README.md`) ولا الاختبارات ولا `scores/` ولا بقية ملفات البنك و`refs/excerpts.jsonl` ولا أدوات التطوير (`scripts/bank.py`/`intake.py`/`stats.py`/`corrupt.py`).
- **بعد التثبيت:** المهارة مستقلة وتعمل بلا إنترنت (البنك والمراجع والعتبات داخل مجلدها). في OpenCode اذكر `@lahn` أو أعطِ الوكيل مسار `.opencode/skills/lahn/SKILL.md`. سكورات العمل تُكتب في مشروعك، لا داخل مجلد المهارة. أول أمر `plan_scaffold.py --out ...` يفتح سجل أدوات محليًا في `.lahn/` بجانب الخطة (يُتجاهل في git).
- **حزمة claude.ai (`--claude`):** تُبنى من قائمة التشغيل نفسها في شجرة مؤقتة ثم تُحذف: `SKILL.md` في جذر `lahn.zip`، وملفات البنك الثلاثة `cards.jsonl` و`cards_c.jsonl` و`instrument_cards.jsonl` بصيغة `.gz`، والمراجع التشغيلية فقط (`ref_*.abc` و`ref_*.json`) داخل ملف بيانات واحد `refs.jsonl.gz` (وليس ZIP داخليًا لأن رفع claude.ai يرفض ZIP داخل ZIP)، وبقية ملفات التشغيل كما هي. تفشل الحزمة إن تجاوزت 200 ملف أو 30,000,000 بايت غير مضغوطة، ولا تحتوي مستندات التطوير أو `__pycache__`. المصدر و`--project`/`--global` يبقيان عاديَّين بلا ضغط. السكربتات تقرأ الشكلين مباشرة وتفضّل العادي إن وُجد.
- **حماية:** `--project` على مستودع المصدر نفسه مرفوض، والوجهة أو الحزمة الموجودة تحتاج `--force`، و`--project` و`--global` و`--claude` لا يجتمعون.
- **الاختبار:** `python3 tests/test_install.py` (يتأكد من قائمة الملفات، التثبيت المحلي/العام، `--force`، ورفض مستودع المصدر، وتشغيل المكتبي والفاحص من النسخة المثبّتة، وحدود حزمة claude.ai ومحتواها وتشغيلها المضغوط).
