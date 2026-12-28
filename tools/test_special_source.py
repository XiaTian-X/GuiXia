"""专项来源的本地 Git 和模拟 HTTPS 测试。"""

from io import BytesIO
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.request import HTTPSHandler
from urllib.response import addinfourl

import special_release as release
from special_source import GitHubSource, GitSource, MANIFEST, RAW


class LocalSource(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.env = dict(PATH=os.environ.get("PATH", os.defpath), HOME=str(self.root),
                        GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "-q")
        self.git("config", "user.name", "Local Test")
        self.git("config", "user.email", "test@example.invalid")
        (self.root / "data").mkdir()
        self.name = "data/例 子.txt"
        self.file = self.root / self.name
        self.file.write_bytes(b"first\r\n")
        (self.root / "link").symlink_to(self.name)
        self.git("add", "--all")
        self.git("commit", "-qm", "sample")
        self.first = self.git("rev-parse", "HEAD")
        self.source = GitSource(self.root)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, env=self.env, text=True).strip()

    def test_pinned_original_ignores_overrides_and_dirty_workspace(self):
        self.file.write_bytes(b"second")
        self.git("commit", "-qam", "change")
        second = self.git("rev-parse", "HEAD")
        self.git("replace", self.first, second)
        self.file.write_bytes(b"third")
        with patch.dict(os.environ, GIT_DIR="/not-the-repo", GIT_INDEX_FILE="/not-the-index",
                        GIT_OBJECT_DIRECTORY="/missing"):
            self.assertEqual(self.source.read(self.first, self.name), b"first\r\n")
            self.assertEqual(self.source.read(second, self.name), b"second")
            self.assertEqual(self.source.read(self.first, self.name), b"first\r\n")
        self.assertEqual(self.file.read_bytes(), b"third")
        with patch.object(release, "LIMIT", 4), self.assertRaises(ValueError):
            self.source.read(self.first, self.name)

    def test_reject_noncommits_and_nonfiles(self):
        self.git("tag", "-am", "tag", "sample")
        for ref in ("HEAD", "main", self.first[:10], self.first.upper(), "0" * 40,
                    self.git("rev-parse", "sample"), self.git("rev-parse", "HEAD^{tree}"),
                    self.git("rev-parse", "HEAD:" + self.name)):
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                self.source.read(ref, self.name)
        for path in ("link", "data", "missing", "../data", self.name + "/"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.source.read(self.first, path)
        with self.assertRaises(ValueError):
            GitSource(self.root / "data").read(self.first, self.name)


class HostedSource(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, no_proxy="*"))
        self.http = self.enterContext(patch.object(HTTPSHandler, "https_open"))
        self.source = GitHubSource()
        self.commit = "a" * 40

    def reply(self, status=200, data=b"abc", **headers):
        def respond(req):
            response = addinfourl(BytesIO(data), headers, req.full_url, status)
            response.msg = str(status)
            return response
        self.http.side_effect = respond

    def test_fixed_host_and_encoded_path(self):
        self.reply()
        self.assertEqual(self.source.read("main", MANIFEST), b"abc")
        self.assertEqual(self.http.call_args.args[0].full_url, RAW + "main/" + MANIFEST)
        self.assertEqual(self.source.read(self.commit, "data/例 #?%.md"), b"abc")
        req = self.http.call_args.args[0]
        self.assertEqual(req.full_url, RAW + self.commit + "/data/%E4%BE%8B%20%23%3F%25.md")
        self.assertTrue(0 < req.timeout <= 30)

    def test_invalid_targets_never_requested(self):
        for ref, path in (("main", "other"), ("HEAD", MANIFEST), ("a" * 39, MANIFEST),
                          (self.commit, "//other"), (self.commit, "https://example.invalid"),
                          (self.commit, "../item"), (self.commit, "a\\b"), (self.commit, "a/./b")):
            with self.subTest(ref=ref, path=path), self.assertRaises(ValueError):
                self.source.read(ref, path)
        self.http.assert_not_called()

    def test_no_redirects_or_partial_bodies(self):
        for status in (301, 302, 307, 308, 404, 206):
            self.http.reset_mock()
            self.reply(status, location="https://elsewhere.invalid/forbidden")
            with self.subTest(status=status), self.assertRaises(ValueError):
                self.source.read("main", MANIFEST)
            self.http.assert_called_once()
        for length in (None, "1", "999", "invalid"):
            self.reply(**({"Content-Length": length} if length else {}))
            with patch.object(release, "LIMIT", 2), self.assertRaises(ValueError):
                self.source.read("main", MANIFEST)
        self.http.side_effect = TimeoutError()
        with self.assertRaisesRegex(ValueError, "^github-unavailable$"):
            self.source.read("main", MANIFEST)


if __name__ == "__main__":
    unittest.main()
