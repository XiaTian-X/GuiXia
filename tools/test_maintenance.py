"""Offline checks for public Skill entry points and change briefs."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from check_briefs import check_brief
from check_links import check_links, check_skill_files, skill_catalog


ENTRY = "skills/sample/SKILL.md"
UI = "skills/sample/agents/openai.yaml"


def package(header="name: sample\ndescription: Choose this task"):
    return {
        ENTRY: f"---\n{header}\n---\n# Instructions\n".encode(),
        UI: b"interface:\n  default_prompt: Use $sample.\n",
    }


class SkillTests(unittest.TestCase):
    def test_catalog_only_exports_discovery_fields(self):
        files = package("name: sample\ndescription: >- # example\n  First line\n\n  next line\nmetadata:\n  key: other")
        self.assertEqual(1, check_skill_files(files))
        self.assertEqual("name: sample\ndescription: >-\n  First line\n\n  next line\n\n",
                         skill_catalog(files)["sample"])

    def test_catalog_stops_at_end_of_block(self):
        files = package("name: sample\ndescription: >-\n  Visible\n # internal\nmetadata:\n  key: another")
        self.assertEqual("name: sample\ndescription: >-\n  Visible\n\n", skill_catalog(files)["sample"])

    def test_navigation_needs_a_link_not_an_image_or_unused_definition(self):
        for markup, reachable in (
            (b"![Pic](references/x.md)", False), (b'<img src="references/x.md">', False),
            (b"[ref]: references/x.md", False),
            (b"![Pic][ref]\n\n[ref]: references/x.md", False),
            (b"[Read][ref]\n\n[ref]: references/x.md", True),
            (b'<a href="references/x.md">Guide</a>', True),
        ):
            with self.subTest(markup=markup):
                files = package()
                files[ENTRY] += markup
                files["skills/sample/references/x.md"] = b"# Guide"
                if reachable:
                    self.assertEqual(check_links(files), 1)
                else:
                    with self.assertRaisesRegex(ValueError, "无法从"):
                        check_links(files)

    def test_invalid_descriptions(self):
        for text in ("", "description:", "description: ''", "description: # todo",
                     "description: >-\n  ", "description: >- # pending", "description: null",
                     "description: one\ndescription: two"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "description"):
                check_skill_files(package(f"name: sample\n{text}"))

    def test_duplicate_name_and_bad_invocation(self):
        with self.assertRaisesRegex(ValueError, "name"):
            check_skill_files(package("name: sample\nname: other\ndescription: Example"))
        for text in ("$sample-old", "$other # $sample", "# $sample", "$wrong\t# $sample", ""):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "默认提示"):
                check_skill_files({**package(), UI: f"  default_prompt: {text}".encode()})

    def test_optional_ui_and_required_body(self):
        self.assertEqual(1, check_skill_files({ENTRY: package()[ENTRY]}))
        with self.assertRaisesRegex(ValueError, "正文"):
            check_skill_files({ENTRY: package()[ENTRY].split(b"#")[0]})

    def test_indirect_routes_and_isolated_cycle(self):
        files = package()
        files["skills/README.md"] = b"[Sample](sample/SKILL.md)"
        files["skills/sample/references/a.md"] = b"[Further](b.md)"
        files["skills/sample/references/b.md"] = b"[Back](a.md)"
        files[ENTRY] += b"[External](https://example.org/references/a.md)"
        with self.assertRaisesRegex(ValueError, "a.md"):
            check_links(files)
        files[ENTRY] += b"\n[Local](references/a.md)"
        self.assertEqual(4, check_links(files))
        files[ENTRY] += b"\n[Outside](../README.md)"
        with self.assertRaisesRegex(ValueError, "超出"):
            check_links(files)

    def test_literal_reference_and_external_example(self):
        files = package()
        files[ENTRY] += b"`https://example.org/references/remote.md`"
        self.assertEqual(1, check_skill_files(files))
        files[ENTRY] += b"\n`references/local.md`"
        with self.assertRaisesRegex(ValueError, "local.md"):
            check_skill_files(files)

    def test_missing_package_resource(self):
        files = package()
        files[UI] += b"  icon_small: ./assets/icon.svg\n"
        with self.assertRaisesRegex(ValueError, "icon.svg"):
            check_skill_files(files)


BRIEF = """# 示例变更单

## 现状与目标

- **现状**　支持 CSV
- **目标变化**　增加 JSON
- **范围和非目标**　仅本地
- **不变项**　保留列序

## 验收

本次仅提供模拟记录。

| 预期结果 | 级别 | 验证入口／方式 | 状态与证据 |
| --- | --- | --- | --- |
| 新格式 | 必验 | 核对样例 | **通过**。样例一致，旧格式仍待确认 |
| 列顺序 | 必验 | 对比旧样本 | 待确认，未测 |

### 其他样例

| 编号 | 说明 |
| --- | --- |
| 1 | 比较 |
"""

RISK = """
## 仅高风险改动补充

- **影响范围**　演练库
- **分步执行与验收**　先演练再核对
- **回退或恢复**　从快照恢复
- **独立复审**　尚未安排
- **执行前核对**　未获授权
"""


class BriefTests(unittest.TestCase):
    def test_all_states_are_valid_records(self):
        self.assertEqual(2, check_brief(BRIEF))
        self.assertEqual(2, check_brief(BRIEF.replace("待确认，未测", "通过（已复验）")))
        other = BRIEF.replace("必验", "建议").replace("待确认，未测", "不适用，未启用")
        self.assertEqual(2, check_brief(other.replace("**通过**", "不通过")))

    def test_missing_duplicate_or_misplaced_field(self):
        field = "- **不变项**　保留列序"
        for change in ("", field + "\n" + field, "- **不变项**", "<!-- " + field + " -->",
                       "~~~\n" + field + "\n~~~", "## 别处\n\n" + field):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "不变项"):
                check_brief(BRIEF.replace(field, change))

    def test_wrong_table_or_unsupported_status(self):
        for old, new in (("级别", "优先级"), ("必验", "可选"), ("对比旧样本", ""),
                         ("待确认，未测", "待确认"), ("待确认，未测", "已完成"),
                         ("通过", "通过率"), ("新格式", "两|列")):
            with self.subTest(new=new), self.assertRaises(ValueError):
                check_brief(BRIEF.replace(old, new))
        self.assertEqual(2, check_brief(BRIEF.replace("新格式", r"JSON\|CSV")))

    def test_risk_is_declared_by_the_reviewer(self):
        self.assertEqual(2, check_brief(BRIEF + RISK, high_risk=True))
        with self.assertRaisesRegex(ValueError, "高风险"):
            check_brief(BRIEF, high_risk=True)
        with self.assertRaisesRegex(ValueError, "回退"):
            check_brief(BRIEF + RISK.replace("回退或恢复", "备份"))

    def test_template_can_use_pending_placeholders(self):
        self.assertEqual(2, check_brief(BRIEF.replace("待确认，未测", "待确认") + RISK, template=True))


class TreeTests(unittest.TestCase):
    def test_staged_and_working_inputs_are_independent(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

        def run(*args):
            return subprocess.run(args, cwd=root, env=env, capture_output=True, text=True)

        run("git", "init", "-q").check_returncode()
        (root / "tools").mkdir()
        for script in ("repository.py", "check_links.py", "check_briefs.py"):
            shutil.copyfile(Path(__file__).with_name(script), root / "tools" / script)
        record = "docs/validation/demo.md"
        files = {**package(), "docs/templates/change-brief.md": (BRIEF + RISK).encode(),
                 record: BRIEF.replace("示例变更单", "示例记录").replace("## 现状", "##  现状").encode()}
        for name, content in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_bytes(content)
        run("git", "add", "--", "docs", "skills").check_returncode()
        broken = {ENTRY: package("name: sample")[ENTRY],
                  record: files[record].decode().replace("必验", "未知").encode()}
        for name, content in broken.items():
            (root / name).write_bytes(content)
        for script in ("check_links.py", "check_briefs.py"):
            cmd = (sys.executable, "-B", "tools/" + script)
            self.assertEqual(1, run(*cmd).returncode)
            run(*cmd, "--staged").check_returncode()
        run("git", "add", "--", *broken).check_returncode()
        for name in broken:
            (root / name).write_bytes(files[name])
        for script, field in (("check_links.py", "description"), ("check_briefs.py", "级别")):
            cmd = (sys.executable, "-B", "tools/" + script)
            run(*cmd).check_returncode()
            self.assertIn(field, run(*cmd, "--staged").stderr)


if __name__ == "__main__":
    unittest.main()
