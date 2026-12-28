#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic cheap preparation for one exported session (no model).

Run from a handoff group root:
  python3 analysis/prepare.py

In the repo:
  python3 tools/session_prepare.py --session session.json --out-dir analysis/

Writes session/{messages.json,tool_calls.json,summary.json,timeline.md,strip.md},
cheap_report.md, cheap_timeline.md, and session_metadata.md. No thinking text is read.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for _p in (HERE, ROOT / 'tools'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import session_strip as SS  # noqa: E402


def _fmt(n):
    if n is None:
        return '—'
    return f"{int(n):,}"


def stage_for_call(call):
    cmd = str(call.get('cmd') or '')
    name = str(call.get('name') or '')
    raw_scripts = call.get('scripts') if isinstance(call.get('scripts'), list) else []
    scripts = {str(s) for s in raw_scripts}
    # priority: actual tool stage (highest executed skill script wins)
    if scripts & {'yue2_export.py', 'yue2_check.py'}:
        return 'S7'
    if 'check.py' in scripts:
        return 'S7' if 'score.abc' in cmd else 'S6'
    if scripts & {'plan_compile.py', 'verify_provenance.py'}:
        return 'S5'
    if 'plan_assemble.py' in scripts or name in ('edit', 'write'):
        return 'S4'
    if 'plan_worksheet.py' in scripts:
        return 'S3'
    if 'retrieve.py' in scripts:
        return 'S2'
    if 'plan_scaffold.py' in scripts:
        return 'S1'
    if call.get('adhoc_python'):
        if any(k in cmd for k in ("'w'", '"w"', 'json.dump', 'open(')) and any(k in cmd for k in ('choice', 'plan', 'lines.json', 'manifest')):
            return 'S4'
        if 'worksheet' in cmd:
            return 'S3'
        if any(k in cmd for k in ('plan', 'choices', 'manifest', 'work.abc')):
            return 'S4'
        return 'S0'
    if name in ('read', 'edit', 'write'):
        return 'S0' if name == 'read' else 'S4'
    return 'S0'


def build_report(session_path: Path, out_dir: Path | None = None, tool_trace: Path | None = None):
    out_dir = Path(out_dir) if out_dir else HERE
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, tools, summary = SS.build(session_path)
    sess_dir = out_dir / 'session'
    sess_dir.mkdir(parents=True, exist_ok=True)
    (sess_dir / 'messages.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
    (sess_dir / 'tool_calls.json').write_text(json.dumps(tools, ensure_ascii=False, indent=1), encoding='utf-8')
    (sess_dir / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
    (sess_dir / 'timeline.md').write_text(SS.render_timeline(rows), encoding='utf-8')
    (sess_dir / 'strip.md').write_text(SS.render_strip(summary, tools), encoding='utf-8')

    doc = json.loads(session_path.read_text(encoding='utf-8'))
    info = doc.get('info') or {}
    messages = doc.get('messages') or []
    first_user = next((m for m in messages if m.get('type') == 'user'), None)
    prompt = (first_user.get('text') or '')[:600].replace('\n', ' ') if first_user else ''
    model = info.get('model') or {}
    model_s = f"{model.get('providerID','')}/{model.get('id','')}" if isinstance(model, dict) else str(model)
    if isinstance(model, dict) and model.get('variant'):
        model_s += f" ({model.get('variant')})"
    loc = info.get('location') if isinstance(info.get('location'), dict) else {}
    directory = info.get('directory') or loc.get('directory') or '—'
    t = summary['totals']
    lines = ['# تقرير رخيص (حتمي بلا قراءة تفكير) — جلسة lahn v0.8.0', '',
             '**المصدر:** تصدير الجلسة المقدم؛ لا نموذج ولا قراءة نص تفكير.',
             '**الغرض:** مدخل حتمي لاختبار فرضيات v0.9.0؛ الأرقام للتحقق المتقاطع، لا بديل عن تحليل الجلسة.',
             '', '## 0) الجلسة', '',
             f"- ملف الجلسة: `{session_path.name}`",
             f"- id: `{info.get('id','—')}`",
             f"- النموذج: `{model_s}` — الوكيل: `{info.get('agent','—')}`",
             f"- مجلد العمل: `{directory}`",
             f"- عدد الرسائل: {len(messages)}",
             f"- البرومبت المختصر: {prompt[:300].replace('|','/')}", '',
             '## 1) الإجماليات', '',
             '| المقياس | القيمة |', '|---|---:|']
    for key, label in [
        ('messages', 'الرسائل'), ('assistant_msgs', 'ردود المساعد'),
        ('tool_calls', 'استدعاءات الأدوات'), ('wall_s', 'الزمن الحائطي (ث)'),
        ('tool_dur_sum_s', 'زمن الأدوات (ث)'), ('prompt_tokens_sum', 'مجموع prompt'),
        ('cache_read_sum', 'كاش مقروء'), ('input_sum', 'إدخال جديد'),
        ('output_sum', 'إخراج'), ('reasoning_sum', 'تفكير'),
        ('tool_out_chars_sum', 'أحرف مخرجات الأدوات'),
        ('reason_chars_sum', 'أحرف التفكير')]:
        lines.append(f'| {label} | {_fmt(t.get(key))} |')

    ass = [r for r in rows if r['type'] in ('assistant', 'compaction')]
    peak = max(ass, key=lambda r: r['prompt_tokens']) if ass else None
    first = next((r for r in ass if r['prompt_tokens']), None)
    comp = t.get('compaction')
    lines.extend(['', '## 2) منحنى السياق والضغط', ''])
    lines.append('- أول prompt مساعد: ' + (_fmt(first['prompt_tokens']) + f" (seq {first['seq']})" if first else '—'))
    lines.append('- الذروة: ' + (_fmt(peak['prompt_tokens']) + f" عند seq {peak['seq']}" if peak else '—'))
    lines.append('- الضغط التلقائي: ' + (f"عند seq {comp['seq']} (ملخص {comp.get('summary_chars')} حرف)" if comp else 'لا شيء معلن'))
    tops = sorted(ass, key=lambda r: -r['prompt_tokens'])[:5]
    lines.append('- أعلى 5 بالـprompt: ' + '، '.join(f"seq {r['seq']} ({_fmt(r['prompt_tokens'])})" for r in tops))

    # Stage table (heuristic attribution, per call)
    stage_data = {f'S{i}': {'calls': 0, 'out_chars': 0, 'dur_ms': 0} for i in range(9)}
    for c in tools:
        st = stage_for_call(c)
        stage_data[st]['calls'] += 1
        stage_data[st]['out_chars'] += int(c.get('out_chars') or 0)
        stage_data[st]['dur_ms'] += int(c.get('dur_ms') or 0)
    lines.extend(['', '## 3) جدول المراحل التقريبي S0–S8 (إسناد بالسطر/الأمر)', '',
                  '| المرحلة | استدعاءات | أحرف مخرجات | زمن أدوات (ث) |', '|---|---:|---:|---:|'])
    for st, d in stage_data.items():
        lines.append(f"| {st} | {d['calls']} | {_fmt(d['out_chars'])} | {round(d['dur_ms']/1000, 1)} |")

    lines.extend(['', '## 4) الأدوات والأزمنة والخروج غير الصفري', ''])
    lines.append('- توزيع الأدوات: ' + (', '.join(f"`{k}`={v}" for k, v in sorted(summary['tool_counts'].items(), key=lambda kv: -kv[1])) or '—'))
    if summary['scripts']:
        lines.append('- السكربتات المنفذة فعلًا: ' + ', '.join(
            f"`{k}`={v['calls']}" + (f" ({v['failures']} فشل)" if v['failures'] else '')
            for k, v in summary['scripts'].items()))
    else:
        lines.append('- السكربتات المنفذة فعلًا: —')
    lines.append(f"- استدعاءات Python المكتوبة inline: {summary.get('adhoc_python_calls', 0)}")
    lines.append('- رموز الخروج: ' + json.dumps(summary['exit_counts'], ensure_ascii=False))
    if summary['non_zero_exits']:
        lines.append('- الخروج غير الصفري:')
        for c in summary['non_zero_exits'][:15]:
            cmd = ' '.join(str(c.get('cmd', '')).split())[:180]
            lines.append(f"  - msg {c.get('msg_seq')} `{c.get('name')}` exit {c.get('exit')}: {cmd}")
    else:
        lines.append('- الخروج غير الصفري: لا شيء')
    top_out = summary.get('top_tool_outputs') or []
    lines.append('- أعلى 5 مخرجات أدوات: ' + ('; '.join(
        f"seq {x.get('msg_seq')} {x.get('out_chars')} حرفًا" for x in top_out[:5]) or '—'))
    top_dur = summary.get('top_tool_durations') or []
    lines.append('- أطول 5 استدعاءات: ' + ('; '.join(
        f"seq {x.get('msg_seq')} {round((x.get('dur_ms') or 0)/1000,1)}ث" for x in top_dur[:5]) or '—'))
    cmds = [str(c.get('cmd') or '').strip() for c in tools if str(c.get('cmd') or '').strip()]
    repeated = [(cmd, n) for cmd, n in Counter(cmds).most_common(5) if n > 1]
    if repeated:
        lines.append('- أوامر مكررة حرفيًا: ' + '; '.join(
            f"{n}× `{' '.join(c.split())[:100]}`" for c, n in repeated))
    else:
        lines.append('- أوامر مكررة حرفيًا: لا شيء')
    lines.extend(['', '## 5) مقارنة خط الأساس v0.6.0 (للسياق فقط)', '',
                  '- v0.6.0 A: 52 رد مساعد، 55 استدعاء، 488.6s حائطي، 226.0s أدوات، 229,722 حرف مخرجات، 4,492,416 prompt، ضغط واحد.',
                  '- v0.6.0 B: 29 رد مساعد، 34 استدعاء، 292.7s حائطي، 142.1s أدوات، 239,047 حرف مخرجات، 2,960,789 prompt، بلا ضغط.',
                  '- لا تجمع الجلستين في متوسط؛ هذه الجلسة v0.8.0 تُقارن بخط الأساس الملائم لها فقط إن لزم.'])
    lines.extend(['', '## 6) ملاحظات أولية (فرضيات تُختبر من الجلسة، وليست أحكامًا)', ''])
    notes = []
    if t['tool_calls'] > 22:
        notes.append(f"استدعاءات الأدوات {t['tool_calls']} فوق ميزانية التقدير (12–22) — راجع التكرار والمراحل.")
    if t['tool_calls'] < 12:
        notes.append(f"استدعاءات الأدوات {t['tool_calls']} أقل من التقدير الأدنى (12) — قد تكون قصة قصيرة أو تخطي بوابة.")
    if t['tool_out_chars_sum'] > 90_000:
        notes.append(f"مخرجات الأدوات {t['tool_out_chars_sum']:,} حرفًا كبيرة — راجع أكبر المخرجات.")
    if t['wall_s'] and t['wall_s'] > 0 and t['tool_dur_sum_s'] / max(t['wall_s'], 1) > 0.5:
        notes.append(f"زمن الأدوات {t['tool_dur_sum_s']}ث من {t['wall_s']}ث (>50%).")
    if summary.get('non_zero_exits'):
        notes.append(f"خروج غير صفري ×{len(summary['non_zero_exits'])} — يفحص سببه.")
    if not notes:
        notes.append('لا إشارة كلفة بارزة من الأرقام الحتمية وحدها.')
    for n in notes:
        lines.append(f'- {n}')
    lines.extend(['', '## 7) تنبيهات قراءة', '',
                  '- المخرجات في `outputs.zip` للتحقق من الوقائع فقط؛ لا تستنتج منها نية الوكيل.',
                  '- لا تقرأ `sessions/session_v080.json` كاملًا ولا `session/timeline.md` كاملًا في السياق؛ استخدم `analysis/session/` و`slice.py` للرسائل الساخنة فقط.',
                  '- القراءة المحدودة للتفكير: ≤1,500 حرف للرسالة الواحدة، وللرسائل الساخنة فقط.', ''])
    (out_dir / 'cheap_report.md').write_text('\n'.join(lines), encoding='utf-8')
    (out_dir / 'cheap_timeline.md').write_text(
        '# Cheap timeline\n\nOpen `session/timeline.md` only for needed rows; do not paste it whole.\n', encoding='utf-8')
    meta = ['# Session metadata (deterministic)', '',
            f"- file: `{session_path}`",
            f"- info: `{json.dumps(info, ensure_ascii=False)[:1500]}`",
            f"- messages: {len(messages)}",
            f"- first user prompt (short): {prompt[:500]}", '']
    (out_dir / 'session_metadata.md').write_text('\n'.join(meta), encoding='utf-8')
    if tool_trace and Path(tool_trace).is_file():
        rows_tt = []
        for raw in Path(tool_trace).read_text(encoding='utf-8').splitlines():
            if raw.strip():
                try:
                    rows_tt.append(json.loads(raw))
                except Exception:
                    pass
        tl = ['# Live tool trace (`.lahn/tool_trace.jsonl`, deterministic)', '',
              '| # | t | script | exit | ms | args |', '|---:|---:|---|---:|---:|---|']
        for i, r in enumerate(rows_tt, 1):
            tl.append(f"| {i} | {r.get('t','')} | `{r.get('script','')}` | {r.get('exit','')} | {r.get('duration_ms','')} | {str(r.get('args',''))[:160].replace('|','/')} |")
        (out_dir / 'live_tool_trace.md').write_text('\n'.join(tl) + '\n', encoding='utf-8')
    return {'status': 'ok', 'tool_calls': t['tool_calls'], 'out': str(out_dir)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    default_session = ROOT / 'sessions' / 'session_v080.json'
    ap.add_argument('--session', default=str(default_session))
    ap.add_argument('--out-dir', default=str(HERE))
    ap.add_argument('--tool-trace', default=None)
    args = ap.parse_args(argv)
    p = Path(args.session)
    if not p.is_file():
        print(json.dumps({'status': 'error', 'error': 'missing_session_file', 'expected': str(p)}, ensure_ascii=False))
        return 2
    res = build_report(p, Path(args.out_dir), Path(args.tool_trace) if args.tool_trace else None)
    print(json.dumps(res, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
