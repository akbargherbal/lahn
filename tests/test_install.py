#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for install.sh (same simple install method as the previous skill repo).

Covers: --list, --project (create/refuse/force), --global, exact allowlisted tree,
no dev files in the deployed skill, and running the installed retrieve.py + check.py
from a project folder outside the skill.

Run:
    python3 tests/test_install.py
    python3 -m pytest -q tests/test_install.py
"""
from __future__ import annotations

import fnmatch
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
INSTALL = BASE / 'install.sh'
SKILL_ID = 'lahn'
EXAMPLE = BASE / 'scores' / 'phase4b' / 'new' / 'nur_al_atma.abc'

FORBIDDEN = [
    'install.sh', 'tests', 'scores', 'data', 'track', 'db', 'analysis',
    'refs/intake_report.json', 'refs/excerpts.jsonl',
    'bank/phrases.jsonl', 'bank/motifs.jsonl', 'bank/contours.jsonl',
    'bank/rhythm_templates.jsonl', 'bank/cadences.jsonl', 'bank/bank_report.json',
    'bank/instrument_phrases.jsonl', 'bank/instrument_bank_report.json',
    'scripts/instrument_bank.py', 'scripts/test_instrument_bank.py',
    'scripts/test_retrieve.py', 'scripts/test_check.py', 'scripts/phase4b_compose.py',
    'scripts/phase4b_audio.py', 'scripts/phase4b_ab_score.py', 'scripts/test_phase4b.py',
    'scripts/intake.py', 'scripts/bank.py', 'scripts/stats.py', 'scripts/corrupt.py',
    'scripts/lines_pilot.py', 'scripts/test_lines_pilot.py',
    'scripts/test_yue2.py', 'scripts/test_plan_compile.py', 'scripts/test_verify_provenance.py',
    'scripts/test_plan_worksheet.py', 'scripts/test_plan_scaffold.py',
    'docs/data-tiers.md', 'docs/data-inventory.md',
    '.git', '__pycache__',
]

REPO_ONLY_MARKERS = ('المستودع فقط', 'غير مثبت', 'بناء فقط', 'للبناء فقط')
INSTALLED_PATH_RE = re.compile(
    r'(?<![A-Za-z0-9_./-])((?:scripts|docs|bank|refs)/[^\s`\'"()\[\]<>،؛]+)')


def installed_path_problems(dest: Path) -> list[str]:
    docs = [dest / 'SKILL.md', dest / 'bank' / 'README.md']
    docs += sorted((dest / 'docs').glob('*.md'))
    problems: list[str] = []
    all_paths = [str(p.relative_to(dest)).replace(os.sep, '/')
                 for p in dest.rglob('*')]
    for doc in docs:
        active_repo_only = False
        for lineno, line in enumerate(doc.read_text(encoding='utf-8').splitlines(), 1):
            if line.lstrip().startswith('#'):
                active_repo_only = any(m in line for m in REPO_ONLY_MARKERS)
            marked = active_repo_only or any(m in line for m in REPO_ONLY_MARKERS)
            for match in INSTALLED_PATH_RE.finditer(line):
                raw = match.group(1).rstrip('.,;:')
                rel = raw.rstrip('/')
                if not rel:
                    continue
                if '*' in rel:
                    exists = any(fnmatch.fnmatch(p, rel) for p in all_paths)
                else:
                    exists = (dest / rel).exists()
                if not exists and not marked:
                    problems.append(f'{doc.relative_to(dest)}:{lineno}: {raw}')
    return problems


def run_install(*args: str, env: dict | None = None):
    cmd = [str(INSTALL), *args] if os.access(INSTALL, os.X_OK) else ['bash', str(INSTALL), *args]
    return subprocess.run(cmd, cwd=str(BASE), capture_output=True, text=True,
                          encoding='utf-8', env=env, timeout=300)


def listed_files() -> list[str]:
    p = run_install('--list')
    assert p.returncode == 0, p.stderr
    return [line.strip() for line in p.stdout.splitlines() if line.strip()]


def expanded_allowlist(listed: list[str]) -> list[str]:
    out = []
    for rel in listed:
        if '*' in rel:
            hits = sorted(glob.glob(str(BASE / rel)))
            assert hits, f'no matches for {rel}'
            out.extend(str(Path(h).relative_to(BASE)).replace(os.sep, '/') for h in hits)
        else:
            out.append(rel)
    return sorted(out)


def deployed_tree(dest: Path) -> list[str]:
    out = []
    for root, dirs, files in os.walk(dest):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for name in files:
            out.append(str(Path(root, name).relative_to(dest)).replace(os.sep, '/'))
    return sorted(out)


def assert_deployed(test: unittest.TestCase, dest: Path, listed: list[str]):
    expanded = expanded_allowlist(listed)
    test.assertEqual(deployed_tree(dest), expanded)
    for rel in expanded:
        test.assertTrue((dest / rel).is_file(), rel)
        test.assertEqual((dest / rel).read_bytes(), (BASE / rel).read_bytes(), rel)
    for rel in FORBIDDEN:
        test.assertFalse((dest / rel).exists(), rel)
    test.assertFalse(any('__pycache__' in p for p in deployed_tree(dest)))
    test.assertEqual(len(list((dest / 'refs').glob('ref_*.abc'))), 177)
    test.assertEqual(len(list((dest / 'refs').glob('ref_*.json'))), 177)
    test.assertEqual(sorted(p.name for p in (dest / 'bank').iterdir() if p.is_file()),
                     ['README.md', 'blueprints.jsonl', 'cards.jsonl', 'cards_c.jsonl',
                      'instrument_cards.jsonl'])
    front = (dest / 'SKILL.md').read_text(encoding='utf-8').split('---', 2)[1]
    test.assertTrue(any(line.strip() == 'name: ' + SKILL_ID for line in front.splitlines()))


class InstallTests(unittest.TestCase):
    def test_list_names_allowlist_and_copies_nothing(self):
        listed = listed_files()
        for rel in ('SKILL.md', 'scripts/retrieve.py', 'scripts/check.py',
                    'scripts/abclib.py', 'scripts/yue2_abc.py', 'scripts/yue2_check.py',
                    'scripts/yue2_export.py', 'scripts/line_helper.py',
                    'scripts/plan_scaffold.py', 'scripts/duration_prior.py',
                    'scripts/plan_worksheet.py', 'scripts/plan_assemble.py',
                    'scripts/plan_compile.py', 'scripts/verify_provenance.py',
                    'scripts/tool_trace.py', 'scripts/review.py',
                    'scripts/YUE2_ABC_LICENSE.txt',
                    'thresholds.json', 'bank/cards.jsonl', 'bank/cards_c.jsonl',
                    'bank/blueprints.jsonl', 'bank/instrument_cards.jsonl',
                    'refs/ref_*.abc', 'refs/ref_*.json',
                    'docs/المكتبي-والاسترجاع.md', 'docs/منهج-التكييف-والبنك.md',
                    'docs/خطة-تصدير-YuE2-والتحقق.md', 'docs/مثال-كامل.md',
                    'docs/skill-philosophy.md', 'docs/الفاحص-والعتبات.md'):
            self.assertIn(rel, listed)
        for rel in ('scripts/phase4b_compose.py', 'tests/test_install.py',
                    'scores/phase4b/new/nur_al_atma.abc', 'bank/phrases.jsonl',
                    'bank/instrument_phrases.jsonl', 'bank/instrument_bank_report.json',
                    'scripts/instrument_bank.py', 'scripts/test_instrument_bank.py',
                    'refs/excerpts.jsonl', 'scripts/bank.py', 'scripts/intake.py',
                    'scripts/lines_pilot.py'):
            self.assertNotIn(rel, listed)
        self.assertFalse((BASE / '.opencode' / 'skills' / SKILL_ID).exists())

    def test_project_install_uses_lahn_id_and_exact_allowlist(self):
        listed = listed_files()
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            p = run_install('--project', str(project))
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = project / '.opencode' / 'skills' / SKILL_ID
            self.assertTrue(dest.is_dir())
            assert_deployed(self, dest, listed)
            self.assertIn('Installed lahn', p.stdout)
            self.assertIn('destination: ' + str(dest), p.stdout)
            self.assertIn('skill ID: lahn', p.stdout)
            self.assertIn(f'files: {len(expanded_allowlist(listed))}', p.stdout)
            # only the skill folder is created in the project (no AGENTS.md, no agents)
            self.assertEqual(sorted(p.name for p in project.iterdir()), ['.opencode'])
            self.assertEqual(sorted(p.name for p in (project / '.opencode').iterdir()), ['skills'])
            self.assertEqual(sorted(p.name for p in (project / '.opencode' / 'skills').iterdir()), ['lahn'])

    def test_missing_project_is_created_even_with_spaces_and_ampersand(self):
        listed = listed_files()
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / 'nested' / 'song & style'
            p = run_install('--project', str(project))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertTrue(project.is_dir())
            self.assertIn('Created', p.stdout)
            assert_deployed(self, project / '.opencode' / 'skills' / SKILL_ID, listed)

    def test_project_path_that_is_a_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'file'
            path.write_text('not a folder\n', encoding='utf-8')
            p = run_install('--project', str(path))
            self.assertNotEqual(p.returncode, 0)
            self.assertIn('project is not a directory', p.stderr)

    def test_source_checkout_is_refused_and_unchanged(self):
        before = sorted(str(p.relative_to(BASE)) for p in BASE.iterdir())
        dest = BASE / '.opencode' / 'skills' / SKILL_ID
        existed = dest.exists()
        p = run_install('--project', str(BASE))
        self.assertNotEqual(p.returncode, 0)
        self.assertIn('source checkout', p.stderr)
        self.assertEqual(dest.exists(), existed)
        self.assertEqual(sorted(str(p.relative_to(BASE)) for p in BASE.iterdir()), before)

    def test_existing_destination_needs_force_and_other_skills_survive(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            other = project / '.opencode' / 'skills' / 'other'
            other.mkdir(parents=True)
            (other / 'SKILL.md').write_text('other skill\n', encoding='utf-8')
            self.assertEqual(run_install('--project', str(project)).returncode, 0)
            dest = project / '.opencode' / 'skills' / SKILL_ID
            (dest / 'old-junk.txt').write_text('must disappear on force\n', encoding='utf-8')
            second = run_install('--project', str(project))
            self.assertNotEqual(second.returncode, 0)
            self.assertIn('--force', second.stderr)
            forced = run_install('--project', str(project), '--force')
            self.assertEqual(forced.returncode, 0, forced.stderr)
            self.assertFalse((dest / 'old-junk.txt').exists())
            self.assertTrue((other / 'SKILL.md').is_file())

    def test_global_uses_home_config_folder(self):
        listed = listed_files()
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, HOME=home)
            p = run_install('--global', env=env)
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = Path(home) / '.config' / 'opencode' / 'skills' / SKILL_ID
            self.assertTrue(dest.is_dir())
            assert_deployed(self, dest, listed)
            self.assertFalse((Path(home) / '.opencode').exists())
            self.assertFalse((Path(home) / 'AGENTS.md').exists())
            self.assertIn('destination: ' + str(dest), p.stdout)

    def test_argument_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run_install().returncode, 2)
            self.assertEqual(run_install('--project', tmp, '--global').returncode, 2)
            self.assertEqual(run_install('--bogus').returncode, 2)
            self.assertEqual(run_install('--project').returncode, 2)
            p = run_install('--help')
            self.assertEqual(p.returncode, 0)
            self.assertIn('bash install.sh --project DIR [--force]', p.stdout)

    def test_fresh_install_smoke_paths_bank_boundary_and_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            p = run_install('--project', str(project))
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = project / '.opencode' / 'skills' / SKILL_ID
            self.assertTrue((dest / 'scripts' / 'review.py').is_file())
            self.assertTrue((dest / 'docs' / 'الفاحص-والعتبات.md').is_file())
            for rel in ('bank/phrases.jsonl', 'bank/instrument_phrases.jsonl',
                        'bank/instrument_bank_report.json', 'refs/excerpts.jsonl',
                        'scripts/bank.py', 'scripts/intake.py', 'scripts/instrument_bank.py'):
                self.assertFalse((dest / rel).exists(), rel)

            self.assertEqual(installed_path_problems(dest), [])

            bank_readme = (dest / 'bank' / 'README.md').read_text(encoding='utf-8')
            self.assertIn('### ملفات التشغيل المثبتة', bank_readme)
            self.assertIn('### ملفات المستودع فقط (غير مثبتة في نسخة المهارة)', bank_readme)
            runtime_table = bank_readme.split('### ملفات التشغيل المثبتة', 1)[1]
            runtime_table = runtime_table.split('### ملفات المستودع فقط', 1)[0]
            self.assertIn('cards.jsonl', runtime_table)
            self.assertIn('cards_c.jsonl', runtime_table)
            self.assertIn('instrument_cards.jsonl', runtime_table)
            self.assertNotIn('phrases.jsonl', runtime_table)
            self.assertNotIn('instrument_phrases.jsonl', runtime_table)
            self.assertNotIn('excerpts.jsonl', runtime_table)
            repo_only = bank_readme.split('### ملفات المستودع فقط', 1)[1]
            self.assertIn('phrases.jsonl', repo_only)
            self.assertIn('instrument_phrases.jsonl', repo_only)
            self.assertIn('instrument_bank_report.json', repo_only)

            work = project / 'work'
            work.mkdir()
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
            sp = subprocess.run([sys.executable, str(dest / 'scripts' / 'review.py'),
                                 '--schema', '--compact'],
                                cwd=str(work), capture_output=True, text=True,
                                encoding='utf-8', timeout=120, env=env)
            self.assertEqual(sp.returncode, 0, sp.stderr)
            schema = json.loads(sp.stdout)
            self.assertEqual(schema.get('tool'), 'scripts/review.py')
            self.assertIn('cadence_context', schema.get('output_top_keys') or [])

            plan_doc = {
                'title': 'installed review smoke', 'meter': '4/4', 'key': 'Bb', 'bpm': 96,
                'lines': [{
                    'line': 1, 'section': 'verse',
                    'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                    'rhythm': {'card': 'rt:00003'},
                    'contour': {'card': 'ct:ref_037:L01', 'start_midi': 60},
                    'entry_rest_16': 4,
                }],
            }
            plan_path = work / 'plan.json'
            plan_path.write_text(json.dumps(plan_doc, ensure_ascii=False), encoding='utf-8')
            plan_work = work / 'plan_work.abc'
            pp = subprocess.run([sys.executable, str(dest / 'scripts' / 'plan_compile.py'),
                                 '--plan', str(plan_path), '--out', str(plan_work)],
                                cwd=str(work), capture_output=True, text=True,
                                encoding='utf-8', timeout=180, env=env)
            self.assertEqual(pp.returncode, 0, pp.stderr)
            rp = subprocess.run([sys.executable, str(dest / 'scripts' / 'review.py'),
                                 '--work', str(plan_work), '--plan', str(plan_path),
                                 '--compact'],
                                cwd=str(work), capture_output=True, text=True,
                                encoding='utf-8', timeout=180, env=env)
            self.assertEqual(rp.returncode, 0, rp.stderr)
            rep = json.loads(rp.stdout)
            self.assertEqual(rep.get('cadence_context', {}).get('status'), 'checked')
            self.assertFalse(rep['cadence_context'].get('has_cadence_choice'))
            self.assertTrue(rep.get('copy_guard', {}).get('ok'))
            self.assertEqual(
                rep['work_report']['comparison']['final_cadence']['key'], 'Bb')

    def test_deployed_skill_runs_retrieve_and_check_from_another_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            p = run_install('--project', str(project))
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = project / '.opencode' / 'skills' / SKILL_ID
            work = project / 'work'
            work.mkdir()
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
            # retrieve from outside the skill folder
            need = {'type': 'line', 'role': 'peak', 'energy': 0.85, 'n_syllables': 14,
                    'bar_notes': 7, 'meter': '4/4', 'top': 4}
            rp = subprocess.run([sys.executable, str(dest / 'scripts' / 'retrieve.py'),
                                 '--need', json.dumps(need), '--compact'],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=180, env=env)
            self.assertEqual(rp.returncode, 0, rp.stderr)
            r = json.loads(rp.stdout)
            self.assertEqual(r.get('status'), 'ok')
            self.assertEqual(r.get('n_candidates'), 4)
            self.assertEqual([g['unit_type'] for g in r['groups']], ['rhythm_template', 'contour'])
            # check a known-good example with the installed bank/refs/thresholds
            cp = subprocess.run([sys.executable, str(dest / 'scripts' / 'check.py'),
                                 str(EXAMPLE), '--maqam', 'nahawand', '--compact'],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=180, env=env)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            c = json.loads(cp.stdout)
            self.assertEqual(c.get('status'), 'accepted')
            self.assertLessEqual(c.get('n_warnings'), 1)
            self.assertNotIn('authenticity', c)
            self.assertEqual((c.get('maqam_note') or {}).get('n_outside'), 0)
            # export to native YuE2 and validate with the installed tools
            native_out = work / 'native.abc'
            side_out = work / 'native.sidecar.json'
            ep = subprocess.run([sys.executable, str(dest / 'scripts' / 'yue2_export.py'),
                                 str(EXAMPLE), '-o', str(native_out), '--sidecar', str(side_out)],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=180, env=env)
            self.assertEqual(ep.returncode, 0, ep.stderr)
            self.assertTrue(native_out.is_file() and side_out.is_file())
            side = json.loads(side_out.read_text(encoding='utf-8'))
            self.assertEqual(len(side.get('lyrics') or []), 8)
            # optional instrument retrieval and worksheet section run from installed copy
            inst_need = {'type': 'instrument', 'role': 'intro', 'tiers': 'A', 'top': 3}
            ip = subprocess.run([sys.executable, str(dest / 'scripts' / 'retrieve.py'),
                                 '--need', json.dumps(inst_need), '--brief', '--compact'],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=180, env=env)
            self.assertEqual(ip.returncode, 0, ip.stderr)
            ij = json.loads(ip.stdout)
            self.assertEqual(ij.get('status'), 'ok')
            self.assertEqual(ij['groups'][0].get('unit_type'), 'instrument_phrase')
            self.assertEqual(len(ij['groups'][0].get('candidates') or []), 3)
            self.assertTrue(all(c['type'] == 'instrument_phrase'
                                for c in ij['groups'][0]['candidates']))
            inst_ws_input = work / 'inst_ws_input.json'
            inst_ws_input.write_text(json.dumps({
                'meter': '4/4', 'key': 'Bb', 'bpm': 96,
                'lines': [{'line': 1, 'section': 'verse', 'role': 'verse',
                           'energy': 0.55, 'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا'}],
            }, ensure_ascii=False), encoding='utf-8')
            ws_inst_out = work / 'worksheet_instrument.json'
            wip = subprocess.run([sys.executable, str(dest / 'scripts' / 'plan_worksheet.py'),
                                  '--input', str(inst_ws_input), '--out', str(ws_inst_out),
                                  '--allow-missing-briefs', '--instrument', 'intro',
                                  '--compact'],
                                 cwd=str(work), capture_output=True, text=True,
                                 encoding='utf-8', timeout=180, env=env)
            self.assertEqual(wip.returncode, 0, wip.stderr or wip.stdout)
            wj = json.loads(ws_inst_out.read_text(encoding='utf-8'))
            self.assertIn('instrument', wj)
            self.assertEqual(wj['instrument']['roles'], ['intro'])
            self.assertGreater(wj['instrument']['n_candidates'], 0)
            # line helper runs from the installed copy too
            hp = subprocess.run([sys.executable, str(dest / 'scripts' / 'line_helper.py'),
                                 'syllabify', '--text', 'وَ مُحَلِّلُ', '--json'],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=120, env=env)
            self.assertEqual(hp.returncode, 0, hp.stderr)
            self.assertTrue(json.loads(hp.stdout).get('lines'))
            # plan compiler + provenance verifier run from the installed copy
            plan_doc = {
                'title': 'installed', 'meter': '4/4', 'key': 'Bb', 'bpm': 96,
                'lines': [{
                    'line': 1, 'section': 'verse',
                    'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                    'rhythm': {'card': 'rt:00003'},
                    'contour': {'card': 'ct:ref_037:L01', 'start_midi': 60},
                    'entry_rest_16': 4,
                }],
            }
            plan_path = work / 'plan.json'
            plan_path.write_text(json.dumps(plan_doc, ensure_ascii=False), encoding='utf-8')
            plan_work = work / 'plan_work.abc'
            plan_manifest = work / 'manifest.json'
            pp = subprocess.run([sys.executable, str(dest / 'scripts' / 'plan_compile.py'),
                                 '--plan', str(plan_path), '--out', str(plan_work),
                                 '--manifest', str(plan_manifest)],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=180, env=env)
            self.assertEqual(pp.returncode, 0, pp.stderr)
            self.assertTrue(plan_work.is_file() and plan_manifest.is_file())
            vp = subprocess.run([sys.executable, str(dest / 'scripts' / 'verify_provenance.py'),
                                 '--work', str(plan_work), '--plan', str(plan_path), '--compact'],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=180, env=env)
            self.assertEqual(vp.returncode, 0, vp.stderr)
            self.assertTrue(json.loads(vp.stdout).get('pass'))
            # scaffold + worksheet run from the installed copy too
            poem = work / 'poem.txt'
            poem.write_text(
                'style prompt, Maqam Ajam\nLyrics:\n---\n'
                '[Verse 1 | vocals]\nيَا أَيُّهَا الْمُغْتَابُنَا\n'
                'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا...\n', encoding='utf-8')
            scaffold_out = work / 'scaffold.json'
            sp = subprocess.run([sys.executable, str(dest / 'scripts' / 'plan_scaffold.py'),
                                 '--source', str(poem), '--meter', '4/4', '--key', 'Bb',
                                 '--bpm', '96', '--out', str(scaffold_out), '--compact'],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=120, env=env)
            self.assertEqual(sp.returncode, 0, sp.stderr or sp.stdout)
            scaffold = json.loads(sp.stdout)
            self.assertEqual(len(scaffold.get('lines') or []), 2)
            self.assertEqual(scaffold['lines'][0]['section'], 'verse')
            self.assertEqual(scaffold_out.read_text(encoding='utf-8').strip(), sp.stdout.strip())
            bp_brief = work / 'blueprint_brief.json'
            bp_brief.write_text(json.dumps({
                'status': 'ok',
                'groups': [{'unit_type': 'blueprint', 'candidates': [{'id': 'bp:ref_110', 'type': 'blueprint'}]}],
            }), encoding='utf-8')
            motif_brief = work / 'motif_brief.json'
            motif_brief.write_text(json.dumps({
                'status': 'ok',
                'groups': [{'unit_type': 'motif', 'candidates': [{'id': 'mt:01007', 'type': 'motif'}]}],
            }), encoding='utf-8')
            ws_input = work / 'ws_input.json'
            ws_input.write_text(json.dumps({
                'meter': '4/4', 'key': 'Bb', 'bpm': 96,
                'lines': [{'line': 1, 'section': 'verse', 'role': 'verse',
                           'energy': 0.55, 'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا'}],
            }, ensure_ascii=False), encoding='utf-8')
            ws_out = work / 'worksheet.json'
            wp = subprocess.run([sys.executable, str(dest / 'scripts' / 'plan_worksheet.py'),
                                 '--input', str(ws_input), '--out', str(ws_out),
                                 '--blueprint-brief', str(bp_brief),
                                 '--motif-brief', str(motif_brief),
                                 '--compact', '--brief'],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=180, env=env)
            self.assertEqual(wp.returncode, 0, wp.stderr or wp.stdout)
            ws = json.loads(wp.stdout)
            self.assertEqual(ws.get('status'), 'ok')
            self.assertEqual(len(ws.get('lines') or []), 1)
            self.assertTrue((ws['lines'][0].get('rhythm') or []))
            self.assertTrue((ws['lines'][0].get('contour') or []))
            self.assertTrue((ws['lines'][0].get('cadence') or []))
            self.assertTrue(ws_out.is_file())
            yp = subprocess.run([sys.executable, str(dest / 'scripts' / 'yue2_check.py'),
                                 str(native_out), '--compact'],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=180, env=env)
            self.assertEqual(yp.returncode, 0, yp.stderr)
            self.assertTrue(json.loads(yp.stdout).get('ok'))
            np = subprocess.run([sys.executable, str(dest / 'scripts' / 'check.py'),
                                 str(native_out), '--maqam', 'nahawand', '--compact'],
                                cwd=str(work), capture_output=True, text=True, encoding='utf-8',
                                timeout=180, env=env)
            self.assertEqual(np.returncode, 0, np.stderr)
            nr = json.loads(np.stdout)
            self.assertEqual(nr.get('dialect'), 'yue2-native')
            self.assertEqual(nr.get('status'), 'accepted')


if __name__ == '__main__':
    unittest.main(verbosity=2)
