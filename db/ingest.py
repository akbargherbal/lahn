#!/usr/bin/env python3
"""
ingest.py — يحوّل مجلد تراك (ملفات arabmaqamrock-transcribe) إلى قاعدة SQLite موحّدة.

الاستخدام:
    python3 db/ingest.py                     # يأخذ المجلد اللي فيه db/ كتراك واحد
    python3 db/ingest.py ../track_a ../track_b ... -o db/music.db
    python3 db/ingest.py --reset             # يمسح الجداول ويعيد البناء

كل الملفات الأصلية تنقرأ كما هي (بدون تعديل)؛ المكرر بالضبط يُسجَّل في files
وفيه is_duplicate_of، والأعلام/التعارضات تنحفظ في quality_flags.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PC = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5,
      'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}
PC_NAME_FLAT = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']

ROLE_BY_NAME = {
    'meta.json': 'meta', 'result.json': 'run_report',
    'tokens.json': 'model_tokens', 'tokens.txt': 'model_tokens_text',
    'events.json': 'events', 'events.tsv': 'events_flat',
    'beat.lab': 'beats', 'downbeat.lab': 'downbeats', 'rhythm_events.lab': 'rhythm_events',
    'chord.lab': 'chords', 'key.lab': 'key', 'structure.lab': 'structure',
    'melody_full.lab': 'melody_full', 'melody_vocal.lab': 'melody_vocal',
    'melody_instrumental.lab': 'melody_instrumental',
    'score.abc': 'score_abc', 'playback.json': 'playback',
    'transcription.mid': 'midi_all', 'melody.mid': 'midi_melody',
    'melody_vocal.mid': 'midi_vocal', 'melody_instrumental.mid': 'midi_instrumental',
    'chords.mid': 'midi_chords',
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def read_tsv(path: Path):
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        if line.strip() and not line.startswith('#'):
            rows.append(line.split('\t'))
    return rows


def read_lab(path: Path):
    """start \\t end \\t value"""
    out = []
    for r in read_tsv(path):
        if len(r) >= 3:
            try:
                out.append((float(r[0]), float(r[1]), r[2]))
            except ValueError:
                pass
    return out


def parse_chord(raw: str):
    """'Bb:maj' -> ('Bb', 10, 'maj') ; يوحّد A# و Bb على نفس الـ pitch class."""
    raw = raw.strip()
    tonic, _, quality = raw.partition(':')
    pc = PC.get(tonic)
    if pc is None:
        m = re.match(r'^([A-Ga-g][#b]?)', tonic)
        pc = PC.get(m.group(1).capitalize(), 0) if m else 0
    return PC_NAME_FLAT[pc], pc, (quality or 'maj')


def guess_name_hint(folder_name: str):
    """يحاول يفكّ اسم الملف: maqam_title_YYYYMMDD_seq_hash (تقريبي، للتلميح فقط)."""
    parts = folder_name.split('_')
    date_i = next((i for i, p in enumerate(parts) if re.fullmatch(r'\d{8}', p)), None)
    if date_i is None or date_i == 0:
        return {'maqam_hint': None, 'title_hint': folder_name}
    return {'maqam_hint': parts[0], 'title_hint': ' '.join(parts[1:date_i])}


# --------------------------- MIDI (خفيف، بدون مكتبات) ---------------------------
def _varlen(buf, i):
    v = 0
    while True:
        b = buf[i]
        i += 1
        v = (v << 7) | (b & 0x7F)
        if not b & 0x80:
            return v, i


def read_midi_simple(path: Path):
    """يرجّع (ticks_per_beat, tempo_map, per_track_notes[(onset_s, offset_s, pitch)]).
    يكفي لملفات هذا الـ pipeline (SMF نوع 1، نيوتات note_on/off)."""
    data = path.read_bytes()
    assert data[:4] == b'MThd'
    hlen = int.from_bytes(data[4:8], 'big')
    fmt, ntracks, division = (int.from_bytes(data[8:10], 'big'), int.from_bytes(data[10:12], 'big'),
                              int.from_bytes(data[12:14], 'big'))
    pos = 8 + hlen
    tracks = []
    for _ in range(ntracks):
        assert data[pos:pos + 4] == b'MTrk', 'bad MIDI chunk'
        tlen = int.from_bytes(data[pos + 4:pos + 8], 'big')
        tracks.append(data[pos + 8:pos + 8 + tlen])
        pos += 8 + tlen

    def parse_track(buf):
        i, t, status, tempos, notes, on = 0, 0, None, [], [], {}
        while i < len(buf):
            dt, i = _varlen(buf, i)
            t += dt
            b = buf[i]
            if b & 0x80:
                status = b
                i += 1
            if status == 0xFF:  # meta
                mtype = buf[i]; i += 1
                ln, i = _varlen(buf, i)
                payload = buf[i:i + ln]; i += ln
                if mtype == 0x51 and ln == 3:
                    tempos.append((t, int.from_bytes(payload, 'big')))
                status = None
            elif status in (0xF0, 0xF7):
                ln, i = _varlen(buf, i); i += ln; status = None
            else:
                hi = status & 0xF0
                if hi in (0xC0, 0xD0):
                    i += 1
                else:
                    d1, d2 = buf[i], buf[i + 1]; i += 2
                    if hi == 0x90 and d2 > 0:
                        on[d1] = t
                    elif hi == 0x80 or (hi == 0x90 and d2 == 0):
                        if d1 in on:
                            notes.append((on.pop(d1), t, d1))
        return tempos, sorted(notes)

    parsed = [parse_track(tb) for tb in tracks]
    tempos = sorted(tp for tp, _ in parsed for tp in tp) or [(0, 500000)]
    if tempos[0][0] != 0:
        tempos.insert(0, (0, 500000))

    def tick_to_s(tick):
        sec, last_tick, tempo = 0.0, 0, tempos[0][1]
        for tt, tp in tempos:
            if tt > tick:
                break
            sec += (tt - last_tick) * tempo / 1e6 / division
            last_tick, tempo = tt, tp
        return sec + (tick - last_tick) * tempo / 1e6 / division

    out = []
    for _, notes in parsed:
        out.append([(round(tick_to_s(a), 6), round(tick_to_s(b), 6), p) for a, b, p in notes])
    return division, tempos, out


# ---------------------------------- الإدخال ----------------------------------
def ingest_track(con: sqlite3.Connection, folder: Path):
    folder = folder.resolve()
    track_id = folder.name
    cur = con.cursor()
    warnings = []

    def role_of(rel):
        name = Path(rel).name
        if rel == f'audio/{track_id}.mp3':
            return 'audio'
        if rel == f'lyrics/{track_id}.txt':
            return 'lyrics'
        return ROLE_BY_NAME.get(name)

    def one(rel):
        return folder / rel

    # ---- manifest + duplicates ----
    files = []
    for p in sorted(folder.rglob('*')):
        if not p.is_file() or p.suffix in ('.db', '.db-wal', '.db-shm'):
            continue
        rel = p.relative_to(folder).as_posix()
        if rel.startswith('db/'):
            continue
        files.append((rel, sha256_file(p), p.stat().st_size))

    seen_sha = {}
    duplicates = []
    manifest = []
    for rel, digest, size in files:
        name = Path(rel).name
        role = ROLE_BY_NAME.get(name)
        if role is None and rel.startswith('notation/'):
            role = 'notation:' + name
        if role is None and rel == f'audio/{track_id}.mp3':
            role = 'audio'
        if role is None and rel == f'lyrics/{track_id}.txt':
            role = 'lyrics'
        dup = seen_sha.get(digest)
        if dup is None:
            seen_sha[digest] = rel
        elif role != 'meta':  # meta.json قد يتطابق بين تراكات؟ لا يهم، نسجّل التطابق
            duplicates.append((rel, dup))
        manifest.append((track_id, rel, digest, size, role or 'other', dup))

    # ---- meta / result ----
    meta = json.loads(one('meta.json').read_text()) if one('meta.json').exists() else {}
    result = json.loads(one('result.json').read_text()) if one('result.json').exists() else {}
    hints = guess_name_hint(track_id)

    # ---- key ----
    key_raw = key_mode = None
    key_pc = None
    keys = read_lab(one('key.lab'))
    if keys:
        key_raw = keys[0][2]
        tonic, _, key_mode = key_raw.partition(':')
        key_pc = PC.get(tonic)

    # ---- sections ----
    sections = read_lab(one('structure.lab'))

    # ---- beats / downbeats ----
    beats = []
    for r in read_tsv(one('beat.lab')):
        if len(r) >= 4:
            beats.append((float(r[0]), int(float(r[1])), int(float(r[2])), int(float(r[3]))))
    downbeats = [float(x) for x in one('downbeat.lab').read_text().split()] if one('downbeat.lab').exists() else []

    bpm = None
    if len(beats) > 1:
        span = beats[-1][0] - beats[0][0]
        if span > 0:
            bpm = 60.0 * (len(beats) - 1) / span

    # ---- playback: notes + measures ----
    notes, measures = [], []
    if one('playback.json').exists():
        pb = json.loads(one('playback.json').read_text())
        voice_map = {'Vocal': 'vocal', 'Ins': 'instrumental', 'Instrumental': 'instrumental'}
        for tr in pb.get('tracks', []):
            voice = voice_map.get(tr.get('name'))
            if voice is None:
                continue  # تراك الكوردات نتعامل معه من chords.mid
            for n in tr.get('notes', []):
                notes.append((voice, int(n['pitch']), float(n['start']), float(n['end']), int(n.get('velocity', 0))))
        for m in pb.get('measures', []):
            measures.append((int(m['index']), float(m['start']), float(m['end']), float(m['score_start']),
                             float(m['score_end']), float(m.get('leading_rest', 0)), float(m.get('trailing_rest', 0))))

    # ---- events.json ----
    events = []
    if one('events.json').exists():
        ev = json.loads(one('events.json').read_text())
        for e in ev.get('events', []):
            events.append((int(e['subbeat']), float(e['time']), json.dumps(e.get('values', {}), ensure_ascii=False),
                           json.dumps(e.get('tokens_by_field', {}), ensure_ascii=False)))

    # ---- chords: chord.lab هو المرجع، و events.json احتياط/فحص ----
    lab_chords = read_lab(one('chord.lab'))
    ev_chords = []
    for _, t, vj, _ in events:
        v = json.loads(vj)
        if 'chord' in v:
            ev_chords.append((t, v['chord']))
    chords_src = lab_chords
    if not chords_src and ev_chords:
        chords_src = [(t, None, c) for t, c in ev_chords]
        warnings.append('chord.lab مفقود: استخدمنا events.json (بدون أزمنة نهاية دقيقة)')
    chords = []
    for i, (s, e, raw) in enumerate(chords_src):
        root_name, root_pc, quality = parse_chord(raw)
        chords.append((i, s, e, root_pc, root_name, quality, raw))

    # ---- chord voicings من chords.mid ----
    voicings = []
    if one('chords.mid').exists():
        try:
            _, _, tr_notes = read_midi_simple(one('chords.mid'))
            alln = sorted(n for ns in tr_notes for n in ns)
            groups = {}
            for s, e, p in alln:
                groups.setdefault((s, e), []).append(p)
            for i, ((s, e), ps) in enumerate(sorted(groups.items())):
                voicings.append((i, s, e, json.dumps(sorted(ps))))
        except Exception as ex:  # ما نوقف الإدخال عشان MIDI
            warnings.append(f'chords.mid ما انقرأ: {ex}')

    # ---- tokens.txt ----
    tokens = []
    if one('tokens.txt').exists():
        for line in one('tokens.txt').read_text(encoding='utf-8', errors='replace').splitlines():
            if not line or line.startswith('#'):
                continue
            a = line.split('\t')
            if len(a) != 3:
                continue
            try:
                pos, tid = int(a[0]), int(a[1])
            except ValueError:
                continue
            tok = a[2]
            kind = classify_token(tok)
            tokens.append((pos, tid, tok, kind))

    # ---------------------------- quality flags ----------------------------
    flags = set()

    def flag(f, d=''):
        flags.add((track_id, f, str(d)))

    # 1) diagnostics / warnings من المحرّك
    for d in result.get('diagnostics', []):
        flag('engine_diagnostic', d)
    for w in result.get('warnings', []) + (json.loads(one('playback.json').read_text()).get('warnings', [])
                                            if one('playback.json').exists() else []):
        flag('engine_warning', w)
    # 2) ملفات مكررة حرفيًا
    for rel, dup in duplicates:
        flag('duplicate_file', f'{rel} == {dup}')
    # 3) فرق تسمية الكورد بين events.json و chord.lab (A# مقابل Bb)
    if len(ev_chords) == len(lab_chords):
        norm = lambda x: parse_chord(x)[1:]  # (pc, quality)
        diff = sorted({(ev, lab) for (_, ev), (_, _, lab) in zip(ev_chords, lab_chords) if norm(ev) != norm(lab)
                       or ev != lab})
        for ev, lab in diff:
            flag('enharmonic_spelling', f'events.json {ev} vs chord.lab {lab}')
    elif ev_chords and lab_chords:
        flag('chord_count_mismatch', f'events={len(ev_chords)} chord.lab={len(lab_chords)}')
    # 4) فجوة الشبكة الإيقاعية بين beat.lab و notation/song_beats.txt
    if one('notation/song_beats.txt').exists():
        nb = read_tsv(one('notation/song_beats.txt'))
        if len(nb) != len(beats):
            times = [float(r[0]) for r in nb if r]
            over = [t for t in times if result.get('duration_seconds') and t > result['duration_seconds']]
            flag('beat_grid_mismatch', f'beat.lab rows={len(beats)} vs notation/song_beats.txt rows={len(nb)}; '
                                       f'rows beyond duration: {over}')
    # 5) صوت الأصلي أطول من الترانسكريبت (فرق بسيط)
    if meta.get('duration_s') and result.get('duration_seconds') and \
            abs(float(meta['duration_s']) - float(result['duration_seconds'])) > 0.02:
        flag('duration_diff', f"meta.duration_s={meta['duration_s']} vs result.duration_seconds={result['duration_seconds']}")
    # 6) beat.lab يقول 4/4 لكل النبضات بينما diagnostics يستنتج أوزانًا مختلفة
    meters = {(b[2], b[3]) for b in beats}
    if meters == {(4, 4)} and any('inferred' in d for d in result.get('diagnostics', [])):
        flag('meter_conflict', 'beat.lab يعطي 4/4 لكل النبضات، بينما diagnostics يستنتج 3/4 و2/4 و1/4 في مازورات معينة')
    # 7) melody_full = vocal + instrumental ?
    if one('melody_full.lab').exists():
        mf = read_lab(one('melody_full.lab'))
        n_lab_vocal = len(read_lab(one('melody_vocal.lab')))
        n_lab_ins = len(read_lab(one('melody_instrumental.lab')))
        if len(mf) != n_lab_vocal + n_lab_ins:
            flag('melody_count_mismatch', f'melody_full={len(mf)} vs vocal+instrumental={n_lab_vocal + n_lab_ins}')
    # 8) الملف الصوتي: هل بصمته تطابق ما في meta.json؟
    for rel, digest, size in files:
        if rel == f'audio/{track_id}.mp3' and meta.get('source_wav_sha256') and digest != meta['source_wav_sha256']:
            flag('audio_hash_mismatch', f'{rel} sha256={digest[:16]}… != meta.source_wav_sha256={meta["source_wav_sha256"][:16]}…')
    # 9) MIDI: التيمبو الافتراضي 120 بينما ABC يقول 104
    if one('transcription.mid').exists():
        try:
            _, tempos, _ = read_midi_simple(one('transcription.mid'))
            tvals = {tp for _, tp in tempos}
            if tvals == {500000} and bpm:
                flag('midi_default_tempo', f'MIDI tempo=120bpm ثابت بينما المتوسط الفعلي {bpm:.1f}bpm '
                                           f'(Q:1/4=104 في ABC) → محاذاة المازورات في DAW تحتاج خريطة تيمبو من playback.measures')
        except Exception as ex:
            warnings.append(f'transcription.mid ما انقرأ: {ex}')

    # ---------------------------- INSERT ----------------------------
    cur.execute("""INSERT OR REPLACE INTO tracks
        (track_id,title_hint,maqam_hint,source_file,source_sha256,duration_s,key_raw,key_tonic_pc,key_mode,bpm_avg,
         created_utc,tool,model,model_revision,audio_seconds,transcribe_s,abc_measures,ingest_warnings)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (track_id, hints['title_hint'], hints['maqam_hint'], meta.get('source_wav'),
         meta.get('source_wav_sha256'), result.get('duration_seconds'), key_raw, key_pc, key_mode, bpm,
         meta.get('created_utc'), meta.get('tool'), meta.get('model'), meta.get('model_revision'),
         meta.get('duration_s'), result.get('elapsed_seconds'), result.get('abc_measures'),
         json.dumps(warnings, ensure_ascii=False)))
    cur.executemany("INSERT OR REPLACE INTO files VALUES (?,?,?,?,?,?)", manifest)
    cur.executemany("INSERT OR REPLACE INTO sections (track_id,idx,label,start_s,end_s) VALUES (?,?,?,?,?)",
                    [(track_id, i, lab, s, e) for i, (s, e, lab) in enumerate(sections)])
    cur.executemany("INSERT OR REPLACE INTO beats VALUES (?,?,?,?,?,?)",
                    [(track_id, i, t, bib, mn, md) for i, (t, bib, mn, md) in enumerate(beats)])
    cur.executemany("INSERT OR REPLACE INTO downbeats VALUES (?,?,?)",
                    [(track_id, i + 1, t) for i, t in enumerate(downbeats)])
    cur.executemany("INSERT OR REPLACE INTO measures VALUES (?,?,?,?,?,?,?,?)",
                    [(track_id, *m) for m in measures])
    cur.executemany("INSERT OR REPLACE INTO chords VALUES (?,?,?,?,?,?,?,?)",
                    [(track_id, *c) for c in chords])
    cur.executemany("INSERT OR REPLACE INTO notes VALUES (?,?,?,?,?,?,?)",
                    [(track_id, i, v, p, s, e, vel) for i, (v, p, s, e, vel) in enumerate(notes)])
    cur.executemany("INSERT OR REPLACE INTO chord_voicings VALUES (?,?,?,?,?)",
                    [(track_id, *v) for v in voicings])
    cur.executemany("INSERT OR REPLACE INTO tokens VALUES (?,?,?,?,?)",
                    [(track_id, *t) for t in tokens])
    cur.executemany("INSERT OR REPLACE INTO events VALUES (?,?,?,?,?)",
                    [(track_id, sb, t, vj, tj) for sb, t, vj, tj in events])

    # ---- محاذاة الكلمات مع اللحن (إذا فيه ملف كلمات + نوتات غناء) ----
    lyrics_rel = next((rel for rel, digest, size in files if role_of(rel) == 'lyrics'), None)
    vocal_notes = [(s, e, p) for (v, p, s, e, vel) in notes if v == 'vocal']
    if lyrics_rel and vocal_notes:
        try:
            from lyrics_align import parse_lyrics, align_track, insert_into_db
            lyrics_doc = parse_lyrics(one(lyrics_rel))
            res = align_track(vocal_notes, lyrics_doc)
            res['track_id'] = track_id
            insert_into_db(con, track_id, res, lyrics_doc)
        except Exception as ex:  # ما نوقف الإدخال: نسجّل المشكلة
            warnings.append(f'lyrics alignment failed: {ex}')
            flag('lyrics_alignment_failed', str(ex))

    cur.execute("UPDATE tracks SET ingest_warnings=? WHERE track_id=?",
                (json.dumps(warnings, ensure_ascii=False), track_id))
    cur.executemany("INSERT OR REPLACE INTO quality_flags VALUES (?,?,?)", sorted(flags))
    con.commit()
    return {'track_id': track_id, 'files': len(files), 'duplicates': len(duplicates), 'notes': len(notes),
            'chords': len(chords), 'sections': len(sections), 'beats': len(beats), 'tokens': len(tokens),
            'events': len(events), 'voicings': len(voicings), 'flags': len(flags)}


def classify_token(tok: str) -> str:
    if tok.startswith('<|'):
        return 'special'
    if tok.startswith('<time_'):
        return 'timestamp'
    if tok.startswith('<subbeat_shift') or tok.startswith('<eighth_pos') or tok.startswith('<meter'):
        return 'rhythm'
    if tok.startswith('<chord_full'):
        return 'chord'
    if tok.startswith('<structure_'):
        return 'structure'
    if tok.startswith('<key_'):
        return 'key'
    if tok.startswith('<pitch_'):
        return 'pitch'
    if tok.startswith('<duration_'):
        return 'duration'
    return 'other'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folders', nargs='*', help='مجلدات التراكات (افتراضي: المجلد الأب لـ db/)')
    ap.add_argument('-o', '--output', default=str(HERE / 'music.db'))
    ap.add_argument('--schema', default=str(HERE / 'schema.sql'))
    ap.add_argument('--reset', action='store_true')
    args = ap.parse_args()

    folders = [Path(f) for f in args.folders] or [HERE.parent]
    out = Path(args.output)
    if args.reset and out.exists():
        out.unlink()
    con = sqlite3.connect(out)
    con.executescript(Path(args.schema).read_text(encoding='utf-8'))
    # نسمح بإعادة إدخال نفس التراك: نمسح صفوفه القديمة أولًا
    for f in folders:
        tid = f.resolve().name
        for t in ('lyric_syllables', 'lyric_words', 'lyric_lines', 'lyrics_sections',
                  'quality_flags', 'tokens', 'events', 'chord_voicings', 'notes', 'chords',
                  'measures', 'downbeats', 'beats', 'sections', 'files'):
            con.execute(f'DELETE FROM {t} WHERE track_id = ?', (tid,))
        con.execute('DELETE FROM tracks WHERE track_id = ?', (tid,))
    con.commit()
    for f in folders:
        if not (f / 'meta.json').exists() and not (f / 'events.json').exists():
            print(f'[skip] {f}: ما يشبه مجلد تراك', file=sys.stderr)
            continue
        stats = ingest_track(con, f)
        print(json.dumps(stats, ensure_ascii=False))
    con.close()
    print(f'OK → {out}')


if __name__ == '__main__':
    main()
