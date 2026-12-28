"""只读获取规夏原件。调用方另行核对清单、版本和逐文件摘要。"""

from http.client import HTTPException
import os
from pathlib import Path
import re
import subprocess
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, build_opener

import special_release as release


MANIFEST = "docs/special/manifest.json"
RAW = "https://raw.githubusercontent.com/XiaTian-X/GuiXia/"


def _check(commit, path, *, discovery=False):
    if not isinstance(path, str) or not isinstance(commit, str):
        raise ValueError("invalid-source")
    release.clean(path)
    if discovery and (commit, path) == ("main", MANIFEST):
        return
    release.require(re.fullmatch(r"[0-9a-f]{40}", commit), "invalid-commit")


class GitSource:
    def __init__(self, repo: Path):
        self.repo = Path(repo).resolve()
        self._trees = {}

    def _git(self, *args):
        env = dict(PATH=os.environ.get("PATH", os.defpath), GIT_CEILING_DIRECTORIES=str(self.repo.parent),
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_NO_LAZY_FETCH="1",
                   GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0", LC_ALL="C")
        try:
            return subprocess.run(["git", "--no-replace-objects", "--no-optional-locks", *args],
                                  cwd=self.repo, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                                  timeout=30, check=True).stdout
        except (OSError, subprocess.SubprocessError):
            raise ValueError("git-unavailable") from None

    def _inventory(self, commit):
        # ls-tree 也能从标签或树取件，先单独确认原始对象类型。
        release.require(self._git("cat-file", "-t", commit) == b"commit\n", "not-commit")
        files = {}
        for row in self._git("ls-tree", "--full-tree", "-rlz", commit).split(b"\0"):
            if not row:
                continue
            info, name = row.split(b"\t", 1)
            mode, kind, oid, size = info.split()
            if mode in (b"100644", b"100755") and kind == b"blob" and size.isdigit():
                release.require(name not in files, "duplicate-source")
                files[name] = oid.decode("ascii"), int(size)
        return files

    def read(self, commit: str, path: str) -> bytes:
        _check(commit, path)
        if commit not in self._trees:
            self._trees[commit] = self._inventory(commit)
        file = self._trees[commit].get(path.encode())
        release.require(file and file[1] <= release.LIMIT, "invalid-source-file")
        raw = self._git("cat-file", "blob", file[0])
        release.require(len(raw) == file[1], "invalid-source-size")
        return raw


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class GitHubSource:
    def __init__(self):
        self._opener = build_opener(_NoRedirect)

    def read(self, commit: str, path: str) -> bytes:
        _check(commit, path, discovery=True)
        url = RAW + commit + "/" + quote(path, safe="/")
        try:
            with self._opener.open(url, timeout=20) as response:
                release.require(response.status == 200 and response.geturl() == url, "unexpected-response")
                size = response.headers.get("Content-Length")
                if size is not None:
                    release.require(re.fullmatch(r"[0-9]{1,16}", size) and int(size) <= release.LIMIT,
                                    "invalid-source-size")
                data = response.read(release.LIMIT + 1)
                release.require(len(data) <= release.LIMIT and (size is None or len(data) == int(size)),
                                "invalid-source-size")
                return data
        except HTTPError as exc:
            exc.close()
            raise ValueError("github-unavailable") from None
        except (OSError, HTTPException):
            raise ValueError("github-unavailable") from None
