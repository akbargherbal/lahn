#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the compressed runtime layout (bank/*.jsonl.gz + refs.jsonl.gz).

The source repository keeps the plain bank and refs.  These tests build a
compressed-only runtime fixture from the same source data and prove that the
shared readers and tools produce the same results as the plain layout, without
unpacking or writing inside the fixture tree.

Run: python3 scripts/test_compressed_layout.py
"""
from __future__ import annotations

import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import abclib  # noqa: E402
import copy_guard as G  # noqa: E402
import duration_prior as DP  # noqa: E402
import plan_compile as P  # noqa: E402
import retrieve as R  # noqa: E402

BANK_FILES = ('cards.jsonl', 'cards_c.jsonl', 'instrument_cards.jsonl')
REF_GLOBS = ('ref_*.abc', 'ref_*.json')


def _snapshot(root: Path) -> dict[str, tuple[bytes, int]]:
    return {
        p.relative_to(root).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns)
        for p in sorted(root.rglob('*')) if p.is_file()
    }


def _gzip_write(src: Path, dst: Path) -> None:
    dst.write_bytes(gzip.compress(src.read_bytes(), compresslevel=9, mtime=0))


def _write_refs_bundle(dst: Path, refs_dir: Path, items: list[tuple[str, str]] | None = None) -> None:
    if items is None:
        files = sorted(
            (p for pattern in REF_GLOBS for p in refs_dir.glob(pattern)),
            key=lambda p: p.name,
        )
        items = [(p.name, p.read_text(encoding='utf-8')) for p in files]
    data = ''.join(json.dumps({'name': name, 'text': text}, ensure_ascii=False) + '\n'
                   for name, text in items).encode('utf-8')
    dst.write_bytes(gzip.compress(data, compresslevel=9, mtime=0))


def _make_compressed_runtime(root: Path) -> Path:
    bank = root / 'bank'
    bank.mkdir(parents=True)
    for name in BANK_FILES:
        _gzip_write(ROOT / 'bank' / name, bank / (name + '.gz'))
    shutil.copyfile(ROOT / 'bank' / 'blueprints.jsonl', bank / 'blueprints.jsonl')
    _write_refs_bundle(root / 'refs.jsonl.gz', ROOT / 'refs')
    return root


def _run(cmd: list[str], cwd: Path, env: dict | None = None):
    e = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    if env:
        e.update(env)
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                          encoding='utf-8', timeout=240, env=e)


class CompressedHelpersTest(unittest.TestCase):
    def test_data_file_prefers_plain_then_gz(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            root = Path(tmp)
            plain = root / 'data.jsonl'
            gz = root / 'data.jsonl.gz'
            plain.write_text('plain\n', encoding='utf-8')
            gz.write_bytes(gzip.compress(b'compressed\n', mtime=0))
            self.assertTrue(abclib.data_file_exists(plain))
            self.assertEqual(abclib.resolve_data_file(plain), plain)
            self.assertEqual(abclib.read_data_text(plain), 'plain\n')
            plain.unlink()
            self.assertTrue(abclib.data_file_exists(plain))
            self.assertEqual(abclib.resolve_data_file(plain), gz)
            self.assertEqual(abclib.read_data_text(plain), 'compressed\n')
            self.assertEqual(abclib.data_file_fingerprint(plain)[0], 'data.jsonl.gz')
            self.assertGreater(abclib.data_file_size(plain), 0)
            self.assertEqual(sorted(p.name for p in root.iterdir()), ['data.jsonl.gz'])

    def test_refreader_prefers_plain_dir_then_sibling_or_direct_bundle(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            root = Path(tmp)
            refs = root / 'refs'
            refs.mkdir()
            (refs / 'ref_001.json').write_text('{"key":"C"}', encoding='utf-8')
            (refs / 'ref_002.abc').write_text('X:1\n', encoding='utf-8')
            _write_refs_bundle(root / 'refs.jsonl.gz', root / 'refs_missing',
                               [('ref_001.json', '{"key":"Dm"}'), ('ref_003.abc', 'X:2\n')])
            with abclib.RefReader(root / 'refs') as r:
                self.assertEqual(r.kind, 'dir')
                self.assertEqual(r.names('ref_*.json'), ['ref_001.json'])
                self.assertEqual(r.read_text('ref_001.json'), '{"key":"C"}')
                self.assertIsNotNone(r.fingerprint('ref_001.json'))
                self.assertIsNone(r.fingerprint('ref_999.json'))
            shutil.rmtree(refs)
            with abclib.RefReader(root / 'refs') as r:
                self.assertEqual(r.kind, 'bundle')
                self.assertEqual(r.names('ref_*.json'), ['ref_001.json'])
                self.assertEqual(r.names('ref_*.abc'), ['ref_003.abc'])
                self.assertEqual(r.read_text('ref_001.json'), '{"key":"Dm"}')
                self.assertIsNotNone(r.fingerprint('ref_001.json'))
                with self.assertRaises(FileNotFoundError):
                    r.read_text('ref_999.json')
            with abclib.RefReader(root / 'refs.jsonl.gz') as r:
                self.assertEqual(r.kind, 'bundle')
                self.assertEqual(r.names(), ['ref_001.json', 'ref_003.abc'])
            self.assertEqual(sorted(p.name for p in root.iterdir()), ['refs.jsonl.gz'])


class CompressedParityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Path('/tmp/opencode').mkdir(parents=True, exist_ok=True)
        cls._tmp = tempfile.TemporaryDirectory(dir='/tmp/opencode', prefix='lahn_comp_')
        cls.root = _make_compressed_runtime(Path(cls._tmp.name))
        cls.bank_dir = cls.root / 'bank'
        cls.refs_dir = cls.root / 'refs'
        cls.thresholds = R.load_thresholds(ROOT / 'thresholds.json')

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_fixture_has_only_compressed_runtime_files_and_equal_bytes(self):
        self.assertEqual(sorted(p.name for p in self.bank_dir.iterdir()),
                         ['blueprints.jsonl', 'cards.jsonl.gz', 'cards_c.jsonl.gz',
                          'instrument_cards.jsonl.gz'])
        for name in BANK_FILES:
            self.assertEqual(gzip.decompress((self.bank_dir / (name + '.gz')).read_bytes()),
                             (ROOT / 'bank' / name).read_bytes(), name)
        self.assertEqual((self.bank_dir / 'blueprints.jsonl').read_bytes(),
                         (ROOT / 'bank' / 'blueprints.jsonl').read_bytes())
        self.assertFalse(self.refs_dir.exists())
        with gzip.open(self.root / 'refs.jsonl.gz', 'rt', encoding='utf-8') as fh:
            objs = [json.loads(line) for line in fh if line.strip()]
        names = [o['name'] for o in objs]
        self.assertEqual(len(names), 354)
        self.assertEqual(len([n for n in names if n.endswith('.abc')]), 177)
        self.assertEqual(len([n for n in names if n.endswith('.json')]), 177)
        self.assertTrue(all('/' not in n and n.startswith('ref_') for n in names))
        self.assertEqual(names, sorted(names))
        self.assertTrue(all(o['text'].encode('utf-8') ==
                            (ROOT / 'refs' / o['name']).read_bytes() for o in objs))

    def test_bank_counts_ids_and_instrument_lazy_load_match_plain(self):
        plain = R.Bank(ROOT / 'bank', thresholds_doc=self.thresholds, split='all')
        comp = R.Bank(self.bank_dir, thresholds_doc=self.thresholds, split='all')
        self.assertEqual(dict(comp.tier_counts), dict(plain.tier_counts))
        self.assertEqual({k: len(v) for k, v in comp.by_type.items()},
                         {k: len(v) for k, v in plain.by_type.items()})
        self.assertEqual(set(comp.by_id), set(plain.by_id))
        for key in ('blueprint', 'rhythm_template', 'contour', 'phrase', 'motif',
                    'cadence', 'melisma', 'breath'):
            self.assertEqual(comp.by_id[plain.by_type[key][0]['id']],
                             plain.by_id[plain.by_type[key][0]['id']], key)
        self.assertFalse(comp._instrument_loaded)
        plain.ensure_instrument_cards()
        comp.ensure_instrument_cards()
        self.assertEqual({k: len(v) for k, v in comp.by_type.items()},
                         {k: len(v) for k, v in plain.by_type.items()})
        self.assertEqual(set(comp.by_id), set(plain.by_id))
        inst = comp.by_type['instrument_phrase'][0]
        self.assertEqual(inst, plain.by_id[inst['id']])
        build_plain = R.Bank(ROOT / 'bank', thresholds_doc=self.thresholds, split='build')
        build_comp = R.Bank(self.bank_dir, thresholds_doc=self.thresholds, split='build')
        self.assertEqual(set(build_comp.by_id), set(build_plain.by_id))

    def test_bank_cache_uses_compressed_fingerprint_and_writes_outside_fixture(self):
        fixture_before = _snapshot(self.root)
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            root = Path(tmp)
            bank = root / 'bank'
            bank.mkdir()
            line = (ROOT / 'bank' / 'cards.jsonl').read_text(encoding='utf-8').splitlines()[0]
            first = json.loads(line)
            _gzip_write_data(bank / 'cards.jsonl.gz', [first])
            cache_dir = root / 'cache'
            old = {k: os.environ.get(k) for k in ('LAHN_CACHE_DIR', 'LAHN_BANK_CACHE')}
            try:
                os.environ['LAHN_CACHE_DIR'] = str(cache_dir)
                os.environ['LAHN_BANK_CACHE'] = '1'
                b1 = R.Bank(bank, thresholds_doc=self.thresholds, split='all')
                self.assertIn(first['id'], b1.by_id)
                second = dict(first, id=first['id'] + ':copy')
                _gzip_write_data(bank / 'cards.jsonl.gz', [first, second])
                b2 = R.Bank(bank, thresholds_doc=self.thresholds, split='all')
                self.assertIn(second['id'], b2.by_id)
                self.assertEqual(len(list(cache_dir.glob('bank-v*.pkl'))), 2)
            finally:
                for k, v in old.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v
        self.assertEqual(_snapshot(self.root), fixture_before)

    def test_retrieve_cli_matches_plain(self):
        needs = [
            {'type': 'line', 'role': 'peak', 'energy': 0.85, 'n_syllables': 14,
             'bar_notes': 7, 'meter': '4/4', 'top': 4},
            {'type': 'instrument', 'role': 'intro', 'tiers': 'A', 'top': 3},
            {'type': 'line', 'role': 'verse', 'energy': 0.5, 'n_syllables': 10,
             'tiers': 'A,C', 'top': 4},
        ]
        env = {'LAHN_BANK_CACHE': '0'}
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            work = Path(tmp)
            for need in needs:
                with self.subTest(need=need['type'], tiers=need.get('tiers')):
                    a = _run([sys.executable, str(ROOT / 'scripts' / 'retrieve.py'),
                              '--need', json.dumps(need, ensure_ascii=False), '--compact',
                              '--bank', str(ROOT / 'bank'),
                              '--thresholds', str(ROOT / 'thresholds.json')], work, env)
                    b = _run([sys.executable, str(ROOT / 'scripts' / 'retrieve.py'),
                              '--need', json.dumps(need, ensure_ascii=False), '--compact',
                              '--bank', str(self.bank_dir),
                              '--thresholds', str(ROOT / 'thresholds.json')], work, env)
                    self.assertEqual(a.returncode, 0, a.stderr)
                    self.assertEqual(b.returncode, 0, b.stderr)
                    self.assertEqual(json.loads(a.stdout), json.loads(b.stdout))

    def test_plan_compile_line_and_instrument_match_plain(self):
        plan = {
            'title': 'compressed parity', 'meter': '4/4', 'key': 'Fm', 'bpm': 96,
            'lines': [{
                'line': 1, 'section': 'verse', 'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                'rhythm': {'card': 'rt:00003'},
                'contour': {'card': 'ct:ref_037:L01', 'start_midi': 60},
                'cadence': {'card': 'cd:00001', 'override_last_midi': 60},
                'entry_rest_16': 4,
            }],
            'instrument': [{'role': 'intro', 'before_line': 1,
                            'card': 'ip:ref_001:001', 'start_midi': 72}],
        }
        text_a, man_a = P.compile_plan(plan, ROOT / 'bank')
        text_b, man_b = P.compile_plan(plan, self.bank_dir)
        self.assertEqual(text_b, text_a)
        self.assertEqual(man_b, man_a)
        self.assertEqual(man_b['instrument']['summary']['n_blocks'], 1)

    def test_card_source_key_and_line_helper_match_plain(self):
        card = None
        with (ROOT / 'bank' / 'cards.jsonl').open(encoding='utf-8') as fh:
            for line in fh:
                if not line.strip():
                    continue
                obj = json.loads(line)
                if obj.get('id') == 'ct:ref_037:L01':
                    card = obj
                    break
        self.assertIsNotNone(card)
        abclib.clear_source_key_cache()
        key_plain = abclib.card_source_key(card, ROOT / 'refs')
        abclib.clear_source_key_cache()
        key_comp = abclib.card_source_key(card, self.refs_dir)
        self.assertEqual(key_comp, key_plain)

        phrase = None
        with (ROOT / 'bank' / 'cards.jsonl').open(encoding='utf-8') as fh:
            for line in fh:
                if '"ref_001:e01"' in line:
                    phrase = json.loads(line)
                    break
        self.assertIsNotNone(phrase)
        parsed = abclib.read_abc(phrase['excerpt'], strict=True, require_lyrics=True)
        doc = {
            'section': 'verse', 'provenance': 'adapted from ref_001:e01',
            'key': 'Fm', 'semitones': 0,
            'tokens': [e['lyric'] for e in parsed['events']],
        }
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            work = Path(tmp)
            spec = work / 'spec.json'
            spec.write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')
            a = _run([sys.executable, str(ROOT / 'scripts' / 'line_helper.py'),
                      'adapt-phrase', '--card-id', 'ref_001:e01',
                      '--spec', str(spec), '--bank', str(ROOT / 'bank')], work)
            b = _run([sys.executable, str(ROOT / 'scripts' / 'line_helper.py'),
                      'adapt-phrase', '--card-id', 'ref_001:e01',
                      '--spec', str(spec), '--bank', str(self.bank_dir)], work)
            self.assertEqual(a.returncode, 0, a.stderr)
            self.assertEqual(b.returncode, 0, b.stderr)
            self.assertEqual(b.stdout, a.stdout)

    def test_duration_prior_matches_plain(self):
        prior_plain = DP.load_prior(ROOT / 'refs')
        prior_comp = DP.load_prior(self.refs_dir)
        self.assertEqual(prior_comp, prior_plain)
        text = 'يَا أَيُّهَا الْمُغْتَابُنَا'
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            work = Path(tmp)
            a = _run([sys.executable, str(ROOT / 'scripts' / 'duration_prior.py'),
                      '--text', text, '--refs', str(ROOT / 'refs'), '--compact'], work)
            b = _run([sys.executable, str(ROOT / 'scripts' / 'duration_prior.py'),
                      '--text', text, '--refs', str(self.refs_dir), '--compact'], work)
            self.assertEqual(a.returncode, 0, a.stderr)
            self.assertEqual(b.returncode, 0, b.stderr)
            self.assertEqual(json.loads(b.stdout), json.loads(a.stdout))

    def test_copy_guard_matches_plain(self):
        plan = {
            'title': 'guard', 'meter': '4/4', 'key': 'Bb', 'bpm': 96,
            'lines': [{
                'line': 1, 'section': 'verse', 'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                'rhythm': {'card': 'rt:00003'},
                'contour': {'card': 'ct:ref_037:L01', 'start_midi': 60},
                'cadence': {'card': 'cd:00001', 'override_last_midi': 60},
                'entry_rest_16': 4,
            }],
        }
        work_text, _ = P.compile_plan(plan, ROOT / 'bank')
        idx_plain = G.build_reference_index(ROOT / 'refs')
        idx_comp = G.build_reference_index(self.refs_dir)
        self.assertEqual(idx_comp, idx_plain)
        rep_plain = G.guard_text(work_text, refs_dir=ROOT / 'refs')
        rep_comp = G.guard_text(work_text, refs_dir=self.refs_dir)
        self.assertEqual(rep_comp, rep_plain)
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            work = Path(tmp) / 'guard_work.abc'
            work.write_text(work_text, encoding='utf-8')
            a = _run([sys.executable, str(ROOT / 'scripts' / 'copy_guard.py'),
                      '--work', str(work), '--refs', str(ROOT / 'refs'), '--compact'],
                     Path(tmp))
            b = _run([sys.executable, str(ROOT / 'scripts' / 'copy_guard.py'),
                      '--work', str(work), '--refs', str(self.refs_dir), '--compact'],
                     Path(tmp))
        self.assertEqual(a.returncode, b.returncode)
        self.assertEqual(json.loads(b.stdout), json.loads(a.stdout))

    def test_read_only_compressed_runtime_is_not_modified(self):
        before = _snapshot(self.root)
        self.assertTrue(self.thresholds)
        bank = R.Bank(self.bank_dir, thresholds_doc=self.thresholds, split='all')
        bank.ensure_instrument_cards()
        prior = DP.load_prior(self.refs_dir)
        self.assertEqual(prior['source_refs'], 177)
        idx = G.build_reference_index(self.refs_dir)
        self.assertTrue(idx)
        abclib.card_source_key({'ref': 'ref_001'}, self.refs_dir)
        self.assertEqual(_snapshot(self.root), before)


def _gzip_write_data(dst: Path, cards: list[dict]) -> None:
    data = ''.join(json.dumps(c, ensure_ascii=False) + '\n' for c in cards).encode('utf-8')
    dst.write_bytes(gzip.compress(data, compresslevel=9, mtime=0))


if __name__ == '__main__':
    unittest.main(verbosity=2)
