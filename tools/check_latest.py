"""Verify the published latest/ directory against its selected Git source."""

import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import PurePosixPath
import re
import subprocess
import sys

from check_links import check_links
from repository import ROOT, git, read_file, read_source, require_commit


MANIFEST = "latest/manifest.json"
VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")


def unique_fields(pairs: list) -> dict:
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"发布清单包含重复字段：{key}")
        fields[key] = value
    return fields


def version_key(version: str) -> tuple[int, ...]:
    if not isinstance(version, str) or not VERSION.fullmatch(version):
        raise ValueError("正式版本必须为 X.Y.Z，不含前缀、前导零、预发布号或构建信息")
    return tuple(map(int, version.split(".")))


def validate_metadata(version: str, released_at: str) -> None:
    version_key(version)
    if not isinstance(released_at, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", released_at):
        raise ValueError("released_at 必须为北京时间日期 YYYY-MM-DD")
    if date.fromisoformat(released_at) > datetime.now(timezone(timedelta(hours=8))).date():
        raise ValueError("发布日期不能晚于北京时间今天")


def parse_manifest(raw: bytes) -> dict:
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
    # Only the pre-release empty sentinel ever used the old format.
    if data == {"source_commit": None, "files": {}}:
        return {"version": None, "released_at": None, **data}
    if not isinstance(data, dict) or set(data) != {"version", "released_at", "source_commit", "files"}:
        raise ValueError("发布清单应包含 version、released_at、source_commit 和 files")
    if not isinstance(data["files"], dict):
        raise ValueError("files 应按规范路径登记 SHA-256")
    if data["files"]:
        validate_metadata(data["version"], data["released_at"])
    elif any(data[key] is not None for key in ("version", "released_at", "source_commit")):
        raise ValueError("空清单的版本、发布日期和源提交必须均为 null")
    return data


def check_history(manifest: dict, *, new_release: bool = False) -> None:
    """A revert can restore an exact historical manifest, never recycle its version."""
    version = manifest["version"]
    seen = False
    newer = False
    commits = git("log", "--format=%H", "--", MANIFEST).decode().splitlines()
    for commit in commits:
        previous = parse_manifest(read_source(commit, MANIFEST))
        if not previous["files"]:
            continue
        if previous["version"] == version:
            if previous != manifest:
                raise ValueError(f"历史版本 {version} 已绑定其他清单，不能改绑")
            seen = True
        elif version_key(previous["version"]) > version_key(version) or previous["released_at"] > manifest["released_at"]:
            newer = True
    tag = f"standards/v{version}"
    tagged = git("tag", "--list", tag).strip()
    if new_release and (seen or tagged):
        raise ValueError(f"版本 {version} 已占用，恢复旧版请按回退流程操作")
    if tagged:
        target = git("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}").decode().strip()
        require_commit(target)
        if not seen or parse_manifest(read_source(target, MANIFEST)) != manifest:
            raise ValueError(f"正式标签 {tag} 与发布清单不符")
    if newer and not seen:
        raise ValueError("新版本必须高于已发布版本，发布日期不得倒退")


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
    manifest = parse_manifest(read_file(MANIFEST, staged))
    source = manifest["source_commit"]
    files = manifest["files"]
    if release and not files:
        raise ValueError("正式发布清单不能为空")

    expected = {"latest/README.md", MANIFEST}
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
    if not files:
        return "latest/ 尚无正式发布"
    check_history(manifest)
    return (f"latest/ {manifest['version']}（{manifest['released_at']}）"
            f"与源提交 {source} 的 {len(files)} 份文件一致")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="核对 latest/ 与发布清单")
    parser.add_argument("--staged", action="store_true", help="核对将要提交的暂存区版本")
    parser.add_argument("--release", action="store_true", help="正式发布时要求清单非空")
    options = parser.parse_args()
    try:
        print(check(options.staged, options.release))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
