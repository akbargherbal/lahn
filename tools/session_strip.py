#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""session_strip.py — استخراج حتمي رخيص من تصدير جلسة OpenCode (JSON).

لا يستدعي نموذجًا ولا يقرأ نص التفكير كاملًا؛ يحسب الأطوال والمجاميع ويستخرج
أسماء الأدوات/السكربتات والأوامر ورموز الخروج إلى ملفات صغيرة:

  messages.json  سطر لكل رسالة (توكنز/زمن/أحرف/أدوات)
  tool_calls.json سطر لكل استدعاء أداة
  summary.json   الإجماليات وتوزيع الأدوات/السكربتات
  timeline.md    جدول مختصر لكل رسالة
  strip.md       شريط مراجعة: الأدوات والسكربتات المستخدمة + التكلفة/الزمن

الاستعمال:
  python3 tools/session_strip.py session.json --out-dir local_workspace/v060/analysis_A
  python3 tools/session_strip.py session.json --out-dir DIR --stdout
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


def _parts(message):
    content = message.get('content')
    if isinstance(content, list):
        return content
    parts = message.get('parts')
    if isinstance(parts, list):
        return parts
    return []


def _tool_text(state):
    content = state.get('content') or state.get('result') or []
    parts = []
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        try:
            return json.dumps(content, ensure_ascii=False)
        except Exception:
            return str(content)
    for item in content:
        if isinstance(item, dict):
            if 'text' in item and isinstance(item['text'], str):
                parts.append(item['text'])
            else:
                parts.append(json.dumps(item, ensure_ascii=False))
        else:
            parts.append(str(item))
    return '\n'.join(parts)


def _tool_from_part(part):
    """يعيد (name, id, input, state, time) من جزء أداة قديم/جديد."""
    if not isinstance(part, dict):
        return None
    ptype = part.get('type')
    name = part.get('name') or part.get('tool')
    if ptype not in ('tool', 'tool-call', 'tool_call', 'tool-invocation') and not name:
        return None
    state = part.get('state')
    if not isinstance(state, dict):
        state = {}
    inp = state.get('input')
    if not isinstance(inp, dict):
        inp = part.get('input')
    if not isinstance(inp, dict):
        inp = {}
    return (part.get('name') or part.get('tool') or 'unknown',
            part.get('id') or part.get('callID') or part.get('call_id'),
            inp, state, part.get('time') or state.get('time') or {})


def _load_session(path: Path):
    doc = json.loads(path.read_text(encoding='utf-8'))
    if isinstance(doc, list):
        return {'info': {}, 'messages': doc}
    if not isinstance(doc, dict):
        raise ValueError('session JSON must be an object or message list')
    messages = doc.get('messages')
    if not isinstance(messages, list):
        for key in ('session_messages', 'events'):
            if isinstance(doc.get(key), list):
                messages = doc[key]
                break
    if messages is None:
        messages = []
    return {'info': doc.get('info') or {}, 'messages': messages}


def _cmd_of(inp):
    if not isinstance(inp, dict):
        return ''
    for key in ('command', 'cmd'):
        if isinstance(inp.get(key), str):
            return inp[key]
    for key in ('filePath', 'file_path', 'path', 'pattern', 'url', 'prompt'):
        if isinstance(inp.get(key), str):
            return f"{key}={inp[key]}"
    try:
        return json.dumps(inp, ensure_ascii=False, sort_keys=True)
    except Exception:
        return str(inp)


_PY_INVOKE_RE = re.compile(
    r"\bpython(?:3(?:\.\d+)?)?\s+(?:-[A-Za-z]+\s+)*['\"]?"
    r"([^\s'\"|;&]+\.py)(?=$|[ '\"\n])")
_ADHOC_PY_RE = re.compile(r"\bpython(?:3(?:\.\d+)?)?\s+-\s*(?:<<|$|[A-Za-z])")


def extract_scripts(cmd: str):
    """أسماء ملفات .py المُنفَّذة فعلًا عبر python، وليس مجرد ذكرها في grep/sed."""
    names = []
    for match in _PY_INVOKE_RE.finditer(cmd or ''):
        name = Path(match.group(1)).name
        names.append(name)
    return names


def has_adhoc_python(cmd: str) -> bool:
    return bool(_ADHOC_PY_RE.search(cmd or ''))


def build(session_path: Path):
    doc = _load_session(session_path)
    messages = doc['messages']
    times = []
    for m in messages:
        t = (m.get('time') or m.get('created') or {})
        created = t.get('created') if isinstance(t, dict) else None
        if isinstance(created, (int, float)):
            times.append(created)
    t0 = min(times) if times else 0
    rows = []
    tool_calls = []
    for i, m in enumerate(messages):
        typ = m.get('type') or m.get('role') or 'message'
        tk = m.get('tokens') or {}
        cache = tk.get('cache') or {}
        t = m.get('time') or {}
        created = t.get('created') if isinstance(t, dict) else None
        completed = t.get('completed') if isinstance(t, dict) else None
        tokens_in = tk.get('input', 0) or 0
        cache_read = cache.get('read', 0) or 0
        cache_write = cache.get('write', 0) or 0
        rows.append({
            'seq': i,
            'type': typ,
            'id': m.get('id'),
            't_rel_s': round((created - t0) / 1000.0, 2) if created else None,
            'dur_ms': (completed - created) if (completed and created) else None,
            'prompt_tokens': tokens_in + cache_read + cache_write,
            'input': tokens_in,
            'cache_read': cache_read,
            'output': tk.get('output', 0) or 0,
            'reasoning': tk.get('reasoning', 0) or 0,
            'tools': [],
            'tool_out_chars': 0,
            'tool_dur_ms': 0,
            'reason_chars': 0,
            'text_chars': 0,
        })
        if typ == 'compaction':
            rows[-1]['summary_chars'] = len(m.get('summary') or '')
            rows[-1]['reason'] = m.get('reason')
        for part in _parts(m):
            if not isinstance(part, dict):
                continue
            if part.get('type') == 'reasoning':
                rows[-1]['reason_chars'] += len(part.get('text') or '')
            if part.get('type') == 'text':
                rows[-1]['text_chars'] += len(part.get('text') or '')
            extracted = _tool_from_part(part)
            if not extracted:
                continue
            name, call_id, inp, state, tt = extracted
            txt = _tool_text(state)
            cmd = _cmd_of(inp) if inp else (part.get('text') or part.get('title') or '')
            created_t = tt.get('created') if isinstance(tt, dict) else None
            done_t = None
            if isinstance(tt, dict):
                done_t = tt.get('completed') or tt.get('ran')
            exit_code = None
            meta = state.get('metadata') if isinstance(state.get('metadata'), dict) else {}
            exit_code = meta.get('exit', state.get('exit'))
            status = state.get('status') or part.get('state') or part.get('status')
            call = {
                'msg_seq': i,
                'name': name,
                'call_id': call_id,
                'cmd': cmd,
                'cmd_chars': len(cmd),
                'scripts': extract_scripts(cmd),
                'adhoc_python': has_adhoc_python(cmd),
                't_rel_s': round((created_t - t0) / 1000.0, 2) if created_t else rows[-1]['t_rel_s'],
                'dur_ms': (done_t - created_t) if (created_t and done_t) else None,
                'status': status,
                'exit': exit_code,
                'out_chars': len(txt),
                'out_head': txt[:160].replace('\n', ' ⏎ '),
            }
            tool_calls.append(call)
            rows[-1]['tools'].append(name)
            rows[-1]['tool_out_chars'] += len(txt)
            rows[-1]['tool_dur_ms'] += call['dur_ms'] or 0

    assistant = [r for r in rows if r['type'] in ('assistant', 'compaction')]
    wall_ms = max(times) - min(times) if len(times) > 1 else 0
    totals = {
        'messages': len(rows),
        'assistant_msgs': sum(1 for r in rows if r['type'] == 'assistant'),
        'tool_calls': len(tool_calls),
        'prompt_tokens_sum': sum(r['prompt_tokens'] for r in assistant),
        'input_sum': sum(r['input'] for r in assistant),
        'cache_read_sum': sum(r['cache_read'] for r in assistant),
        'output_sum': sum(r['output'] for r in assistant),
        'reasoning_sum': sum(r['reasoning'] for r in assistant),
        'tool_out_chars_sum': sum(t['out_chars'] for t in tool_calls),
        'reason_chars_sum': sum(r['reason_chars'] for r in rows),
        'wall_s': round(wall_ms / 1000.0, 1),
        'tool_dur_sum_s': round(sum(t['dur_ms'] or 0 for t in tool_calls) / 1000.0, 1),
    }
    comp = next((r for r in rows if r['type'] == 'compaction'), None)
    if comp:
        totals['compaction'] = {
            'seq': comp['seq'], 't_rel_s': comp['t_rel_s'],
            'prompt_tokens': comp['prompt_tokens'], 'cache_read': comp['cache_read'],
            'output': comp['output'], 'summary_chars': comp.get('summary_chars'),
            'reason': comp.get('reason'),
        }
    used_scripts = Counter()
    script_failures = Counter()
    for call in tool_calls:
        for s in call['scripts']:
            used_scripts[s] += 1
            if call['exit'] not in (0, None, '0'):
                script_failures[s] += 1
    exits = Counter(str(c['exit']) for c in tool_calls)
    summary = {
        'session': str(session_path),
        'info': doc.get('info') or {},
        'totals': totals,
        'tool_counts': dict(Counter(c['name'] for c in tool_calls)),
        'exit_counts': dict(exits),
        'scripts': {s: {'calls': n, 'failures': script_failures.get(s, 0)}
                    for s, n in used_scripts.most_common()},
        'adhoc_python_calls': sum(1 for c in tool_calls if c.get('adhoc_python')),
        'top_tool_outputs': sorted(
            [{k: c[k] for k in ('msg_seq', 'name', 'cmd', 'out_chars', 'dur_ms', 'exit')}
             for c in tool_calls], key=lambda c: -c['out_chars'])[:15],
        'top_tool_durations': sorted(
            [{k: c[k] for k in ('msg_seq', 'name', 'cmd', 'out_chars', 'dur_ms', 'exit')}
             for c in tool_calls], key=lambda c: -(c['dur_ms'] or 0))[:15],
        'non_zero_exits': [
            {k: c[k] for k in ('msg_seq', 'name', 'cmd', 'exit', 'status')}
            for c in tool_calls if c['exit'] not in (0, None, '0')
        ],
    }
    return rows, tool_calls, summary


def render_timeline(rows):
    lines = ['# Cheap timeline (one line per message)', '',
             '| # | type | t_s | dur_s | prompt | cache | new_in | out | reas | out_chars | tools |',
             '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|']
    for r in rows:
        tools = r.get('tools') or []
        lines.append(
            f"| {r['seq']} | {r['type']} | {r['t_rel_s']} | "
            f"{round((r['dur_ms'] or 0) / 1000.0, 1)} | {r['prompt_tokens']} | "
            f"{r['cache_read']} | {r['input']} | {r['output']} | {r['reasoning']} | "
            f"{r['tool_out_chars']} | {', '.join(tools)} |")
    return '\n'.join(lines) + '\n'


def render_strip(summary, tool_calls, max_cmd=140):
    t = summary['totals']
    lines = [
        '# Session tool strip', '',
        f"- messages: {t['messages']} (assistant {t['assistant_msgs']}), "
        f"tool calls: {t['tool_calls']}",
        f"- wall: {t['wall_s']}s, tool time: {t['tool_dur_sum_s']}s, "
        f"prompt sum: {t['prompt_tokens_sum']} (cache {t['cache_read_sum']}, "
        f"new in {t['input_sum']}), out: {t['output_sum']}, reasoning: {t['reasoning_sum']}",
        f"- tool output chars: {t['tool_out_chars_sum']}, "
        f"reasoning chars: {t['reason_chars_sum']}, exits: {summary['exit_counts']}",
    ]
    if t.get('compaction'):
        c = t['compaction']
        lines.append(f"- compaction: seq {c['seq']} at {c['t_rel_s']}s, "
                     f"summary_chars {c.get('summary_chars')}")
    lines.extend(['', '## Tools/scripts by calls', ''])
    for name, n in sorted(summary['tool_counts'].items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append(f"- `{name}`: {n}")
    if summary['scripts']:
        lines.extend(['', '## Scripts executed (python invocation)', ''])
        for s, rec in summary['scripts'].items():
            fail = f", {rec['failures']} fail" if rec['failures'] else ''
            lines.append(f"- `{s}`: {rec['calls']}{fail}")
    if summary.get('adhoc_python_calls'):
        lines.append(f"- inline Python heredoc calls: {summary['adhoc_python_calls']}")
    lines.extend(['', '## Calls', '',
                  '| # | msg | t_s | tool | exit | time | cmd |',
                  '|---:|---:|---:|---|---:|---:|---|'])
    for i, c in enumerate(tool_calls, 1):
        cmd = ' '.join(str(c.get('cmd') or '').split()).replace('|', '/')
        if len(cmd) > max_cmd:
            cmd = cmd[: max_cmd - 3] + '...'
        lines.append(
            f"| {i} | {c['msg_seq']} | {c['t_rel_s']} | `{c['name']}` | {c['exit']} | "
            f"{round((c['dur_ms'] or 0) / 1000.0, 2)}s | {cmd} |")
    if summary['non_zero_exits']:
        lines.extend(['', '## Non-zero exits', ''])
        for c in summary['non_zero_exits']:
            cmd = ' '.join(str(c.get('cmd') or '').split())[:100]
            lines.append(f"- msg {c['msg_seq']} `{c['name']}` exit {c['exit']}: {cmd}")
    lines.append('')
    return '\n'.join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='استخراج حتمي رخيص من تصدير جلسة OpenCode')
    ap.add_argument('session', help='ملف تصدير الجلسة JSON')
    ap.add_argument('--out-dir', required=True, help='مجلد الكتابة')
    ap.add_argument('--stdout', action='store_true', help='اطبع شريط المراجعة أيضًا')
    args = ap.parse_args(argv)
    session_path = Path(args.session)
    try:
        rows, tool_calls, summary = build(session_path)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({'status': 'error', 'error': str(exc)}, ensure_ascii=False))
        return 2
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'messages.json').write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
    (out_dir / 'tool_calls.json').write_text(
        json.dumps(tool_calls, ensure_ascii=False, indent=1), encoding='utf-8')
    (out_dir / 'summary.json').write_text(
        json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
    timeline = render_timeline(rows)
    strip = render_strip(summary, tool_calls)
    (out_dir / 'timeline.md').write_text(timeline, encoding='utf-8')
    (out_dir / 'strip.md').write_text(strip, encoding='utf-8')
    if args.stdout:
        print(strip, end='')
    else:
        print(json.dumps({'status': 'ok', 'out_dir': str(out_dir),
                          'tool_calls': summary['totals']['tool_calls'],
                          'wall_s': summary['totals']['wall_s']}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
