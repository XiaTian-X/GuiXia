"""Preview or prepare a complete latest/ snapshot from one Git commit."""

import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from check_latest import MANIFEST, check, check_history, load_sources, parse_manifest, validate_metadata, version_key
from repository import ROOT, read_file


def write_snapshot(changes: dict[str, bytes | None], previous: dict[str, str]) -> None:
    # Update the manifest last. Keep backups until the entire snapshot passes.
    with TemporaryDirectory(dir=ROOT) as scratch, ExitStack() as undo:
        for index, (name, content) in enumerate(changes.items()):
            target = ROOT / "latest" / name
            if target.resolve() != target:
                raise ValueError(f"发布路径包含符号链接：{name}")

            if name in previous:
                current = read_file(f"latest/{name}")
                if hashlib.sha256(current).hexdigest() != previous[name]:
                    raise ValueError(f"校验后文件已变化：{name}")
                backup = Path(scratch) / f"{index}.old"
                shutil.copy2(target, backup)
                undo.callback(backup.replace, target)
            elif os.path.lexists(target):
                raise ValueError(f"新增路径已被占用：{name}")

            if content is None:
                target.unlink()
                continue

            pending = Path(scratch) / f"{index}.new"
            pending.write_bytes(content)
            directory = ROOT / "latest"
            for part in Path(name).parts[:-1]:
                directory /= part
                if not directory.exists():
                    directory.mkdir()
                    undo.callback(directory.rmdir)
            if name in previous:
                pending.replace(target)
            else:
                # The link fails atomically if another writer created the file.
                os.link(pending, target)
                undo.callback(target.unlink)

        result = check(release=True)
        undo.pop_all()
    print(result)


def prepare(source: str, paths: list[str], write: bool, allow_remove: bool, version: str, released_at: str) -> None:
    validate_metadata(version, released_at)
    original = read_file(MANIFEST)
    check()
    previous = parse_manifest(original)
    old_files = previous["files"]
    contents = load_sources(source, paths)
    files = {name: hashlib.sha256(contents[name]).hexdigest() for name in sorted(contents)}
    manifest = {"version": version, "released_at": released_at, "source_commit": source, "files": files}
    print(f"版本：{previous['version'] or '尚未发布'} → {version}，发布日期：{released_at}")
    print(f"源提交：{previous['source_commit'] or '尚未发布'} → {source}")
    if previous == manifest:
        print("当前副本和清单已与所选版本一致")
        return
    if previous["files"]:
        if version_key(version) <= version_key(previous["version"]) or released_at < previous["released_at"]:
            raise ValueError("请递增版本且勿提前发布日期。同号只能重复生成相同的清单")
    check_history(manifest, new_release=True)

    changes = {}
    for name, digest in files.items():
        if old_files.get(name) != digest:
            print("修改" if name in old_files else "新增", name)
            changes[name] = contents[name]
    removed = old_files.keys() - files.keys()
    for name in sorted(removed):
        print("撤下", name)
        changes[name] = None

    if not write:
        print("预览结束。写入需加 --write" + (" --allow-remove" if removed else ""))
        return
    if removed and not allow_remove:
        raise ValueError("请核对全部撤下项，确认后加 --allow-remove")

    changes["manifest.json"] = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()
    write_snapshot(changes, {**old_files, "manifest.json": hashlib.sha256(original).hexdigest()})


def main() -> None:
    parser = argparse.ArgumentParser(description="从已确认的 Git 提交生成 latest/，默认只预览")
    parser.add_argument("--source", required=True, help="完整的源提交哈希")
    parser.add_argument("--version", required=True, help="规范正式版本 X.Y.Z")
    parser.add_argument("--released-at", required=True, help="本次发布日期 YYYY-MM-DD（北京时间）")
    parser.add_argument("paths", nargs="+", help="本次发布的全部规范路径，含沿用的文件及依赖")
    parser.add_argument("--write", action="store_true", help="写入本地 latest/ 目录")
    parser.add_argument("--allow-remove", action="store_true", help="允许撤下未列入本次清单的旧规范")
    args = parser.parse_args()
    with ExitStack() as cleanup:
        if args.write:
            lock = ROOT / ".guixia-publish.lock"
            lock.mkdir()
            cleanup.callback(lock.rmdir)
        prepare(args.source, args.paths, args.write, args.allow_remove, args.version, args.released_at)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
