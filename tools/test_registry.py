"""Regression checks for display names in README headings and image labels."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unicodedata
import unittest

from check_registry import check_readme


class ReadmeNames(unittest.TestCase):
    name = "晴夏 QíngXià"
    project = {"display_name": name, "name_source": "confirmed"}

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.page = Path(directory.name) / "README.md"

    def check(self, text, project=None, logo=None):
        raw = text.encode("utf-8")
        self.page.write_bytes(raw)
        check_readme(project or self.project, self.page, logo)
        self.assertEqual(self.page.read_bytes(), raw)

    def test_equivalent_spellings(self):
        decomposed = unicodedata.normalize("NFD", self.name)
        self.check(f"# **{decomposed}**\n\n![{decomposed}](logo.svg)")
        self.check(f"# {self.name}", dict(self.project, display_name=decomposed))
        self.check(f'<img src="primary.svg" alt="{decomposed} Logo">\n\n# 配套图库',
                   {"display_name": "配套图库", "name_source": "readme"}, self.project)

    def test_entities_are_decoded_once(self):
        self.check('# 晴夏&#32;QíngXià\n\n<img src="logo.svg" alt="晴夏&#32;QíngXià">')
        self.check('# 晴夏&#x20;Q&iacute;ngXi&agrave;\n\n![晴夏&#32;QíngXià](logo.svg)')
        with self.assertRaisesRegex(ValueError, "替代文本"):
            self.check(f'# {self.name}\n\n<img src="logo.svg" alt="晴夏&amp;#32;QíngXià">')
        with self.assertRaisesRegex(ValueError, "替代文本"):
            self.check(f"# {self.name}\n\n![晴夏&#32QíngXià][mark]\n\n[mark]: logo.svg")

    def test_conflicting_readme_record_requires_confirmation(self):
        with self.assertRaisesRegex(ValueError, "名称待确认"):
            self.check("# 新标题", dict(self.project, name_source="readme"))

    def test_distinct_spellings(self):
        for gap in ("", "  ", "\t", "\u3000", "&nbsp;", "\u200b", "&#32", "&#0000000032;"):
            with self.subTest(gap=gap), self.assertRaisesRegex(ValueError, "一级标题"):
                self.check(f"# 晴夏{gap}QíngXià")
        for alt in (f" {self.name}", f"{self.name} ", "晴夏 Qíng Xià", "晴夏 QingXia", "晴夏 Qíngxià"):
            with self.subTest(alt=alt), self.assertRaisesRegex(ValueError, "替代文本"):
                self.check(f"# {self.name}\n\n![{alt}](logo.svg)")


if __name__ == "__main__":
    unittest.main()
