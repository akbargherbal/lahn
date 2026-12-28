#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for tools/session_slice.py and tools/session_prepare.py."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SLICE = BASE / 'tools' / 'session_slice.py'
PREPARE = BASE / 'tools' / 'session_prepare.py'
sys.path.insert(0, str(BASE / 'tools'))
import session_slice as SS  # noqa: E402


def sample_session():
    long_reason = 'reason ' * 400
    long_out = 'out ' * 400
    return {
        'info': {'id': 'ses_test', 'model': {'id': 'm', 'providerID': 'p'}, 'agent': 'build'},
        'messages': [
            {'id': 'm1', 'type': 'user', 'time': {'created': 1000}, 'text': 'make a score'},
            {'id': 'm2', 'type': 'assistant', 'time': {'created': 2000, 'completed': 2600},
             'tokens': {'input': 100, 'cache': {'read': 900, 'write': 0}, 'output': 50, 'reasoning': 20},
             'content': [
                 {'type': 'reasoning', 'text': long_reason},
                 {'type': 'text', 'text': 'working'},
                 {'type': 'tool', 'id': 'c1', 'name': 'bash',
                  'state': {'input': {'command': 'python3 scripts/plan_scaffold.py --out plan.json'},
                            'status': 'completed', 'metadata': {'exit': 0},
                            'content': [{'type': 'text', 'text': long_out}],
                            'time': {'created': 2100, 'completed': 2300}}},
             ]},
            {'id': 'm3', 'type': 'assistant', 'time': {'created': 3000, 'completed': 3100},
             'tokens': {'input': 20, 'cache': {'read': 980, 'write': 0}, 'output': 10, 'reasoning': 5},
             'content': [{'type': 'text', 'text': 'done'}]},
        ],
    }


class SessionSliceTest(unittest.TestCase):
    def test_parse_ranges_and_clip(self):
        self.assertEqual(SS.parse_ranges(['1', '3-5', '4']), [1, 3, 4, 5])
        self.assertEqual(SS.clip('abcdef', 4), 'abcd\n... [clipped 2 chars]')
        self.assertEqual(SS.clip('abcdef', 0), '')

    def test_cli_prints_only_selected_and_bounds(self):
        with tempfile.TemporaryDirectory(prefix='sslice_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            src = td / 'session.json'
            src.write_text(json.dumps(sample_session(), ensure_ascii=False), encoding='utf-8')
            cp = subprocess.run([sys.executable, str(SLICE), '1', '--file', str(src),
                                 '--reason', '200', '--out', '100', '--cmd-limit', '120'],
                                capture_output=True, text=True, encoding='utf-8', timeout=60)
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            out = cp.stdout
            self.assertIn('=== msg 1 [assistant]', out)
            self.assertNotIn('=== msg 0', out)
            self.assertNotIn('=== msg 2', out)
            self.assertIn('REASONING:', out)
            self.assertLess(len(out), 1500)
            self.assertIn('TOOL[bash]', out)

    def test_prepare_writes_reports(self):
        with tempfile.TemporaryDirectory(prefix='sprep_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            src = td / 'session.json'
            src.write_text(json.dumps(sample_session(), ensure_ascii=False), encoding='utf-8')
            outdir = td / 'analysis'
            cp = subprocess.run([sys.executable, str(PREPARE), '--session', str(src),
                                 '--out-dir', str(outdir)],
                                capture_output=True, text=True, encoding='utf-8', timeout=60)
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            for rel in ['cheap_report.md', 'cheap_timeline.md', 'session_metadata.md',
                        'session/messages.json', 'session/tool_calls.json', 'session/summary.json',
                        'session/timeline.md', 'session/strip.md']:
                self.assertTrue((outdir / rel).is_file(), rel)
            report = (outdir / 'cheap_report.md').read_text(encoding='utf-8')
            self.assertIn('S1', report)
            self.assertIn('plan_scaffold.py', report)
            self.assertNotIn('reason reason reason', report)
            summary = json.loads((outdir / 'session' / 'summary.json').read_text(encoding='utf-8'))
            self.assertEqual(summary['totals']['tool_calls'], 1)


if __name__ == '__main__':
    unittest.main()
