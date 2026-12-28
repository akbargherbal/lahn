#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bounded slice of an exported OpenCode session for evidence passes.

Usage:
  python3 analysis/slice.py 5 15 18 --reason 1200 --out 600
  python3 analysis/slice.py 29-34 --reason 800 --out 0
  python3 tools/session_slice.py 5 --file session.json --reason 800 --out 0

Prints per selected message: metadata/tokens/time, reasoning excerpt,
tool commands (up to --cmd-limit), and output excerpt (first/last).
Never prints the whole session.
"""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SESSION = HERE.parent / 'sessions' / 'session_v080.json'


def parse_ranges(tokens):
    out = []
    for tok in tokens:
        if '-' in tok:
            a, b = tok.split('-', 1)
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(tok))
    return sorted(set(out))


def clip(s, n, keep_tail=0):
    s = str(s or '')
    if n <= 0:
        return ''
    if len(s) <= n:
        return s
    if keep_tail and n > keep_tail + 40:
        head = n - keep_tail - 20
        return s[:head] + '\n... [clipped] ...\n' + s[-keep_tail:]
    return s[:n] + f'\n... [clipped {len(s)-n} chars]'


def tool_text(st):
    content = st.get('content') or st.get('result') or []
    if isinstance(content, str):
        return content
    parts = []
    if not isinstance(content, list):
        try:
            return json.dumps(content, ensure_ascii=False)
        except Exception:
            return str(content)
    for x in content:
        if isinstance(x, dict):
            parts.append(x.get('text') or json.dumps(x, ensure_ascii=False))
        else:
            parts.append(str(x))
    return '\n'.join(parts)


def resolve_session(arg):
    if arg:
        return Path(arg)
    if DEFAULT_SESSION.is_file():
        return DEFAULT_SESSION
    alt = Path.cwd() / 'sessions' / 'session_v080.json'
    if alt.is_file():
        return alt
    raise SystemExit(f'missing session file: pass --file (tried {DEFAULT_SESSION})')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('seqs', nargs='+')
    ap.add_argument('--reason', type=int, default=1000)
    ap.add_argument('--out', type=int, default=400)
    ap.add_argument('--cmd-limit', type=int, default=700)
    ap.add_argument('--text', type=int, default=1500)
    ap.add_argument('--file', default=None)
    a = ap.parse_args()
    session = resolve_session(a.file)
    d = json.loads(session.read_text(encoding='utf-8'))
    msgs = d['messages']
    times = [m.get('time', {}).get('created') for m in msgs if isinstance(m.get('time', {}).get('created'), (int, float))]
    t0 = min(times) if times else 0
    for seq in parse_ranges(a.seqs):
        if seq < 0 or seq >= len(msgs):
            continue
        m = msgs[seq]
        typ = m.get('type') or m.get('role')
        tk = m.get('tokens') or {}
        cache = tk.get('cache', {})
        t = m.get('time') or {}
        created = t.get('created', t0)
        rel = round((created - t0) / 1000, 2) if created else 0
        if typ in ('assistant', 'compaction'):
            print(f"\n=== msg {seq} [{typ}] t={rel}s prompt={tk.get('input',0)+cache.get('read',0)+cache.get('write',0)} "
                  f"cache={cache.get('read',0)} new={tk.get('input',0)} out={tk.get('output',0)} reas={tk.get('reasoning',0)}")
        else:
            print(f"\n=== msg {seq} [{typ}] t={rel}s")
        if typ == 'compaction':
            print('summary:', clip(m.get('summary', ''), a.reason))
            continue
        if typ == 'user':
            print('user text:', (m.get('text', '') or '')[:800])
            continue
        if typ == 'idle':
            print('outcome:', m.get('outcome'))
            continue
        if typ == 'system':
            print('system text:', clip(m.get('text') or json.dumps(m, ensure_ascii=False), min(a.reason, 400)))
            continue
        for c in m.get('content') or m.get('parts') or []:
            if not isinstance(c, dict):
                continue
            p = c.get('type')
            if p == 'reasoning':
                print('REASONING:', clip(c.get('text', ''), a.reason))
            elif p == 'text':
                print('TEXT:', clip(c.get('text', ''), a.text))
            elif p in ('tool', 'tool-call', 'tool_call', 'tool-invocation') or c.get('name'):
                st = c.get('state') if isinstance(c.get('state'), dict) else {}
                inp = st.get('input') if isinstance(st.get('input'), dict) else (c.get('input') if isinstance(c.get('input'), dict) else {})
                cmd = ''
                for key in ('command', 'cmd', 'filePath', 'path'):
                    if isinstance(inp.get(key), str):
                        cmd = inp[key]
                        break
                if not cmd:
                    cmd = json.dumps(inp, ensure_ascii=False)
                tt = c.get('time') or st.get('time') or {}
                created_t = tt.get('created') if isinstance(tt, dict) else None
                done_t = (tt.get('completed') or tt.get('ran')) if isinstance(tt, dict) else None
                dur = (done_t - created_t) if (created_t and done_t) else None
                meta = st.get('metadata') if isinstance(st.get('metadata'), dict) else {}
                txt = tool_text(st)
                print(f"TOOL[{c.get('name') or c.get('tool')}] exit={meta.get('exit', st.get('exit'))} dur_ms={dur} out_chars={len(txt)}")
                print('CMD:', clip(cmd, a.cmd_limit))
                if a.out > 0:
                    print('OUT:', clip(txt, a.out, keep_tail=min(120, a.out // 4)))


if __name__ == '__main__':
    main()
