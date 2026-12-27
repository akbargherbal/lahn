#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for tool_trace.py and automatic skill-script trace logging."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

POEM = "Lyrics:\n---\nيَا أَيُّهَا الْمُغْتَابُنَا\nلَيْسَ الْجَمَالُ بِمِئْزَرٍ\n"


def run(script, *args, cwd):
    return subprocess.run([sys.executable, str(HERE / script), *args],
                          cwd=str(cwd), capture_output=True, text=True,
                          encoding='utf-8', timeout=120)


class ToolTraceTest(unittest.TestCase):
    def test_scaffold_starts_trace_and_following_tool_appends_strip(self):
        with tempfile.TemporaryDirectory(prefix='trace_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            src = td / 'poem.txt'
            src.write_text(POEM, encoding='utf-8')
            cp = run('plan_scaffold.py', '--source', str(src), '--meter', '4/4',
                     '--key', 'D', '--bpm', '80', '--out', str(td / 'plan.json'), '--compact',
                     cwd=td)
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            log = td / '.lahn' / 'tool_trace.jsonl'
            md = td / '.lahn' / 'tool_trace.md'
            self.assertTrue(log.is_file())
            self.assertTrue(md.is_file())
            events = [json.loads(x) for x in log.read_text(encoding='utf-8').splitlines() if x.strip()]
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]['script'], 'plan_scaffold.py')
            self.assertEqual(events[0]['exit'], 0)
            self.assertIn('plan_scaffold.py', md.read_text(encoding='utf-8'))

            cp2 = run('duration_prior.py', '--source', str(src), '--compact', cwd=td)
            self.assertEqual(cp2.returncode, 0, cp2.stderr or cp2.stdout)
            events = [json.loads(x) for x in log.read_text(encoding='utf-8').splitlines() if x.strip()]
            self.assertEqual([e['script'] for e in events],
                             ['plan_scaffold.py', 'duration_prior.py'])
            text = md.read_text(encoding='utf-8')
            self.assertIn('2 calls', text)
            self.assertIn('duration_prior.py', text)
            self.assertIn('| # | t+s | script | exit | time | args |', text)

            strip = run('tool_trace.py', 'strip', '--log', str(log), cwd=td)
            self.assertEqual(strip.returncode, 0, strip.stderr)
            self.assertIn('duration_prior.py', strip.stdout)
            summary = run('tool_trace.py', 'summary', '--log', str(log), '--compact', cwd=td)
            self.assertEqual(summary.returncode, 0, summary.stderr)
            info = json.loads(summary.stdout)
            self.assertEqual(info['n_calls'], 2)
            self.assertEqual(info['scripts']['plan_scaffold.py']['calls'], 1)

    def test_no_trace_log_means_no_writes(self):
        with tempfile.TemporaryDirectory(prefix='notrace_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            src = td / 'poem.txt'
            src.write_text(POEM, encoding='utf-8')
            cp = run('duration_prior.py', '--source', str(src), '--compact', cwd=td)
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            self.assertFalse((td / '.lahn').exists())

    def test_error_exit_is_logged(self):
        with tempfile.TemporaryDirectory(prefix='traceerr_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            cp = run('plan_scaffold.py', '--source', str(td / 'missing.txt'),
                     '--out', str(td / 'plan.json'), '--compact', cwd=td)
            self.assertEqual(cp.returncode, 2)
            log = td / '.lahn' / 'tool_trace.jsonl'
            events = [json.loads(x) for x in log.read_text(encoding='utf-8').splitlines() if x.strip()]
            self.assertEqual(events[-1]['script'], 'plan_scaffold.py')
            self.assertEqual(events[-1]['exit'], 2)
            md = (td / '.lahn' / 'tool_trace.md').read_text(encoding='utf-8')
            self.assertIn('1 failed', md)

    def test_log_found_from_path_argument(self):
        with tempfile.TemporaryDirectory(prefix='tracepath_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            src = td / 'poem.txt'
            src.write_text(POEM, encoding='utf-8')
            cp = run('plan_scaffold.py', '--source', str(src), '--meter', '4/4',
                     '--key', 'D', '--bpm', '80', '--out', str(td / 'plan.json'), '--compact',
                     cwd='/tmp/opencode')
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            other = Path('/tmp/opencode')
            cp2 = run('duration_prior.py', '--source', str(src), '--compact', cwd=other)
            self.assertEqual(cp2.returncode, 0, cp2.stderr or cp2.stdout)
            log = td / '.lahn' / 'tool_trace.jsonl'
            events = [json.loads(x) for x in log.read_text(encoding='utf-8').splitlines() if x.strip()]
            self.assertEqual(events[-1]['script'], 'duration_prior.py')


if __name__ == '__main__':
    unittest.main()
