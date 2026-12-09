# SPDX-License-Identifier: GPL-3.0-or-later
import tempfile
import unittest
from pathlib import Path

from decomp_context import natives, pending_notes, research, sections


class ResearchContextTests(unittest.TestCase):
    def test_note_comparison_matches_api_whitespace_normalization(self):
        notes = ['first\n', ' second ', 'second\n']
        self.assertEqual(pending_notes(notes, {'first'}), ['second'])
        self.assertEqual(pending_notes(notes, {'first', 'second'}), [])

    def test_headings_ignore_code_fences(self):
        text = '# Real\n```sh\n# shell comment\n```\n## Next\n~~~~\n# example\n~~~~\n'
        self.assertEqual(list(sections(text)), [(1, 'Real'), (5, 'Next')])

    def test_snapshots_preserve_languages_and_hash_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'docs/en').mkdir(parents=True)
            (root / 'docs/topic.md').write_bytes(b'# Tema\r\n')
            (root / 'docs/en/topic.md').write_bytes(b'# Topic\n')
            (root / 'local').mkdir()
            (root / 'local/private.md').write_text('excluded')
            docs = list(research(root))
            self.assertEqual({doc[1] for doc in docs}, {'docs/topic.md', 'docs/en/topic.md'})
            self.assertNotEqual(docs[0][3], docs[1][3])
            self.assertEqual(list(sections(docs[1][2])), [(1, 'Tema')])

    def test_native_sources_include_features_without_natives_suffix(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / 'local/wiicompiled-mlb/src/runtime/src/hle/mlb/modern_postseason.cpp'
            source.parent.mkdir(parents=True)
            source.write_text('// authored host replacement\n', encoding='utf-8')
            self.assertEqual([row[1] for row in natives(root)],
                             ['native/wiicompiled-mlb/modern_postseason.cpp'])


if __name__ == '__main__':
    unittest.main()
