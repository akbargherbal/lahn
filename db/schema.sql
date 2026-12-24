-- ============================================================
--  music.db  ·  مخطط موحّد لتحليل تراكات (SheetSage2 / arabmaqamrock)
--  كل الجداول مربوطة بـ track_id، فتشيل آلاف التراكات بنفس الهيكل.
-- ============================================================
PRAGMA foreign_keys = ON;

-- 1) التراكات: صف واحد لكل ملف صوتي/تراك
CREATE TABLE IF NOT EXISTS tracks (
    track_id        TEXT PRIMARY KEY,          -- اسم مجلد التراك
    title_hint      TEXT,                      -- من اسم الملف (اختياري/تقريبي)
    maqam_hint      TEXT,                      -- أول حقل باسم الملف (مثال: kurd)
    source_file     TEXT,                      -- من meta.json
    source_sha256   TEXT,                      -- بصمة الملف الصوتي الأصلي (للـ dedup)
    duration_s      REAL,
    key_raw         TEXT,                      -- مثل D:minor (من key.lab)
    key_tonic_pc    INTEGER,                   -- 0..11 (D = 2)
    key_mode        TEXT,                      -- minor / major / ...
    bpm_avg         REAL,                      -- من متوسط فجوات beat.lab
    created_utc     TEXT,
    tool            TEXT,
    model           TEXT,
    model_revision  TEXT,
    audio_seconds   REAL,                      -- meta.json duration_s (زمن الملف الأصلي)
    transcribe_s    REAL,                      -- result.json elapsed_seconds
    abc_measures    INTEGER,
    ingest_warnings TEXT                       -- JSON list
);

-- 2) فهرس الملفات: كل ملف في مجلد التراك + بصمته + دوره + هل هو مكرر
CREATE TABLE IF NOT EXISTS files (
    track_id       TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    rel_path       TEXT NOT NULL,              -- مثال: notation/song_chords.txt
    sha256         TEXT NOT NULL,
    bytes          INTEGER,
    role           TEXT,                       -- meta | tokens | events | chords | notes | score | ...
    is_duplicate_of TEXT,                      -- نفس المحتوى بالضبط لملف ثاني (rel_path)
    PRIMARY KEY (track_id, rel_path)
);

-- 3) البنية (مقاطع: intro / verse / chorus / interlude / outro)
CREATE TABLE IF NOT EXISTS sections (
    track_id  TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    idx       INTEGER NOT NULL,
    label     TEXT NOT NULL,
    start_s   REAL NOT NULL,
    end_s     REAL NOT NULL,
    dur_s     REAL GENERATED ALWAYS AS (end_s - start_s) STORED,
    PRIMARY KEY (track_id, idx)
);

-- 4) النبضات (كل نبضة) + 5) بدايات المازورات (downbeats)
CREATE TABLE IF NOT EXISTS beats (
    track_id     TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    idx          INTEGER NOT NULL,
    time_s       REAL NOT NULL,
    beat_in_bar  INTEGER,
    meter_num    INTEGER,
    meter_den    INTEGER,
    PRIMARY KEY (track_id, idx)
);
CREATE TABLE IF NOT EXISTS downbeats (
    track_id TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    idx      INTEGER NOT NULL,
    time_s   REAL NOT NULL,
    PRIMARY KEY (track_id, idx)
);

-- 6) المازورات كما يراها المحرّك (تربط الزمن الحقيقي بالزمن المكتوب score_time)
CREATE TABLE IF NOT EXISTS measures (
    track_id      TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    idx           INTEGER NOT NULL,
    start_s       REAL NOT NULL,
    end_s         REAL NOT NULL,
    score_start   REAL NOT NULL,
    score_end     REAL NOT NULL,
    leading_rest  REAL,
    trailing_rest REAL,
    PRIMARY KEY (track_id, idx)
);

-- 7) الكوردات: مقطع لكل كورد، مع جذر موحّد (pitch class) وجودة
CREATE TABLE IF NOT EXISTS chords (
    track_id   TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    idx        INTEGER NOT NULL,
    start_s    REAL NOT NULL,
    end_s      REAL NOT NULL,
    root_pc    INTEGER NOT NULL,               -- 0=C .. 11=B  (A# و Bb كلها 10)
    root_name  TEXT NOT NULL,                  -- Bb (شكل موحّد للعرض)
    quality    TEXT NOT NULL,                  -- maj / min / ...
    raw        TEXT NOT NULL,                  -- النص الأصلي من chord.lab
    PRIMARY KEY (track_id, idx)
);
CREATE INDEX IF NOT EXISTS ix_chords_time ON chords(track_id, start_s);

-- 8) النوتات (اللحن: vocal + instrumental) من playback.json
CREATE TABLE IF NOT EXISTS notes (
    track_id   TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    idx        INTEGER NOT NULL,
    voice      TEXT NOT NULL CHECK (voice IN ('vocal','instrumental')),
    pitch      INTEGER NOT NULL,               -- MIDI
    onset_s    REAL NOT NULL,
    offset_s   REAL NOT NULL,
    dur_s      REAL GENERATED ALWAYS AS (offset_s - onset_s) STORED,
    velocity   INTEGER,
    PRIMARY KEY (track_id, idx)
);
CREATE INDEX IF NOT EXISTS ix_notes_time ON notes(track_id, onset_s);

-- 9) فويسنغ الكوردات (تراك Chords في MIDI: 4 نوتات لكل كورد)
CREATE TABLE IF NOT EXISTS chord_voicings (
    track_id  TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    idx       INTEGER NOT NULL,
    start_s   REAL NOT NULL,
    end_s     REAL NOT NULL,
    pitches   TEXT NOT NULL,                   -- JSON list مثل [38,50,53,57]
    PRIMARY KEY (track_id, idx)
);

-- 10) توكنات الموديل الخام (لتحليل سلوك الموديل فقط)
CREATE TABLE IF NOT EXISTS tokens (
    track_id  TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    pos       INTEGER NOT NULL,
    token_id  INTEGER NOT NULL,
    token     TEXT NOT NULL,
    kind      TEXT,                            -- control | timestamp | rhythm | chord | melody | dur | ...
    PRIMARY KEY (track_id, pos)
);

-- 11) الأحداث الدلالية (events.json) كـ JSON خام لأي إعادة معالجة
CREATE TABLE IF NOT EXISTS events (
    track_id     TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    subbeat      INTEGER NOT NULL,
    time_s       REAL NOT NULL,
    values_json  TEXT NOT NULL,
    tokens_json  TEXT NOT NULL,
    PRIMARY KEY (track_id, subbeat)
);

-- 12) أعلام الجودة: نتائج الفحوصات والـ diagnostics (لا نخبيها تحت السجادة)
CREATE TABLE IF NOT EXISTS quality_flags (
    track_id TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    flag     TEXT NOT NULL,                    -- duplicate_file | meter_inferred | enharmonic_spelling | ...
    detail   TEXT,
    PRIMARY KEY (track_id, flag, detail)
);

-- 13) الكلمات ومحاذاتها مع اللحن (من ملف lyrics الناتج مع الأغنية + نوتات الغناء)
CREATE TABLE IF NOT EXISTS lyrics_sections (
    track_id      TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    idx           INTEGER NOT NULL,            -- ترتيب القسم في ملف الكلمات (Intro, Verse 1, ...)
    label         TEXT NOT NULL,               -- Intro / Verse 1 / Verse 2 / Verse 3 / Outro
    tag           TEXT,                        -- الوسم الكامل من الملف (مع وصف الأداء)
    note          TEXT,                        -- وصف الأداء/الآلات بعد أول |
    n_lines       INTEGER,
    n_syllables   INTEGER,
    inline_notes  TEXT,                        -- وسوم إنتاجية داخل القسم مثل [distorted guitar swell]
    PRIMARY KEY (track_id, idx)
);
CREATE TABLE IF NOT EXISTS lyric_lines (
    track_id         TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    idx              INTEGER NOT NULL,         -- ترتيب السطر في الأغنية (0..27)
    section_label    TEXT NOT NULL,            -- Intro / Verse 1 / ...
    line_in_section  INTEGER NOT NULL,
    text             TEXT NOT NULL,            -- الشطر المشكول
    n_words          INTEGER,
    n_syllables      INTEGER,
    start_s          REAL,                     -- بداية أول نوتة في السطر
    end_s            REAL,                     -- نهاية آخر نوتة في السطر
    n_notes          INTEGER,
    first_note_idx   INTEGER,                  -- idx في جدول notes (voice='vocal')
    last_note_idx    INTEGER,
    block_idx        INTEGER,                  -- الكتلة الغنائية (مفصولة بسكتة > 5s)
    PRIMARY KEY (track_id, idx)
);
CREATE TABLE IF NOT EXISTS lyric_words (
    track_id        TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    line_idx        INTEGER NOT NULL,
    word_idx        INTEGER NOT NULL,
    text            TEXT NOT NULL,
    n_syllables     INTEGER NOT NULL,
    start_s         REAL NOT NULL,
    end_s           REAL NOT NULL,
    first_note_idx  INTEGER,
    last_note_idx   INTEGER,
    PRIMARY KEY (track_id, line_idx, word_idx)
);
CREATE TABLE IF NOT EXISTS lyric_syllables (
    track_id        TEXT NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    line_idx        INTEGER NOT NULL,
    word_idx        INTEGER NOT NULL,
    syl_idx         INTEGER NOT NULL,
    text            TEXT NOT NULL,             -- المقطع الصوتي تقريبًا (وَ / مُ / حَ / لِّ / مٌ)
    start_s         REAL NOT NULL,
    end_s           REAL NOT NULL,
    n_notes         INTEGER NOT NULL,          -- 1 = عادي، 2+ = مدّ/ميلزما على نفس المقطع
    first_note_idx  INTEGER,
    last_note_idx   INTEGER,
    pitches         TEXT,                      -- JSON list لطبقات النوتات
    PRIMARY KEY (track_id, line_idx, word_idx, syl_idx)
);
CREATE INDEX IF NOT EXISTS ix_lyric_lines_time ON lyric_lines(track_id, start_s);
CREATE INDEX IF NOT EXISTS ix_lyric_words_time ON lyric_words(track_id, start_s);

-- ============================================================
--  Views / مشتقات جاهزة للاستعلام
-- ============================================================

-- النوتة + الكورد الشغّال وقت بدايتها + المقطع + هل هي من نغمات الكورد
DROP VIEW IF EXISTS v_notes_enriched;
CREATE VIEW v_notes_enriched AS
SELECT
    n.track_id, n.idx, n.voice, n.pitch, n.pitch % 12 AS pitch_class,
    n.onset_s, n.offset_s, n.dur_s, n.velocity,
    (SELECT c.idx FROM chords c
      WHERE c.track_id = n.track_id AND c.start_s <= n.onset_s + 1e-6
      ORDER BY c.start_s DESC LIMIT 1) AS chord_idx,
    (SELECT sec.label FROM sections sec
      WHERE sec.track_id = n.track_id AND sec.start_s <= n.onset_s AND n.onset_s < sec.end_s
      LIMIT 1) AS section_label,
    (SELECT (n.pitch % 12) IN (
                c2.root_pc,
                (c2.root_pc + CASE c2.quality WHEN 'min' THEN 3 ELSE 4 END) % 12,
                (c2.root_pc + 7) % 12)
       FROM chords c2
      WHERE c2.track_id = n.track_id AND c2.start_s <= n.onset_s + 1e-6
      ORDER BY c2.start_s DESC LIMIT 1) AS is_chord_tone
FROM notes n;

-- تسلسل تغيّر الكوردات (بدون التكرار) + المقطع.
-- ملاحظة: أول كورد في كل مقطع يُعتبر "بداية" حتى لو كان نفس كورد المقطع السابق.
DROP VIEW IF EXISTS v_chord_changes;
CREATE VIEW v_chord_changes AS
WITH c AS (
    SELECT ch.track_id, ch.idx, ch.start_s, ch.raw AS chord,
           (SELECT sec.idx FROM sections sec
             WHERE sec.track_id = ch.track_id AND sec.start_s <= ch.start_s AND ch.start_s < sec.end_s
             LIMIT 1) AS section_idx
    FROM chords ch
), d AS (
    SELECT c.*,
           LAG(chord)      OVER w AS prev_chord,
           LAG(section_idx) OVER w AS prev_section_idx
    FROM c
    WINDOW w AS (PARTITION BY track_id ORDER BY idx)
)
SELECT d.track_id, d.start_s, d.chord, d.section_idx,
       (SELECT sec.label FROM sections sec
         WHERE sec.track_id = d.track_id AND sec.idx = d.section_idx) AS section_label,
       CASE WHEN d.prev_chord IS NULL OR d.prev_chord <> d.chord THEN d.prev_chord END AS prev_chord
FROM d
WHERE d.prev_chord IS NULL OR d.prev_chord <> d.chord
   OR d.section_idx IS NOT d.prev_section_idx;

-- انتقالات الكوردات (bigrams) — أساس شغل الماركوف والتحليل
DROP VIEW IF EXISTS v_chord_transitions;
CREATE VIEW v_chord_transitions AS
SELECT track_id, prev_chord AS from_chord, chord AS to_chord, COUNT(*) AS n
FROM v_chord_changes
WHERE prev_chord IS NOT NULL
GROUP BY track_id, prev_chord, chord;

-- حصة كل كورد لكل نوع مقطع (verse / chorus / ...)
DROP VIEW IF EXISTS v_section_chords;
CREATE VIEW v_section_chords AS
SELECT c.track_id, sec.label AS section_label, c.raw AS chord,
       COUNT(*) AS n_segments,
       ROUND(SUM(c.end_s - c.start_s), 2) AS total_s
FROM chords c
JOIN sections sec
  ON sec.track_id = c.track_id AND sec.start_s <= c.start_s AND c.start_s < sec.end_s
GROUP BY c.track_id, sec.label, c.raw;

-- كلمات الأغنية مع توقيتها (كلمة/مقطع) — جاهزة للكاريوكي أو البحث
DROP VIEW IF EXISTS v_lyric_words;
CREATE VIEW v_lyric_words AS
SELECT w.track_id, w.line_idx, l.section_label, w.word_idx, w.text, w.n_syllables,
       w.start_s, w.end_s, ROUND(w.end_s - w.start_s, 2) AS dur_s,
       w.first_note_idx, w.last_note_idx, l.text AS line_text
FROM lyric_words w JOIN lyric_lines l
  ON l.track_id = w.track_id AND l.idx = w.line_idx;

-- ملخص التراك في صف واحد
DROP VIEW IF EXISTS v_track_summary;
CREATE VIEW v_track_summary AS
SELECT
    t.track_id, t.title_hint, t.maqam_hint, t.duration_s, t.key_raw, ROUND(t.bpm_avg, 1) AS bpm,
    (SELECT COUNT(*) FROM sections s WHERE s.track_id = t.track_id) AS n_sections,
    (SELECT COUNT(*) FROM chords c WHERE c.track_id = t.track_id) AS n_chords,
    (SELECT COUNT(*) FROM notes n WHERE n.track_id = t.track_id AND voice = 'vocal') AS n_vocal,
    (SELECT COUNT(*) FROM notes n WHERE n.track_id = t.track_id AND voice = 'instrumental') AS n_ins,
    (SELECT ROUND(AVG(is_chord_tone) * 100, 1) FROM v_notes_enriched e WHERE e.track_id = t.track_id) AS chord_tone_pct,
    (SELECT COUNT(*) FROM quality_flags q WHERE q.track_id = t.track_id) AS n_quality_flags
FROM tracks t;
