import tempfile
import unittest
from pathlib import Path

from migrate_spec import MAPPING, migrate


class MigrateSpecTest(unittest.TestCase):
    def test_duplicate_and_fenced_headings(self):
        from migrate_spec import add_ids
        text = "## 重名！\n```md\n## 重名！\n```\n## 重名！"
        result = add_ids(text)
        self.assertIn('```md\n## 重名！\n```',result)
        self.assertTrue(result.endswith('{#spec-重名-1}'))
        self.assertEqual(result,add_ids(result))

    def test_missing_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                migrate(Path(tmp), Path(tmp))

    def test_maps_and_renames_files(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            source = Path(src)
            (source / "nml-language-spec-v0.5-draft.md").write_text("# 语言规范\n", encoding="utf-8")
            target = Path(dst)
            migrate(source, target, partial=True)
            self.assertTrue((target / "versions" / "v0.5" / "language-spec" / "index.md").is_file())
            self.assertIn("canonical: /v0.5/language-spec/", (target / "versions" / "v0.5" / "language-spec" / "index.md").read_text(encoding="utf-8"))

    def test_rewrites_old_links_and_drops_stale_anchors(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            source = Path(src)
            (source / "nml-language-spec-v0.5-draft.md").write_text(
                "# 语言规范\n\n[ebnf](nml-ebnf-v0.5-draft.md#old-anchor) [guide](nml-programming-guide-v0.5-draft.md)\n",
                encoding="utf-8",
            )
            target = Path(dst)
            migrate(source, target, partial=True)
            text = (target / "versions" / "v0.5" / "language-spec" / "index.md").read_text(encoding="utf-8")
            self.assertIn("](../ebnf.md)", text)
            self.assertIn("](../programming-guide.md)", text)
            self.assertNotIn("nml-ebnf-v0.5-draft.md", text)
            self.assertNotIn("old-anchor", text)

    def test_rewrites_links_from_subdirectory(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            source = Path(src)
            (source / "nml-standard-library-reference-v0.5-draft.md").write_text(
                "# 标准库参考\n\n[spec](nml-language-spec-v0.5-draft.md)\n", encoding="utf-8"
            )
            target = Path(dst)
            migrate(source, target, partial=True)
            text = (target / "versions" / "v0.5" / "reference" / "standard-library.md").read_text(encoding="utf-8")
            self.assertIn("](../language-spec/index.md)", text)

    def test_rewrites_in_page_anchors(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            source = Path(src)
            (source / "nml-ebnf-v0.5-draft.md").write_text(
                "# 词法与语法\n\n[§4](#4-缺失资源硬错误) [bad](#no-such-section)\n\n## 4. 缺失资源硬错误\n",
                encoding="utf-8",
            )
            target = Path(dst)
            migrate(source, target, partial=True)
            text = (target / "versions" / "v0.5" / "ebnf.md").read_text(encoding="utf-8")
            self.assertIn("](#spec-4-缺失资源硬错误)", text)
            self.assertIn("](#)", text)
            self.assertNotIn("](#4-缺失资源硬错误)", text)

    def test_split_pages_catalog_all_fragments(self):
        import csv
        from migrate_spec import catalog
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            landing = target / 'versions/v0.5/language-spec/index.md'
            chapter = target / 'versions/v0.5/language-spec/expressions.md'
            landing.parent.mkdir(parents=True)
            landing.write_text('## 总则 {#spec-总则}\n', encoding='utf8')
            chapter.write_text('## 第 8 章 {#spec-第-8-章}\n', encoding='utf8')
            catalog(target)
            with (target / 'redirects.csv').open(encoding='utf8') as f:
                rows = list(csv.DictReader(f))
            by_fragment = {(r['old_file'], r['old_fragment']): r for r in rows}
            landing_row = by_fragment[('nml-language-spec-v0.5-draft.md', '总则')]
            chapter_row = by_fragment[('nml-language-spec-v0.5-draft.md', '第-8-章')]
            self.assertEqual(landing_row['new_url'], '/v0.5/language-spec/')
            self.assertEqual(chapter_row['new_url'], '/v0.5/language-spec/expressions/')
            self.assertEqual(chapter_row['new_fragment'], 'spec-第-8-章')
            checksums = (target / 'SHA256SUMS.txt').read_text('utf8')
            self.assertIn('versions/v0.5/language-spec/index.md', checksums)
            self.assertIn('versions/v0.5/language-spec/expressions.md', checksums)

    def test_dev_page_links_to_v05_use_absolute_url(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            source = Path(src)
            (source / "nml-language-change-v0.6-concept-draft.md").write_text(
                "# v0.6 概念\n\n[spec](nml-language-spec-v0.5-draft.md)\n", encoding="utf-8"
            )
            target = Path(dst)
            migrate(source, target, partial=True)
            text = (target / "docs" / "changes" / "v0.6-concept.md").read_text(encoding="utf-8")
            self.assertIn("](https://spec.nml-lang.org/v0.5/language-spec/)", text)


if __name__ == "__main__":
    unittest.main()
