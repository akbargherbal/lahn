# لحن — مستودع العمل

**تاريخ التجميع:** 2026-12-24 · **آخر تحديث:** 2026-12-25
**المستودع:** `https://github.com/akbargherbal/lahn` (خاص، `main`) — انسخه على أي VM جديدة.
**الهدف:** مهارة/خط إنتاج يخرج منه الوكيل **سكور غناء حيّ** (ABC + `w:`) لا بليدًا — ثم لاحقًا قاعدة بيانات تدريب لنموذج لغوي يكتب السكور.

---

## ١) وش داخل المستودع

| المسار | المحتوى |
|---|---|
| `PLAN.md` | **الخطة الحالية**: «اللحن الحي أولًا» بمحرك التكييف — بنك البطاقات والمكتبي، عتبات، فاحص، اختبار A/B سماعي، وتنبيه المقامات |
| `SKILL.md` | مسودة مهارة «لحن» بدورة **«اسأل المكتبي → اختر وكيّف → الحم → افحص»** (محدّثة 2026-12-25؛ تُثبَّت مع بناء البنك و`retrieve.py` في المرحلة 4) |
| `docs/abc_score_fundamentals.md` | دليل المصطلحات: hook / motif / riff / lick / fill / pedal point… |
| `docs/لماذا-يصعب-على-النماذج-اللغوية-كتابة-سكور-ممتاز.md` | وثيقة المشكلة: «الصحيح ≠ الجيد» + خطوات العمل (محدّثة 2026-12-25: التكييف قبل التأليف) |
| `docs/منهج-التكييف-والبنك.md` | **المنهج المعتمد**: حدود تكييف كل وحدة (قوس/إيقاع/كنتور/مقتطف/موتيف/قفلة)، المكتبي والبطاقات، الدورة الجديدة، الأخطاء الأساسية، والعلاقة بمصنع البيانات |
| `docs/data-inventory.md` | **جرد مصادر GCS + كل الأرقام المقيسة** (المقامات، YT500، v3، قاعدة الكلمات، إحصاء الجمل والموتيفات) |
| `docs/data-tiers.md` | **تصنيف طبقات البيانات A/B/C للاستمرارية**: 177 قدوة كاملة، 438 بنك موسّع (كلماتها في OSTRIS)، YT500 منجم ألحان؛ مصادر، حالة، ونواقص كل طبقة + أوامر إعادة التجهيز |
| `scripts/` | كود المرحلة 1: `abclib.py` (قراءة/كتابة ABC + تقطيع الكلمات + DP + مزايا الحيوية)، `intake.py` (بناء `refs/`)، `bank.py` (بناء `bank/`) |
| `refs/` | **مراجع طبقة A:** 177 سكور ABC غنائي مع `w:` + json لكل مرجع + `excerpts.jsonl` (9,204) + `intake_report.json` + `README.md` (الاصطلاحات والمزايا) |
| `bank/` | **بنك وحدات A المفهرس:** 38,547 بطاقة (`cards.jsonl`) + أقواس/قوالب إيقاع/كنتور/مقتطفات/موتيفات/قفلات + `bank_report.json` + `README.md` (سياسة الاستعمال: المقتطفات 1–3/سكور) |
| `data/177_abc_lyrics_dataset_enriched.pkl` | الداتاست المخصّب: 177 تراك (كلمات + محاذاة + نوتات + كوردات + أقسام) — 8.6MB |
| `data/snapshots/` | لقطات فهارس GCS وقت الجلسة: `yt500_index.json`، `v3_arabmaqamrock_index.json` |
| `track/` | ملفات تراكنا `kurd_antara_mullaq_21072026_007_982e3dca` كاملة: `audio/`، `lyrics/`، `*.lab`، `score.abc`، `*.mid`، `events.*`، `tokens.*`، `notation/` |
| `db/` | قاعدتنا ومحاذاتنا للتراك: `ingest.py`، `lyrics_align.py`، `schema.sql`، `queries.sql`، `report.py`، `README.md`، `music.db`، `out/` (json/lrc/srt/tsv) |
| `analysis/` | سكربتات الاستكشاف: `proto_align.py`، `syll_proto.py`، `chroma_check.py` + `chroma_check.json` (فحص الصوت)، `asr_small*.json`، `vocal_only.abc` |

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

**الطبقات (تفصيلها في `docs/data-tiers.md`):** A = 177 تراكًا (5/5) → `refs/` والقدوة؛ B = 438 (تشمل الـ177، ~7.5/10) → توسيع بنك اللحن، كلماتها في `OSTRIS…/v3_arabmaqamrock_dataset.zip` والمحاذاة موجودة للـ177 فقط؛ C = YT500 (491 ABC بشرية بلا كلمات) → منجم موتيفات/قفلات بوب.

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
- **الخطة (`PLAN.md`)**: المراحل 1 ✅ → 2 (`stats.py` + `thresholds.json`) → 3 (`check.py` + `corrupt.py` + `test_check.py`) → 4 (`retrieve.py` + تثبيت `SKILL.md`) → 5 اختبار A/B سماعي مع المستخدم → 6 تحزيم `.skill` → 7 خطة بديلة (تدريب/LoRA، يحتاج GPU).
- **المرحلة 1 مكتملة (2026-12-25) — `scripts/` + `refs/` + `bank/`:**
  - `refs/`: **177/177** مرجعًا أُعيد قراءتها وتفكيكها وطابقت النوتات والبنية ورموز `w:` (84,609 نوتة، 4,992 سطرًا، 66,282 مقطعًا، 9,204 مقتطفات). النوتات من `score_melody_vocal` (تشغيل الـpkl)، البنية من `ABC_SCORE` (Vocal). كل الأسطر مغطاة (0 سطر بأقل من مقاطعه)؛ أعلام الجودة في `intake_report.json` (121 تعدد أوزان، 111 فيها نوتات بعيدة >2ث عن مدى السطر = 1,460 نوتة، 3 كلمات بلا حركات، `ref_152` تحويل مقام) ولا استُبعد شيء.
  - `bank/`: **38,547 بطاقة** — 177 قوسًا، 1,821 قالب إيقاع، 4,992 كنتور، 9,204 مقتطفات (كلها أُعيد فحص ABC لها: 0 أخطاء)، 19,348 موتيفًا (2–5 نوتات، المتكرر ≥2)، 1,152 قفلة، 1,843 مليسما، 10 أنماط نَفَس. الفهرس بالمزايا فقط، وكل وحدة تحمل أصلها ومقابض تكييفها (التفاصيل `refs/README.md` و`bank/README.md`).
  - **التالي:** المرحلة 2 (`scripts/stats.py` + `thresholds.json`: تقسيم 80/20 حسب `lyric_group_id`، وتوزيعات الحيوية من مجموعة البناء فقط).
- **منهج التكييف (`docs/منهج-التكييف-والبنك.md`)** صار محرّك الخطة: الوكيل يبحث في بنك ألحان مفهرس (بطاقات: أقواس، قوالب إيقاع/كنتور، مقتطفات بـ`w:`، موتيفات، قفلات، أنماط نَفَس)، يختار ويكيّف ويحم، ثم يمرّر الفاحص؛ التأليف الحر للروابط فقط. هذا أساس **مصنع بيانات التدريب**: توليد أزواج (كلمات → سكور) بهذه الدورة + سجل أصل + فاحص + عينة سماع صغيرة.
- **خطة دخول B وC (2026-12-25):** موثقة بالتفصيل في `docs/data-tiers.md` §«خطة التشغيل» وفي `PLAN.md` §10 (والصفّين 4ب/4ج في جدول المراحل): ليش نبدأ بـA (المكتمل + معيار الممتاز)، وماذا نعمل بالضبط في B (نصوص OSTRIS + محاذاة الـ261 + توسيع البنك + تمرير عينة على الفاحص) وC (فصل الغناء + كلمات ~214 + موتيفات/قفلات بشرية بوسم C)، وسياسة المكتبي عند الدمج، وأن توسعة B/C ليست شرطًا لاختبار A/B.
- **مُنجَز:** المرحلة 1 (الكود: `abclib.py`، `intake.py`، `bank.py`؛ المخرجات: `refs/` و`bank/`). **لم يُكتب بعد:** `stats.py`، `check.py`، `corrupt.py`، `retrieve.py`.

---

## ٧) ملاحظات تشغيل

- حساب GCS: `ghurbal.akbar@gmail.com` — استخدم `gcloud storage` (لا `gsutil`). الجهاز CPU فقط (لا GPU)؛ التدريب لاحقًا يحتاج GPU خارجه.
- أرقام المحاذاة/الـpkl في `docs/data-inventory.md` مقيسة في جلسة 2026-12-24.
