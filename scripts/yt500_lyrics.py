#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""yt500_lyrics.py — مطابقة كلمات YT500 المتزامنة (lyrics.db) ومحاذاتها وبناء بطاقات phrase بوسم C.

المدخل:
  data/yt500/tracks.jsonl   (من scripts/intake_c.py)
  data/lyrics.db            (lyrics.db.gz مفكوك)
المخرج:
  bank/phrases_c.jsonl      بطاقات/وحدات مقتطف بشرية بـw: (طبقة C، lyrics_trusted=true)
  bank/cards_c.jsonl        يعاد كتابته = بطاقات C غير phrase + بطاقات phrase الجديدة
  data/yt500/lyrics_match.json  تقرير المطابقة والمحاذاة

الاستعمال:
  python3 scripts/yt500_lyrics.py --source data/yt500/tracks.jsonl --lyrics-db data/lyrics.db --bank bank
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import unicodedata
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import abclib  # noqa: E402
import bank as bank_a  # noqa: E402
import bank_c  # noqa: E402

VERSION = 1
MAX_PHRASE_LINES = 4
MIN_PHRASE_LINES = 2
LRC_RE = re.compile(r'\[(\d{1,2}):(\d{2}(?:\.\d+)?)\]')


def norm_text(s) -> str:
    s = unicodedata.normalize('NFKD', str(s or ''))
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower().replace('\u0640', '')
    s = re.sub(r'[^\w\u0600-\u06FF]+', ' ', s)
    return ' '.join(s.split())


def load_db_matches(db_path: Path) -> tuple[dict, dict, dict]:
    con = sqlite3.connect(str(db_path))
    artist_map = {}
    for aid, slug, ar, en in con.execute('select id, slug, name_ar, name_en from artists'):
        for n in (slug, ar, en):
            if n:
                artist_map.setdefault(norm_text(n), aid)
    songs_by_artist = defaultdict(list)
    for sid, aid, ta, te, dur in con.execute(
            'select id, artist_id, title_ar, title_en, duration_sec from songs'):
        songs_by_artist[aid].append((sid, norm_text(ta), norm_text(te), dur))
    synced = {}
    for sid, text, pref, q in con.execute(
            "select song_id, text, is_preferred, quality_score from lyrics "
            "where has_synced=1 order by is_preferred desc, quality_score desc, id"):
        if sid not in synced and text:
            synced[sid] = text
    return artist_map, songs_by_artist, synced


def match_track(track: dict, artist_map: dict, songs_by_artist: dict) -> dict | None:
    aid = artist_map.get(norm_text(track.get('artist')))
    if aid is None:
        return None
    nt = norm_text(track.get('title'))
    if not nt:
        return None
    best = None
    for sid, nta, nte, dur in songs_by_artist.get(aid, []):
        for cand in (nta, nte):
            if not cand:
                continue
            if cand == nt:
                return {'song_id': sid, 'method': 'exact', 'score': 1.0}
            a, b = set(nt.split()), set(cand.split())
            if a and b:
                j = len(a & b) / len(a | b)
                contain = len(a & b) / max(len(a), len(b))
                if j >= 0.6 and contain >= 0.6 and (best is None or j > best['score']):
                    best = {'song_id': sid, 'method': 'token', 'score': round(j, 3)}
    return best


def parse_lrc(text: str) -> list[dict]:
    out = []
    for raw in str(text or '').splitlines():
        stamps = LRC_RE.findall(raw)
        if not stamps:
            continue
        lyric = LRC_RE.sub('', raw).strip()
        if not lyric:
            continue
        for mm, ss in stamps:
            t = int(mm) * 60 + float(ss)
            out.append({'time': round(t, 2), 'text': lyric})
    out.sort(key=lambda x: x['time'])
    return out


def align_tokens(tokens: list[str], n_notes: int, max_run: int = 5) -> list[list[int]] | None:
    """DP: وزّع n_notes على tokens (كل token ≥1 نوتة، والحد الأمثل max_run)،
    بتكلفة تطابق بدايات الرموز مع النسب المتساوية على امتداد السطر."""
    m = len(tokens)
    if m == 0 or n_notes < m or n_notes > m * max_run:
        return None
    INF = float('inf')
    dp = [[INF] * (n_notes + 1) for _ in range(m + 1)]
    back = [[0] * (n_notes + 1) for _ in range(m + 1)]
    dp[0][0] = 0.0
    for i in range(1, m + 1):
        target = (i - 1) / m
        for j in range(i, n_notes + 1):
            best = INF
            bk = 0
            for k in range(max(i - 1, j - max_run), j):
                if dp[i - 1][k] == INF:
                    continue
                cost = dp[i - 1][k] + (k / n_notes - target) ** 2
                if cost < best:
                    best = cost
                    bk = k
            dp[i][j] = best
            back[i][j] = bk
    if dp[m][n_notes] == INF:
        return None
    counts = []
    j = n_notes
    for i in range(m, 0, -1):
        k = back[i][j]
        counts.append(j - k)
        j = k
    counts.reverse()
    return counts


def midi_to_abc(midi: int) -> str:
    midi = int(midi)
    pc = midi % 12
    octv = midi // 12 - 5  # 60..71 => 0
    names = {0: 'C', 1: '^C', 2: 'D', 3: '^D', 4: 'E', 5: 'F',
             6: '^F', 7: 'G', 8: '^G', 9: 'A', 10: '^A', 11: 'B'}
    # avoid "^^C": parse as accidental + letter
    acc = {'^C': ('^', 'C'), '^D': ('^', 'D'), '^F': ('^', 'F'),
           '^G': ('^', 'G'), '^A': ('^', 'A')}.get(names[pc], ('', names[pc]))
    letter = acc[1]
    if octv >= 1:
        letter = letter.lower() + "'" * (octv - 1)
    elif octv < 0:
        letter = letter + ',' * (-octv)
    return acc[0] + letter


def render_bar(bar: dict) -> str | None:
    length = int(round(float(bar.get('length16') or 0)))
    if length <= 0:
        return None
    tokens = []
    cursor = 0
    for n in sorted(bar.get('notes') or [], key=lambda e: e['off16']):
        off = int(round(float(n['off16'])))
        dur = int(round(float(n['dur16'])))
        if off < cursor:
            off = cursor
        if off >= length:
            break
        dur = max(1, min(dur, length - off))
        if off > cursor:
            tokens.append(f'z{off - cursor}')
        tokens.append(f'{midi_to_abc(n["midi"])}{dur}')
        cursor = off + dur
    if cursor < length:
        tokens.append(f'z{length - cursor}')
    if cursor > length:
        return None
    return ' '.join(tokens)


def phrase_abc(ref: str, title: str, meter: str, bpm: int, section: str,
               line_rows: list[dict]) -> str | None:
    out = ['X:1', f'T:{ref} — {title or "YT500"}', f'M:{meter}', 'L:1/16',
           f'Q:1/4={int(bpm)}', 'K:C',
           f'% section: {section}', '% tier C phrase (YT500, synced lyrics; trusted)']
    for row in line_rows:
        bars = []
        for b in row['line'].get('bars') or []:
            bs = render_bar(b)
            if bs is None:
                return None
            bars.append(bs)
        if not bars:
            return None
        out.append(' '.join(f'{b} |' for b in bars))
        out.append('w: ' + ' '.join(row['w_tokens']))
    return '\n'.join(out) + '\n'


def align_track(track: dict, lrc_lines: list[dict]) -> dict:
    bpm = track.get('bpm') or 90
    q16_per_sec = float(bpm) * 4.0 / 60.0
    vlines = track.get('lines') or []
    pairs = []
    vi = 0
    for ly in lrc_lines:
        target = ly['time'] * q16_per_sec
        # scan forward for nearest vocal line within tolerance 3.5s (monotonic)
        best = None
        j = vi
        limit = int(3.5 * q16_per_sec)
        while j < len(vlines):
            diff = abs(float(vlines[j].get('start16', 0)) - target)
            if diff <= limit and (best is None or diff < best[1]):
                best = (j, diff)
            if float(vlines[j].get('start16', 0)) > target + limit:
                break
            j += 1
        if best is not None:
            vi = best[0] + 1
            pairs.append({'lyric': ly, 'vline': best[0], 'diff16': round(best[1], 2)})
    aligned = []
    for p in pairs:
        ln = vlines[p['vline']]
        notes = ln.get('notes') or []
        tokens = abclib.syllabify_tokens(p['lyric']['text'])
        if not tokens or not notes:
            continue
        counts = align_tokens(tokens, len(notes))
        if counts is None:
            continue
        w_tokens = []
        for tok, cnt in zip(tokens, counts):
            w_tokens.append(tok)
            w_tokens.extend(['_'] * (cnt - 1))
        if len(w_tokens) != len(notes):
            continue
        aligned.append({'vline': p['vline'], 'lyric_text': p['lyric']['text'],
                        'section': ln.get('section') or 'verse',
                        'tokens': tokens, 'w_tokens': w_tokens,
                        'diff16': p['diff16']})
    return {'aligned': aligned, 'n_lrc': len(lrc_lines), 'n_pairs': len(pairs)}


def build_phrase_cards(track: dict, aligned: list[dict], next_idx: int) -> tuple[list[dict], int]:
    vlines = track.get('lines') or []
    ref = bank_c.ref_of(track['track_id'], track.get('video_id'))
    meter = track.get('meter') or '4/4'
    bpm = track.get('bpm') or 90
    cards = []
    # runs of consecutive vocal lines in the same section
    runs = []
    cur = []
    for a in aligned:
        if cur and (a['vline'] != cur[-1]['vline'] + 1 or a['section'] != cur[-1]['section']):
            runs.append(cur)
            cur = []
        cur.append(a)
    if cur:
        runs.append(cur)
    for run in runs:
        n = len(run)
        for size in range(MIN_PHRASE_LINES, min(MAX_PHRASE_LINES, n) + 1):
            for start in range(0, n - size + 1):
                win = run[start:start + size]
                if (vlines[win[0]['vline']].get('bars') and
                        any(len(vlines[w['vline']].get('bars') or []) > 4 for w in win)):
                    continue
                rows = []
                for w in win:
                    rows.append({'line': vlines[w['vline']], 'w_tokens': w['w_tokens']})
                section = win[0]['section']
                abc = phrase_abc(ref, track.get('title'), meter, bpm, section, rows)
                if not abc:
                    continue
                try:
                    parsed = abclib.read_abc(abc, strict=True, require_lyrics=True)
                except Exception:  # noqa: BLE001
                    continue
                if not parsed.get('ok') or not parsed.get('events'):
                    continue
                p = parsed['events']
                pitches = [int(e['midi']) for e in p]
                durs16 = [max(1, int(round(float(abclib._q16(e['dur']))))) for e in p]
                steps = [b - a for a, b in zip(pitches, pitches[1:])]
                prefix = [0]
                for s in steps:
                    prefix.append(prefix[-1] + s)
                n_notes = len(pitches)
                text = ' '.join(w['lyric_text'] for w in win)
                n_words = len(text.split())
                n_syl = sum(len(w['tokens']) for w in win)
                n_mel = sum(1 for w in win for t in w['w_tokens'] if t == '_')
                entry_dur = p[0]['start']
                entry = 'downbeat' if int(abclib._q16(entry_dur)) == 0 else 'offbeat'
                rng = max(pitches) - min(pitches)
                role = bank_c.SECTION_ROLE.get(str(section).lower(), 'verse')
                energy = max(0.0, min(1.0, 0.3 + 0.04 * rng + 0.5 * (n_mel / n_notes if n_notes else 0)))
                feats = {
                    'n_lines': len(win), 'n_notes': n_notes, 'n_syllables': n_syl,
                    'n_words': n_words, 'n_melisma': n_mel,
                    'range_semitones': rng,
                    'leap_gt4_share': round(sum(1 for s in steps if abs(s) > 4) / len(steps), 4) if steps else 0.0,
                    'net_contour': (pitches[-1] - pitches[0]) if pitches else 0,
                    'peak_position': round(pitches.index(max(pitches)) / max(1, n_notes - 1), 4),
                    'shape': bank_a.classify_shape(prefix),
                    'n_unique_dur16': len(set(durs16)), 'n_barline_ties': 0,
                    'entry': entry, 'entry_offset_16': int(abclib._q16(entry_dur)),
                    'gap_before_16': 0, 'role': role, 'end_role': role,
                    'energy': round(energy, 4), 'melisma_rate': round(n_mel / n_notes, 4),
                    'gaps_capped': 0,
                    'lyrics_trusted': True, 'synced_lyrics': True,
                }
                cid = f'yt_ph:{next_idx:05d}'
                next_idx += 1
                rec = {
                    'id': cid, 'unit_type': 'phrase', 'tier': 'C', 'style': 'pop',
                    'ref': ref, 'source_track_id': track['track_id'], 'pkl_row': None,
                    'lyric_group_id': ref, 'lines': [w['vline'] for w in win],
                    'line_start': win[0]['vline'], 'line_end': win[-1]['vline'],
                    'n_lines': len(win), 'section_index': 0, 'section_type': section,
                    'role': role, 'end_role': role, 'text': text,
                    'n_words': n_words, 'n_syllables': n_syl, 'n_notes': n_notes,
                    'n_melisma': n_mel,
                    'start_tick': 0, 'end_tick': 0, 'key': 'C', 'meter': meter,
                    'bpm': bpm, 'l_unit': '1/16', 'gaps_capped': 0, 'abc': abc,
                    'features': feats, 'usage_limit_per_score': 3,
                    'adaptation_handles': bank_a.ADAPT['phrase'],
                    'origin': f'C corpus (YT500) synced lyrics; {ref} lines {win[0]["vline"]}-{win[-1]["vline"]}',
                    'lyrics_trusted': True, 'synced_lyrics': True,
                }
                card = dict(rec)
                cards.append(card)
    return cards, next_idx


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='مطابقة كلمات YT500 المتزامنة وبناء بطاقات phrase (طبقة C)')
    ap.add_argument('--source', default=str(ROOT / 'data' / 'yt500' / 'tracks.jsonl'))
    ap.add_argument('--lyrics-db', default=str(ROOT / 'data' / 'lyrics.db'))
    ap.add_argument('--bank', default=str(ROOT / 'bank'))
    ap.add_argument('--report', default=str(ROOT / 'data' / 'yt500' / 'lyrics_match.json'))
    ap.add_argument('--max-phrases', type=int, default=None)
    args = ap.parse_args(argv)
    src = Path(args.source)
    db = Path(args.lyrics_db)
    if not src.exists() or not db.exists():
        print(f'[yt500_lyrics] مدخل مفقود: {src if not src.exists() else db}', file=sys.stderr)
        return 2
    tracks = [json.loads(l) for l in src.open(encoding='utf-8') if l.strip()]
    artist_map, songs_by_artist, synced = load_db_matches(db)
    matched = []
    aligned_tracks = []
    stats = {'tracks': len(tracks), 'matched': 0, 'synced_matched': 0,
             'aligned': 0, 'lrc_lines': 0, 'aligned_lines': 0, 'flagged': 0}
    for tr in tracks:
        m = match_track(tr, artist_map, songs_by_artist)
        if not m:
            continue
        stats['matched'] += 1
        sid = m['song_id']
        if sid not in synced:
            continue
        stats['synced_matched'] += 1
        lrc = parse_lrc(synced[sid])
        stats['lrc_lines'] += len(lrc)
        al = align_track(tr, lrc)
        stats['aligned_lines'] += len(al['aligned'])
        if al['aligned']:
            stats['aligned'] += 1
            aligned_tracks.append((tr, m, al))
    cards = []
    next_idx = 1
    for tr, m, al in aligned_tracks:
        cs, next_idx = build_phrase_cards(tr, al['aligned'], next_idx)
        cards.extend(cs)
        if args.max_phrases and len(cards) >= args.max_phrases:
            cards = cards[:args.max_phrases]
            break
    cards.sort(key=lambda c: c['id'])
    bank_dir = Path(args.bank)
    bank_dir.mkdir(parents=True, exist_ok=True)
    with (bank_dir / 'phrases_c.jsonl').open('w', encoding='utf-8') as fh:
        for c in cards:
            fh.write(json.dumps(c, ensure_ascii=False) + '\n')
    # merge into cards_c.jsonl: keep existing non-phrase cards
    old = []
    cf = bank_dir / 'cards_c.jsonl'
    if cf.exists():
        for line in cf.open(encoding='utf-8'):
            if line.strip():
                c = json.loads(line)
                if c.get('unit_type') != 'phrase':
                    old.append(c)
    merged = sorted(old + cards, key=lambda c: c['id'])
    with cf.open('w', encoding='utf-8') as fh:
        for c in merged:
            fh.write(json.dumps(c, ensure_ascii=False) + '\n')
    rep = {
        'version': VERSION, 'generator': 'scripts/yt500_lyrics.py', **stats,
        'phrases_c': len(cards),
        'phrases_by_lines': {'2': sum(1 for c in cards if c['n_lines'] == 2),
                             '3': sum(1 for c in cards if c['n_lines'] == 3),
                             '4': sum(1 for c in cards if c['n_lines'] == 4)},
        'cards_c_total': len(merged),
    }
    rp = Path(args.report)
    rp.parent.mkdir(parents=True, exist_ok=True)
    rp.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f"[yt500_lyrics] matched {stats['matched']} · synced {stats['synced_matched']} · "
          f"aligned tracks {stats['aligned']} · lines {stats['aligned_lines']}/{stats['lrc_lines']} · "
          f"phrases {len(cards)}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
