"""Check project records, regenerate the index, or compare a README with one record."""

import argparse
from html import escape, unescape
from html.entities import html5
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
import tomllib
import unicodedata
from urllib.parse import urlsplit

from check_links import prose
from repository import ROOT, read_file, read_source, require_commit


REGISTRY = ROOT / "registry"
PRIMARY_HEADER = "| 项目 ID | 展示名 | 名称依据 | 命名系列 | 主仓库 |"
LEGACY_PRIMARY_HEADER = "| 项目 ID | 展示名 | 名称依据 | 系列 | 主仓库 |"
SOURCES = {"confirmed": "维护者确认", "readme": "README 一级标题", "pending": "待确认"}
ROLES = {
    "primary": "主项目", "template": "模板", "content": "内容",
    "instance": "实际项目", "example": "示例", "module": "模块",
}
RELATIONS = {
    "companion": ("配套于", {"template", "content"}),
    "managed_by": ("管理工具为", {"content", "instance"}),
    "generated_from": ("生成自", {"instance"}),
    "example_of": ("示范对象为", {"example"}),
    "part_of": ("隶属于", {"module"}),
}
IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TONED_VOWELS = "āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ"
SYLLABLE = re.compile(rf"[A-ZÜ{TONED_VOWELS.upper()}][a-zü{TONED_VOWELS}]*")
MARKDOWN_ENTITY = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9A-Fa-f]{1,6}|[A-Za-z][A-Za-z0-9]+);")


def nfc(text: str) -> str:
    """Compare canonically equivalent spellings without folding whitespace."""
    return unicodedata.normalize("NFC", text)


def markdown_text(text: str) -> str:
    """Unlike HTML, Markdown requires a complete, semicolon-terminated entity."""
    def decode(match: re.Match) -> str:
        token = match[0]
        return unescape(token) if token.startswith("&#") else html5.get(token[1:], token)

    return MARKDOWN_ENTITY.sub(decode, text)


def check_xia_name(key: str, display_name: str) -> None:
    chinese, _, pinyin = nfc(display_name).partition(" ")
    syllables = SYLLABLE.findall(pinyin)
    if (
        not re.fullmatch(r"[\u3400-\u4dbf\u4e00-\u9fff]*夏", chinese)
        or "".join(syllables) != pinyin
        or len(syllables) != len(chinese)
        or syllables[-1] != "Xià"
        or any(sum(letter in TONED_VOWELS for letter in part.lower()) != 1 for part in syllables)
    ):
        raise ValueError(f"{key} 的夏系列展示名应使用中文名、一个半角空格和首字母大写的带调连写拼音，例如「规夏 GuīXià」")


def check_relationships(projects: dict) -> None:
    for key, record in projects.items():
        if record["role"] == "primary":
            if {"related_project", "relationship", "logo_project"} & record.keys():
                raise ValueError(f"{key} 是主项目，关联由配套项目登记")
            continue

        target = record.get("related_project")
        relation = record.get("relationship")
        if target == key or target not in projects:
            raise ValueError(f"{key} 须引用另一个已登记的项目 ID")
        if relation not in RELATIONS or record["role"] not in RELATIONS[relation][1]:
            raise ValueError(f"{key} 的关系与项目角色不匹配")
        # Only generated work can point to an intermediate template.
        targets = {"primary", "template"} if relation == "generated_from" else {"primary"}
        if projects[target]["role"] not in targets:
            raise ValueError(f"{key} 的关联目标角色不匹配：{target}")
        if "logo_project" in record and record["logo_project"] != target:
            raise ValueError(f"{key} 共用的标识须来自所关联的项目")


def read_projects(source: str | None) -> dict:
    name = "registry/projects.toml"
    if source is not None:
        require_commit(source)
        raw = read_source(source, name)
    else:
        raw = read_file(name)
    data = tomllib.loads(raw.decode("utf-8"))
    projects = data.get("projects")
    if set(data) != {"projects"} or not isinstance(projects, dict) or not projects:
        raise ValueError("登记表须包含 [projects.<id>] 记录")
    names, repositories = set(), set()
    required = {"display_name", "name_source"}
    allowed = required | {"series", "repository", "role", "related_project", "relationship", "logo_project"}
    for key, record in projects.items():
        if not IDENTIFIER.fullmatch(key) or not isinstance(record, dict):
            raise ValueError(f"项目 ID 或记录格式错误：{key}")
        if not required <= record.keys() <= allowed:
            raise ValueError(f"{key} 的字段不完整或含未知字段")
        for field, value in record.items():
            if not isinstance(value, str) or not value.isprintable() or not value or value.strip() != value:
                raise ValueError(f"{key}.{field} 需要无首尾空白的非空文本")
        if "series" in record and not IDENTIFIER.fullmatch(record["series"]):
            raise ValueError(f"{key} 的命名系列 ID 无效")
        if record["name_source"] not in SOURCES:
            raise ValueError(f"{key} 的名称依据无效")
        # The original registry contained primary projects only.
        role = record.setdefault("role", "primary")
        if role not in ROLES:
            raise ValueError(f"{key} 的项目角色无效")
        # Historical audits use the spelling recorded at that commit.
        if source is None and record.get("series") == "xia":
            check_xia_name(key, record["display_name"])
        name = nfc(record["display_name"]).casefold()
        if name in names:
            raise ValueError(f"{key} 的展示名重复")
        names.add(name)
        url = record.get("repository")
        if url is None:
            if role == "primary":
                raise ValueError(f"{key} 缺少主仓库地址")
            continue
        if not re.fullmatch(r"https://[\w-]+(?:\.[\w-]+)*(?::[0-9]+)?(?:/[\w.-]+){2,}", url):
            raise ValueError(f"{key} 应使用公开仓库的 HTTPS 地址")
        parsed = urlsplit(url)
        if not parsed.hostname or parsed.port == 0 or {"..", "."}.intersection(parsed.path.split("/")):
            raise ValueError(f"{key} 的仓库地址无效")
        repository = url.casefold().removesuffix(".git")
        if repository in repositories:
            raise ValueError(f"{key} 的仓库重复")
        repositories.add(repository)
    check_relationships(projects)
    return projects


def table_name(record: dict) -> str:
    return re.sub(r"([\\|`*_\[\]])", r"\\\1", escape(record["display_name"]))


def repository_link(record: dict) -> str:
    url = record.get("repository")
    if not url:
        return "公开入口待确认"
    return f"[{url.rsplit('/', 1)[-1]}]({url})"


def index_text(projects: dict) -> str:
    rows = [
        "# 项目登记",
        "",
        "按本仓 ID 查找名称和入口，再按关联关系定位主项目。各仓实际采用的规范、版本和例外以各自的开发入口为准。",
        "",
        "## 主项目",
        "",
        "「—」表示未登记命名系列。标志所体现的品牌归属另见[命名系列与品牌系列](../docs/project-index.md#命名系列与品牌系列)。",
        "",
        PRIMARY_HEADER,
        "| --- | --- | --- | --- | --- |",
    ]
    related = []
    for key, record in projects.items():
        name = table_name(record)
        link = repository_link(record)
        source = SOURCES[record["name_source"]]
        if record["role"] == "primary":
            rows.append(f"| `{key}` | {name} | {source} | {record.get('series', '—')} | {link} |")
            continue
        target = projects[record["related_project"]]
        relation = RELATIONS[record["relationship"]][0]
        target_name = table_name(target)
        if "repository" in target:
            target_name = f"[{target_name}]({target['repository']})"
        related.append(
            f"| `{key}` | {name} | {source} | {ROLES[record['role']]} | "
            f"{relation} {target_name} | {link} |"
        )
    if related:
        rows.extend([
            "", "## 配套与关联项目", "",
            "| 项目 ID | 本仓展示名 | 名称依据 | 角色 | 关系与目标 | 本仓入口 |",
            "| --- | --- | --- | --- | --- | --- |",
            *related,
        ])
    return "\n".join(rows) + """

## 登记与核对

按[项目命名规范](../docs/project-naming.md)和[登记规则](../docs/project-index.md)修改 [projects.toml](projects.toml)。主项目名称或地址变化时，按项目 ID 引用它的配套项可统一查到新值。本仓名称、发布版本和许可各自核对。

本页由工具整页生成。使用 Python 3.11 或更高版本，在规夏仓库根目录运行 `python3 tools/check_registry.py` 检查一致性。更新前按[维护步骤](../tools/README.md#更新登记索引)核对现有改动，确认后再运行 `python3 tools/check_registry.py --write`。

运行 `python3 tools/check_registry.py --readme guixia README.md` 核对一级标题和可识别的品牌图替代文本。配套仓请使用自己的 ID。多图对应关系、章节适用性和跨仓说明按 [README 规范](../docs/project-readme.md#主项目与配套项目)复核。
"""


def historical_rows(text: str) -> list[str]:
    """Ignore historical prose changes and accept the original primary table heading."""
    rows = [line for line in text.splitlines() if line.startswith("|")]
    if rows and rows[0] == LEGACY_PRIMARY_HEADER:
        rows[0] = PRIMARY_HEADER
    return rows


class HeaderImages(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            image = dict(attrs)
            self.images.append((image.get("alt") or "", image.get("src") or ""))


def check_logos(images: list, title: str, logo: dict | None) -> None:
    names = set()
    for alt, url in images:
        if not alt or re.search(r"shields\.io|badge", url, re.I):
            continue
        path = url.split("?", 1)[0].split("#", 1)[0]
        # A labelled promo card may share a repository with logos. Keep any
        # logo hints in its own filename and all path hints for other images.
        filename = path.rsplit("/", 1)[-1]
        if nfc(alt) == f"{title} 宣传图" and re.search(r"(?:^|[-_])card[-_.]", filename, re.I):
            path = filename
        if (re.search(r"logo|wordmark|primary|brand", path, re.I)
                or alt.rstrip().lower().endswith(" logo")):
            names.add(nfc(alt))
    if not names:
        return
    if logo and logo["name_source"] == "pending":
        raise ValueError(f"品牌图名称待确认：{logo['display_name']}")

    # A companion can display its own mark next to the shared one.
    expected = nfc(logo["display_name"]) if logo else title
    matched = set()
    for alt in names:
        label = alt if alt in {title, expected} else re.sub(r" logo\Z", "", alt, flags=re.I)
        if label not in {title, expected}:
            raise ValueError(f"品牌图替代文本「{alt}」与登记名不一致，请核对「{expected}」")
        matched.add(label)
    if expected not in matched:
        raise ValueError(f"请核对共用标识的替代文本，应包含登记名「{expected}」")


def check_readme(record: dict, path: Path, logo: dict | None = None) -> None:
    expected = nfc(record["display_name"])
    if record["name_source"] == "pending":
        raise ValueError(f"展示名待确认：{expected}")
    body = prose(path.read_text(encoding="utf-8-sig"))
    header = re.split(r"^ {0,3}(?:##\s|<h2\b)", body, maxsplit=1, flags=re.I | re.M)[0]
    header = re.sub(r"`+([^`\n]+)`+", lambda match: escape(match[1]), header)
    heading = re.search(
        r"^ {0,3}#[ \t]+([^\n]+)|<h1\b[^>]*>(.*?)</h1>|^([^\n]+)\n=+[ \t]*$",
        header, re.I | re.M | re.S,
    )
    if not heading:
        raise ValueError(f"页首缺少一级标题，应为「{expected}」")
    title = next(group for group in heading.groups() if group is not None)
    if heading[1]:
        title = re.sub(r"[ \t]+#+[ \t]*$", "", title)
    # Strip heading syntax before decoding entities so unexpected spaces survive.
    title = re.sub(r"<[^>]+>", "", title.strip(" \t\r\n"))
    title = unescape(title) if heading[2] else markdown_text(title)
    title = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", title)
    if title.startswith(("**", "__")) and title.endswith(title[:2]):
        title = title[2:-2]
    if nfc(title) != expected:
        if record["name_source"] == "readme":
            raise ValueError(f"名称待确认：当前一级标题「{title}」与从旧标题登记的「{expected}」不一致")
        raise ValueError(f"一级标题「{title}」与登记名「{expected}」不一致")
    parser = HeaderImages()
    parser.feed(header)
    for alt, url in re.findall(r"!\[([^\]]*)\]\(([^)\s]+)", header):
        parser.images.append((markdown_text(alt), url))
    references = dict(re.findall(r"^ {0,3}\[([^\]]+)\]:\s*<?([^\s>]+)", body, re.M))
    for alt, key in re.findall(r"!\[([^\]]*)\]\[([^\]]*)\]", header):
        parser.images.append((markdown_text(alt), references.get(key or alt, "")))
    check_logos(parser.images, expected, logo)


def main():
    parser = argparse.ArgumentParser(description="核对规夏项目登记和 README 名称")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="整页覆盖登记索引，使用前先核对现有改动")
    mode.add_argument("--readme", nargs=2, metavar=("项目ID", "路径"), help="只读核对项目 README")
    parser.add_argument("--source", help="使用指定完整 Git 提交中的登记，不读取工作区登记")
    args = parser.parse_args()
    if args.write and args.source is not None:
        parser.error("--write 只能根据工作区登记表生成索引")
    projects = read_projects(args.source)
    if args.readme:
        key, filename = args.readme
        if key not in projects:
            raise ValueError(f"项目尚未登记：{key}")
        record = projects[key]
        logo = projects[record["logo_project"]] if "logo_project" in record else None
        check_readme(record, Path(filename), logo)
        print(f"{key} 的 README 标题与可识别的品牌图名称检查通过")
        return
    index = REGISTRY / "README.md"
    content = index_text(projects)
    if args.write:
        if index.resolve() != index:
            raise ValueError("项目索引写入路径包含符号链接")
        index.write_text(content, encoding="utf-8")
        print(f"已生成 {len(projects)} 个项目的索引")
        return
    name = "registry/README.md"
    current = read_source(args.source, name) if args.source else read_file(name)
    actual = current.decode("utf-8").replace("\r\n", "\n")
    if args.source:
        actual = historical_rows(actual)
        content = historical_rows(content)
    if actual != content:
        raise ValueError("项目索引与登记表不一致，请先核对来源和现有改动，参见 tools/README.md 的更新登记索引步骤")
    pending = sum(record["name_source"] == "pending" for record in projects.values())
    missing_url = sum("repository" not in record for record in projects.values())
    print(f"登记与索引一致，共 {len(projects)} 个项目，{pending} 个名称、{missing_url} 个公开入口待确认")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
