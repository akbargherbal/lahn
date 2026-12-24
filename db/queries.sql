-- ============================================================
--  queries.sql — استعلامات جاهزة (تشتغل على تراك واحد أو آلاف التراكات)
--  جرّبها:  sqlite3 db/music.db < queries.sql
-- ============================================================

-- 1) جرد الملفات: كم ملف لكل دور، وهل فيه تكرار؟
SELECT role, COUNT(*) AS files, COUNT(DISTINCT track_id) AS tracks
FROM files GROUP BY role ORDER BY files DESC;

SELECT rel_path, is_duplicate_of
FROM files WHERE is_duplicate_of IS NOT NULL ORDER BY rel_path;

-- 2) ملخص كل تراك
SELECT * FROM v_track_summary ORDER BY track_id;

-- 3) مصفوفة المقام × المقام الموسيقي (key) + السرعة والطول
SELECT maqam_hint, key_raw, COUNT(*) AS tracks,
       ROUND(AVG(bpm), 1) AS avg_bpm,
       ROUND(AVG(duration_s), 1) AS avg_dur_s
FROM v_track_summary
GROUP BY maqam_hint, key_raw
ORDER BY tracks DESC;

-- 4) أكثر انتقالات الكوردات على مستوى الكوربس (مع نسبة الانتشار)
SELECT from_chord, to_chord, SUM(n) AS total,
       COUNT(DISTINCT track_id) AS tracks_with_transition
FROM v_chord_transitions
GROUP BY from_chord, to_chord
ORDER BY total DESC LIMIT 25;

-- 5) بصمة كل مقام: أي كوردات تظهر معه ونسبتها
WITH per_track AS (
  SELECT t.track_id, t.maqam_hint, c.root_name || ':' || c.quality AS chord, COUNT(*) AS n
  FROM chords c JOIN tracks t USING (track_id)
  GROUP BY 1, 2, 3
), per_track_share AS (
  SELECT *, n * 1.0 / SUM(n) OVER (PARTITION BY track_id) AS share FROM per_track
)
SELECT maqam_hint, chord, COUNT(DISTINCT track_id) AS tracks,
       ROUND(AVG(share) * 100, 1) AS avg_share_pct
FROM per_track_share GROUP BY maqam_hint, chord
HAVING tracks >= 1
ORDER BY maqam_hint, avg_share_pct DESC;

-- 6) "أعطني أغاني فيها تسلسل كوردات معيّن" (n-gram بحث)
WITH seq AS (
  SELECT track_id, ROW_NUMBER() OVER (PARTITION BY track_id ORDER BY start_s) AS rn, chord
  FROM v_chord_changes
), grams AS (
  SELECT track_id, rn,
         GROUP_CONCAT(chord, ' > ') OVER (PARTITION BY track_id ORDER BY rn
                                          ROWS BETWEEN CURRENT ROW AND 3 FOLLOWING) AS gram,
         COUNT(*) OVER (PARTITION BY track_id ORDER BY rn
                        ROWS BETWEEN CURRENT ROW AND 3 FOLLOWING) AS n
  FROM seq
)
SELECT track_id, rn, gram FROM grams
WHERE n = 4 AND gram LIKE 'G:min > C:maj > F:maj > A:maj'
ORDER BY track_id, rn;

-- 7) حركة اللحن: توزيع الفواصل (خطوة / ثالثة / قفزة) — مؤشر أسلوبي لكل مقام/مغني
WITH iv AS (
  SELECT track_id, voice,
         pitch - LAG(pitch) OVER (PARTITION BY track_id, voice ORDER BY onset_s, idx) AS d
  FROM notes
)
SELECT voice,
       CASE WHEN d = 0 THEN 'repeat'
            WHEN ABS(d) <= 2 THEN 'step(1-2)'
            WHEN ABS(d) <= 4 THEN 'third(3-4)'
            WHEN ABS(d) <= 7 THEN 'fourth/fifth(5-7)'
            ELSE 'big leap(>7)' END AS move,
       COUNT(*) AS n,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY voice), 1) AS pct
FROM iv WHERE d IS NOT NULL
GROUP BY voice, move ORDER BY voice, pct DESC;

-- 8) توقيع البنية: ترتيب المقاطع المختصر (للتنقيب عن أنماط الأشكال)
SELECT track_id, GROUP_CONCAT(code, '-') AS form
FROM (SELECT track_id, idx, SUBSTR(label, 1, 1) AS code FROM sections ORDER BY track_id, idx)
GROUP BY track_id;

-- 9) معدل التكرار الهارموني: كم مقطع يعيد نفس تسلسل الكوردات؟
WITH sig AS (
  SELECT track_id, section_idx, GROUP_CONCAT(chord, '>') AS seq
  FROM v_chord_changes WHERE section_idx IS NOT NULL
  GROUP BY track_id, section_idx
), rep AS (
  SELECT track_id, seq, COUNT(*) AS c FROM sig GROUP BY track_id, seq
)
SELECT track_id, SUM(CASE WHEN c > 1 THEN c ELSE 0 END) AS repeated_sections,
       COUNT(*) AS distinct_sequences
FROM rep GROUP BY track_id;

-- 10) كفاءة "التوزيع" (لكل الملفات): نسبة النوتات اللي على نغمات الكورد، وكثافة الملء
SELECT track_id, voice, COUNT(*) AS notes,
       ROUND(AVG(is_chord_tone) * 100, 1) AS chord_tone_pct,
       ROUND(AVG(dur_s), 3) AS avg_note_s
FROM v_notes_enriched GROUP BY track_id, voice;

-- 11) مشكلة الجودة الأشهر عبر الكوربس (أي مقاطع/راكات تشتكي منها)
SELECT flag, COUNT(*) AS flags, COUNT(DISTINCT track_id) AS tracks
FROM quality_flags GROUP BY flag ORDER BY flags DESC;

-- ============================================================
--  طبقة الكلمات ومحاذاتها مع اللحن (lyrics alignment)
-- ============================================================

-- 12) ملخص الكلمات والمحاذاة لكل تراك (المقاطع، الأسطر، الكلمات، المقاطع الصوتية، نسبة النوتات)
SELECT t.track_id,
       (SELECT COUNT(*) FROM lyrics_sections s WHERE s.track_id=t.track_id) AS sections,
       (SELECT COUNT(*) FROM lyric_lines l WHERE l.track_id=t.track_id) AS lines,
       (SELECT COUNT(*) FROM lyric_words w WHERE w.track_id=t.track_id) AS words,
       (SELECT COUNT(*) FROM lyric_syllables y WHERE y.track_id=t.track_id) AS syllables,
       (SELECT COUNT(*) FROM notes n WHERE n.track_id=t.track_id AND n.voice='vocal') AS vocal_notes,
       (SELECT ROUND(AVG(n_notes), 2) FROM lyric_lines l WHERE l.track_id=t.track_id) AS avg_notes_per_line,
       (SELECT ROUND(SUM(n_notes)*1.0/SUM(n_syllables), 2) FROM lyric_lines l WHERE l.track_id=t.track_id) AS notes_per_syllable
FROM tracks t;

-- 13) أسطر تراك معيّن مع توقيتها (بدّل المعرّف أو احذف الشرط لكل التراكات)
SELECT idx, section_label, line_in_section, ROUND(start_s,2) start_s, ROUND(end_s,2) end_s,
       n_notes, n_syllables, ROUND(n_notes*1.0/n_syllables, 2) notes_per_syl,
       first_note_idx, last_note_idx, text
FROM lyric_lines
WHERE track_id = 'kurd_antara_mullaq_21072026_007_982e3dca'
ORDER BY idx;

-- 14) كلمات تراك معيّن مع توقيت البداية/النهاية (جاهزة لكاريوكي/بحث)
SELECT line_idx, section_label, word_idx, text, n_syllables,
       ROUND(start_s,2) start_s, ROUND(end_s,2) end_s,
       first_note_idx, last_note_idx
FROM v_lyric_words
WHERE track_id = 'kurd_antara_mullaq_21072026_007_982e3dca'
ORDER BY line_idx, word_idx;

-- 15) توزيع المقاطع الصوتية حسب عدد النوتات لكل مقطع (1 = عادي، 2+ = مدّ/ميلزما)
SELECT n_notes, COUNT(*) AS syllables, ROUND(COUNT(*)*100.0/SUM(COUNT(*)) OVER (), 1) AS pct
FROM lyric_syllables
GROUP BY n_notes ORDER BY n_notes;

-- 16) الأسطر المكرّرة حرفيًا (اللازمة/الـ Outro) ومقارنة عدد نوتاتها
SELECT text, COUNT(*) AS repeats, GROUP_CONCAT(idx) AS line_idxs,
       GROUP_CONCAT(n_notes) AS notes_per_line, GROUP_CONCAT(n_syllables) AS syl_per_line
FROM lyric_lines
GROUP BY track_id, text HAVING COUNT(*) > 1
ORDER BY repeats DESC, MIN(idx);

-- 17) الأقسام الغنائية وأطول/أقصر سطر فيها (لكشف الأداء الأبطأ/الأسرع)
SELECT section_label, COUNT(*) AS lines,
       ROUND(AVG(n_notes*1.0/n_syllables), 2) AS avg_notes_per_syl,
       ROUND(AVG(n_notes), 1) AS avg_notes_per_line,
       ROUND(AVG(end_s - start_s), 2) AS avg_line_s
FROM lyric_lines GROUP BY track_id, section_label
ORDER BY track_id, MIN(idx);
