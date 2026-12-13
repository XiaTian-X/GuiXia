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


def check_links(files: dict[str, bytes]) -> int:
    """Resolve links only against the given files, never against a second tree."""
    pages = {
        name: prose(data.decode("utf-8"))
        for name, data in files.items() if name.endswith(".md")
    }
    anchors = {name: heading_ids(page) for name, page in pages.items()}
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
                if name.startswith("skills/") and target.split("/")[:2] != name.split("/")[:2]:
                    errors.append(f"{name}:{number} 相对链接超出 Skill 目录 {link}")
                elif target not in files:
                    errors.append(f"{name}:{number} 缺少链接目标 {link}")
                elif url.fragment and unquote(url.fragment) not in anchors.get(target, set()):
                    errors.append(f"{name}:{number} 找不到锚点 {link}")
    if errors:
        raise ValueError("\n".join(errors))
    return count


def check_skill_files(files: dict[str, bytes]) -> int:
    """Check package IDs and literal asset paths used by the public Skills."""
    packages = {name.split("/")[1] for name in files if name.startswith("skills/") and name.count("/") >= 2}
    for package in sorted(packages):
        entry = f"skills/{package}/SKILL.md"
        text = files.get(entry, b"").decode("utf-8")
        header = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
        if not header or not re.search(rf"^name:\s*{re.escape(package)}\s*$", header[1], re.M):
            raise ValueError(f"{entry} 缺失或 name 与目录不一致")

    for name, content in files.items():
        if not name.startswith("skills/"):
            continue
        if name.endswith("/agents/openai.yaml"):
            paths = re.findall(r"^\s*icon_(?:small|large):\s*([^\s#]+)", content.decode(), re.M)
        elif name.endswith(".md"):
            paths = re.findall(r"\bscripts/[\w.-]+\.(?:py|mjs)\b", content.decode())
        else:
            continue
        package = name.split("/")[1]
        for path in paths:
            relative = path.strip("\"'")
            if f"skills/{package}/{relative}" not in files:
                raise ValueError(f"{name} 缺少包内资源 {relative}")
    return len(packages)


def public_files(staged: bool) -> dict[str, bytes]:
    extra = () if staged else ("--others", "--exclude-standard")
    names = git("ls-files", "-z", "--cached", *extra, "--", "README.md", "AGENTS.md",
                "LICENSE.md", "PROJECT-RIGHTS.md", "THIRD-PARTY.md",
                "docs/", "registry/", "tools/", "latest/", "skills/")
    files = {}
    for name in names.decode().split("\0"):
        if not name or (not staged and not (ROOT / name).is_file()):
            continue
        inspect = name.endswith((".md", "/agents/openai.yaml"))
        files[name] = read_file(name, staged) if inspect else b""
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="核对公开文档的仓库内链接和 Skill 资源")
    parser.add_argument("--staged", action="store_true", help="只检查暂存区")
    try:
        inventory = public_files(parser.parse_args().staged)
        print(f"已核对 {check_links(inventory)} 处仓库内链接和 {check_skill_files(inventory)} 个 Skill")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
