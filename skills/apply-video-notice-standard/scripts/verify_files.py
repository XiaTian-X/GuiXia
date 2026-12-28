"""核对获准目录中明确点名的材料。标准输入为 JSON 数组，不扫描或写入作品。"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import sys


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("JSON 字段重复")
    return result


def jobs(data):
    if not isinstance(data, list) or not data:
        raise ValueError("请提供非空材料数组")
    seen = set()
    for item in data:
        if (not isinstance(item, dict) or not {"id", "path"} <= item.keys()
                or item.keys() - {"id", "path", "sha256"}):
            raise ValueError("每项只接受 id、path 及可选 sha256")
        key, name = item["id"], item["path"]
        if (not isinstance(key, str) or not key.strip() or key != key.strip()
                or len(key) > 160 or key in seen):
            raise ValueError("id 须为互不重复的非空短标识")
        seen.add(key)
        if (not isinstance(name, str) or not name.strip() or "\x00" in name or "\\" in name
                or PureWindowsPath(name).drive or ":" in name
                or any(p in ("", ".", "..") for p in name.split("/"))):
            raise ValueError("仅接受用 / 分隔的作品内相对路径")
        if "sha256" in item and (not isinstance(item["sha256"], str)
                                 or not re.fullmatch("[0-9a-f]{64}", item["sha256"])):
            raise ValueError("sha256 应为登记的 64 位小写十六进制摘要")
    return data


def stamp(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def open_local(root, name):
    parts = name.split("/")
    if os.open in os.supports_dir_fd and hasattr(os, "O_NOFOLLOW"):
        # Only descend through real directories. Keep the final descriptor
        # non-blocking until its type is known, including on a replaced path.
        flags = os.O_RDONLY | os.O_NOFOLLOW
        fd = os.open(root, flags | os.O_DIRECTORY)
        try:
            for part in parts[:-1]:
                child = os.open(part, flags | os.O_DIRECTORY, dir_fd=fd)
                os.close(fd)
                fd = child
            info = os.stat(parts[-1], dir_fd=fd, follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode):
                raise OSError("非普通文件")
            target = os.open(parts[-1], flags | os.O_NONBLOCK, dir_fd=fd)
            return os.fdopen(target, "rb")
        finally:
            os.close(fd)
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise OSError("不读取链接")
    if path.resolve(strict=True) != path or not stat.S_ISREG(path.stat().st_mode):
        raise OSError("非普通文件")
    return path.open("rb")


def probe(root, item):
    try:
        stream = open_local(root, item["path"])
    except FileNotFoundError:
        return {"result": "missing"}
    except OSError:
        return {"result": "unreadable"}
    try:
        with stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode):
                return {"result": "unreadable"}
            digest = hashlib.sha256()
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
            if stamp(before) != stamp(os.fstat(stream.fileno())):
                return {"result": "unstable"}
        with open_local(root, item["path"]) as current:
            if stamp(before) != stamp(os.fstat(current.fileno())):
                return {"result": "unstable"}
    except OSError:
        return {"result": "unstable"}
    actual = digest.hexdigest()
    status = "observed"
    if "sha256" in item:
        status = "matched" if item["sha256"] == actual else "different"
    return {"result": status, "sha256": actual, "bytes": before.st_size}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", required=True, type=Path, help="本次获准读取的作品根")
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("作品根必须是目录")
    inputs = jobs(json.load(sys.stdin, object_pairs_hook=unique))
    print(json.dumps({item["id"]: probe(root, item) for item in inputs}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError):
        sys.exit("无法读取作品根或输入")
    except ValueError as exc:
        sys.exit(f"输入有误，{exc}")
