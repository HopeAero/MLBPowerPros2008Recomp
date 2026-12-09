# SPDX-License-Identifier: GPL-3.0-or-later
"""Index repository Markdown in an existing private decompdecomp project.

Run with its pinned Python environment. Preview by default; --apply copies
references and adds searchable notes through the running application's API.
No function status, source, compiler settings or worker allocation is changed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3

from wiicompiled_native_coverage import HOOK

POLICY = '''Research context: before working on a function, read its PRIOR-WORK notes and search_notes for its address, candidate name and subsystem. Read references/research/INDEX.md for ALL repository Markdown, and references/prior-work/INDEX.md for curated findings, SDK symbols and existing native hooks. Read the relevant source sections before retrying known work. References are snapshots: compare the recorded hash with the original before relying on changing findings. Historical notes may be superseded by the current source. Consult existing matched functions and saved attempts too. Host natives and inferred SDK names are semantic evidence, not original Wii source or proof of a byte match; only compile_and_diff proves a function match. Do not infer REL offsets from runtime addresses. Matching decompilation, translated coverage, native bindings and measured behavior/performance are separate results. Preserve originals and generated code; all private evidence stays under local/.'''


def sections(text):
    """Yield Markdown heading locations, ignoring headings inside code fences."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None and re.match(r"^#{1,6}\s+", line):
            yield number, line.lstrip('#').strip()


def research(root):
    """Keep relative paths, including ES/EN duplicate basenames."""
    for source in sorted([*root.glob('*.md'), *(root / 'docs').rglob('*.md')]):
        if source.is_symlink():
            raise ValueError(f'Research must be a regular repository file: {source}')
        raw = source.read_bytes()
        text = raw.decode('utf-8-sig')
        yield source, source.relative_to(root).as_posix(), text, hashlib.sha256(raw).hexdigest()


def natives(root):
    """Keep separate host trees: a source registration does not prove an active hook."""
    for tree in ['wiicompiled-mlb', 'wiicompiled-pcsw', 'wiicompiled-pcopt']:
        folder = root / 'local' / tree / 'src/runtime/src/hle/mlb'
        for source in sorted(folder.glob('*.cpp')):
            raw = source.read_bytes()
            yield source, f'native/{tree}/{source.name}', raw.decode('utf-8-sig'), hashlib.sha256(raw).hexdigest()


def pending_notes(notes, existing):
    # decompdecomp strips text before storing it.
    return [note for note in dict.fromkeys(note.strip() for note in notes) if note not in existing]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    root = args.root.resolve()
    home = root / 'local/decomp'
    database = home / '.decomp/decomp.db'
    with sqlite3.connect(database.resolve().as_uri() + '?mode=ro', uri=True) as db:
        db.row_factory = sqlite3.Row
        project = db.execute("SELECT * FROM projects WHERE slug='rl8e54'").fetchone()
        if project is None:
            raise ValueError('Import RL8E54 into decompdecomp first.')
        old_notes = {r[0] for r in db.execute(
            'SELECT text FROM notes WHERE project_id=? AND function_id IS NULL', (project['id'],))}
        config = json.loads(project['config'])
    destination = Path(project['root']) / 'references/research'
    documents = list(research(root))
    native_sources = list(natives(root))
    index = ['# Repository research', '',
             'Read the relevant sections before re-deriving behavior. These are reference snapshots.',
             'Paths below are relative to references/research/. Hashes identify the copied version.',
             'Historical notes can be superseded; consult the current original when sources change.',
             'Curated symbols/native hooks: references/prior-work/INDEX.md.', '',
             f'Original repository: {root}', '']
    notes = []
    for source, relative, text, digest in documents:
        index.extend([f'## {relative}', f'SHA-256: {digest}', ''])
        headings = list(sections(text)) or [(1, source.stem)]
        lines = text.splitlines()
        for i, (line, title) in enumerate(headings):
            index.append(f'- {relative}:{line}: {title}')
            end = headings[i + 1][0] - 1 if i + 1 < len(headings) else len(lines)
            body = '\n'.join(lines[line:end])
            # Addresses aid search, not association: a reference may name data or a REL address.
            addresses = list(dict.fromkeys(re.findall(r'0x[0-9a-fA-F]{8}\b', body)))
            notes.append(f'PRIOR-WORK MD: {title[:200]}\n'
                         f'Source: references/research/{relative}:{line}\n'
                         f'SHA-256: {digest}\n'
                         f'Address mentions (not verified entrypoints): {" ".join(addresses[:40])}\n'
                         f'Excerpt (read source for full evidence and limits):\n{body[:850]}')
        index.append('')
    index.extend(['## Native host implementations', '',
                  'These are our host replacements, not original Wii source or proof of a match.',
                  'Trees can differ. Inspect the hook body, patch chain and validation before reuse.',
                  'Addresses below are registration literals; SDK remapping may change the target.', ''])
    for _, relative, text, digest in native_sources:
        index.append(f'- {relative} (SHA-256: {digest})')
        for match in HOOK.finditer(text):
            address = match[1] or match[2]
            line = text[:match.start()].count('\n') + 1
            notes.append(f'PRIOR-WORK host source: {match[3]} registration 0x{address.upper()}\n'
                         f'Source: references/research/{relative}:{line}\nSHA-256: {digest}\n'
                         'Host replacement reference only. Confirm the target address, active binding, '
                         'behavior and validation; source registration alone proves none of these. '
                         'Do not copy the host ABI into matching Wii code.')
    fresh = pending_notes(notes, old_notes)
    instructions = config.get('instructions', '')
    if POLICY not in instructions:
        instructions = (instructions + '\n\n' + POLICY).strip()
    if len(instructions) > 4000:
        raise ValueError('Instructions exceed the app limit; refusing to truncate existing policy.')
    assert all(len(note) <= 2000 for note in notes)
    report = {'documents': len(documents), 'native_sources': len(native_sources),
              'notes': len(notes), 'new_notes': len(fresh),
              'manifest': {relative: digest for _, relative, _, digest in documents + native_sources}}
    print(json.dumps({k: v for k, v in report.items() if k != 'manifest'}), flush=True)
    if not args.apply:
        return
    from decompnet.app.cli import _call
    info = json.loads((home / '.decomp/server.json').read_text(encoding='utf-8'))
    _call(info, '/api/project?slug=rl8e54', timeout=30)
    for source, relative, _, _ in documents + native_sources:
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    (destination / 'INDEX.md').write_text('\n'.join(index) + '\n', encoding='utf-8')
    # SQLite backup API includes WAL contents without modifying the live database.
    backup = home / 'logs/before-research-context.db'
    backup.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database.resolve().as_uri() + '?mode=ro', uri=True) as src:
        with sqlite3.connect(backup) as dst:
            src.backup(dst)
    for i, note in enumerate(fresh, 1):
        _call(info, '/api/note', {'slug': 'rl8e54', 'function': '', 'text': note}, timeout=30)
        if i % 100 == 0:
            print(f'Imported {i}/{len(fresh)} sections', flush=True)
    _call(info, '/api/instructions', {'slug': 'rl8e54', 'text': instructions}, timeout=30)
    (home / 'logs/research-context.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print('Research references and instructions synchronized; function status unchanged.', flush=True)


if __name__ == '__main__':
    main()
