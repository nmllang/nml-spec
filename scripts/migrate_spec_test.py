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
            self.assertTrue((target / "versions" / "v0.5" / "language-spec.md").is_file())
            self.assertIn("canonical: /v0.5/language-spec/", (target / "versions" / "v0.5" / "language-spec.md").read_text(encoding="utf-8"))

    def test_rewrites_old_links_and_drops_stale_anchors(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            source = Path(src)
            (source / "nml-language-spec-v0.5-draft.md").write_text(
                "# 语言规范\n\n[ebnf](nml-ebnf-v0.5-draft.md#old-anchor) [guide](nml-programming-guide-v0.5-draft.md)\n",
                encoding="utf-8",
            )
            target = Path(dst)
            migrate(source, target, partial=True)
            text = (target / "versions" / "v0.5" / "language-spec.md").read_text(encoding="utf-8")
            self.assertIn("](ebnf.md)", text)
            self.assertIn("guide（筹备中）", text)
            self.assertNotIn("nml-ebnf-v0.5-draft.md", text)
            self.assertNotIn("old-anchor", text)

    def test_rewrites_links_from_subdirectory(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            source = Path(src)
            (source / "nml-change-log-v0.5-draft.md").write_text(
                "# 变更记录\n\n[spec](nml-language-spec-v0.5-draft.md)\n", encoding="utf-8"
            )
            target = Path(dst)
            migrate(source, target, partial=True)
            text = (target / "versions" / "v0.5" / "changes" / "change-log.md").read_text(encoding="utf-8")
            self.assertIn("](../language-spec.md)", text)

    def test_rewrites_in_page_anchors(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            source = Path(src)
            (source / "nml-implementation-profile-v0.5-draft.md").write_text(
                "# 实现契约\n\n[§4](#4-缺失资源硬错误) [bad](#no-such-section)\n\n## 4. 缺失资源硬错误\n",
                encoding="utf-8",
            )
            target = Path(dst)
            migrate(source, target, partial=True)
            text = (target / "versions" / "v0.5" / "implementation-profile.md").read_text(encoding="utf-8")
            self.assertIn("](#spec-4-缺失资源硬错误)", text)
            self.assertIn("](#)", text)
            self.assertNotIn("](#4-缺失资源硬错误)", text)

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
