#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""package_claude.py — build the compressed claude.ai skill ZIP from a staged runtime tree.

The staging directory is produced by install.sh from the same runtime allowlist as
the OpenCode installs.  This helper is repository-only and is not installed into
the skill.

Layout of the output ZIP (SKILL.md at the root):
  bank/cards.jsonl.gz, bank/cards_c.jsonl.gz, bank/instrument_cards.jsonl.gz
  bank/blueprints.jsonl
  refs.jsonl.gz (one JSON line {name, text} per runtime ref_*.abc/ref_*.json)
  the rest of the runtime files unchanged

The refs are stored as a gzip JSONL data file, not a nested ZIP, because the
claude.ai uploader rejects ZIP archives that contain another .zip file.

Usage:
  python3 tools/package_claude.py --stage DIR --out lahn.zip [--force]
"""
from __future__ import annotations

import argparse
import fnmatch
import gzip
import json
import os
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

MAX_FILES = 200
MAX_UNCOMPRESSED_BYTES = 30_000_000
GZIP_BANK_FILES = ('cards.jsonl', 'cards_c.jsonl', 'instrument_cards.jsonl')
FIXED_ZIP_TIME = (2020, 1, 1, 0, 0, 0)
FORBIDDEN_PARTS = ('__pycache__',)
FORBIDDEN_SUFFIXES = ('.pyc', '.pyo')
FORBIDDEN_EXACT = {
    'install.sh', 'docs/skill-philosophy.md', 'bank/README.md', 'refs/README.md',
    'refs/excerpts.jsonl', 'refs/intake_report.json', 'bank/phrases.jsonl',
    'bank/motifs.jsonl', 'bank/contours.jsonl', 'bank/rhythm_templates.jsonl',
    'bank/cadences.jsonl', 'bank/bank_report.json',
    'bank/instrument_phrases.jsonl', 'bank/instrument_bank_report.json',
}


class PackageError(Exception):
    """The staged tree or generated package is not acceptable."""


def _zip_write(zf: zipfile.ZipFile, arcname: str, data: bytes) -> None:
    info = zipfile.ZipInfo(arcname, date_time=FIXED_ZIP_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    zf.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def _gzip_file(src: Path, dst: Path) -> None:
    with src.open('rb') as fin, dst.open('wb') as raw:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw,
                           compresslevel=9, mtime=0) as gz:
            shutil.copyfileobj(fin, gz)
    src.unlink()


def _make_refs_bundle(refs_dir: Path, out_path: Path) -> list[str]:
    if not refs_dir.is_dir():
        raise PackageError(f'staging refs directory is missing: {refs_dir}')
    files = sorted((p for p in refs_dir.iterdir()
                    if p.is_file() and p.name.startswith('ref_')
                    and p.suffix in ('.abc', '.json')),
                   key=lambda p: p.name)
    if not files:
        raise PackageError(f'staging refs directory has no runtime ref files: {refs_dir}')
    names = [p.name for p in files]
    for name in names:
        if '/' in name or not fnmatch.fnmatch(name, 'ref_*'):
            raise PackageError(f'non-runtime ref entry: {name}')
    with out_path.open('wb') as raw:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw,
                           compresslevel=9, mtime=0) as gz:
            for p in files:
                text = p.read_text(encoding='utf-8')
                line = json.dumps({'name': p.name, 'text': text},
                                  ensure_ascii=False) + '\n'
                gz.write(line.encode('utf-8'))
    return names


def _compress_bank(stage: Path) -> None:
    bank = stage / 'bank'
    if not bank.is_dir():
        raise PackageError(f'staging bank directory is missing: {bank}')
    for name in GZIP_BANK_FILES:
        src = bank / name
        if not src.is_file():
            raise PackageError(f'staging bank file is missing: {name}')
        _gzip_file(src, bank / (name + '.gz'))


def _validate_and_collect(stage: Path) -> tuple[list[tuple[str, bytes]], list[str]]:
    refs_bundle = stage / 'refs.jsonl.gz'
    if not refs_bundle.is_file():
        raise PackageError('refs.jsonl.gz was not created')
    refs_dir = stage / 'refs'
    if refs_dir.exists():
        raise PackageError('plain refs/ directory must not remain in the package')
    for name in GZIP_BANK_FILES:
        if (stage / 'bank' / name).exists():
            raise PackageError(f'plain bank file must not remain in the package: {name}')

    entries: list[tuple[str, bytes]] = []
    for path in sorted(stage.rglob('*'), key=lambda p: p.relative_to(stage).as_posix()):
        if not path.is_file():
            continue
        rel = path.relative_to(stage).as_posix()
        parts = rel.split('/')
        if rel.lower().endswith('.zip'):
            raise PackageError(f'nested zip file is not allowed in the package: {rel}')
        if any(part in FORBIDDEN_PARTS for part in parts):
            raise PackageError(f'forbidden path in package: {rel}')
        if rel.endswith(FORBIDDEN_SUFFIXES):
            raise PackageError(f'forbidden compiled file in package: {rel}')
        if rel in FORBIDDEN_EXACT or rel.startswith(('tests/', 'scores/', 'reports/',
                                                     'studies/', 'tools/', '.git/')):
            raise PackageError(f'repository-only path in package: {rel}')
        if rel.startswith('refs/'):
            raise PackageError(f'plain refs path in package: {rel}')
        entries.append((rel, path.read_bytes()))

    names = [rel for rel, _ in entries]
    for required in ('SKILL.md', 'refs.jsonl.gz', 'bank/blueprints.jsonl',
                     'bank/cards.jsonl.gz', 'bank/cards_c.jsonl.gz',
                     'bank/instrument_cards.jsonl.gz'):
        if required not in names:
            raise PackageError(f'required package entry is missing: {required}')
    if names.count('SKILL.md') != 1:
        raise PackageError('SKILL.md must appear once at the package root')
    if len(entries) > MAX_FILES:
        raise PackageError(f'package has {len(entries)} files; claude.ai limit is {MAX_FILES}')
    total = sum(len(data) for _, data in entries)
    if total > MAX_UNCOMPRESSED_BYTES:
        raise PackageError(
            f'package has {total} uncompressed entry bytes; '
            f'claude.ai limit is {MAX_UNCOMPRESSED_BYTES}')

    refs: list[str] = []
    try:
        with gzip.open(refs_bundle, 'rt', encoding='utf-8') as fh:
            for line in fh:
                if not line.strip():
                    continue
                obj = json.loads(line)
                if not isinstance(obj, dict):
                    raise ValueError('refs bundle line is not an object')
                name = obj.get('name')
                text = obj.get('text')
                if not isinstance(name, str) or not isinstance(text, str):
                    raise ValueError('refs bundle line has invalid name/text')
                if '/' in name or not fnmatch.fnmatch(name, 'ref_*'):
                    raise PackageError(f'non-runtime entry in refs.jsonl.gz: {name}')
                if not (name.endswith('.abc') or name.endswith('.json')):
                    raise PackageError(f'unexpected entry in refs.jsonl.gz: {name}')
                refs.append(name)
    except (OSError, ValueError, EOFError) as exc:
        raise PackageError(f'refs.jsonl.gz is not valid: {exc}') from exc
    if refs != sorted(refs):
        raise PackageError('refs.jsonl.gz entries are not sorted')
    if len(refs) != len(set(refs)):
        raise PackageError('duplicate entry in refs.jsonl.gz')
    return entries, refs


def build_package(stage: Path, out: Path, force: bool = False) -> dict:
    stage = Path(stage)
    out = Path(out)
    if not stage.is_dir():
        raise PackageError(f'staging directory is missing: {stage}')
    if out.exists() and not force:
        raise PackageError(f'output exists: {out} (pass --force to replace)')
    out.parent.mkdir(parents=True, exist_ok=True)

    _compress_bank(stage)
    refs = _make_refs_bundle(stage / 'refs', stage / 'refs.jsonl.gz')
    shutil.rmtree(stage / 'refs')
    entries, refs = _validate_and_collect(stage)

    fd, tmp_name = tempfile.mkstemp(prefix='.lahn-claude-', suffix='.zip',
                                    dir=str(out.parent))
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp_name, 'w', compression=zipfile.ZIP_DEFLATED,
                             compresslevel=9) as zf:
            for rel, data in entries:
                _zip_write(zf, rel, data)
        with zipfile.ZipFile(tmp_name, 'r') as zf:
            info = zf.infolist()
            if len(info) != len(entries):
                raise PackageError('outer ZIP entry count changed while writing')
            if sum(i.file_size for i in info) > MAX_UNCOMPRESSED_BYTES:
                raise PackageError('outer ZIP exceeds the uncompressed byte limit')
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, out)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise

    return {
        'destination': str(out),
        'files': len(entries),
        'uncompressed_bytes': sum(len(data) for _, data in entries),
        'archive_bytes': out.stat().st_size,
        'refs': len(refs),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Build the compressed claude.ai skill ZIP.')
    ap.add_argument('--stage', required=True, help='staged runtime directory')
    ap.add_argument('--out', required=True, help='output ZIP path')
    ap.add_argument('--force', action='store_true', help='replace an existing output')
    args = ap.parse_args(argv)
    try:
        result = build_package(Path(args.stage), Path(args.out), force=args.force)
    except (PackageError, OSError) as exc:
        print(f'package_claude.py: {exc}', file=sys.stderr)
        return 1
    print('Packaged lahn for claude.ai')
    print(f"  destination: {result['destination']}")
    print(f"  files: {result['files']}")
    print(f"  refs: {result['refs']}")
    print(f"  uncompressed bytes: {result['uncompressed_bytes']}")
    print(f"  archive bytes: {result['archive_bytes']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
