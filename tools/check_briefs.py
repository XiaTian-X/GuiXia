"""Check the structure of GuiXia's Markdown change briefs, without judging evidence."""

import argparse
import re
import subprocess
import sys

from check_links import prose
from repository import ROOT, git, read_file


TEMPLATE = "docs/templates/change-brief.md"
GOALS = ("现状", "目标变化", "范围和非目标", "不变项")
RISKS = ("影响范围", "分步执行与验收", "回退或恢复", "独立复审", "执行前核对")
COLUMNS = ["预期结果", "级别", "验证入口／方式", "状态与证据"]
RISK_SECTION = "仅高风险改动补充"


def section(text: str, title: str) -> str:
    parts = re.split(rf"^## +{title}[ \t]*$", text, flags=re.M)
    if len(parts) != 2:
        raise ValueError(f"应有一处二级标题「{title}」")
    return re.split(r"^##? ", parts[1], maxsplit=1, flags=re.M)[0]


def check_fields(body: str, labels: tuple[str, ...]) -> None:
    for label in labels:
        entries = re.findall(rf"^[-*] +\*\*{label}\*\*(.*)$", body, re.M)
        if len(entries) != 1 or not re.search(r"\w", entries[0]):
            raise ValueError(f"「{label}」缺失、重复或未填写")


def columns(line: str) -> list[str]:
    line = line.strip()
    if not line.startswith("|") or not line.endswith("|"):
        raise ValueError("验收表行应以竖线开头和结尾")
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1])]


def check_brief(markdown: str, *, template: bool = False, high_risk: bool = False) -> int:
    text = prose(markdown)
    check_fields(section(text, "现状与目标"), GOALS)
    if template or high_risk or re.search(rf"^## +{RISK_SECTION}", text, re.M):
        check_fields(section(text, RISK_SECTION), RISKS)
    body = section(text, "验收").strip()
    # Only the first table is the acceptance table. Later examples can have other columns.
    blocks = re.split(r"\n[ \t]*\n", body)
    table = next((block.splitlines() for block in blocks if block.lstrip().startswith("|")), [])
    if len(table) < 3 or columns(table[0]) != COLUMNS:
        raise ValueError("验收表头不匹配或缺少验收项")
    rule = columns(table[1])
    if len(rule) != 4 or not all(re.fullmatch(r":?-{3,}:?", item) for item in rule):
        raise ValueError("验收表分隔行不完整")
    for index, row in enumerate(table[2:], 1):
        cells = columns(row)
        if len(cells) != 4 or not all(cells):
            raise ValueError(f"验收项 {index} 需完整填写四列")
        if cells[1].strip("*") not in {"必验", "建议"}:
            raise ValueError(f"验收项 {index} 的级别不明确")
        result = cells[3].replace("**", "")
        match = re.match(r"^(通过|不通过|待确认|不适用)(?=$|[\s。，、：；（,.:;(])", result)
        if not match:
            raise ValueError(f"验收项 {index} 应以四种状态之一开头")
        if not template and not re.search(r"\w", result[match.end():]):
            raise ValueError(f"验收项 {index} 缺少证据或原因")
    return len(table) - 2


def check_repository(staged: bool) -> tuple[int, int]:
    check_brief(read_file(TEMPLATE, staged).decode(), template=True)
    extra = () if staged else ("--others", "--exclude-standard")
    names = git("ls-files", "-z", "--cached", *extra, "--", "docs/validation/")
    count = rows = 0
    for name in names.decode().split("\0"):
        if not name.endswith(".md") or (not staged and not (ROOT / name).is_file()):
            continue
        text = read_file(name, staged).decode()
        if not re.search(r"^# .*变更单|^## +现状与目标[ \t]*$", prose(text), re.M):
            continue
        try:
            rows += check_brief(text)
        except ValueError as exc:
            raise ValueError(f"{name} {exc}") from exc
        count += 1
    return count, rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="只检查变更单结构，不判定是否通过验收")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--staged", action="store_true", help="只检查暂存区")
    source.add_argument("--stdin", action="store_true", help="从标准输入检查单份变更单")
    parser.add_argument("--high-risk", action="store_true", help="要求输入的变更单含高风险补充段")
    args = parser.parse_args()
    if args.high_risk and not args.stdin:
        parser.error("--high-risk 需配合 --stdin 使用")
    try:
        if args.stdin:
            rows = check_brief(sys.stdin.buffer.read().decode(), high_risk=args.high_risk)
            print(f"已核对单份变更单结构，含 {rows} 项验收")
        else:
            count, rows = check_repository(args.staged)
            print(f"已核对模板及 {count} 份变更单结构，含 {rows} 项验收")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
