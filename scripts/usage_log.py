#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""usage_log.py — سجل استخدام محلي اختياري (JSONL) لبطاقات البنك عبر الجلسات.

لا يكتب داخل مجلد المهارة أبدًا؛ يُستعمل فقط عندما يمرّر الوكيل/المستخدم مسارًا
محليًا صريحًا (`--ledger path`). كل سطر سجل مستقل يُضاف بلا تعديل السابق.

الاستعمال:
  python3 scripts/usage_log.py --ledger work/.lahn/usage.jsonl summary --compact
  python3 scripts/usage_log.py --ledger work/.lahn/usage.jsonl record --json '{...}'
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import tool_trace  # noqa: E402

import abclib  # noqa: E402

VERSION = 1


def load_ledger(path: Path | str) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    entries = []
    for line in p.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        try:
            doc = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(doc, dict):
            entries.append(doc)
    return entries


def append_entry(path: Path | str, entry: dict) -> dict:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    rec = dict(entry)
    rec.setdefault('timestamp', datetime.now(timezone.utc).isoformat(timespec='seconds'))
    rec['version'] = VERSION
    with p.open('a', encoding='utf-8') as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + '\n')
    return rec


def recent_card_ids(entries: list[dict], exclude_score: str | None = None,
                    limit_scores: int = 20) -> set[str]:
    ids: set[str] = set()
    sel = [e for e in entries if not exclude_score or e.get('score_id') != exclude_score]
    for e in sel[-limit_scores:]:
        for cid in e.get('cards') or []:
            if isinstance(cid, dict):
                cid = cid.get('id')
            if cid:
                ids.add(str(cid))
    return ids


def summarize(entries: list[dict]) -> dict:
    counter: Counter = Counter()
    refs: Counter = Counter()
    meters: Counter = Counter()
    bpms: list[int] = []
    for e in entries:
        for cid in e.get('cards') or []:
            if isinstance(cid, dict):
                cid = cid.get('id')
            if cid:
                counter[str(cid)] += 1
        for r in e.get('refs') or []:
            refs[str(r)] += 1
        if e.get('meter'):
            meters[str(e['meter'])] += 1
        if isinstance(e.get('bpm'), (int, float)):
            bpms.append(int(e['bpm']))
    return {
        'version': VERSION,
        'n_scores': len(entries),
        'n_unique_cards': len(counter),
        'top_cards': counter.most_common(10),
        'top_refs': refs.most_common(5),
        'meters': dict(meters),
        'bpm_min': min(bpms) if bpms else None,
        'bpm_max': max(bpms) if bpms else None,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='سجل استخدام محلي اختياري')
    ap.add_argument('--ledger', required=True, help='مسار ملف JSONL محلي (خارج مجلد المهارة)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sp = sub.add_parser('summary')
    sp.add_argument('--compact', action='store_true')
    rp = sub.add_parser('record')
    rp.add_argument('--json', required=True, help='كائن السطر: score_id/cards/refs/meter/bpm/maqam/mood/poem_hash')
    args = ap.parse_args(argv)
    entries = load_ledger(args.ledger)
    if args.cmd == 'record':
        try:
            rec = json.loads(args.json)
        except Exception as exc:  # noqa: BLE001
            print(json.dumps({'version': VERSION, 'ok': False, 'error': str(exc)}, ensure_ascii=False))
            return 2
        if not isinstance(rec, dict):
            return 2
        written = append_entry(args.ledger, rec)
        print(json.dumps({'version': VERSION, 'ok': True, 'entry': written}, ensure_ascii=False))
        return 0
    print(json.dumps(summarize(entries), ensure_ascii=False,
                     separators=(',', ':') if args.compact else None,
                     indent=None if args.compact else 1))
    return 0


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
