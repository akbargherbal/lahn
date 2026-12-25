# تصنيف البيانات (A / B / C) ومصادرها — ورقة استمرارية

**آخر تحديث:** 2026-12-25 · **السبب:** الـVM قد تتوقف؛ كل شيء دائم لازم يكون في GCS وهذا المستودع على GitHub (`akbargherbal/lahn`، خاص).

هذا الملف يلخّص **طبقات البيانات** كما اتفقنا عليها: أي مجموعة «قدوة كاملة»، أي مجموعة «توسيع بنك لحن»، وأي مجموعة «منجم ألحان». الأرقام المقيسة وتفاصيلها في `docs/data-inventory.md`، والخطة في `PLAN.md`.

---

## 0) الخلاصة في جدول

| الطبقة | البيانات | التقييم (كما حدّده المستخدم) | الدور في المشروع | جاهز الآن؟ | النقص |
|---|---|---|---|---|---|
| **A — قدوة كاملة** | 177 تراكًا (من الـ438) | **5/5** — أفضل الأفضل | **`refs/`**: يتعلم منها الوكيل كل شيء (الأقسام، السكتات، القوس، القفلات، الأربطة، `w:`)، ومنها تُبنى العتبات | **نعم** (كلمات + محاذاة + نوتات في الـpkl) | لا شيء جوهري؛ تنبيه تشغيلين SheetSage2 (§A) |
| **B — بنك موسّع** | 438 تراكًا (تشمل الـ177) → **+261** | جيدة–جيدة جدًا (~7.5/10، ≥4/5) | **توسيع بنك الجمل/الموتيفات/القفلات** ≈ 2.5× مادة A، والتحقق أن العتبات ما ترفض «جيدًا» | النوتات نعم (ترانزكربت v3)؛ **الكلمات في المصدر الأصلي**؛ المحاذاة **لا** | محاذاة الـ261 (DP بأنفسنا) أو استخدامها بلا `w:` |
| **C — منجم ألحان** | 491 ABC (من 495) | جيدة–ممتازة، **بشرية حقيقية** — لكن **بوب** مختلف الهندسة | **تشليح سريع**: موتيفات، خلايا إيقاعية، أشكال صعود/هبوط، قفلات، مداخل | النوتات نعم (ABC فيها Vocal + Ins) | **بلا كلمات 0/491**؛ نستخرج قناة الغناء؛ الكلمات/المحاذاة من قاعدة الكلمات (~214) أو ASR |

**قاعدة الاستخدام:** التصنيف A/B/C **بحسب جودة اللحن التوليدي**، وليس بحسب وسم المقام (الوسم برومبت — انظر `data-inventory.md` §3). `refs/` للقدوة = **A فقط**. B و C لا تُستخدمان قدوة للهيكل/العتبات (C بوب، وB أقل جودة).

> **كيف تُستخدم الطبقات في العمل؟** راجع `docs/منهج-التكييف-والبنك.md`: A = القدوة والبنك الأساس (أقواس، قوالب، مقتطفات، موتيفات، قفلات)؛ B = توسعة بنك الجمل/الموتيفات بعد محاذاة الـ261؛ C = منجم موتيفات/خلايا/قفلات بشرية بلا قدوة هيكل.

---

## A) الطبقة 177 — القدوة الكاملة

- **المصدر الرسمي:** `data/177_abc_lyrics_dataset_enriched.pkl` (177 صفًا، 24 عمودًا) — وما يطابقه في GCS:
  - `gs://akbar-december-2024-backup/arabmaqamrock/datasets/five_stars/v1/` وأصبح له **نسخة مجمّعة** في `TRANSCRIPTS/five_stars/v1/` (شوف §النسخ أدناه).
  - `TRANSCRIPTS/five_stars/v1/transcripts/<uuid>/` = تشغيل SheetSage2 **المطابق للـpkl** (لتراكنا: 467 نوتة غناء، Q=100).
  - `TRANSCRIPTS/five_stars/v1/derived/a1/<uuid>/` = **محاذاة الكلمات لـ177** (`words.json`، `song.srt`، `song.vtt`).
  - `TRANSCRIPTS/five_stars/v1/corpus/lyrics.jsonl` (177)، `manifest.jsonl` (177)، `audit.json`.
  - `TRANSCRIPTS/five_stars/v1/audio/{Ajam,Hijaz,Kurd,Nahawand}.tar` (mp3 للتحقق/السماع).
- **الأرقام:** 177 تراكًا، **112 قصيدة** (`lyric_group_id`؛ 29 ثنائي، 6 ثلاثي، 8 رباعي)، 4,992 سطرًا، 24,292 كلمة، **84,609 نوتة غناء**، 25,069 كوردًا، تغطية محاذاة وسيطة 0.971.
- **الحقول المهمة في الـpkl:** `score_melody_vocal` (`[start, end, midi]`)، `score_beats` (`[t, beat_in_bar, num, den]`)، `score_downbeats`، `score_chords`، `score_key` (كله `*:minor`)، `alignment_lines` (`{line, text, start, end}`)، `alignment_words` (`{word, start, end, line}`)، `lyric_group_id` (للتقسيم الصحيح 80/20)، `track_id`، `maqam` (وسم برومبت فقط).
- **`ABC_SCORE` في الـpkl:** سكور كامل (Vocal+Ins) **بلا سطور `w:`** → لذلك نبني `refs/` من `score_melody_vocal` + المحاذاة، لا من `ABC_SCORE`.
- **⚠️ تنبيه التشغيلين:** `TRANSCRIPTS/v3_arabmaqamrock_dataset/<اسم>.zip` و`track/` المحلي فيهما **تشغيل SheetSage2 ثانٍ** لنفس تراكنا (493 نوتة، Q=104) يختلف عن تشغيل الـpkl (467، Q=100). المحاذاة في الـpkl محسوبة على نسخة الـ467. **قدوة A نأخذها من الـpkl**؛ لا نخلط التشغيلين.
- **الاستخدام:** المرحلة 1 `refs/` (ABC غناء فقط + `w:` + json + `excerpts.jsonl`)، ثم `thresholds.json` (80/20 حسب `lyric_group_id`).

## B) الطبقة 438 — بنك موسّع (تشمل الـ177)

- **الترانزكربت:** `gs://akbar-december-2024-backup/TRANSCRIPTS/v3_arabmaqamrock_dataset/` = 438 zip + `_index.json` (توزيع بادئة الوسم: ajam 118، nahawand 112، hijaz 107، kurd 101). كل zip (~62–63KB، 27 ملفًا) فيه `melody_vocal.lab`، `melody_instrumental.lab`، `score.abc` (Vocal+Ins)، `chord.lab`، `beat.lab` … **بلا كلمات وبلا `w:` وبلا محاذاة**.
- **الكلمات (مصدرها الأصلي):** `gs://akbar-december-2024-backup/OSTRIS_Arabic_Suno_Finetuning/v3_arabmaqamrock_dataset.zip`
  - الحجم: **2,530,501,579 بايت (2.36 GiB)**، تاريخ الرفع 2026-10-10، وبجواره `.sha256`.
  - حسب خطة v3 (`arabmaqamrock/docs/plans/v3-arabmaqamrock-transcription.md`): **438 mp3 + 438 txt** → «كل الـ438 لها كلمات» = الـ`.txt` هنا، **مو** في زips الترانزكربت.
  - **لم ننزّل الـ2.36GB ولا تحققنا من محتواه بعد** — أول خطوة عملية للطبقة B: تنزيله (أو `gcloud storage cat`/إخراج قائمة أسماء عبر Python `zipfile` بدون فك كامل) والتأكد من أسماء الـtxt ومطابقتها للـ438.
- **المحاذاة:** موجودة **للـ177 فقط** (`five_stars/v1/derived/a1/`). الـ**261 الباقية بلا محاذاة** → نولّدها بـDP (نفس أسلوب `db/lyrics_align.py`؛ نوتات `melody_vocal.lab` + نص `.txt`)، أو نستخدمها مؤقتًا بلا `w:` لبناء بنك الجمل/الموتيفات فقط.
- **الدور:** توسيع البنك (موتيفات/جمل/قفلات ≈ 2.5×)، والتحقق أن `check.py`/العتبات لا ترفض سكورًا «جيدًا 7.5/10» (فلا نضيّق الحيوية على قدوة A فقط). ليست مرجع هيكل/قبول نهائي.
- **نفس مشكلة المقام:** v3 لا يضيف تنوعًا مقاميًا (نفس Suno)؛ الوسم برومبت.

## C) الطبقة YT500 — منجم ألحان بشرية

- **المصدر:** `gs://akbar-december-2024-backup/TRANSCRIPTS/YT500/` — `YT500/abc/shard-01..25.json` (4.7MB، ABC + ميتاداتا لـ495 تراكًا؛ **491 ok + 4 `no-abc`**)، `_index.json`، `_manifest.jsonl`. الصوت: `yt_top_500_music_playlist/audio/*.m4a` + `metadata/*.info.json`.
- **أرقام:** 30 فنانًا، 38.3 ساعة؛ **0/491 فيها `w:` أو كلمات**؛ `abc` فيه صوتان `V: Vocal` و`V: Ins` (لازم فصل قناة الغناء عند الاستيراد)؛ 22 مفتاحًا (464 مينور/27 major)، سرعة وسيط 90 (70–133)، أوزان 4/4 (173) و2/4 (168) ومختلطة؛ **266,971 نوتة غناء** (وسيط 539)، 127,839 نوتة آلات، أقسام وسيط 9.
- **`_paused_at.txt` / `_resume.md` قديمة** (178/495) — الترانسكربشن مكتمل فعليًا؛ لا تعتمد عليها.
- **الكلمات:** `gs://akbar-december-2024-backup/lyrics/latest/lyrics.db.gz` — 2,645 أغنية (1,651 بكلمات، 1,111 متزامنة)، 13 فنانًا. يغطي 383/491 تراكًا حسب الفنان؛ مطابقة عناوين خشنة أعطت ~262 عنوانًا، **232 بكلمات، 214 متزامنة**. الباقي (17 فنانًا خارج القاعدة + عناوين غير مطابقة) يحتاج ASR أو يستبعد من أزواج «نص→سكور» ويبقى في بنك الألحان.
- **الدور:** تشليح سريع للموتيفات/الخلايا الإيقاعية/القفلات/المداخل — **مادة خام بالأسلوب البوب**، مو قدوة للهيكل والقصيدة (A هي القدوة). لا يُستخدم كمرجع وحيد لأي عتبة.
- **ملاحظة:** `lyrics_eligible` في JSON مجرد علم (True لدى 491/491) ولا يعني أن الكلمات موجودة.

---

## النسخ في GCS (توحيد المسارات)

- **2026-12-25:** نُسخ مجلد `gs://akbar-december-2024-backup/arabmaqamrock/datasets/five_stars` كاملًا إلى:
  `gs://akbar-december-2024-backup/TRANSCRIPTS/five_stars` (فيه `v1/…` بنفس البنية).
  - الأمر: `gcloud storage rsync --recursive "$SRC" "$DST"` (وليس gsutil).
  - الحجم: **1,213,076,219 بايت (~1.13 GiB)** حسب `gcloud storage du -s` للمصدر وللنسخة (متطابقان)؛ **6,408 مدخلًا** في `gcloud storage ls -r` لكل منهما، ومقارنة الأسماء سطرًا بسطر أعطت **0 فرق في الاتجاهين** (6,408/6,408؛ فحص 2026-12-25).
  - المصدر القديم `arabmaqamrock/datasets/five_stars/` باقٍ كما هو (لم يُحذف).
- الهدف: **كل الترانزكربتات/الـ177 تحت `TRANSCRIPTS/`** بجوار `v3_arabmaqamrock_dataset/` و`YT500/`.

### خريطة `TRANSCRIPTS/` بعد التوحيد

```
gs://akbar-december-2024-backup/
├── TRANSCRIPTS/
│   ├── five_stars/v1/               ← نسخة 2026-12-25 (المطابقة لـ177 + المحاذاة)
│   │   ├── transcripts/<uuid>/      (467 نوتة لتراكنا = تشغيل الـpkl)
│   │   ├── derived/a1/<uuid>/       (محاذاة 177)
│   │   ├── corpus/{lyrics.jsonl, manifest.jsonl, audit.json}
│   │   ├── audio/{Ajam,Hijaz,Kurd,Nahawand}.tar
│   │   ├── PLAN.md, README.md, transcripts.zip
│   ├── v3_arabmaqamrock_dataset/    (438 zip + _index.json؛ بلا كلمات/محاذاة)
│   ├── YT500/YT500/abc/shard-*.json (491 ABC؛ بلا كلمات)
│   └── YT500/shards…/_index.json/_manifest.jsonl
├── OSTRIS_Arabic_Suno_Finetuning/
│   └── v3_arabmaqamrock_dataset.zip (2.36GiB؛ 438 mp3 + 438 txt = كلمات B)
├── yt_top_500_music_playlist/       (audio/ + metadata/ لـ YT500)
└── lyrics/latest/lyrics.db.gz       (قاعدة الكلمات: 13 فنانًا)
```

- ما زال في مكانه القديم: `arabmaqamrock/datasets/five_stars/…` (مصدر النسخ)، `arabmaqamrock/datasets/last_bayt_repeat/`.

---

## الخطوات التالية المرتبطة بالبيانات (بالترتيب)

1. **A الآن:** بناء `abclib.py` + `refs/` من الـpkl (177) → `stats.py`/`thresholds.json` (تقسيم 80/20 بـ`lyric_group_id`) → `check.py`+`corrupt.py` → A/B سماعي صغير.
2. **B لاحقًا:** فحص `OSTRIS_Arabic_Suno_Finetuning/v3_arabmaqamrock_dataset.zip` (قائمة أسماء + نص txt)، تحميل الكلمات الـ438 أو الـ261؛ محاذاة الـ261 بـDP (460+ تراك ترانزكربت jاهز في `v3_arabmaqamrock_dataset/`)؛ إضافة جمل/موتيفات البنك؛ تمرير عينة منها على `check.py` للتحقق من العتبات.
3. **C لاحقًا:** استيراد `abc` إلى نوتات (إزالة صوت `Ins` وتنظيف رموز الكوردات) → بنك موتيفات/قفلات/خلايا بشرية؛ مطابقة كلمات من `lyrics.db` للـ214 المتزامنة؛ والبقية ASR أو بلا كلمات.
4. **مصنع البيانات (الاتجاه الأحدث):** توليد أزواج (كلمات → سكور) بالاستخدام المنضبط (L1–L4، قواعد لحام، سجل مصدر)، `check.py` بوابة، وعينة سماع 20–30؛ ثم تدريب/LoRA على GPU.

## ما لا يجب فعله (لتجنّب الالتباس)

- لا تبحث عن الكلمات داخل zips الـ`v3_arabmaqamrock_dataset` — مو موجودة؛ الكلمات في `OSTRIS…/v3_arabmaqamrock_dataset.zip`.
- لا تستخدم v3 zip لتراكنا (493 نوتة) كمصدر محاذاة — محاذاة الـpkl على تشغيل الـ467.
- لا تعتمد على `_paused_at.txt` / `_resume.md` في YT500 — قديمة.
- لا تعرف «جودة» من وسم المقام، ولا تفرض قواعد مقامية في `check.py`.
- لا تسحب `refs/` من YT500 أو B لتعريف «الممتاز»؛ القدوة A.

## إعادة التجهيز على VM جديدة (إن توقفت الحالية)

```bash
# 1) الكود والوثائق (المستودع خاص؛ يلزم توكن GitHub)
gh repo clone akbargherbal/lahn /content/lahn      # أو git clone https://github.com/akbargherbal/lahn.git
# 2) البيانات الصغيرة (pkl 8.6MB) — إن لم تكن في المستودع
gcloud storage cp gs://akbar-december-2024-backup/177_abc_lyrics_dataset_enriched.pkl /content/lahn/data/
# 3) للقراءة فقط: خمس_stars من مكانها الموحد
gcloud storage ls gs://akbar-december-2024-backup/TRANSCRIPTS/five_stars/v1/
# 4) عند الحاجة: YT500 ABC وقاعدة الكلمات (4.7MB + 2MB)
gcloud storage cp 'gs://akbar-december-2024-backup/TRANSCRIPTS/YT500/YT500/abc/shard-*.json' /content/lahn/data/yt_abc/
gcloud storage cp 'gs://akbar-december-2024-backup/lyrics/latest/lyrics.db.gz' /tmp/opencode/ && gunzip -f /tmp/opencode/lyrics.db.gz
```

> `gcloud storage` (لا `gsutil`)؛ الحساب `ghurbal.akbar@gmail.com`. راجع `README.md` لقائمة الملفات في المستودع.
