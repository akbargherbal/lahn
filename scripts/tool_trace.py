#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tool_trace.py — سجل محلي رخيص لأدوات/سكربتات المهارة خلال جلسة العمل.

لا يتصل بنموذج ولا يستدعي وكيلًا. إن وُجد `.lahn/tool_trace.jsonl` في مجلد العمل
(أو في سجل صريح عبر `LAHN_TRACE_LOG`) يضيف كل سكربت تشغيل المهارة سطرًا واحدًا:
الاسم، الوسائط المختصرة، الزمن، ورمز الخروج؛ ويحدّث `.lahn/tool_trace.md` كشريط
مراجعة مقروء. لا يُنشئ السجل إلا `plan_scaffold.py --out ...` (أول أمر في المسار)
أو `LAHN_TRACE_LOG`. غياب السجل يعني صفر كتابة ولا تغيير في السلوك.

الاستعمال:
  python3 scripts/tool_trace.py strip
  python3 scripts/tool_trace.py strip --log work/.lahn/tool_trace.jsonl --limit 100
  python3 scripts/tool_trace.py summary --compact
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

TRACE_DIR = '.lahn'
TRACE_JSONL = 'tool_trace.jsonl'
TRACE_MD = 'tool_trace.md'
ARG_LIMIT = 120


def _env_log():
    raw = os.environ.get('LAHN_TRACE_LOG')
    if raw is None:
        return False
    raw = raw.strip()
    if raw.lower() in ('', '0', 'off', 'false', 'no'):
        return None
    return Path(raw).expanduser()


def _pathish(value: str) -> bool:
    if not value or len(value) > 600:
        return False
    if value.startswith(('-', '{', '[', '<')) or '\n' in value or '\r' in value:
        return False
    if '://' in value:
        return False
    if value in ('-',):
        return False
    p = Path(value)
    if p.suffix.lower() in ('.json', '.jsonl', '.abc', '.txt', '.md', '.csv', '.yaml', '.yml'):
        return True
    return '/' in value or os.sep in value


def _iter_argv_path_strings(argv):
    for i, tok in enumerate(argv or []):
        if not isinstance(tok, str):
            continue
        value = tok
        if tok.startswith('--') and '=' in tok:
            value = tok.split('=', 1)[1]
        elif tok.startswith('-'):
            continue
        if _pathish(value):
            yield value


def _log_in_ancestors(start: Path):
    try:
        cur = start.resolve()
    except OSError:
        cur = start
    if cur.is_file() or (cur.exists() and not cur.is_dir()):
        cur = cur.parent
    for parent in (cur, *cur.parents):
        candidate = parent / TRACE_DIR / TRACE_JSONL
        if candidate.is_file():
            return candidate
    return None


def resolve_log(argv=None, cwd=None):
    env = _env_log()
    if env is None:
        return None
    if env is not False:
        return env
    cwd_path = Path(cwd) if cwd else Path.cwd()
    found = _log_in_ancestors(cwd_path)
    if found:
        return found
    for value in _iter_argv_path_strings(argv):
        p = Path(value)
        if not p.is_absolute():
            p = cwd_path / p
        found = _log_in_ancestors(p)
        if found:
            return found
    return None


def _arg_value(argv, flag: str):
    args = list(argv or [])
    for i, tok in enumerate(args):
        if tok == flag:
            return args[i + 1] if i + 1 < len(args) else None
        if tok.startswith(flag + '='):
            return tok.split('=', 1)[1]
    return None


def create_log_for_output(out_value: str, cwd=None):
    cwd_path = Path(cwd) if cwd else Path.cwd()
    anchor = Path(out_value).expanduser()
    if not anchor.is_absolute():
        anchor = cwd_path / anchor
    anchor_dir = anchor if anchor.is_dir() else anchor.parent
    trace_dir = anchor_dir / TRACE_DIR
    trace_dir.mkdir(parents=True, exist_ok=True)
    log_path = trace_dir / TRACE_JSONL
    if not log_path.exists():
        log_path.write_text('', encoding='utf-8')
    return log_path


def _short_args(argv, limit=ARG_LIMIT):
    parts = []
    for tok in argv or []:
        if not isinstance(tok, str):
            tok = str(tok)
        tok = ' '.join(tok.split())
        if len(tok) > 80:
            tok = tok[:77] + '...'
        parts.append(tok)
    text = ' '.join(parts)
    if len(text) > limit:
        text = text[: max(0, limit - 3)] + '...'
    return text


def _load_events(log_path: Path):
    events = []
    try:
        text = Path(log_path).read_text(encoding='utf-8')
    except OSError:
        return events
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            doc = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(doc, dict):
            events.append(doc)
    return events


def summarize_events(events):
    total_ms = sum(float(e.get('duration_ms') or 0) for e in events)
    scripts = Counter(str(e.get('script') or 'unknown') for e in events)
    fails = Counter(str(e.get('script') or 'unknown') for e in events
                    if e.get('exit') not in (0, None))
    times = {}
    for e in events:
        s = str(e.get('script') or 'unknown')
        times[s] = times.get(s, 0.0) + float(e.get('duration_ms') or 0)
    return {
        'version': 1,
        'n_calls': len(events),
        'failures': sum(fails.values()),
        'total_tool_s': round(total_ms / 1000.0, 2),
        'scripts': {s: {'calls': n, 'failures': fails.get(s, 0),
                         'total_s': round(times.get(s, 0.0) / 1000.0, 2)}
                    for s, n in scripts.items()},
    }


def _fmt_secs(ms) -> str:
    try:
        return f"{float(ms or 0) / 1000.0:.2f}s"
    except (TypeError, ValueError):
        return "0.00s"


def render_strip(events, limit=ARG_LIMIT):
    lines = []
    info = summarize_events(events)
    if not events:
        return "# Tool trace\n\nNo skill tool calls recorded yet.\n"
    lines.append(f"# Tool trace — {info['n_calls']} calls, "
                 f"{info['total_tool_s']:.2f}s tool time, {info['failures']} failed")
    lines.append('')
    by = []
    for name, rec in sorted(info['scripts'].items()):
        by.append(f"`{name}` {rec['calls']} ({rec['total_s']:.2f}s"
                  + (f", {rec['failures']} fail" if rec['failures'] else '') + ')')
    lines.append('**By script:** ' + ' · '.join(by))
    lines.append('')
    lines.append('| # | t+s | script | exit | time | args |')
    lines.append('|---:|---:|---|---:|---:|---|')
    t0 = None
    for i, e in enumerate(events, 1):
        try:
            t = float(e.get('t') or 0)
        except (TypeError, ValueError):
            t = 0.0
        if t0 is None:
            t0 = t
        rel = max(0.0, t - t0)
        args = str(e.get('args') or '').replace('|', '/').replace('\n', ' ')
        if len(args) > limit:
            args = args[: max(0, limit - 3)] + '...'
        ex = e.get('exit')
        lines.append(
            f"| {i} | {rel:.1f} | `{e.get('script') or 'unknown'}` | {ex} | "
            f"{_fmt_secs(e.get('duration_ms'))} | {args} |")
    lines.append('')
    return '\n'.join(lines)


def _write_strip(log_path: Path):
    md = log_path.with_name(TRACE_MD)
    events = _load_events(log_path)
    text = render_strip(events)
    tmp = md.with_name(md.name + '.tmp')
    tmp.write_text(text, encoding='utf-8')
    os.replace(tmp, md)


def log_event(log_path, script, argv, exit_code, duration_ms, cwd=None):
    try:
        path = Path(log_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        event = {
            't': round(time.time(), 3),
            'ts': datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'script': Path(str(script)).name,
            'args': _short_args(argv),
            'cwd': str(cwd if cwd is not None else Path.cwd()),
            'exit': int(exit_code) if isinstance(exit_code, (int, float)) else exit_code,
            'duration_ms': int(round(float(duration_ms or 0))),
        }
        with path.open('a', encoding='utf-8') as fh:
            fh.write(json.dumps(event, ensure_ascii=False) + '\n')
        _write_strip(path)
    except Exception:
        return False
    return True


def run_cli(script_name, main_fn, argv=None, create_from_arg=None):
    """شغّل main() وسجّل الاستدعاء إن وُجد سجل تتبّع. لا يغيّر رمز الخروج."""
    argv_use = list(sys.argv[1:] if argv is None else argv)
    log_path = None
    try:
        if create_from_arg and '--schema' not in argv_use:
            out_value = _arg_value(argv_use, create_from_arg)
            if out_value:
                log_path = create_log_for_output(out_value)
        if log_path is None:
            log_path = resolve_log(argv=argv_use)
    except Exception:
        log_path = None

    start = time.monotonic()
    exit_code = 1
    try:
        result = main_fn(argv)
        if isinstance(result, int):
            exit_code = result
        elif result is None:
            exit_code = 0
        else:
            exit_code = 0
        return result
    except SystemExit as exc:
        code = exc.code
        if code is None:
            exit_code = 0
        elif isinstance(code, int):
            exit_code = code
        else:
            exit_code = 1
        raise
    except KeyboardInterrupt:
        exit_code = 130
        raise
    except BaseException:
        exit_code = 1
        raise
    finally:
        if log_path is not None:
            log_event(log_path, script_name, argv_use, exit_code,
                      (time.monotonic() - start) * 1000.0)


def _default_log_arg(args):
    if args.log:
        return Path(args.log).expanduser()
    env = _env_log()
    if env:
        return env
    found = _log_in_ancestors(Path.cwd())
    return found


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description='سجل أدوات المهارة المحلي: شريط وملخص')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sp = sub.add_parser('strip', help='اطبع شريط المراجعة المقروء')
    sp.add_argument('--log', default=None, help='مسار .lahn/tool_trace.jsonl')
    sp.add_argument('--limit', type=int, default=ARG_LIMIT, help='حد أحرف الوسائط لكل سطر')
    sp.add_argument('--out', default=None, help='اكتب الشريط إلى ملف')
    sp.add_argument('--json', action='store_true', help='اطبع ملخصًا JSON بدل الجدول')
    sm = sub.add_parser('summary', help='ملخص JSON لإجماليات الاستدعاءات')
    sm.add_argument('--log', default=None, help='مسار .lahn/tool_trace.jsonl')
    sm.add_argument('--compact', action='store_true')
    args = ap.parse_args(argv)
    log_path = _default_log_arg(args)
    if log_path is None or not Path(log_path).is_file():
        payload = {'version': 1, 'status': 'error',
                   'error': {'code': 'no_trace_log',
                             'message': 'لا يوجد .lahn/tool_trace.jsonl بعد.'}}
        if getattr(args, 'json', False) or args.cmd == 'summary':
            print(json.dumps(payload, ensure_ascii=False,
                             separators=(',', ':') if getattr(args, 'compact', False) else None,
                             indent=None if getattr(args, 'compact', False) else 1))
        else:
            print(payload['error']['message'])
        return 2
    events = _load_events(Path(log_path))
    if args.cmd == 'summary' or getattr(args, 'json', False):
        info = summarize_events(events)
        info['status'] = 'ok'
        info['log'] = str(log_path)
        print(json.dumps(info, ensure_ascii=False,
                         separators=(',', ':') if getattr(args, 'compact', False) else None,
                         indent=None if getattr(args, 'compact', False) else 1))
        return 0
    text = render_strip(events, limit=args.limit)
    if args.out:
        Path(args.out).write_text(text, encoding='utf-8')
    else:
        print(text, end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
