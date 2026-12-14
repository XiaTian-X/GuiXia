"""Check links within a Git file inventory or an in-memory release snapshot."""

import argparse
import html
import posixpath
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

from repository import ROOT, git, read_file


FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
LINK = re.compile(
    r"(?:\]\(\s*|^ {0,3}\[[^\]\n]+\]:\s*)(<[^>\n]+>|(?:[^\s()]|\([^\n()]*\))+)", re.M
)
HTML_LINK = re.compile(r"""<(?:a|img)\b[^>]*?\s(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)


def prose(markdown: str) -> str:
    """Preserve line numbers while ignoring examples in blocks and comments."""
    fence = ""
    lines = []
    for line in markdown.splitlines():
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not line[marker.end():].strip():
                fence = ""
            line = ""
        elif marker:
            fence = marker[1]
            line = ""
        lines.append(line)
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m[0].count("\n"), "\n".join(lines), flags=re.S)


def heading_ids(text: str) -> set[str]:
    anchors = set()
    for line in text.splitlines():
        heading = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if heading:
            title = html.unescape(re.sub(r"<[^>]+>", "", heading[1]))
            slug = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            anchor = slug
            suffix = 0
            while anchor in anchors:
                suffix += 1
                anchor = f"{slug}-{suffix}"
            anchors.add(anchor)
        anchors.update(re.findall(r"""<a\s+(?:id|name)=["']([^"']+)["']""", line, re.I))
    return anchors


def navigation_link(match: re.Match, text: str) -> bool:
    """Keep image paths and unused definitions in the link audit, not in navigation."""
    markup = match[0]
    if markup.startswith("<"):
        return bool(re.match(r"<a\b[^>]*\shref\s*=", markup, re.I))
    if markup.startswith("]("):
        line = text[text.rfind("\n", 0, match.start()) + 1:match.start()]
        return not re.search(r"!\[[^\[\]]*$", line)
    label = markup.split("]", 1)[0].split("[", 1)[1].casefold()
    # Full, collapsed or shortcut references outside image markup and definitions.
    for use in re.finditer(r"(?<![!\]])\[([^\]\n]+)\](?:\[([^\]\n]*)\]|(?![:(\[]))", text):
        if (use[2] or use[1]).casefold() == label:
            return True
    return False


def check_links(files: dict[str, bytes]) -> int:
    """Resolve links only against the given files, never against a second tree."""
    pages = {
        name: prose(data.decode("utf-8"))
        for name, data in files.items() if name.endswith(".md")
    }
    anchors = {name: heading_ids(page) for name, page in pages.items()}
    routes = {name: set() for name in pages if name.startswith("skills/") and name.count("/") >= 2}
    count = 0
    errors = []
    for name, page in pages.items():
        text = re.sub(r"`+[^`\n]+`+", "", page)
        for pattern in (LINK, HTML_LINK):
            for match in pattern.finditer(text):
                link = match[1]
                url = urlsplit(html.unescape(link.strip("<>")))
                if url.scheme or url.netloc:
                    continue
                number = text.count("\n", 0, match.start()) + 1
                path = posixpath.join(posixpath.dirname(name), unquote(url.path)) if url.path else name
                target = posixpath.normpath(path)
                if target not in files:
                    target = posixpath.normpath(posixpath.join(target, "README.md"))
                count += 1
                if name in routes and target.split("/")[:2] != name.split("/")[:2]:
                    errors.append(f"{name}:{number} 相对链接超出 Skill 目录 {link}")
                elif target not in files:
                    errors.append(f"{name}:{number} 缺少链接目标 {link}")
                elif url.fragment and unquote(url.fragment) not in anchors.get(target, set()):
                    errors.append(f"{name}:{number} 找不到锚点 {link}")
                elif name in routes and target in routes and navigation_link(match, text):
                    routes[name].add(target)
    # An inbound link from another unreachable file is not an entry point.
    pending = [name for name in routes if re.fullmatch(r"skills/[^/]+/SKILL\.md", name)]
    reached = set(pending)
    while pending:
        for target in routes[pending.pop()] - reached:
            reached.add(target)
            pending.append(target)
    for name in sorted(routes.keys() - reached):
        if name.split("/")[2] == "references":
            errors.append(f"{name} 无法从本包 SKILL.md 沿链接到达")
    if errors:
        raise ValueError("\n".join(errors))
    return count


def without_comment(field: str) -> str:
    """Handle the single-line plain and quoted values used by this repository."""
    field = field.strip()
    quoted = re.fullmatch(r"""("[^"]*"|'[^']*')(?:\s+#.*)?""", field)
    if quoted:
        return quoted[1]
    return re.split(r"(?:^|\s)#", field, maxsplit=1)[0].rstrip()


def skill_catalog(files: dict[str, bytes]) -> dict[str, str]:
    """Extract just the two discovery fields in the repository's frontmatter style."""
    catalog = {}
    packages = {name.split("/")[1] for name in files if name.startswith("skills/") and name.count("/") >= 2}
    for package in sorted(packages):
        entry = f"skills/{package}/SKILL.md"
        text = files.get(entry, b"").decode().replace("\r\n", "\n")
        header = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.S)
        if not header or not text[header.end():].strip():
            raise ValueError(f"{entry} 缺少头部或正文")
        names = re.findall(r"^name:[ \t]*(.*)$", header[1], re.M)
        if [without_comment(value).strip("\"'") for value in names] != [package]:
            raise ValueError(f"{entry} name 缺失、重复或与目录不一致")
        descriptions = re.findall(r"^description:[ \t]*(.*(?:\n(?:[ \t].*|$))*)", header[1], re.M)
        if len(descriptions) != 1:
            raise ValueError(f"{entry} description 缺失或重复")
        first, _, rest = descriptions[0].rstrip().partition("\n")
        description = without_comment(first)
        if description in {">", ">-", "|", "|-"}:
            # Less-indented YAML comments after a block are outside the description.
            indent = None
            lines = rest.splitlines()
            for number, line in enumerate(lines):
                if not line.strip():
                    continue
                depth = len(line) - len(line.lstrip(" "))
                if indent is None:
                    indent = depth
                if depth < indent:
                    if not all(not s.strip() or s.lstrip().startswith("#") for s in lines[number:]):
                        raise ValueError(f"{entry} description 缩进不一致")
                    rest = "\n".join(lines[:number]).rstrip()
                    break
            description += "\n" + rest
            value = rest.strip()
        elif rest:
            raise ValueError(f"{entry} 多行 description 请使用块标量")
        else:
            value = description.strip("\"'").strip()
        if not value or value.lower() in {"null", "~", "false", "true", "[]", "{}"}:
            raise ValueError(f"{entry} description 应有文字")
        catalog[package] = f"name: {package}\ndescription: {description}\n\n"
    return catalog


def check_skill_files(files: dict[str, bytes]) -> int:
    """Check discovery metadata, default prompts and local assets in the same tree."""
    catalog = skill_catalog(files)

    for name, content in files.items():
        if not name.startswith("skills/") or name.count("/") < 2:
            continue
        package = name.split("/")[1]
        if name.endswith("/agents/openai.yaml"):
            config = content.decode()
            prompts = re.findall(r"^[ \t]*default_prompt:[ \t]*(.*)$", config, re.M)
            if prompts and (len(prompts) != 1 or package not in
                            re.findall(r"\$([a-zA-Z0-9_-]+)", without_comment(prompts[0]))):
                raise ValueError(f"{name} 默认提示应指向 ${package}")
            paths = re.findall(r"^[ \t]*icon_(?:small|large):[ \t]*([^\s#]+)", config, re.M)
        elif name.endswith(".md"):
            page = content.decode()
            paths = re.findall(r"\bscripts/[\w.-]+\.(?:py|mjs)\b", page)
            paths += re.findall(r"`(?:\./)?(references/[\w./-]+\.md)`", prose(page))
        else:
            continue
        for path in paths:
            relative = path.strip("\"'").removeprefix("./")
            if f"skills/{package}/{relative}" not in files:
                raise ValueError(f"{name} 缺少包内资源 {relative}")
    return len(catalog)


def public_files(staged: bool, *, catalog_only: bool = False) -> dict[str, bytes]:
    extra = () if staged else ("--others", "--exclude-standard")
    roots = ("skills/",) if catalog_only else (
        "README.md", "AGENTS.md", "LICENSE.md", "PROJECT-RIGHTS.md", "THIRD-PARTY.md",
        "docs/", "registry/", "tools/", "latest/", "skills/")
    names = git("ls-files", "-z", "--cached", *extra, "--", *roots)
    files = {}
    for name in names.decode().split("\0"):
        if not name or (not staged and not (ROOT / name).is_file()):
            continue
        inspect = name.endswith(".md") or name.startswith("skills/")
        if catalog_only:
            inspect = name.endswith("/SKILL.md")
        files[name] = read_file(name, staged) if inspect else b""
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="核对公开文档的仓库内链接和 Skill 资源")
    parser.add_argument("--staged", action="store_true", help="只检查暂存区")
    parser.add_argument("--skill-catalog", action="store_true", help="仅导出试读用的 Skill 名称与描述")
    try:
        args = parser.parse_args()
        inventory = public_files(args.staged, catalog_only=args.skill_catalog)
        if args.skill_catalog:
            sys.stdout.buffer.write("".join(skill_catalog(inventory).values()).encode())
        else:
            print(f"已核对 {check_links(inventory)} 处仓库内链接和 {check_skill_files(inventory)} 个 Skill")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
