#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for tools/session_strip.py (deterministic session export strip)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SCRIPT = BASE / 'tools' / 'session_strip.py'


def sample_session():
    return {
        'info': {'id': 'ses_test', 'model': {'id': 'm'}},
        'messages': [
            {'id': 'm1', 'type': 'user', 'time': {'created': 1000},
             'text': 'make a score'},
            {'id': 'm2', 'type': 'assistant', 'time': {'created': 2000, 'completed': 2600},
             'tokens': {'input': 100, 'cache': {'read': 900, 'write': 0}, 'output': 50,
                        'reasoning': 20},
             'content': [
                 {'type': 'reasoning', 'text': 'x' * 40},
                 {'type': 'text', 'text': 'working'},
                 {'type': 'tool', 'id': 'c1', 'name': 'bash',
                  'state': {'input': {'command': 'python3 scripts/plan_scaffold.py --out plan.json'},
                            'status': 'completed',
                            'metadata': {'exit': 0},
                            'content': [{'type': 'text', 'text': 'ok'}],
                            'time': {'created': 2100, 'completed': 2300}}},
                 {'type': 'tool', 'id': 'c2', 'name': 'bash',
                  'state': {'input': {'command': 'python3 scripts/check.py work.abc --gate'},
                            'status': 'error', 'metadata': {'exit': 1},
                            'content': [{'type': 'text', 'text': 'bad'}],
                            'time': {'created': 2400, 'completed': 2500}}},
             ]},
        ],
    }


class SessionStripTest(unittest.TestCase):
    def test_extracts_tools_scripts_totals_and_leaves_input(self):
        with tempfile.TemporaryDirectory(prefix='sstrip_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            src = td / 'session.json'
            payload = json.dumps(sample_session(), ensure_ascii=False)
            src.write_text(payload, encoding='utf-8')
            out = td / 'out'
            cp = subprocess.run([sys.executable, str(SCRIPT), str(src), '--out-dir', str(out)],
                                capture_output=True, text=True, encoding='utf-8', timeout=60)
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            for name in ('messages.json', 'tool_calls.json', 'summary.json',
                         'timeline.md', 'strip.md'):
                self.assertTrue((out / name).is_file(), name)
            summary = json.loads((out / 'summary.json').read_text(encoding='utf-8'))
            self.assertEqual(summary['totals']['tool_calls'], 2)
            self.assertEqual(summary['totals']['messages'], 2)
            self.assertEqual(summary['tool_counts'], {'bash': 2})
            self.assertEqual(summary['scripts']['plan_scaffold.py']['calls'], 1)
            self.assertEqual(summary['scripts']['check.py']['calls'], 1)
            self.assertEqual(summary['scripts']['check.py']['failures'], 1)
            self.assertEqual(len(summary['non_zero_exits']), 1)
            calls = json.loads((out / 'tool_calls.json').read_text(encoding='utf-8'))
            self.assertEqual(calls[0]['exit'], 0)
            self.assertEqual(calls[1]['exit'], 1)
            strip = (out / 'strip.md').read_text(encoding='utf-8')
            self.assertIn('plan_scaffold.py', strip)
            self.assertIn('check.py', strip)
            self.assertIn('Non-zero exits', strip)
            self.assertEqual(src.read_text(encoding='utf-8'), payload)

    def test_script_detection_ignores_mentions_and_counts_adhoc_python(self):
        sys.path.insert(0, str(BASE / 'tools'))
        import session_strip as SS
        self.assertEqual(
            SS.extract_scripts('python3 scripts/plan_scaffold.py --out p && grep plan_compile.py x && sed -n 1p plan_worksheet.py'),
            ['plan_scaffold.py'])
        self.assertEqual(SS.extract_scripts("python3 - <<'PY'\nprint(1)\nPY"), [])
        self.assertTrue(SS.has_adhoc_python("python3 - <<'PY'\nprint(1)\nPY"))
        self.assertFalse(SS.has_adhoc_python('python3 scripts/check.py work.abc --gate'))

    def test_missing_input_returns_error(self):
        with tempfile.TemporaryDirectory(prefix='sstrip_err_', dir='/tmp/opencode') as tmp:
            cp = subprocess.run([sys.executable, str(SCRIPT), str(Path(tmp) / 'nope.json'),
                                 '--out-dir', str(Path(tmp) / 'out')],
                                capture_output=True, text=True, encoding='utf-8', timeout=60)
            self.assertEqual(cp.returncode, 2)
            self.assertIn('error', cp.stdout)


if __name__ == '__main__':
    unittest.main()
