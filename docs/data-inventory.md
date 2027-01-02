# جرد مصادر البيانات والاكتشافات المقيسة

**تاريخ القياس:** 2026-12-24 · **آخر تحديث:** 2026-12-30 · **الجهاز:** CPU فقط · **الأداة:** `gcloud storage` (الحساب: اسأل المالك)

هذا الملف يحفظ «أثر» ما فُحص واستُنتج في الجلسة، مع مسارات GCS لإعادة التحميل. الأرقام مقيسة على الملفات وقت الجلسة.

> **تصنيف الطبقات للاستمرارية (A = 177 قدوة 5/5، B = 438 بنك موسّع ~7.5/10 بكلماتها في مصدر OSTRIS، C = YT500 منجم ألحان بشرية بلا كلمات):** `docs/data-tiers.md`.

---

## 1) خريطة GCS

| المسار | ما فيه | ملاحظات |
|---|---|---|
| `…/TRANSCRIPTS/five_stars/v1/` | **نسخة موحّدة (2026-12-25)** من `arabmaqamrock/datasets/five_stars/v1/` | نفس البنية والحجم (1,213,076,219 بايت؛ 6,408 مدخلًا)؛ استخدمها بدل مسار `arabmaqamrock/datasets/…` |
| `…/arabmaqamrock/datasets/five_stars/v1/` | `audio/{Ajam,Hijaz,Kurd,Nahawand}.tar`، `transcripts/<uuid>/`، `derived/a1/<uuid>/`، `corpus/`، `transcripts.zip` | المصدر الأصلي (باقٍ كما هو)؛ `audio_uri` في الـpkl **لا يوجد** ككائن منفرد؛ الصوت داخل tars |
| `…/arabmaqamrock/datasets/five_stars/v1/derived/a1/` | 177 مجلدًا (`words.json`، `song.srt`، `song.vtt`) | محاذاة الكلمات |
| `…/arabmaqamrock/datasets/five_stars/v1/corpus/` | `lyrics.jsonl` (177)، `manifest.jsonl` (177)، `audit.json` | |
| `…/TRANSCRIPTS/v3_arabmaqamrock_dataset/` | 438 zip + `_index.json` (آخر تحديث 2026-12-24T10:47:35Z) | zip لكل تراك ~62–63 KB |
| `…/TRANSCRIPTS/YT500/` | `_index.json`، `_manifest.jsonl` (495)، `YT500/abc/shard-01..25.json`، `YT500/shard-01..25/<id>.tar.gz` | `_paused_at.txt` و`_resume.md` **قديمة** (تقول 178/495) |
| `…/yt_top_500_music_playlist/` | `audio/` (m4a)، `metadata/` (495 `*.info.json`)، `transcripts/2026-11-09/` | مصدر YT500 |
| `…/lyrics/latest/` | `lyrics.db.gz` (~2MB مضغوط)، `manifest.json` | قاعدة كلمات 13 فنانًا |
| `…/OSTRIS_Arabic_Suno_Finetuning/v3_arabmaqamrock_dataset.zip` | **2,530,501,579 بايت (2.36 GiB)**، رفع 2026-10-10 + `.sha256` | حسب خطة v3: **438 mp3 + 438 txt**؛ هنا **كلمات الـ438** (ليست في zips الترانزكربت). **لم يُنزَّل/يُتحقق بعد** |

*(البادئة: `gs://<bucket>/`)*

---

## 2) الداتاست المخصّب: `177_abc_lyrics_dataset_enriched.pkl`

- 177 صفًا، 24 عمودًا. الصف **106** = تراكنا `kurd_antara_mullaq_21072026_007_982e3dca`.
- أهم الحقول: `track_id`، `maqam`، `lyric_group_id`، `sections`، `plain`، `style_prompt`، `ABC_SCORE`، `score_key`، `score_beats`، `score_downbeats`، `score_chords`، `score_structure`، `score_melody_vocal`، `score_melody_instrumental`، `alignment_words`، `alignment_lines`، `alignment_qa`، `alignment_uris`، `audio_sha256`، `mp3`.
- صيغ الحقول: `score_beats`: `[time_s, beat_in_bar, meter_num, meter_den]`؛ `score_downbeats`: `[time_s…]`؛ `score_chords`: `[start, end, 'F:min']`؛ `score_key`: `[[start, end, 'F:minor']]`؛ `score_melody_vocal`: `[start, end, pitch_midi]`؛ `alignment_lines`: `{line, text, start, end}`؛ `alignment_words`: `{word, start, end, line}`.

**إحصاءات:**
- 177 تراكًا، **112 قصيدة** (`lyric_group_id`: 29 ثنائي، 6 ثلاثي، 8 رباعي)، 4,992 سطرًا، 24,292 كلمة، **84,609 نوتة غناء**، 25,069 كوردًا.
- 177/177 لها `ABC_SCORE` (سكور كامل Vocal+Ins، **بلا سطور `w:`**).
- توزيع الوسم: هجاز 49، عجم 43، كرد 43، نهاوند 42.
- تغطية المحاذاة: وسيط 0.971 (مدى 0.907–1.0)؛ 59 تراكًا فيها تحذيرات كلمة طويلة (`word_dur_max` حتى 39ث)؛ 9 حالات يُشتبه بزيادة rendition.
- توزيع `score_key` (كله مينور): `D:minor` 72، `D#:minor` 31، `G:minor` 28، `C:minor` 20، `F:minor` 15، `E:minor` 4، `A:minor` 3، `Bb:minor` 2، `B:minor` 1، `G#:minor` 1.
- توزيع `score_chords`: min 14,510 / maj 10,276 / N (بلا كورد) 183 / sus 40 / 7 30 / hdi 14 / dim 12 / أخرى.
- رؤوس `ABC_SCORE` كلها مفاتيح مينور (`K:Dm`, `D#m`, `Gm`, `Cm`, …).

---

## 3) التحقق من المقامات (النتيجة: الوسم برومبت لا قياس)

### من نوتات السكور (177 تراكًا)
طريقة: histogram لـ`score_melody_vocal` موزونًا بالمدة ومنسوبًا لتونيك `score_key`، ثم مقارنة قوالب السلالم (عجم/نهاوند/كرد/هجاز) لكل التونيكات.

- **0/177** فيه الثالثة الكبيرة أقوى من الصغيرة (وسيط `major3 − minor3` = −0.115).
- متوسط نسبة الثالثة الكبيرة: عجم 0.0%، هجاز 0.0%، كرد 0.0%، نهاوند 0.1%؛ الثالثة الصغيرة 10.6–12.3%.
- متوسط b2: عجم 0.0%، هجاز 0.0%، كرد 0.2%، نهاوند 0.4% (أعلى 3 تراكات فقط فيها أثر b2: 151، 134، 158).
- أول كورد مينور في **174/177** (عجم 43/43، هجاز 49/49، كرد 41/43، نهاوند 41/42)؛ آخر كورد مينور في **165/177**.
- ملاءمة قوالب السلالم: كل «عجم» → نهاوند (43/43)، كل «هجاز» → نهاوند (49/49، وكرد ثانيًا)، «كرد» → نهاوند 42/43، «نهاوند» → نهاوند 42/42. ولا تراك يطابق عجم (major) أو هجاز.

### من الصوت (CQT) — 5 تراكات
طريقة: `librosa.load` → `effects.harmonic` → CQT (36 bpm/أوكتاف، من C2، 252 صنفًا) → تجميع طاقة_classes النغمية → مطابقة قوالب السلالم. تأكدنا أولًا أن `sha256` ملف mp3 الموجود في tar الملف يطابق `audio_sha256` في الـpkl (**تطابق للخمسة**).

| الصف | الوسم | `score_key` | أعلى pitch classes (صوت) | الثالثة الكبيرة/الصغيرة (صوت) | الحكم |
|---:|---|---|---|---|---|
| 0 | Ajam | F minor | F 23.6%، C 19.5%، C# 13.6%، D# 13.6% | 1.2% / 5.6% | **F minor** |
| 43 | Hijaz | C minor | C 32.4%، G 14.0%، F 12.0%، G# 8.1% | 1.3% / 6.1% | **C minor** |
| 92 | Kurd | D minor | (D) | 2.1% / 8.0% | **D minor** |
| 135 | Nahawand | G# minor | (G#) | 4.1% / 5.6% | G# minor |
| 106 | Kurd | D minor | D 15.1%، C 11.3%، A 10.7%، E 8.2%، D# 6.8% | 2.5% / 6.1% | **D minor** |

- الصف 106: نوتات الـpkl: C 14.4%، D 22.1%، E 18.7%، F 11.2%، G 8.4%، A 15.0%، A# 9.8% → D natural minor. نوتات `db/` عندنا مطابقة تقريبًا (E طبيعي 18.5%).
- ملفات الفحص في `/tmp/opencode/work/audio_check/` (لم تُرفع للمستودع): `audio/<Maqam>/<uuid>.mp3` للصفوف 0، 43، 92، 135، 106 + `chroma_check.py` و`chroma_check.json` (منسوخان في `analysis/`).
- **الاستنتاج:** الخلل في **التوليد** (Suno لم يلتزم بالمقام المطلوب) وSheetSage2 نقل ما سمعه؛ ليس عيبًا في المقامات كفكرة ولا في الترانسكربشن.

### قرار التعامل مع المقام
- لا ملفات مقامات ولا عتبات مقامية في هذه المرحلة.
- الوسم لا يُستخدم للتصنيف؛ الخروج عن المقام المطلوب = **ملاحظة ناعمة** في الفاحص فقط.
- الـ177 تُستخدم كمرجع **لحن** (إيقاع، مداخل، أربطة، مدى، قوس، قفلات، موتيفات).

---

## 4) `TRANSCRIPTS/v3_arabmaqamrock_dataset`

- `_index.json`: `n_tracks` 438؛ التوزيع حسب بادئة الوسم: **ajam 118، nahawand 112، hijaz 107، kurd 101**.
- كل مدخل: `abc_sha256`، `source_wav_sha256`، `zip`، `zip_bytes` (~62–63 KB)، `zip_sha256`، `uploaded_utc`، `restored_utc` (2026-12-24).
- محتوى الـzip (نموذج من 27 ملفًا): `melody_vocal.lab`، `melody_instrumental.lab`، `melody_full.lab`، `beat.lab`، `downbeat.lab`، `chord.lab`، `key.lab`، `structure.lab`، `score.abc` (Vocal+Ins)، `*.mid`، `events.json/tsv`، `playback.json`، `result.json`، `rhythm_events.lab`، `tokens.*`، `notation/` — **بلا lyrics ولا `w:` ولا alignment**.
- **تراكنا `kurd_antara_mullaq_21072026_007_982e3dca` في v3**: `melody_vocal.lab` = **493 سطرًا** (أول نوتة 12.53→12.89)، `Q:1/4=104` → **مطابق للمجلد المحلي** `track/`، ومختلف عن الـpkl (467 نوتة، Q=100). أي أن v3 = تشغيل SheetSage2 ثانٍ (أحدث/مختلف) عن التشغيل الذي بنيت عليه محاذاة الـpkl.
- الـ177 في الـpkl = مجموعة فرعية من الـ438 لكن من التشغيل المطابق لـ`five_stars/v1/transcripts/<uuid>/` (تحققنا: `melody_vocal.lab` في GCS فيه 467 سطرًا ومطابق تمامًا لـ`score_melody_vocal` في الـpkl؛ وكذلك beat 490، downbeat 126، chord 146، structure 17، instrumental 292).
- `five_stars/v1/derived/a1/` = 177 مجلدًا فقط، و`corpus/lyrics.jsonl` = 177 سطرًا → المحاذاة متوفرة لـ177 فقط.
- الخلاصة: v3 لا يضيف تنوعًا موسيقيًا عن الـ177 (نفس أسلوب Suno، ونفس مشكلة الوسم)، فائدته المحتملة 261 تراكًا إضافيًا بلا محاذاة.

---

## 5) `TRANSCRIPTS/YT500/YT500` (أغاني بشرية حقيقية)

### المصدر والحالة
- `_manifest.jsonl`: 495 تراكًا + سطر رأس؛ `corpus: yt_top_500_music_playlist` (إصدار 2026-11-09)؛ `source_prefix: gs://<bucket>/yt_top_500_music_playlist`؛ `total_audio_seconds` 137,786.63 (**38.3 ساعة**)؛ `n_shards` 25؛ `n_duplicate_groups` 5 (10 تراكات)؛ 495 video_id و495 sha256 فريد.
- 30 فنانًا؛ أكثرهم: Majid Al Mohandis 76، Elissa 67، Amr Diab 45، Rabeh Saqer 32، Abdul Majeed Abdullah 31، Assala Nasri 27، Waleed Al Shami 23، Wael Kfoury 22، Najwa Karam 17، Tamer Hosny 16، Oumaima Taleb 15، Assi El Hallani 13، Hussain Al Jassmi 13، Fadl Shaker 11 …؛ Tiers: Tier 1 = 348، Tier 2 = 134، Tier 3 = 13.
- `_index.json`: 25 ألبومًا (shard): **21 `done` + 4 `partial`** (shard-01، 03، 20، 24؛ كل واحدة فيها تراك فاشل واحد)؛ تواريخ الإكمال 2026-11-09T18:53Z → 2026-11-10T04:11Z؛ المجاميع: `track_count` 495، `ok` 487، `flagged` 4، `failed` 4.
- `_paused_at.txt` و`_resume.md` (يقولان 178/495) **بقايا إيقاف قديم**؛ التشغيل أكمل لاحقًا.
- التراك الوحيد `status` في `_manifest.jsonl` كله `pending` (المانيفست لم يُحدَّث بعد الإكمال؛ الاعتماد على `_index` و`abc/*.json`).

### ملفات `YT500/abc/shard-01..25.json` (4.7MB إجمالًا)
- 495 مدخل تراك؛ `transcribe_status`: **ok 491**، `no-abc` 4 (shard-01/0655_dcxCOzupe00، shard-03/0006_INJSYLVA_fg، shard-20/0176_h9BH8M5ot2c، shard-24/0552_AsE0VyQX1B0).
- حقول كل تراك: `abc`، `abc_melody`، `abc_sha256`، `key`، `tempo_bpm`، `meters`، `sections`، `notes_vocal`، `notes_ins`، `has_chords`، `lyrics_eligible`، `qc`، `audio_sha256`، `source_uri`، `raw_gcs`، `youtube_title`، `source_artist`، `duration_s` …
- `abc`: فيه صوتان `V: Vocal` و`V: Ins` مع رموز الكوردات inline؛ `abc_melody` كذلك يحتوي الصوتين (ليس vocal-only)؛ **0/491 فيها سطور `w:`** — لا كلمات ولا محاذاة.
- `lyrics_eligible`: True لدى 491/491 (مجرد علم).
- `qc`: `parse: ok` لدى 491/491؛ يحتوي كذلك `octave`، `vocal_range`، `coverage`، `flags`…

**أرقام الـ491 تراكًا (من `abc` JSON):**
- **المفاتيح:** 22 مفتاحًا مختلفًا؛ **464 مينور / 27 major**.
  - الأكثر: Em 57، Cm 53، Am 53، Gm 52، Dm 51، Bbm 40، Fm 37، F#m 28، Bm 27، G#m 24، D#m 23، C#m 19.
  - major: F 8، G 3، C 3، Db 3، Ab 2، Bb 2، B 2، F# 2 (+ مفاتيح أخرى في الذيل).
- **السرعة:** وسيط 90 BPM (p10 = 70، p90 = 133).
- **الأوزان (meters):** 4/4 فقط 173، 2/4 فقط 168، والباقي مختلطة (تتضمن 1/4، 3/4، 3/8، 1/8 في أقسام).
- **نوتات الغناء:** المجموع **266,971** (وسيط 539 للتراك)؛ نوتات الآلات 127,839.
- **الأقسام:** وسيط 9 لكل تراك.
- **الكوردات:** 491/491 لها كوردات.
- **الفجوة الأساسية:** لا كلمات ولا `w:` → لازم: استخراج قناة الغناء من `abc`، ثم كلمات + محاذاة.

### قاعدة الكلمات `lyrics/latest/lyrics.db.gz`
- `manifest.json`: `total_songs` 2,645؛ `songs_with_lyrics` 1,651؛ `songs_with_synced` 1,111؛ `lyrics_candidates` 2,847؛ `needs_review` 168؛ 13 فنانًا: Elissa، Fadl Shaker، Majid Al Mohandis، Amr Diab، Rabeh Saqer، Abdul Majeed Abdullah، Assala Nasri، Waleed Al Shami، Najwa Karam، Wael Kfoury، Nawal El Kuwaitia، Tamer Hosny، Kadim Al Sahir.
- الجداول: `artists`، `artist_aliases`، `songs`، `song_sources`، `lyrics` (text_raw، text، has_synced، has_word_sync، match_score…)، `missing`، `lyrics_fts`…
- **تغطية YT500 (تقريبية):** الفنانين الـ13 يغطون **383/491** تراكًا؛ مطابقة عناوين بسيطة (≥0.85 بعد التطبيع) أعطت **~262** عنوانًا؛ منها **232** لها كلمات و**214** لها كلمات متزامنة. (المطابقة خشنة — تحتاج تحققًا لكل عنوان.)
- الباقي (17 فنانًا خارج القاعدة + العناوين غير المطابقة) يحتاج ASR/جمع كلمات أو استبعاد من بيانات «نص→سكور» مع إبقائه في بنك الألحان.

---

## 6) قياسات بنك الجمل على الـ177 (المصدر: `score_melody_vocal` + `alignment_lines`)

طريقة: كل نوتة تنسب لسطر إذا وقعت بدايتها داخل `[start, end)` (السطر الأخير: كل ما بعد بدايته). تقسيم إضافي إلى «عبارات فرعية» عند سكتة ≥ ضربة.

- أسطر فيها نوتات: **4,990** من 4,992؛ نوتات منسوبة: 77,243 من 84,609 (91.3%).
- نوتات/سطر: وسيط **15** (p25 14، p75 17، الأدنى 1، الأعلى 64).
- عبارات فرعية: **5,686** (وسيط 14 نوتة، p25 11، p75 16، الأعلى 29، أحادية 25)؛ منها 5,631 بـ≥3 نوتات و5,578 بـ≥4 نوتات.
- **الموتيفات** (نوافذ منزلقة، الشكل = فروق أنصاف التون فقط، بغض النظر عن الطبقة):

| الطول | عدد المرات | أشكال فريدة | حصة أكثر 5 | أكثر الأشكال |
|---|---:|---:|---:|---|
| 3 نوتات | 65,896 | 250 | 39.3% | (0,0) 7040؛ (0,-2) 6148؛ (-2,0) 6062؛ (-2,-2) 3528 |
| 4 نوتات | 60,265 | 1,205 | 15.6% | (0,0,0) 2382؛ (0,-2,0) 2335؛ (0,0,-2) 1678؛ (-2,0,-2) 1602 |
| 5 نوتات | 54,687 | 3,773 | 6.2% | (0,0,0,0) 910؛ (0,-2,0,-2) 724؛ (0,0,-2,0) 609؛ (0,0,0,-2) 585 |

- **قوالب إيقاع السطر** (مدد بالربع ضربة، خام بلا تكميم): 4,990 سطرًا، **4,658 قالبًا فريدًا**، حصة أكثر 5 = 0.7% → تحتاج تكميمًا على شبكة قبل الاسترجاع.
- **القفلات** (آخر فاصلة بين آخر نوتتين في العبارة الفرعية، 18 شكلًا): 0 (1,985)، −2 (1,539)، −1 (1,274)، +2 (317)، −3 (191)، +1 (142)، −4 (91)، +3 (49)، +4 (32)، +5 (13).

**الملمس (177 تراكًا):**

| المقياس | المراجع (177) | الوكيل القديم (وثيقة) |
|---|---:|---:|
| حصة أكثر 3 قوالب إيقاعية | وسيط 22% (الربع–الثلث 17–28%) | 86% |
| أسطر تبدأ على أول المازورة | 20.6% من 4,992 (وسيط التراك 9%) | 28/28 = 100% |
| بدايات نوتات خارج الضربة | وسيط 64% | — |
| المدى الصوتي (p95−p05) | وسيط 15 نصف تون (14–17) | 10 |
| نوتات تعبر خط المازورة | وسيط 2.7% | 0 |
| نسبة السكتات | وسيط 30% (22–39%) | — |
| قفزات > 4 أنصاف تون | وسيط 5.6% (p95 7.8%) | — |

---

## 7) مقارنة محاذاتنا (`db/`) بمحاذاة الـpkl للصف 106

- **الربط الدلالي**: 100% نفسه — 28 سطرًا و134 كلمة.
- **التوقيت**: محاذاتنا (المبنية على `melody_vocal.lab` 493 نوتة) تسبق pkl: MAE **1.18 ثانية** عند بدايات الكلمات، 34% فقط ضمن 0.5 ثانية، والفرق ينمو إلى ~3 ثوانٍ في الـOutro.
- **أيهما أدق؟** دليل CQT salience + ASR المقيّد (prompted) مع توقيت الـpkl.
- **السبب الجذري**: توقيت `melody_vocal.lab` المحلي (493 نوتة) لا خوارزمية DP. `db/` تحتاج إما إعادة البناء على نسخة GCS (`five_stars/v1/transcripts/982e3dca…/` = 467 نوتة) أو تحويل توقيت أولًا.
- ملفات دليل ASR: `analysis/asr_small.json`، `analysis/asr_small_225_282_prompt.json`.

---

## 8) مراجع من مستودع `arabmaqamrock` (خارجي)

- Remote: `https://github.com/akbargherbal/arabmaqamrock.git` (آخر commit وقت الجلسة `2d84f43 plumbing: repair SheetSage2 ABC edge-case failures`).
- `check_abc.py`: فاحص بنية/ملمس/أصالة؛ عتبات: `MIN_SILENCE = 0.25`، `MIN_OFFBEAT = 0.25`، `MIN_REGISTER_SPAN = 12`، `MIN_DESCENDING = 0.40`، `MAX_PHRASE_OVERLAP = 0.35`، `ORIGINALITY_K = 8`، `MAX_LEAP = 7`؛ يدعم `--corpus-dir`.
- `docs/plans/five-stars-abc-corpus.md`: مصدر الـ177؛ «maqam label is a prompt, not a measurement»؛ البرومبت ثابت؛ 112 قصيدة فريدة؛ 89/177 لها تقييمات سماعية سابقة.
- `docs/plans/v3-arabmaqamrock-transcription.md`: خط v3 (438 تراك) وGCS `TRANSCRIPTS/v3_arabmaqamrock_dataset/`.
- `scores/llm_score_writer/` و`scores/` فيها سكورات وكيل قديمة/محسّنة للاختبار.

---

## 9) قرارات معتمدة (ملخص؛ التفاصيل في `docs/منهج-التكييف-والبنك.md` و`docs/DECISIONS.md`؛ خلفية الخطة الأصلية المؤرشفة في `docs/archive/PLAN-master.md`)

- الهدف: **لحن حيّ** يتسمّع أكثر من مرة، لا سكور صحيح بليد. الحكم النهائي: **A/B سماعي** مع المستخدم (5 قصائد جديدة، قديم مقابل جديد، أعمى؛ النجاح: تفضيل الجديد في ≥4/5).
- **المحرك (2026-12-25، `docs/منهج-التكييف-والبنك.md`):** التكييف قبل التأليف — `refs/` + `bank/` (بطاقات: أقواس، قوالب إيقاع/كنتور، مقتطفات بـ`w:`، موتيفات، قفلات، أنماط نَفَس) + المكتبي `retrieve.py` (3–5 بطاقات لكل سؤال، تنويع، مطابقة أقرب) + الفاحص. الوكيل: حلّل → اسأل → اختر وكيّف → الحم → افحص → أصلح موضعيًا بإعادة السؤال؛ التأليف الحر آخر ملجأ للروابط. **فحص النسخ/الأصالة بعد الكتابة** يعمل منذ v0.6.0 عبر حارس النسخ `copy_guard.py` ضمن `review.py` في خط الإنتاج على `work.abc` (لا يقيّد الوكيل أثناء العمل).
- المراحل: (1)–(3) الأساس (A) مكتمل → (4أ/4ب) المكتبي والمسار السريع والخطة/المترجم مكتملة → **v0.2.2** أضافت طبقة C من YT500 وأزالت فحص الأصالة → **v0.2.3** أضافت تقدير المدة/الـBPM الاسترشادي وتقرير `check.py --compare` والمثال الكامل → **v0.6.0** المقتطف الكامل وحدة أساسية وتحويل السلّم `scale_map` وفصل بوابة الوكيل عن مراجعة خط الإنتاج (أول محطة توقف) → **v0.7.0** تأصيل الفلسفة وسجل الأدوات المحلي وتوثيق الجلسات → **v0.8.0–v0.13.0** ملخص الورقة والفحص والتوثيق وخط الآلة الاختياري وورقة الخيارات الحية → **v0.14.0** لوحات الإعادة والجواب المرفق وحقائق المدد وحزمة وثائق الإنتاج → **v0.15.0** مثال «قمر بغداد» وإعادة كتابة `SKILL.md` (محطة توقف محفوظة داخل v0.19.0) → **v0.16.0** حزمة claude.ai المضغوطة → **v0.17.0** بذرة الورقة واستبعاد مراجع القصيدة وتوحيد المفاتيح المقامية → **v0.18.0** ظواهر تسليم الآلة وخيارات الجواب وتوزيع الآلة وتسمية المثال → **v0.19.0** فقرة التصوّر المرئي قبل الأدوات وتدقيق اتساق الوثائق (**محطة التوقف الحالية** غير القابلة للتراجع، تحفظ v0.15.0 وv0.6.0) → **v1.0.0** ترقية رقم الإصدار وتنظيف البيانات الخاصة والمسارات المطلقة → **v1.0.1** التوقّف عند غياب الكلمات، وفرص العودة الاختيارية من الوسوم، وصمت `join_breaths` بمازورة كاملة، وإعادة كتابة `SKILL.md` → **v1.0.2** قياسات `form_measures` للعلم فقط في المراجعة، وإعادة كتابة `SKILL.md` ووثائق الإنتاج كتعليمات واحدة، وإزالة تكرار عبارات الاختيارية، وتجربة الحد الأدنى للشكل ورجوعها (**الإصدار الحالي**؛ التفاصيل في `CHANGELOG.md`). المتبقي: اختبار A/B البشري (المرحلة 5، طقم `scores/phase4b/ab/` جاهز) وأسئلة المالك/خط الإنتاج المفتوحة في `docs/ملاحظات-الإصدار-القادم.md`، ثم الهدفان القادمان المسجّلان فقط: رفع الجودة فوق 9/10 بالضبط الدقيق (finetuning)، وتقليل التكلفة من نحو 25k–40k توكن لكل سكور مولّد، مع الحفاظ على محطة v0.19.0 وعدم التراجع عنها.
- **مصنع بيانات التدريب (الاتجاه الأكبر، وهو أساس الخطة):** توليد أزواج (كلمات → سكور) بدورة التكييف + سجل أصل + فاحص كبوابة + عينة سماع 20–30؛ B = 438 (كلماتها في `OSTRIS…/v3_arabmaqamrock_dataset.zip`، محاذاة الـ261 بـDP) وC = YT500 (موتيفات/قفلات بشرية، بلا قدوة هيكل) للتوسعة.

---

## 10) ملفات مؤقتة لم تدخل المستودع (موجودة في `/tmp/opencode/work` وقت الجلسة)

| الملف | الحجم | البديل |
|---|---:|---|
| `yt_abc/shard-01..25.json` | 4.7MB | `gcloud storage cp '…/TRANSCRIPTS/YT500/YT500/abc/shard-*.json' yt_abc/` |
| `lyrics.db` | 15MB | `lyrics/latest/lyrics.db.gz` |
| `audio_check/*.tar` | ~1GB | `five_stars/v1/audio/{Ajam,Hijaz,Kurd,Nahawand}.tar` |
| `audio_check/audio/<Maqam>/*.mp3` (5 ملفات) | — | نفس الـtars (الصفوف 0، 43، 92، 135، 106) |
| `audio16k.wav` (9MB)، `cqt_abs.npy` (25MB)، `cqt_times.npy`، `librosa_beats.npy` | — | تُعاد من `track/audio/…mp3` |
| `v3_sample.zip` | 105KB | `TRANSCRIPTS/v3_arabmaqamrock_dataset/kurd_antara_mullaq_21072026_007_982e3dca.zip` |
| `yt_sample/` | — | `TRANSCRIPTS/YT500/YT500/shard-01/0044_ZLhWlUFmGMA.tar.gz` |

## YT500 shard schema (inspected 2026-12-26)

- `shard-*.json` (25 files): `{version, artist:"YT500", album, generated_at, ..., tracks:[...]}`.
- Track keys include `track_id`, `artist`, `source_artist`, `title`, `video_id`, `duration_s`, `transcribe_status` (`ok` 491 / `no-abc` 4), `abc` and `abc_melody` (SheetSage2 native YuE2 two-voice ABC, `V: Vocal` + `V: Ins`, chord symbols in Vocal, `% section` labels; 0 with `w:`), `key`, `tempo_bpm`, `meters`, `sections`, `notes_vocal` (sum 266,971), `notes_ins`, `qc`.
- Pitch content parses with `scripts/yue2_abc.py`; tied continuations merge to sounding notes (263,879 after merge). Normalized source: `scripts/intake_c.py` -> `data/yt500/tracks.jsonl` (vocal only, lines = printed vocal music lines, sections from `%` labels).
- `lyrics.db.gz` -> SQLite tables `artists`, `songs`, `lyrics` (2,847 rows: plain 1,735 / synced 1,112 in LRC `[mm:ss.xx]`; 13 artists).
