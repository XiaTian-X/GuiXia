"""Verify the published latest/ directory against its selected Git source."""

import argparse
import hashlib
import json
import os
from pathlib import PurePosixPath
import subprocess
import sys

from check_links import check_links
from repository import ROOT, git, read_file, read_source, require_commit


def unique_fields(pairs: list) -> dict:
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"发布清单包含重复字段：{key}")
        fields[key] = value
    return fields


def load_sources(source: str, paths: list[str]) -> dict[str, bytes]:
    """Read a complete release from a single commit, independent of checkout edits."""
    if not paths or len(paths) != len(set(paths)):
        raise ValueError("发布路径列表不能为空或重复")
    require_commit(source)

    contents = {}
    for name in paths:
        path = PurePosixPath(name)
        if (
            path.as_posix() != name
            or path.parent.as_posix() not in {"docs", "docs/templates"}
            or name in {"docs/README.md", "docs/project-index.md"}
            or "\\" in name
            or not name.isprintable()
            or path.suffix != ".md"
        ):
            raise ValueError(f"只允许发布 docs/ 下的规范正文和 docs/templates/ 下的模板：{name}")

        contents[name] = read_source(source, name)
    check_links(contents)
    return contents


def check(staged: bool = False, release: bool = False) -> str:
    read_file("latest/README.md", staged)
    manifest = json.loads(read_file("latest/manifest.json", staged), object_pairs_hook=unique_fields)
    if not isinstance(manifest, dict) or set(manifest) != {"source_commit", "files"}:
        raise ValueError("发布清单应包含 source_commit 和 files")

    source = manifest["source_commit"]
    files = manifest["files"]
    if not isinstance(files, dict):
        raise ValueError("files 应按规范路径登记 SHA-256")
    if not files and source is not None:
        raise ValueError("未发布状态使用 null 源提交和空文件清单")
    if release and not files:
        raise ValueError("正式发布清单不能为空")

    expected = {"latest/README.md", "latest/manifest.json"}
    contents = load_sources(source, list(files)) if files else {}
    for name, content in contents.items():
        checksum = files[name]
        published = f"latest/{name}"
        if read_file(published, staged) != content:
            raise ValueError(f"发布副本与源提交不一致：{name}")
        if hashlib.sha256(content).hexdigest() != checksum:
            raise ValueError(f"发布清单与源文件的 SHA-256 不一致：{name}")
        expected.add(published)

    modes = ("--cached",) if staged else ("--cached", "--others", "--exclude-standard")
    listed = git("ls-files", "-z", *modes, "--", "latest/")
    actual = {item.decode("utf-8") for item in listed.split(b"\0") if item}
    if not staged:
        actual = {name for name in actual if os.path.lexists(ROOT / name)}
    if actual != expected:
        raise ValueError(f"latest/ 文件与清单不一致：{', '.join(sorted(actual ^ expected))}")
    return f"latest/ 与源提交 {source} 的 {len(files)} 份文件一致" if files else "latest/ 尚无正式发布"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="核对 latest/ 与发布清单")
    parser.add_argument("--staged", action="store_true", help="核对将要提交的暂存区版本")
    parser.add_argument("--release", action="store_true", help="正式发布时要求清单非空")
    options = parser.parse_args()
    try:
        print(check(options.staged, options.release))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
