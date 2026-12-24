#!/usr/bin/env python3
"""report.py — تقرير تجريبي سريع من music.db (يشتغل مع تراك واحد أو آلاف)."""
import argparse
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent


def show(con, title, sql, params=()):
    cur = con.execute(sql, params)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    print(f"\n### {title}")
    if not rows:
        print("(لا نتائج)")
        return
    print(" | ".join(cols))
    print("-" * min(160, sum(len(c) + 3 for c in cols)))
    for r in rows:
        print(" | ".join("" if v is None else str(v) for v in r))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-d', '--db', default=str(HERE / 'music.db'))
    ap.add_argument('-t', '--track', default=None)
    args = ap.parse_args()
    con = sqlite3.connect(args.db)
    where = "WHERE track_id = ?" if args.track else ""
    p = (args.track,) if args.track else ()

    show(con, "ملخص التراكات", "SELECT * FROM v_track_summary " + where, p)

    show(con, "المقاطع: المدة، تغيّرات الكورد، عدد النوتات", f"""
        SELECT s.idx, s.label, ROUND(s.start_s,2) start_s, ROUND(s.end_s,2) end_s, ROUND(s.dur_s,1) dur_s,
          (SELECT COUNT(*) FROM v_chord_changes c WHERE c.track_id=s.track_id AND c.section_idx=s.idx) chord_changes,
          (SELECT COUNT(*) FROM v_notes_enriched n WHERE n.track_id=s.track_id AND n.section_label=s.label
             AND n.voice='vocal' AND n.onset_s>=s.start_s AND n.onset_s<s.end_s) vocal_notes,
          (SELECT COUNT(*) FROM v_notes_enriched n WHERE n.track_id=s.track_id AND n.section_label=s.label
             AND n.voice='instrumental' AND n.onset_s>=s.start_s AND n.onset_s<s.end_s) ins_notes
        FROM sections s {where.replace('track_id','s.track_id')} ORDER BY s.idx""", p)

    show(con, "توزيع الكوردات حسب نوع المقطع (أعلى 4 لكل نوع)", f"""
        SELECT section_label, chord, n_segments, total_s FROM (
          SELECT *, ROW_NUMBER() OVER (PARTITION BY section_label ORDER BY total_s DESC) rn
          FROM (SELECT section_label, chord, SUM(n_segments) n_segments, ROUND(SUM(total_s),1) total_s
                FROM v_section_chords {where} GROUP BY section_label, chord)) WHERE rn <= 4""", p)

    show(con, "أكثر انتقالات الكوردات", f"""
        SELECT from_chord, to_chord, SUM(n) n FROM v_chord_transitions {where}
        GROUP BY from_chord, to_chord ORDER BY n DESC, from_chord LIMIT 10""", p)

    show(con, "مقاطع متكررة هارمونيًا (نفس تسلسل تغيّر الكوردات)", f"""
        WITH sig AS (
          SELECT section_idx, section_label, GROUP_CONCAT(chord, ' > ') seq
          FROM v_chord_changes WHERE section_idx IS NOT NULL {('AND track_id = ?') if args.track else ''}
          GROUP BY section_idx, section_label)
        SELECT seq, COUNT(*) repeats, GROUP_CONCAT(section_label || '#' || section_idx, ', ') sections
        FROM sig GROUP BY seq HAVING repeats > 1 ORDER BY repeats DESC""", p)

    show(con, "إحصاءات النوتات حسب الصوت", f"""
        SELECT voice, COUNT(*) notes, MIN(pitch) min_pitch, MAX(pitch) max_pitch,
               ROUND(AVG(dur_s),3) avg_dur_s, ROUND(AVG(is_chord_tone)*100,1) chord_tone_pct
        FROM v_notes_enriched {where} GROUP BY voice""", p)

    show(con, "نسبة نغمات الكورد من نوتات اللحن حسب نوع المقطع", f"""
        SELECT section_label, COUNT(*) notes, ROUND(AVG(is_chord_tone)*100,1) chord_tone_pct
        FROM v_notes_enriched WHERE is_chord_tone IS NOT NULL {('AND track_id = ?') if args.track else ''}
        GROUP BY section_label ORDER BY notes DESC""", p)

    show(con, "كثافة النوتات لكل دقيقة (vocal / instrumental)", f"""
        SELECT t.track_id, ROUND(t.duration_s,1) dur_s,
          ROUND(60.0*(SELECT COUNT(*) FROM notes n WHERE n.track_id=t.track_id AND voice='vocal')/t.duration_s,1) vocal_per_min,
          ROUND(60.0*(SELECT COUNT(*) FROM notes n WHERE n.track_id=t.track_id AND voice='instrumental')/t.duration_s,1) ins_per_min
        FROM tracks t {where}""", p)

    show(con, "هل تتصادف نوتة غنائية مع نوتة آلية؟ (call & response)", f"""
        SELECT COUNT(*) vocal_notes_with_ins_overlap FROM notes v
        WHERE v.voice='vocal' {('AND v.track_id = ?') if args.track else ''}
          AND EXISTS (SELECT 1 FROM notes i WHERE i.track_id=v.track_id AND i.voice='instrumental'
                      AND i.onset_s < v.offset_s - 1e-6 AND v.onset_s < i.offset_s - 1e-6)""", p)

    show(con, "الكلمات: الأقسام الغنائية ومحاذاتها مع اللحن", f"""
        SELECT ls.idx, ls.label, ls.n_lines, ls.n_syllables,
               ROUND(MIN(ll.start_s),2) start_s, ROUND(MAX(ll.end_s),2) end_s,
               SUM(ll.n_notes) notes, ROUND(SUM(ll.n_notes)*1.0/ls.n_syllables,2) notes_per_syl,
               COUNT(DISTINCT ll.block_idx) blocks
        FROM lyrics_sections ls LEFT JOIN lyric_lines ll
          ON ll.track_id=ls.track_id AND ll.section_label=ls.label
        {('WHERE ls.track_id = ?') if args.track else ''}
        GROUP BY ls.track_id, ls.idx, ls.label, ls.n_lines, ls.n_syllables
        ORDER BY ls.idx""", p)

    show(con, "الكلمات: الأسطر مع التوقيت وعدد النوتات/المقاطع", f"""
        SELECT idx, section_label, line_in_section, ROUND(start_s,2) start_s, ROUND(end_s,2) end_s,
               n_notes, n_syllables, ROUND(n_notes*1.0/n_syllables,2) n_per_syl, text
        FROM lyric_lines {where} ORDER BY idx""", p)

    show(con, "الكلمات: أول كلمة وآخر كلمة في كل قسم", f"""
        WITH w AS (
          SELECT l.section_label, l.idx AS line_idx, w.word_idx, w.text, w.start_s, w.end_s,
                 ROW_NUMBER() OVER (PARTITION BY l.section_label ORDER BY l.idx, w.word_idx) rn,
                 ROW_NUMBER() OVER (PARTITION BY l.section_label ORDER BY l.idx DESC, w.word_idx DESC) rn_rev
          FROM lyric_words w JOIN lyric_lines l
            ON l.track_id=w.track_id AND l.idx=w.line_idx {('WHERE w.track_id = ?') if args.track else ''}
        )
        SELECT section_label, MIN(CASE WHEN rn=1 THEN text END) first_word,
               ROUND(MIN(CASE WHEN rn=1 THEN start_s END),2) first_start_s,
               MIN(CASE WHEN rn_rev=1 THEN text END) last_word,
               ROUND(MAX(CASE WHEN rn_rev=1 THEN end_s END),2) last_end_s
        FROM w GROUP BY section_label ORDER BY MIN(line_idx)""", p)

    show(con, "أعلام الجودة", f"""
        SELECT flag, COUNT(*) n, MIN(substr(detail,1,90)) sample FROM quality_flags {where}
        GROUP BY flag ORDER BY n DESC""", p)

    show(con, "أعلى الكوردات تكرارًا لكل مقام (يشتغل تلقائيًا مع عدة تراكات)", """
        SELECT t.maqam_hint, c.raw chord, COUNT(*) segments
        FROM chords c JOIN tracks t USING (track_id)
        GROUP BY t.maqam_hint, c.raw ORDER BY segments DESC LIMIT 12""")


if __name__ == '__main__':
    main()
