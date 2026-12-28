#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tool_trace.py — سجل محلي رخيص لأدوات/سكربتات المهارة خلال جلسة العمل.

لا يتصل بنموذج ولا يستدعي وكيلًا. إن وُجد `.lahn/tool_trace.jsonl` في مجلد العمل
(أو في سجل صريح عبر `LAHN_TRACE_LOG`) يضيف كل سكربت تشغيل المهارة سطرًا واحدًا:
الاسم، الوسائط المختصرة، الخيارات، probe، الزمن، رمز الخروج، ورسالة فشل مختصرة عند
الخطأ؛ ويحدّث `.lahn/tool_trace.md` كشريط مراجعة مقروء. يُنشأ السجل تلقائيًا بأول
`plan_scaffold.py --out ...` (في جذر التشغيل إن كان الناتج تحته) أو عبر
`LAHN_TRACE_LOG`. غياب السجل يعني صفر كتابة ولا تغيير في السلوك.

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
ERROR_LIMIT = 300
CORE_SCRIPTS = (
    'plan_scaffold.py', 'retrieve.py', 'plan_worksheet.py', 'plan_assemble.py',
    'plan_compile.py', 'verify_provenance.py', 'check.py',
    'yue2_export.py', 'yue2_check.py',
)
_PROBE_FLAGS = ('--schema', '--help', '-h')


def _argv_flags(argv) -> list[str]:
    out: list[str] = []
    for tok in argv or []:
        if not isinstance(tok, str):
            continue
        flag = tok.split('=', 1)[0] if tok.startswith('--') and '=' in tok else tok
        if flag.startswith('--') or flag in ('-h',):
            if flag not in out:
                out.append(flag)
    return out


def _is_probe_flags(flags) -> bool:
    return any(f in _PROBE_FLAGS for f in (flags or []))


class _Tee:
    """Forward a text stream unchanged while keeping a bounded tail for error snippets."""

    def __init__(self, stream, limit=4000):
        self.stream = stream
        self.limit = limit
        self.buf = ''
        self.encoding = getattr(stream, 'encoding', 'utf-8')

    def write(self, s):
        if not isinstance(s, str):
            s = str(s)
        self.buf = (self.buf + s)[-self.limit:]
        return self.stream.write(s)

    def flush(self):
        return self.stream.flush()

    def tail(self) -> str:
        return self.buf

    def isatty(self):
        return bool(getattr(self.stream, 'isatty', lambda: False)())


def _extract_error_text(stdout_text: str, stderr_text: str, limit: int = ERROR_LIMIT) -> str | None:
    for text in (stdout_text, stderr_text):
        for raw in reversed((text or '').splitlines()):
            s = raw.strip()
            if not s:
                continue
            try:
                doc = json.loads(s)
            except (TypeError, ValueError):
                doc = None
            if isinstance(doc, dict):
                err = doc.get('error')
                if isinstance(err, dict) and err.get('message'):
                    return ' '.join(str(err['message']).split())[:limit]
                if isinstance(err, str) and err:
                    return ' '.join(err.split())[:limit]
                if doc.get('message'):
                    return ' '.join(str(doc['message']).split())[:limit]
    for text in (stderr_text, stdout_text):
        for raw in reversed((text or '').splitlines()):
            s = ' '.join(raw.strip().split())
            if s:
                return s[:limit]
    return None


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
    try:
        cwd_res = cwd_path.resolve()
        anchor_res = anchor.resolve()
        under_cwd = (anchor_res == cwd_res or cwd_res in anchor_res.parents)
    except OSError:
        under_cwd = False
    # A session rooted at cwd may write work files under work/ and final files at
    # the root; keep one log at the invocation root so final gates are recorded.
    trace_root = cwd_path if under_cwd else anchor_dir
    trace_dir = trace_root / TRACE_DIR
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
    probes = 0
    stages = set()
    flags_used: Counter = Counter()
    failed_calls = []
    t0 = None
    t_last = None
    for e in events:
        s = str(e.get('script') or 'unknown')
        times[s] = times.get(s, 0.0) + float(e.get('duration_ms') or 0)
        is_probe = bool(e.get('probe'))
        if is_probe:
            probes += 1
        else:
            stages.add(s)
        for fl in (e.get('flags') or []):
            flags_used[str(fl)] += 1
        try:
            t = float(e.get('t') or 0)
        except (TypeError, ValueError):
            t = 0.0
        if t0 is None:
            t0 = t
        t_last = t
        if e.get('exit') not in (0, None):
            failed_calls.append({
                'script': s,
                't_rel_s': round(max(0.0, t - (t0 or 0.0)), 1),
                'exit': e.get('exit'),
                'error': e.get('error'),
                'flags': e.get('flags') or [],
            })
    span_s = round(max(0.0, (t_last or 0.0) - (t0 or 0.0)), 2) if len(events) > 1 else 0.0
    return {
        'version': 1,
        'n_calls': len(events),
        'probes': probes,
        'stage_calls': len(events) - probes,
        'failures': sum(fails.values()),
        'total_tool_s': round(total_ms / 1000.0, 2),
        'span_s': span_s,
        'gap_s': round(max(0.0, span_s - total_ms / 1000.0), 2),
        'scripts': {s: {'calls': n, 'failures': fails.get(s, 0),
                         'total_s': round(times.get(s, 0.0) / 1000.0, 2)}
                    for s, n in scripts.items()},
        'flags_used': dict(sorted(flags_used.items())),
        'failed_calls': failed_calls,
        'not_seen': sorted(set(CORE_SCRIPTS) - stages),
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
    lines.append(f"# Tool trace — {info['n_calls']} calls ({info['probes']} probes), "
                 f"{info['total_tool_s']:.2f}s tool time, {info['failures']} failed, "
                 f"span {info['span_s']:.1f}s")
    lines.append('')
    by = []
    for name, rec in sorted(info['scripts'].items()):
        by.append(f"`{name}` {rec['calls']} ({rec['total_s']:.2f}s"
                  + (f", {rec['failures']} fail" if rec['failures'] else '') + ')')
    lines.append('**By script:** ' + ' · '.join(by))
    lines.append('')
    lines.append('| # | t+s | script | exit | time | flags | args |')
    lines.append('|---:|---:|---|---:|---:|---|---|')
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
        flags = ' '.join(str(x) for x in (e.get('flags') or []))
        if e.get('probe'):
            flags = (flags + ' [probe]').strip()
        lines.append(
            f"| {i} | {rel:.1f} | `{e.get('script') or 'unknown'}` | {ex} | "
            f"{_fmt_secs(e.get('duration_ms'))} | {flags.replace('|', '/')} | {args} |")
    if info.get('flags_used'):
        lines.append('')
        lines.append('**Flags used:** ' + ' · '.join(
            f"`{fl}` ×{n}" for fl, n in info['flags_used'].items()))
    if info.get('failed_calls'):
        lines.append('')
        lines.append('**Failed calls:**')
        for fc in info['failed_calls']:
            err = fc.get('error') or '(no error text)'
            lines.append(f"- {fc['t_rel_s']:.1f}s `{fc['script']}` exit {fc['exit']}: {err}")
    if info.get('not_seen'):
        lines.append('')
        lines.append('**Core scripts not seen:** ' + ', '.join(
            f"`{s}`" for s in info['not_seen']))
    lines.append('')
    return '\n'.join(lines)


def _write_strip(log_path: Path):
    md = log_path.with_name(TRACE_MD)
    events = _load_events(log_path)
    text = render_strip(events)
    tmp = md.with_name(md.name + '.tmp')
    tmp.write_text(text, encoding='utf-8')
    os.replace(tmp, md)


def log_event(log_path, script, argv, exit_code, duration_ms, cwd=None,
              error=None, flags=None):
    try:
        path = Path(log_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        flags_use = _argv_flags(argv) if flags is None else list(flags)
        event = {
            't': round(time.time(), 3),
            'ts': datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'script': Path(str(script)).name,
            'args': _short_args(argv),
            'flags': flags_use,
            'probe': _is_probe_flags(flags_use),
            'cwd': str(cwd if cwd is not None else Path.cwd()),
            'exit': int(exit_code) if isinstance(exit_code, (int, float)) else exit_code,
            'duration_ms': int(round(float(duration_ms or 0))),
        }
        if error:
            event['error'] = ' '.join(str(error).split())[:ERROR_LIMIT]
        with path.open('a', encoding='utf-8') as fh:
            fh.write(json.dumps(event, ensure_ascii=False) + '\n')
        _write_strip(path)
    except Exception:
        return False
    return True


def run_cli(script_name, main_fn, argv=None, create_from_arg=None):
    """شغّل main() وسجّل الاستدعاء إن وُجد سجل تتبّع. لا يغيّر رمز الخروج."""
    argv_use = list(sys.argv[1:] if argv is None else argv)
    flags = _argv_flags(argv_use)
    probe = _is_probe_flags(flags)
    log_path = None
    try:
        if create_from_arg and not probe:
            out_value = _arg_value(argv_use, create_from_arg)
            if out_value:
                log_path = create_log_for_output(out_value)
        if log_path is None:
            log_path = resolve_log(argv=argv_use)
    except Exception:
        log_path = None

    start = time.monotonic()
    exit_code = 1
    saved_out, saved_err = sys.stdout, sys.stderr
    tee_out = tee_err = None
    if log_path is not None:
        tee_out, tee_err = _Tee(saved_out), _Tee(saved_err)
        sys.stdout, sys.stderr = tee_out, tee_err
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
        sys.stdout, sys.stderr = saved_out, saved_err
        if log_path is not None:
            err_text = None
            if exit_code != 0:
                err_text = _extract_error_text(
                    tee_out.tail() if tee_out is not None else '',
                    tee_err.tail() if tee_err is not None else '')
            log_event(log_path, script_name, argv_use, exit_code,
                      (time.monotonic() - start) * 1000.0,
                      error=err_text, flags=flags)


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
