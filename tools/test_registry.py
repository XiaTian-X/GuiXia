"""Regression checks for the project index, README headings and image labels."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unicodedata
import unittest
from unittest.mock import patch

from check_registry import check_readme, historical_rows, index_text, read_projects


class ProjectIndex(unittest.TestCase):
    def test_independent_name_and_historical_header(self):
        raw = """[projects.dayforge]
role = "primary"
display_name = "习以成常 DayForge"
repository = "https://github.com/XiaTian-X/DayForge"
name_source = "confirmed"
"""
        with patch("check_registry.read_file", return_value=raw.encode()):
            current = index_text(read_projects(None))
        self.assertIn("| 项目 ID | 展示名 | 名称依据 | 命名系列 | 主仓库 |", current)
        self.assertIn("| `dayforge` | 习以成常 DayForge | 维护者确认 | — |", current)
        legacy = current.replace("| 命名系列 |", "| 系列 |")
        self.assertEqual(historical_rows(legacy), historical_rows(current))
        for changed in (legacy.replace("| 系列 |", "| 品牌系列 |"),
                        legacy.replace("| — |", "| xia |")):
            self.assertNotEqual(historical_rows(changed), historical_rows(current))
        with patch("check_registry.read_file", return_value=(raw + 'series = "xia"\n').encode()):
            with self.assertRaisesRegex(ValueError, "夏系列展示名"):
                read_projects(None)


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

    def test_promo_card_and_logo_in_same_repository(self):
        root = "https://example.org/xia-logo/main/qingxia/latest"
        card = f'<img src="{root}/qingxia-card-latest.svg" alt="{self.name} 宣传图">'
        self.check(f"{card}\n\n# {self.name}")
        for url in (f"{root}/qingxia-primary-latest.svg", "assets/logo/dark.svg",
                    "logos/dark.svg", "brand/mark.svg", "wordmark/zh.svg", "primary/zh.svg",
                    "images/company-logo/dark.svg", "assets/brand-assets/light.svg"):
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "替代文本"):
                self.check(f"{card}\n\n# {self.name}\n\n![错误名称]({url})")
        for image in (card.replace(self.name, "错误名称"), card.replace("-card-", "-logo-card-")):
            with self.subTest(image=image), self.assertRaisesRegex(ValueError, "替代文本"):
                self.check(f"{image}\n\n# {self.name}")

    def test_distinct_spellings(self):
        for gap in ("", "  ", "\t", "\u3000", "&nbsp;", "\u200b", "&#32", "&#0000000032;"):
            with self.subTest(gap=gap), self.assertRaisesRegex(ValueError, "一级标题"):
                self.check(f"# 晴夏{gap}QíngXià")
        for alt in (f" {self.name}", f"{self.name} ", "晴夏 Qíng Xià", "晴夏 QingXia", "晴夏 Qíngxià"):
            with self.subTest(alt=alt), self.assertRaisesRegex(ValueError, "替代文本"):
                self.check(f"# {self.name}\n\n![{alt}](logo.svg)")


if __name__ == "__main__":
    unittest.main()
