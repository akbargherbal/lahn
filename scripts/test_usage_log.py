#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for usage_log.py and its optional ledger penalty in retrieve.py."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import retrieve as R  # noqa: E402
import usage_log as U  # noqa: E402


class UsageLogTest(unittest.TestCase):
    def test_append_and_summarize(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            p = Path(tmp) / 'work' / '.lahn' / 'usage.jsonl'
            self.assertEqual(U.load_ledger(p), [])
            U.append_entry(p, {'score_id': 's1', 'cards': ['rt:00003', 'ct:ref_037:L01'],
                               'refs': ['ref_037'], 'meter': '4/4', 'bpm': 84})
            U.append_entry(p, {'score_id': 's2', 'cards': ['rt:00003'], 'refs': ['ref_037']})
            entries = U.load_ledger(p)
            self.assertEqual(len(entries), 2)
            self.assertIn('timestamp', entries[0])
            s = U.summarize(entries)
            self.assertEqual(s['n_scores'], 2)
            self.assertEqual(s['n_unique_cards'], 2)
            self.assertEqual(s['top_cards'][0], ('rt:00003', 2))
            self.assertEqual(s['meters'], {'4/4': 1})
            self.assertEqual((s['bpm_min'], s['bpm_max']), (84, 84))

    def test_cli_record_and_summary(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            p = Path(tmp) / 'usage.jsonl'
            cp = subprocess.run([sys.executable, str(HERE / 'usage_log.py'), '--ledger', str(p),
                                 'record', '--json', json.dumps({'score_id': 'a', 'cards': ['mt:1']})],
                                capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(cp.returncode, 0, cp.stderr)
            cp2 = subprocess.run([sys.executable, str(HERE / 'usage_log.py'), '--ledger', str(p),
                                  'summary', '--compact'], capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(cp2.returncode, 0)
            self.assertEqual(json.loads(cp2.stdout)['n_scores'], 1)

    def test_ledger_penalizes_previously_used_cards(self):
        lib = R.Librarian(R.Bank(ROOT / 'bank'))
        need = {'type': 'contour', 'role': 'peak', 'energy': 0.8, 'shape': 'arch',
                'n_syllables': 10, 'top': 4}
        first = lib.retrieve(need)
        top_id = first['groups'][0]['candidates'][0]['id']
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            p = Path(tmp) / 'usage.jsonl'
            U.append_entry(p, {'score_id': 'past', 'cards': [top_id]})
            need5 = dict(need, top=5)
            first_ids = [c['id'] for c in lib.retrieve(need5)['groups'][0]['candidates']]
            self.assertIn(top_id, first_ids)
            second = lib.retrieve(dict(need5, ledger=str(p)))
            cands = second['groups'][0]['candidates']
            second_ids = [c['id'] for c in cands]
            self.assertNotIn(top_id, second_ids)
            self.assertTrue(any('السجل المحلي' in n for n in second.get('notes') or []))

    def test_ledger_excluded_by_score_id(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            p = Path(tmp) / 'usage.jsonl'
            U.append_entry(p, {'score_id': 's1', 'cards': ['mt:1']})
            entries = U.load_ledger(p)
            self.assertEqual(U.recent_card_ids(entries, exclude_score='s1'), set())
            self.assertEqual(U.recent_card_ids(entries), {'mt:1'})


if __name__ == '__main__':
    unittest.main()
