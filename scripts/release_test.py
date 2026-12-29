import unittest, yaml
from pathlib import Path

class ReleaseTest(unittest.TestCase):
    def test_tag(self):
        workflow = yaml.load(Path('.github/workflows/docs.yml').read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(workflow['on']['push']['tags'], ['v0.5'])
        self.assertEqual(workflow['jobs']['deploy']['if'], "github.event_name == 'push' && github.ref == 'refs/tags/v0.5'")

    def test_concept(self):
        text = Path('docs/changes/v0.6-concept.md').read_text('utf8')
        meta = yaml.safe_load(text.split('---')[1])
        self.assertEqual((meta['status'],meta['nml_version'],meta['canonical']), ('concept','0.6','/dev/changes/v0.6-concept/'))

    def test_draft_release_allowed(self):
        from unittest.mock import patch
        import stage_release
        from pathlib import Path
        meta = {'status': 'draft', 'nml_version': '0.5'}
        docs = {'spec': {'status': 'draft', 'nml_version': '0.5',
                         'path': 'versions/v0.5/index.md'}}
        with patch.object(stage_release, 'DOCUMENTS', docs), \
             patch.object(stage_release, 'pages', lambda *a, **k: [
                 (Path('versions/v0.5/index.md'), meta)]):
            stage_release.check_freeze()

    def test_mixed_status_blocks_release(self):
        from unittest.mock import patch
        import stage_release
        docs = {'a': {'status': 'draft', 'nml_version': '0.5',
                      'path': 'versions/v0.5/index.md'},
                'b': {'status': 'stable', 'nml_version': '0.5',
                      'path': 'versions/v0.5/ebnf.md'}}
        with patch.object(stage_release, 'DOCUMENTS', docs):
            with self.assertRaisesRegex(ValueError, 'consistent status'):
                stage_release.check_freeze()

    def test_freeze_expands_split_pages(self):
        from unittest.mock import patch
        import stage_release
        meta = {'status': 'stable', 'nml_version': '0.5'}
        docs = {'spec': {'status': 'stable', 'nml_version': '0.5',
                         'path': 'versions/v0.5/language-spec/index.md',
                         'pages': ['versions/v0.5/language-spec/index.md',
                                   'versions/v0.5/language-spec/lexical.md']}}
        from pathlib import Path
        with patch.object(stage_release, 'DOCUMENTS', docs), \
             patch.object(stage_release, 'pages', lambda *a, **k: [
                 (Path('versions/v0.5/language-spec/index.md'), meta),
                 (Path('versions/v0.5/language-spec/lexical.md'), meta)]):
            stage_release.check_freeze()

    def test_catalog(self):
        import csv, hashlib
        for line in Path('SHA256SUMS.txt').read_text('utf8').splitlines():
            digest, name = line.split('  ')
            self.assertEqual(hashlib.sha256(Path(name).read_bytes()).hexdigest(), digest, name)
        with Path('redirects.csv').open(encoding='utf8') as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len({(r['old_file'],r['old_fragment']) for r in rows}),len(rows))
        self.assertGreaterEqual(sum(bool(r['new_fragment']) and r['new_url'].startswith('/v0.5/') for r in rows),180)
