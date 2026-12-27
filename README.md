# لحن — مستودع العمل

**تاريخ التجميع:** 2026-12-24 · **آخر تحديث:** 2026-12-27
**المستودع:** `https://github.com/akbargherbal/lahn` (خاص، `main`) — انسخه على أي VM جديدة.
**الهدف:** مهارة/خط إنتاج يخرج منه الوكيل **سكور غناء حيّ** (ABC + `w:`) لا بليدًا — ثم لاحقًا قاعدة بيانات تدريب لنموذج لغوي يكتب السكور.

---

## ١) وش داخل المستودع

| المسار | المحتوى |
|---|---|
| `docs/README.md` | **فهرس الوثائق السارية**: من أين تبدأ، الوثائق الأساسية، الأرشيف، وتقارير الاختبار |
| `docs/archive/PLAN-master.md` | الخطة الأصلية للمشروع (مؤرشفة؛ تحتوي قرارات قديمة مثل فحص الأصالة الذي أُزيل في v0.2.2) |
| `docs/archive/PLAN-v0.1.1.md` | خطة الإصدار 0.1.1 (منفذة): إصلاح ثغرات المهارة من مراجعة الوكيل دون تخفيف البوابات |
| `docs/archive/PLAN-v0.2.0.md` | خطة الإصدار 0.2.0 (منفذة): إصلاح مفتاح الفحص الأصلي، تقطيع آمن للسطر، `--brief`، مترجم خطة ميكانيكي، والتحقق من الأصل |
| `docs/archive/PLAN-v0.2.1.md` | خطة الإصدار 0.2.1 (منفذة): مسار سريع للاسترجاع، ورقة توافق للقراءة فقط، تكييف صريح وأصل دقيق، تشخيصات محلية، وهيكل خطة/كتابة ذرّية |
| `docs/archive/PLAN-v0.2.2.md` | خطة الإصدار 0.2.2 (منفذة): طبقة C من YT500 وإزالة فحص الأصالة/النسخ |
| `docs/archive/PLAN-v0.2.3.md` | خطة الإصدار 0.2.3 (منفذة): تقدير المدة/الـBPM الاسترشادي، تقرير `check.py --compare`، أوزان المقاطع، المثال الكامل، والتوضيحات |
| `docs/archive/PLAN-v0.3.0.md` | خطة الإصدار 0.3.0 (منفذة): إصلاحات item 4 وتجارب opt-in للمكتبي والسجل والرف |
| `docs/archive/PLAN-v0.3.1.md` | خطة الإصدار 0.3.1 (منفذة): تفضيل البطاقات المطابقة للطول، تسريع used، حصص بنك صادقة، وأرقام أسطر --compare |
| `docs/archive/PLAN-v0.4.0.md` | خطة الإصدار 0.4.0 (منفذة): بوابة موجزي القوس/الموتيف، ورقة جولة واحدة مع `--lines`/`--summary`/`--brief`، قواعد المدة/الـBPM/السكتات وتحذير `bulk_cycle_fit`، `verify --brief`، `--schema`، وقائمة ما قبل التصدير |
| `docs/archive/PLAN-v0.5.0.md` | خطة الإصدار 0.5.0 (منفذة): تحذير `duration_far_from_prior` الاستشاري، مقياس/تحذير `trailing_padding_share`/`trailing_padding_high`، وحدات المرشحين في `--summary`، وتوضيح أن `full_bank` وسم أصل لا هدف |
| `docs/archive/PLAN-v0.6.0.md` | خطة الإصدار 0.6.0 (منفذة): المقتطف الكامل وحدة أساسية، تحويل السلّم `scale_map`، فصل بوابة الوكيل `--gate` عن مراجعة خط الإنتاج `review.py`، حذف قاعدة التنويع داخل السكور، وأدوات `plan_assemble.py` والموجزات الاختيارية |
| `docs/BENCHMARK-v0.2.1.md` | قياس آلي: 44 حاجة سطر بتحميل بنك واحد مقابل 44 استدعاء CLI (بدون حكم جمالي) |
| `CHANGELOG.md` · `docs/DECISIONS.md` · `PROGRESS.md` | تغييرات الإصدارات، سجل القرارات، وحالة التنفيذ الحالية |
| `SKILL.md` | **مهارة «لحن» المثبَّتة:** مسار سريع من هيكل الخطة → ورقة خيارات بمقتطفات كاملة → اختيار وتكييف يدوي عبر `plan_assemble.py` → ترجمة/تحقق → بوابة `check.py --gate` → تصدير؛ مع تحويل السلّم `scale_map`، وفصل مراجعة خط الإنتاج `review.py` عن حلقة الوكيل |
| `docs/abc_score_fundamentals.md` | دليل المصطلحات: hook / motif / riff / lick / fill / pedal point… |
| `docs/skill-philosophy.md` | فلسفة المهارة: البنك والتكييف، ومن يقرر ماذا، وميزان الحكم على أي تغيير |
| `docs/منهج-التكييف-والبنك.md` | **المنهج المعتمد**: حدود تكييف كل وحدة (قوس/إيقاع/كنتور/مقتطف/موتيف/قفلة)، المكتبي والبطاقات، الدورة الجديدة، الأخطاء الأساسية، والعلاقة بمصنع البيانات |
| `docs/مثال-كامل.md` | **مثال عملي صغير (3 أسطر)**: من القصيدة و`plan_scaffold`/`duration_prior` → ورقة الخيارات → الخطة → `plan_compile`/`verify_provenance` → `check.py --compare` → `yue2_export.py` |
| `docs/المكتبي-والاسترجاع.md` | **مرجع المكتبي `retrieve.py`**: صيغة الحاجة والرد، سلوك الترتيب والتنويع والعقوبات، `seen`/`batch`، سياسة الطبقات، خريطة الإصلاح (18 كودًا)، الاختبار والحدود |
| `docs/data-inventory.md` | **جرد مصادر GCS + كل الأرقام المقيسة** (المقامات، YT500، v3، قاعدة الكلمات، إحصاء الجمل والموتيفات) |
| `docs/data-tiers.md` | **تصنيف طبقات البيانات A/B/C للاستمرارية**: 177 قدوة كاملة، 438 بنك موسّع (كلماتها في OSTRIS)، YT500 منجم ألحان؛ مصادر، حالة، ونواقص كل طبقة + أوامر إعادة التجهيز |
| `docs/الفاحص-والعتبات.md` | **مرجع المرحلة 2–3**: التقسيم، توزيعات البناء، جدول العتبات وأكوادها، ما يرفضه `check.py`، المقام الناعم، ونتائج اختبار `test_check.py` |
| `scripts/` | الكود: `abclib.py` (قراءة/كتابة ABC + تقطيع + DP + مزايا الحيوية)، `intake.py` (بناء `refs/`)، `bank.py` (بناء `bank/`)، `stats.py` (توزيعات البناء ← `thresholds.json`)، `check.py` (فاحص)، `corrupt.py` (بذور عيوب ورتابة)، `test_check.py` (اختبار الفاحص)، `retrieve.py` (المكتبي: 3–5 بطاقات لكل حاجة، `batch`/`seen`/`repair` بمواضع)، `test_retrieve.py` (اختباره)، `line_helper.py` (مساعد ميكانيكي: تقطيع/تنسيق سطر/تكييف مقتطف) و`test_line_helper.py`، `plan_scaffold.py` (هيكل خطة من القصيدة مع تقدير مدة استرشادي) و`test_plan_scaffold.py`، `duration_prior.py` (تقدير المدة وتوزيع BPM من 177 مرجعًا استرشاديًا؛ الأحرف العربية مع الحركات) و`test_duration_prior.py`، `plan_worksheet.py` (ورقة خيارات توافق للقراءة فقط) و`test_plan_worksheet.py`، `plan_assemble.py` (كتابة خطة من اختيارات الوكيل اليدوية) و`test_plan_assemble.py`، `review.py` (مراجعة خط الإنتاج بعد الكتابة) و`test_review.py`، `plan_compile.py` (مترجم خطة السطور الميكانيكي + بيان أصل) و`test_plan_compile.py`، `verify_provenance.py` (التحقق من الأصل مقابل الخطة) و`test_verify_provenance.py`، `yue2_export.py`/`yue2_check.py`/`yue2_abc.py` (تصدير وفحص YuE2)، `intake_c.py`/`bank_c.py`/`yt500_lyrics.py` (طبقة C من YT500: تطبيع الغناء ← بطاقات ← مقتطفات بكلمات متزامنة)، وأدوات المرحلة 4ب: `phase4b_compose.py` (توليد القصائد الخمس)، `phase4b_audio.py` (معاينات A/B)، `phase4b_ab_score.py` (فك العمى وحساب نتيجة A/B)، `test_phase4b.py` (اختبار المخرجات) |
| `thresholds.json` | **عتبات الحيوية**: تقسيم 80/20 حسب `lyric_group_id` (بناء 90 قصيدة/148 مرجعًا، اختبار 22/29)، توزيعات البناء فقط، وقواعد التحذير — لا مقام ولا B/C |
| `reports/check_test_report.json` | نتيجة آخر `test_check.py`: قبول 29/29 مرجعًا محجوزًا بنيويًا، رفض 203/203 عيوبًا بنيوية، التقاط 12/12 بذرة رتابة، PASS |
| `reports/retrieve_test_report.json` | نتيجة آخر `test_retrieve.py`: 71/71 اختبارًا + 25/25 اختبار CLI، PASS (البنك، التنويع، `seen`/`batch`، `--needs-file`/`--pool-top`، العقوبات، المقتطفات بلا حد منذ v0.6.0، الطبقات، الإصلاح، المقام/المزاج، `--brief`، CLI) |
| `install.sh` | **تنصيب المهارة في مشروع OpenCode** (نفس طريقة مهارة `arabic-score-fixer`): `--project DIR` أو `--global` أو `--list` أو `--force`؛ ينسخ ملفات التشغيل فقط (المهارة + المكتبي + الفاحص + البنك المختصر + المراجع + العتبات) إلى `.opencode/skills/lahn/` أو `~/.config/opencode/skills/lahn/` |
| `tests/test_install.py` | اختبار `install.sh`: قائمة الملفات، التثبيت المحلي/العام، رفض مستودع المصدر، `--force`، وتشغيل المكتبي والفاحص من النسخة المثبتة |
| `scores/phase4b/` | **مخرجات المرحلة 4ب + طقم A/B:** 5 قصائد جديدة (`poems/`)، نسخ جديدة (`new/*.abc`، تحذير legacy واحد `melisma_end_dominant` بعد إضافة حارس 0.1.1) وقديمة (`old/*.abc`، 16 تحذيرًا)، سجلات المكتبي (`logs/`)، تقارير الفحص والأصل (`*.report.json`، `phase4b_report.json`/`.md`)، ومعاينات A/B العمياء (`ab/` — 10 mp3 + كلمات + نموذج إجابات + `blind_map.json`) |
| `reports/phase4b_test_report.json` | نتيجة آخر `test_phase4b.py`: **108/108 PASS** (0 أخطاء بنيوية للجديد وتفوقه على القديم، الأصل لكل سطر، المقتطف 1/3، سجلات الاسترجاع، CLI، وطقم A/B) |
| `refs/` | **مراجع طبقة A:** 177 سكور ABC غنائي مع `w:` + json لكل مرجع + `excerpts.jsonl` (9,204) + `intake_report.json` + `README.md` (الاصطلاحات والمزايا) |
| `bank/` | **بنك الوحدات المفهرس:** 38,547 بطاقة طبقة A (`cards.jsonl`: أقواس/قوالب إيقاع/كنتور/مقتطفات/موتيفات/قفلات) + 54,084 بطاقة طبقة C من YT500 (`cards_c.jsonl`: موتيف/قفلة/إيقاع/مقتطف بكلمات موثوقة) + `bank_report*.json` و`README.md` |
| `data/177_abc_lyrics_dataset_enriched.pkl` | الداتاست المخصّب: 177 تراك (كلمات + محاذاة + نوتات + كوردات + أقسام) — 8.6MB |
| `data/snapshots/` | لقطات فهارس GCS وقت الجلسة: `yt500_index.json`، `v3_arabmaqamrock_index.json` |
| `track/` | ملفات تراكنا `kurd_antara_mullaq_21072026_007_982e3dca` كاملة: `audio/`، `lyrics/`، `*.lab`، `score.abc`، `*.mid`، `events.*`، `tokens.*`، `notation/` |
| `db/` | قاعدتنا ومحاذاتنا للتراك: `ingest.py`، `lyrics_align.py`، `schema.sql`، `queries.sql`، `report.py`، `README.md`، `music.db`، `out/` (json/lrc/srt/tsv) |
| `analysis/` | سكربتات الاستكشاف: `proto_align.py`، `syll_proto.py`، `chroma_check.py` + `chroma_check.json` (فحص الصوت)، `asr_small*.json`، `vocal_only.abc` |
| `reports/v031_handoff.zip` | **تحقيق شامل لجلسة lahn v0.3.1 (2026-12-27)**: الجلسة الخام والتحليل الأولي وتقارير الوكلاء الأربعة (`SA1`–`SA4`) والتقرير النهائي (`final_report.md`، `deviations.json`، `open_questions.md`) وتوزيع النماذج حسب الجهد. كلف التحقيق كثيرًا (62 استدعاءً، ~560s، ~307KB مخرجات أدوات، ذروة سياق 170k) ويُحفظ مرجعًا لأي تحسين لاحق للمهارة |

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

1. **المقامات في الـ177 أسماء برومبت لا قياس**: 177/177 سكورات مينور (`score_key` كله `*:minor`)، 0/177 ثالثة كبيرة أقوى من الصغيرة، b2 ≈ 0% حتى في 49 تراك «هجاز». فحص الصوت بـCQT لخمسة تراكات (من كل مقام + تراكنا) طلع كله مينور كذلك → Suno ما التزم بالمقام، وSheetSage2 نقل ما سمعه. **القرار:** المقام ملاحظة ناعمة فقط، لا يرفض سكورًا؛ لا ملفات مقامات ولا عتبات مقامية في هذه المرحلة.
2. **الـ177 = 4,992 سطرًا، 84,609 نوتة غناء، 24,292 كلمة، 112 قصيدة**: تصلح بنك لحن (موتيفات، قوالب، قفلات، محاذاة) بغض النظر عن الوسم.
3. **`TRANSCRIPTS/v3_arabmaqamrock_dataset`**: 438 تراك zip من نفس أغاني Suno (عجم 118، نهاوند 112، هجاز 107، كرد 101)، بدون كلمات/محاذاة؛ الـ177 عندنا = مجموعة فرعية مخصّبة منها (لكن بتشغيل SheetSage2 مختلف، شوف أعلاه).
4. **`TRANSCRIPTS/YT500/YT500`**: 495 أغنية بوب عربية حقيقية (30 فنان، 38.3 ساعة)؛ الترانسكربشن مكتمل: **491 ABC** (4 فشلوا)، 25 shard JSON؛ **266,971 نوتة غناء**، 22 مفتاحًا (464 مينور / 27 major)، سرعة وسيط 90 (70–133)، أوزان 4/4 و2/4 ومختلطة. **لكن ما فيها كلمات ولا `w:`** (0/491) → نستخرج قناة الغناء ونحاذي الكلمات من `lyrics/latest/lyrics.db.gz` (يغطي 13 فنانًا = 383/491 تراكًا؛ مطابقة أولية: ~262 عنوانًا، 232 بكلمات، 214 بتوقيت متزامن) أو ASR.
5. **قاعدة الكلمات** `gs://akbar-december-2024-backup/lyrics/latest/lyrics.db.gz`: 2,645 أغنية، 1,651 بكلمات، 1,111 متزامنة.

---

## ٤) مصادر GCS (لإعادة التحميل)

```
gs://akbar-december-2024-backup/
├── TRANSCRIPTS/
│   ├── five_stars/v1/                             ← نسخة موحّدة (2026-12-25) للـ177 كاملة
│   │   ├── transcripts/<uuid>/                    (• المطابق للـpkl: 467 نوتة لتراكنا)
│   │   ├── derived/a1/<uuid>/words.json           (محاذاة 177 تراك)
│   │   ├── corpus/{lyrics.jsonl, manifest.jsonl, audit.json}   (177)
│   │   ├── audio/{Ajam,Hijaz,Kurd,Nahawand}.tar   (mp3 لكل تراك؛ ~250–290MB لكل ملف)
│   │   └── transcripts.zip
│   ├── v3_arabmaqamrock_dataset/                  (438 zip + _index.json؛ بلا كلمات/محاذاة)
│   └── YT500/
│       ├── _index.json, _manifest.jsonl
│       └── YT500/abc/shard-01..25.json            (ABC + ميتاداتا 495 تراك؛ بلا كلمات)
│           YT500/shard-01..25/<id>.tar.gz         (ملفات الترانزكربت الخام)
├── OSTRIS_Arabic_Suno_Finetuning/
│   └── v3_arabmaqamrock_dataset.zip               (2.36GiB؛ 438 mp3 + 438 txt = كلمات طبقة B)
├── arabmaqamrock/datasets/five_stars/v1/          (المصدر الأصلي للنسخة أعلاه — باقٍ)
├── yt_top_500_music_playlist/{audio,metadata,transcripts}/
└── lyrics/latest/lyrics.db.gz
```

**الطبقات (تفصيلها في `docs/data-tiers.md`):** A = 177 تراكًا (5/5) → `refs/` والقدوة؛ B = 438 (تشمل الـ177، ~7.5/10) → توسيع بنك اللحن، كلماتها في `OSTRIS…/v3_arabmaqamrock_dataset.zip` والمحاذاة موجودة للـ177 فقط؛ C = YT500 (491 ABC بشرية بلا كلمات) → **مُدخلة في v0.2.2**: `bank/*_c.jsonl` (بطاقات بشرية: موتيفات/قفلات/قوالب إيقاع/مقتطفات بكلمات متزامنة) تُقرأ بجانب A بوسم `C` ولا تمسّ `refs/` أو العتبات.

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

**ملفات مؤقتة ما دخلت المستودع** (كبيرة أو قابلة لإعادة التوليد، كانت في `/tmp/opencode/work`): `yt_abc/` (25 JSON، 4.7MB)، `lyrics.db` (15MB)، `audio_check/*.tar` (~1GB)، `audio16k.wav`، `cqt_abs.npy`، `cqt_times.npy`، `librosa_beats.npy`، `audio_check/audio/` (5 mp3).

---

## ٥) مستودع خارجي

`/content/arabmaqamrock` مستودع git قائم بذاته (remote: `https://github.com/akbargherbal/arabmaqamrock.git`، آخر commit وقت التجميع `2d84f43`، شجرة العمل نظيفة). لم ننسخه هنا. ملفاته المهمة:
- `check_abc.py` — فاحص البنية/الملمس/الأصالة الحالي (عتبات: `MIN_SILENCE 0.25`، `MIN_OFFBEAT 0.25`، `MIN_REGISTER_SPAN 12`، `MIN_DESCENDING 0.40`، `MAX_PHRASE_OVERLAP 0.35`، `ORIGINALITY_K 8`، `MAX_LEAP 7`).
- `docs/plans/five-stars-abc-corpus.md` و`docs/plans/v3-arabmaqamrock-transcription.md`.
- `scores/llm_score_writer/` — سكورات قديمة كتبها الوكيل (للاختبار).

---

## ٦) وين وقفنا والخطوة الجاية

- **طبقات البيانات (2026-12-25، `docs/data-tiers.md`):** A = 177 (تقييم 5/5؛ قدوة كل شيء و`refs/`)؛ B = 438 (تشمل الـ177؛ ~7.5/10؛ توسيع بنك اللحن؛ النوتات في `TRANSCRIPTS/v3_arabmaqamrock_dataset/` والكلمات في `OSTRIS…/v3_arabmaqamrock_dataset.zip`، والمحاذاة للـ177 فقط)؛ C = YT500 (491 ABC بشرية بلا كلمات؛ منجم موتيفات/قفلات بوب). نُسخ مجلد `five_stars` كاملًا إلى `TRANSCRIPTS/five_stars/` لتوحيد المسارات.
- **الحالة الحالية (2026-12-27):** الإصدار **v0.6.0** منشور ومختبَر (المقتطف الكامل وحدة أساسية + تحويل السلّم + بوابة الوكيل ومراجعة خط الإنتاج). الخطة الأصلية مؤرشفة في `docs/archive/PLAN-master.md`؛ خطط الإصدارات في `docs/archive/` وفهرس الوثائق في `docs/README.md`. جارٍ تجربة المالك للمهارة؛ اختبار A/B البشري للمرحلة 5 لم يُجرَ بعد، ثم التحزيم (6).
- **المرحلة 1 مكتملة (2026-12-25) — `scripts/` + `refs/` + `bank/`:**
  - `refs/`: **177/177** مرجعًا أُعيد قراءتها وتفكيكها وطابقت النوتات والبنية ورموز `w:` (84,609 نوتة، 4,992 سطرًا، 66,282 مقطعًا، 9,204 مقتطفات). النوتات من `score_melody_vocal` (تشغيل الـpkl)، البنية من `ABC_SCORE` (Vocal). كل الأسطر مغطاة (0 سطر بأقل من مقاطعه)؛ أعلام الجودة في `intake_report.json` (121 تعدد أوزان، 111 فيها نوتات بعيدة >2ث عن مدى السطر = 1,460 نوتة، 3 كلمات بلا حركات، `ref_152` تحويل مقام) ولا استُبعد شيء.
  - `bank/`: **38,547 بطاقة** — 177 قوسًا، 1,821 قالب إيقاع، 4,992 كنتور، 9,204 مقتطفات (كلها أُعيد فحص ABC لها: 0 أخطاء)، 19,348 موتيفًا (2–5 نوتات، المتكرر ≥2)، 1,152 قفلة، 1,843 مليسما، 10 أنماط نَفَس. الفهرس بالمزايا فقط، وكل وحدة تحمل أصلها ومقابض تكييفها (التفاصيل `refs/README.md` و`bank/README.md`).
- **المرحلة 2 مكتملة (2026-12-25) — `scripts/stats.py` + `thresholds.json`:**
  - تقسيم حتمي حسب `lyric_group_id` (112 قصيدة = 90 بناء + 22 اختبار؛ 177 تراكًا = 148 بناء + 29 اختبار؛ لا تسرّب). كل التوزيعات محسوبة من البناء فقط.
  - العتبات التحذيرية (17 قاعدة) مشتقة من p05/p95 ومقيدة بحدود الخطة: `top3_rhythm_share > 0.35`، `range_semitones < 10.1` (p05 البناء؛ بدل ~13 التقديرية)، `downbeat_line_starts > 0.40` أو 3 أسطر متتالية، `rest_share` خارج 15–50%، بلا أربطة مع 20+ مازورة، `leap_gt4_share` >10% أو 0%، سكتات/تنفس/قفلات/موتيفات/افتتاحيات، وتكرار نمط بداية السطر (`line_start_pattern_dominant`) أو نهاية الشطر بمليسما (`melisma_end_dominant`)… (الجدول الكامل في `docs/الفاحص-والعتبات.md`).
- **المرحلة 3 مكتملة (2026-12-25) — `scripts/check.py` + `scripts/corrupt.py` + `scripts/test_check.py`:**
  - `check.py`: يرفض بنيويًا (0/1/2): أخطاء ABC/`w:`/المازورة، ونغمة خارج MIDI 40–96، ونقص/زيادة الرموز، وعيوب صيغة YuE2 الأصلية. يحذّر بأكواد عربية مع أرقام الأسطر/المازورات ومقارنة بوسيط البناء، ويضيف **ملاحظة مقام ناعمة** مع `--maqam` لا تغيّر القبول. يرافق ذلك `--by-line` للتشخيص المحلي و`--compare` لتقرير مقارنات استرشادي (أقسام/ذروة/افتتاحيات/موتيف/قفلات/مدة/مدى/نبر تقريبي) و`duration_s`/`pitch_span_semitones` في المقاييس.
  - `corrupt.py`: 203 عيوب بنيوية من 29 مرجعًا محجوزًا (مازورة ناقصة، مقطع زائد، رمز `w:` ناقص/محذوف، نغمة خارج المدى، ملف مقطوع) + 12 بذرة رتابة.
  - `test_check.py` (`reports/check_test_report.json`): **PASS** — المراجع المحجوزة **29/29** مقبولة بنيويًا (14 مرجعًا عليها تحذيرات، 18 تحذيرًا إجمالًا)، العيوب البنيوية **203/203 = 100%** مرفوضة بالرمز المتوقع، بذور الرتابة **12/12** مقبولة ومُلتقطة، وCLI 0/1/2 صحيح. التفاصيل: `docs/الفاحص-والعتبات.md`.
  - **التالي:** المرحلة 5 — A/B سماعي مع المستخدم من `scores/phase4b/ab/` (10 معاينات mp3 آلية عمياء + كلمات + نموذج إجابات).
- **منهج التكييف (`docs/منهج-التكييف-والبنك.md`)** صار محرّك الخطة: الوكيل يبحث في بنك ألحان مفهرس (بطاقات: أقواس، قوالب إيقاع/كنتور، مقتطفات بـ`w:`، موتيفات، قفلات، أنماط نَفَس)، يختار ويكيّف ويحم، ثم يمرّر الفاحص؛ التأليف الحر للروابط فقط. هذا أساس **مصنع بيانات التدريب**: توليد أزواج (كلمات → سكور) بهذه الدورة + سجل أصل + فاحص + عينة سماع صغيرة.
- **خطة دخول B وC (2026-12-25):** موثقة بالتفصيل في `docs/data-tiers.md` §«خطة التشغيل» وفي `docs/data-tiers.md` §«خطة التشغيل» (والخلفية التاريخية في `docs/archive/PLAN-master.md` §10): ليش نبدأ بـA (المكتمل + معيار الممتاز)، وماذا نعمل بالضبط في B (نصوص OSTRIS + محاذاة الـ261 + توسيع البنك + تمرير عينة على الفاحص) وC (فصل الغناء + كلمات ~214 + موتيفات/قفلات بشرية بوسم C)، وسياسة المكتبي عند الدمج، وأن توسعة B/C ليست شرطًا لاختبار A/B.
- **المرحلة 4أ مكتملة (2026-12-25) — `scripts/retrieve.py` + تثبيت `SKILL.md`:** المكتبي يستقبل حاجة JSON (نوع، دور، طاقة، كنتور، مقاطع، مدخل، قفلة، مستعمل…) ويرجع **3–5 بطاقات** لكل سؤال مع «ليش طابق» و«وش تعدّل» ومقابض التكييف؛ فهرس بالمزايا لا بالمقام؛ تنويع داخل الرد (قوالب/مراجع/قصائد) وعقوبة للبطاقة/القالب/المصدر المستعمل؛ حد المقتطفات 3 لكل سكور مع `phrase_budget`؛ `seen`/`batch` للتنويع عبر الطلبات؛ سياسة الطبقات (A للأقواس، C للمفردات/الخلايا، ومقتطف C بكلمات موثوقة فقط)؛ إصلاح موضعي بخريطة أكواد `check.py` الـ18 مع رد bounded ≤ `top` و`locations`؛ و`split=build` (148 مرجعًا/32,123 بطاقة). `test_retrieve.py` (`reports/retrieve_test_report.json`): **PASS** — 59/59 اختبارًا و25/25 اختبار CLI. `SKILL.md` صارت دورة كاملة بأوامر وصيغ JSON. التفاصيل: `docs/المكتبي-والاسترجاع.md`.
- **المرحلة 4ب مكتملة (2026-12-25) — 5 قصائد جديدة + طقم A/B:** القصائد الخمس الجديدة (`scores/phase4b/poems/`: نُور العَتْمَة، ليل الطفولة، موج البحر، رسالة للسفر، سوق الجمعة — كلها خارج نصوص المراجع الـ112) مرّت كاملة عبر المكتبي (`logs/`)، ولكل سطر بطاقة/أصل في `new/*.abc` وفي `*.report.json`، ومقتطف مكيّف واحد (1/3) لكل قصيدة. الفحص: الجديد **5/5 `exit 0`، 0 أخطاء بنيوية**، لكنه يحمل تحذيرًا legacy واحدًا (`melisma_end_dominant`) أُضيف في 0.1.1 بعد توليده (كانت كل أسطره تنتهي بمليسما)؛ 0 نغمة خارج السلم التقديري؛ والقديم (خط أساس حرّ مُحاكى) مقبول بنيويًا لكن بـ**16 تحذيرًا** لكل قصيدة. `test_phase4b.py` (`reports/phase4b_test_report.json`): **PASS 108/108**. المعاينات: `scores/phase4b/ab/` — 10 mp3 آلية بلا غناء (A/B عمياء، نفس الكلمات/المقام/السرعة)، `README.md` للكلمات والأسئلة، `answers_template.json`، والمفتاح `blind_map.json` (لا يُفتح قبل الإجابة). التفاصيل: `scores/phase4b/README.md`.
- **الإصدار 0.1.1 (2026-12-25):** إصلاح ثغرات أول مراجعة للمهارة: عقد المدخلات/النطاق في `SKILL.md`، إصلاح تسميات الأقسام في المصدّر، فحص YuE2 الأصلي بالـsidecar و`--by-line`، `seen`/`batch`/`locations` في المكتبي، مساعد السطر الميكانيكي `line_helper.py`، وتشديد ضد الرتابة (موضع بداية السطر ومليسما نهاية السطر) مع توجيه صريح لعدم مطاردة صفر التحذيرات بإضافات مزيفة. التفاصيل: `CHANGELOG.md` و`docs/archive/PLAN-v0.1.1.md`.
- **الإصدار 0.2.0 (2026-12-25):** إصلاح مفتاح الفحص الأصلي (اتفاق المقام بين العمل وYuE2)، `syllabify_tokens` لرموز `w:` بلا فراغات، `retrieve.py --brief`، مترجم الخطة الميكانيكي `plan_compile.py` مع بيان أصل، ومدقق الأصل `verify_provenance.py`؛ مع إبقاء البوابات وحد المقتطفات وقاعدة «المساعدات ميكانيكية» كما هي. التفاصيل: `CHANGELOG.md` و`docs/archive/PLAN-v0.2.0.md`.
- **الإصدار 0.2.1 (2026-12-25):** مسار سريع للاسترجاع (`--needs-file`/`--pool-top`)، ورقة خيارات للقراءة فقط `plan_worksheet.py` تحمّل البنك مرة واحدة وتعرض أثر الطول ونطاق الطبقة والقفلة، هيكل خطة `plan_scaffold.py` وكتابة ذرّية، تكييف صريح وأثر `fit` وأصل `full_bank`/`partial_bank`/`free` مع `motif_returns`، وتشخيصات فاحص محلية/مجمّعة وفصل الأخطاء المانعة عن التحذيرات الاستشارية؛ لم تتغير أي عتبة أو بوابة. التفاصيل: `CHANGELOG.md` و`docs/BENCHMARK-v0.2.1.md` و`docs/archive/PLAN-v0.2.1.md`.
- **الإصدار 0.2.2 (2026-12-26):** إدخال YT500 كطبقة C (موتيفات/قفلات/مليسما/قوالب إيقاع/مقتطفات بكلمات متزامنة) في ملفات بنك منفصلة، وإزالة ميزة الأصالة/النسخ الحرفي بالكامل؛ لا تغيير لعتبات أو بوابات A. التفاصيل: `CHANGELOG.md` و`docs/archive/PLAN-v0.2.2.md`.
- **الإصدار 0.2.3 (2026-12-26):** تقدير مدة استرشادي من الأحرف العربية مع الحركات وتوزيع 177 مرجعًا (`duration_prior.py` و`duration_prior` في هيكل الخطة) مع BPM كتوصية لا بوابة، مدة دقيقة في بيان الترجمة وفي مقاييس الفاحص، تقرير `check.py --compare` بتعريفات صريحة، أوزان مقاطع تقريبية في ورقة الخيارات، مثال عملي كامل `docs/مثال-كامل.md`، وتوضيحات المهارة (المليسما/القفلة/النَّفَس/ترتيب الذروة/المدى العملي)؛ لا تغيير لعتبات أو بوابات. التفاصيل: `CHANGELOG.md` و`docs/archive/PLAN-v0.2.3.md`.
- **الإصدار 0.3.1 (2026-12-26):** ورقة الخيارات تفضّل البطاقات المطابقة لطول الشطر (إيقاعًا وكنتورًا) مع fallback مسجّل، تسريع البحث عند قائمة `used` طويلة، حصص بنك صادقة (`bank_rhythm_share`/`bank_pitch_share`/`bank_note_share`) و`cycle` مغيِّر الطول `bank_adapted`، إصلاح أرقام الأسطر في `check.py --compare` لتكون أرقام الأسطر الغنائية، وتحديث المهارة والمثال الكامل. التفاصيل: `CHANGELOG.md` و`docs/archive/PLAN-v0.3.1.md`.
- **الإصدار 0.4.0 (2026-12-27):** إغلاق ثغرات المهارة/الأدوات المتكررة من تجربة v0.3.1: بوابة `blueprint_brief.json`/`motif_brief.json` قبل الورقة، `--lines`/`--summary`/`--brief` حقيقي وبديل `fallback_alternative`، `rest_share_estimate`/`--bpm-table` وتحذير `bulk_cycle_fit` الاستشاري، `verify_provenance --brief` و`--schema` للأدوات، وقائمة ما قبل التصدير ومنع السكربتات الشاملة. التفاصيل: `CHANGELOG.md` و`docs/archive/PLAN-v0.4.0.md`.
- **الإصدار 0.5.0 (2026-12-27):** كشف قصر المقطع والحشو الفارغ قبل التصدير: تحذير `duration_far_from_prior` بمقارنة المدة بـ`duration_prior.broad_range_seconds` مع الضربات/مدى BPM المطلوب، مقياس `trailing_padding_share` وتحذير `trailing_padding_high` فوق 15% في المترجم/المدقق/الفاحص، إظهار معرّفات ووحدات مرشحي الإيقاع في `plan_worksheet --summary`، وتوضيح أن `full_bank` وسم أصل لا هدف مع قاعدة تصحيح موضعي عند تحذير المدة. التفاصيل: `CHANGELOG.md` و`docs/archive/PLAN-v0.5.0.md`.
- **الإصدار 0.6.0 (2026-12-27):** المقتطف الكامل أولًا (مقاطع متتالية، بلا حد لكل سكور، مع `scale_map` دياتوني افتراضي للخطط الجديدة)، بوابة الوكيل `check.py --gate` وخيار `--review` للمترجم/المدقق، مراجعة خط الإنتاج `review.py` مع حارس النسخ على `work.abc`، حذف قاعدة التنويع داخل السكور، موجزات اختيارية و`--brief` كامل، و`plan_assemble.py` و`design_order`. التفاصيل: `CHANGELOG.md` و`docs/archive/PLAN-v0.6.0.md`.
- **مُنجَز:** المراحل 1–3 + 4أ + 4ب (`abclib.py`، `intake.py`، `bank.py`، `stats.py`، `check.py`، `corrupt.py`، `test_check.py`، `retrieve.py`، `test_retrieve.py`، `phase4b_compose.py`، `phase4b_audio.py`، `phase4b_ab_score.py`، `test_phase4b.py`؛ المخرجات `refs/`، `bank/`، `thresholds.json`، `reports/check_test_report.json`، `reports/retrieve_test_report.json`، `scores/phase4b/`، `reports/phase4b_test_report.json`). **التالي:** A/B البشري (المرحلة 5)، ثم التحزيم (6).

---

## ٧) ملاحظات تشغيل

- حساب GCS: `ghurbal.akbar@gmail.com` — استخدم `gcloud storage` (لا `gsutil`). الجهاز CPU فقط (لا GPU)؛ التدريب لاحقًا يحتاج GPU خارجه.
- أرقام المحاذاة/الـpkl في `docs/data-inventory.md` مقيسة في جلسة 2026-12-24.

---

## ٨) تنصيب المهارة (`install.sh`)

نفس طريقة المهارة السابقة (`qasida-fix-repo` / `arabic-score-fixer`): ملف `install.sh` واحد ينسخ **ملفات التشغيل فقط** إلى مجلد مهارة OpenCode.

```bash
bash install.sh --project path/to/a/project   # ينشئ المشروع إن لم يوجد، ثم يثبّت في .opencode/skills/lahn/
bash install.sh --global                      # يثبّت في ~/.config/opencode/skills/lahn/
bash install.sh --list                        # يعرض ملفات التشغيل ولا ينسخ شيئًا
bash install.sh --project path/to/a/project --force   # يستبدل تثبيتًا سابقًا غير فارغ
```

- **ماذا ينسخ؟** `SKILL.md`، الوثائق المرجعية (`docs/المكتبي-والاسترجاع.md` و`docs/منهج-التكييف-والبنك.md` و`docs/خطة-تصدير-YuE2-والتحقق.md` و`docs/مثال-كامل.md`)، `scripts/abclib.py` و`retrieve.py` و`check.py` و`line_helper.py` و`plan_scaffold.py` و`duration_prior.py` و`plan_worksheet.py` و`plan_compile.py` و`verify_provenance.py` و`yue2_*.py`، `thresholds.json`، `bank/README.md` + `bank/cards.jsonl` + `bank/cards_c.jsonl` + `bank/blueprints.jsonl`، و`refs/README.md` + `refs/ref_*.abc` + `refs/ref_*.json` (177 مرجعًا). لا تُنسخ الاختبارات ولا `scores/` ولا بقية ملفات البنك ولا أدوات التطوير.
- **بعد التثبيت:** المهارة مستقلة وتعمل بلا إنترنت (البنك والمراجع والعتبات داخل مجلدها). في OpenCode اذكر `@lahn` أو أعطِ الوكيل مسار `.opencode/skills/lahn/SKILL.md`. سكورات العمل تُكتب في مشروعك، لا داخل مجلد المهارة.
- **حماية:** `--project` على مستودع المصدر نفسه مرفوض، والوجهة غير الفارغة تحتاج `--force`، و`--project` و`--global` لا يجتمعان.
- **الاختبار:** `python3 tests/test_install.py` (يتأكد من قائمة الملفات، التثبيت المحلي/العام، `--force`، ورفض مستودع المصدر، وتشغيل المكتبي والفاحص من النسخة المثبّتة).

