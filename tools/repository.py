"""Git and filesystem access shared by the repository checks."""

from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]


def git(*args: str) -> bytes:
    return subprocess.check_output(("git", "-C", str(ROOT), "--literal-pathspecs", *args))


def read_file(name: str, staged: bool = False) -> bytes:
    if staged:
        entry = git("ls-files", "--stage", "-z", "--", name)
        if entry.split(b" ", 1)[0] not in {b"100644", b"100755"}:
            raise ValueError(f"暂存区中没有普通文件：{name}")
        return git("show", f":{name}")

    path = ROOT / name
    if not path.is_file() or path.resolve() != path:
        raise ValueError(f"工作区中没有普通文件：{name}")
    return path.read_bytes()


def require_commit(source: str) -> None:
    if not isinstance(source, str) or not re.fullmatch(r"[0-9a-f]{40}", source):
        raise ValueError("请指定完整的 Git 提交哈希")
    if git("cat-file", "-t", source).strip() != b"commit":
        raise ValueError("source_commit 必须指向 Git 提交")
    git("merge-base", "--is-ancestor", source, "HEAD")


def read_source(source: str, name: str) -> bytes:
    entry = git("ls-tree", "-z", source, "--", name)
    if entry.split(b" ", 1)[0] not in {b"100644", b"100755"}:
        raise ValueError(f"源提交中没有普通文件：{name}")
    return git("cat-file", "blob", f"{source}:{name}")
