"""Check project records, regenerate the index, or compare a README with one record."""

import argparse
from html import escape, unescape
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
SOURCES = {"confirmed": "维护者确认", "readme": "README 一级标题", "pending": "待确认"}
IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TONED_VOWELS = "āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ"
SYLLABLE = re.compile(rf"[A-ZÜ{TONED_VOWELS.upper()}][a-zü{TONED_VOWELS}]*")


def check_xia_name(key: str, display_name: str) -> None:
    chinese, _, pinyin = unicodedata.normalize("NFC", display_name).partition(" ")
    syllables = SYLLABLE.findall(pinyin)
    if (
        not re.fullmatch(r"[\u3400-\u4dbf\u4e00-\u9fff]*夏", chinese)
        or "".join(syllables) != pinyin
        or len(syllables) != len(chinese)
        or syllables[-1] != "Xià"
        or any(sum(letter in TONED_VOWELS for letter in part.lower()) != 1 for part in syllables)
    ):
        raise ValueError(f"{key} 的夏系列展示名应使用中文名、一个半角空格和首字母大写的带调连写拼音，例如「规夏 GuīXià」")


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
    required = {"display_name", "repository", "name_source"}
    for key, record in projects.items():
        if not IDENTIFIER.fullmatch(key) or not isinstance(record, dict):
            raise ValueError(f"项目 ID 或记录格式错误：{key}")
        if not required <= record.keys() <= required | {"series"}:
            raise ValueError(f"{key} 的字段不完整或含未知字段")
        for field, value in record.items():
            if not isinstance(value, str) or not value.isprintable() or not value or value.strip() != value:
                raise ValueError(f"{key}.{field} 需要无首尾空白的非空文本")
        if "series" in record and not IDENTIFIER.fullmatch(record["series"]):
            raise ValueError(f"{key} 的系列 ID 无效")
        if record["name_source"] not in SOURCES:
            raise ValueError(f"{key} 的名称依据无效")
        # Historical audits use the spelling recorded at that commit.
        if source is None and record.get("series") == "xia":
            check_xia_name(key, record["display_name"])
        url = record["repository"]
        if not re.fullmatch(r"https://[\w-]+(?:\.[\w-]+)*(?::[0-9]+)?(?:/[\w.-]+){2,}", url):
            raise ValueError(f"{key} 应使用公开仓库的 HTTPS 地址")
        parsed = urlsplit(url)
        if not parsed.hostname or parsed.port == 0 or {"..", "."}.intersection(parsed.path.split("/")):
            raise ValueError(f"{key} 的仓库地址无效")
        name = unicodedata.normalize("NFC", record["display_name"]).casefold()
        repository = url.casefold().removesuffix(".git")
        if name in names or repository in repositories:
            raise ValueError(f"{key} 的展示名或仓库重复")
        names.add(name)
        repositories.add(repository)
    return projects


def index_text(projects: dict) -> str:
    rows = [
        "# 项目登记",
        "",
        "夏系列展示名按[项目命名规范](../docs/project-naming.md#夏系列正式展示名)登记。项目实际采用的规范、版本和例外以各自的开发入口为准。",
        "",
        "| 项目 ID | 展示名 | 名称依据 | 系列 | 主仓库 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for key, record in projects.items():
        name = re.sub(r"([\\|`*_\[\]])", r"\\\1", escape(record["display_name"]))
        url = record["repository"]
        source = SOURCES[record["name_source"]]
        repository = url.rsplit("/", 1)[-1]
        rows.append(f"| `{key}` | {name} | {source} | {record.get('series', '—')} | [{repository}]({url}) |")
    return "\n".join(rows) + """

## 登记与核对

在 [projects.toml](projects.toml) 增改记录。项目 ID 和可选的 `series` 使用小写字母、数字和连字符。`display_name` 填完整展示名，`repository` 填公开主仓库的 HTTPS 地址。

`name_source` 取 `confirmed`（维护者已确认）、`readme`（依据项目一级标题）或 `pending`（候选名，待确认）。只有图标等间接依据时用 `pending`。已确认的展示名是核对基准，旧文档的写法差异在对应项目中记录。

在规夏仓库根目录使用 Python 3.11 或更高版本。修改登记后用 `python3 tools/check_registry.py --write` 重新生成本页，运行 `python3 tools/check_registry.py` 检查登记与索引是否一致。

运行 `python3 tools/check_registry.py --readme guixia README.md` 可核对指定项目的一级标题和可识别的品牌图替代文本。替换项目 ID 与文件路径即可检查其他项目。脚本按图像地址或 Logo 标注识别品牌图，复杂排版需人工复核。
"""


class HeaderImages(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            image = dict(attrs)
            self.images.append((image.get("alt") or "", image.get("src") or ""))


def check_readme(record: dict, path: Path) -> None:
    expected = record["display_name"]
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
        title = re.sub(r"\s+#+\s*$", "", title)
    title = unescape(re.sub(r"<[^>]+>", "", title)).strip()
    title = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", title)
    if title.startswith(("**", "__")) and title.endswith(title[:2]):
        title = title[2:-2]
    if title != expected:
        raise ValueError(f"一级标题「{title}」与登记名「{expected}」不一致")
    parser = HeaderImages()
    parser.feed(header)
    for alt, url in re.findall(r"!\[([^\]]*)\]\(([^)\s]+)", header):
        parser.images.append((unescape(alt), url))
    references = dict(re.findall(r"^ {0,3}\[([^\]]+)\]:\s*<?([^\s>]+)", body, re.M))
    for alt, key in re.findall(r"!\[([^\]]*)\]\[([^\]]*)\]", header):
        parser.images.append((unescape(alt), references.get(key or alt, "")))
    for alt, url in parser.images:
        if not alt or re.search(r"shields\.io|badge", url, re.I):
            continue
        logo_path = re.search(r"logo|wordmark|primary", url.split("?")[0], re.I)
        if not logo_path and not alt.lower().endswith(" logo"):
            continue
        if alt.strip() != expected and re.sub(r"\s+logo$", "", alt.strip(), flags=re.I) != expected:
            raise ValueError(f"品牌图替代文本「{alt}」与登记名「{expected}」不一致")


def main():
    parser = argparse.ArgumentParser(description="核对规夏项目登记和 README 名称")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="根据登记表重新生成索引")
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
        check_readme(projects[key], Path(filename))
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
    if current.decode("utf-8").replace("\r\n", "\n") != content:
        raise ValueError("项目索引与登记表不一致，请核对源版本或用 --write 重新生成工作区索引")
    pending = sum(record["name_source"] == "pending" for record in projects.values())
    print(f"登记与索引一致，共 {len(projects)} 个项目，其中 {pending} 个名称待确认")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
