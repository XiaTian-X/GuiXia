"""Exercise the publication commands in fresh, local-only Git repositories."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class PublishTests(unittest.TestCase):
    topic = "docs/topic.md"
    guide = "docs/guide.md"
    day = "2024-02-29"

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        # Running from a Git hook must not target the caller's repository or index.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-q")
        self.git("config", "user.name", "Local Test")
        self.git("config", "user.email", "test@example.invalid")
        for folder in ("tools", "docs", "latest"):
            (self.root / folder).mkdir()
        for script in ("publish.py", "check_latest.py", "check_links.py", "check_delivery.py", "repository.py"):
            shutil.copyfile(Path(__file__).with_name(script), self.root / "tools" / script)
        (self.root / self.topic).write_bytes(b"# Topic\n")
        (self.root / self.guide).write_bytes(b"[Topic](topic.md)\n")
        (self.root / "latest/README.md").write_bytes(b"# Latest\n")
        self.manifest = self.root / "latest/manifest.json"
        self.manifest.write_bytes(b'{"source_commit":null,"files":{}}\n')
        self.source = self.commit("Initial source")

    def git(self, *args):
        return subprocess.check_output(
            ["git", *args], cwd=self.root, env=self.env, text=True
        ).strip()

    def commit(self, message):
        self.git("add", "--all")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def tool(self, script, *args, reject=False):
        result = subprocess.run(
            [sys.executable, "-B", "tools/" + script, *args], cwd=self.root, env=self.env,
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, int(reject), result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stderr

    def publish(self, version="1.0.0", *, day=None, paths=None, write=True, remove=False, reject=False):
        args = ["--source", self.source, "--version", version, "--released-at", day or self.day]
        if write:
            args.append("--write")
        if remove:
            args.append("--allow-remove")
        return self.tool("publish.py", *args, *(paths or [self.topic]), reject=reject)

    def test_first_release_and_revert(self):
        self.tool("check_latest.py")
        self.tool("check_latest.py", "--release", reject=True)
        self.publish(write=False)
        self.assertFalse(self.git("status", "--porcelain"))
        self.publish()
        self.assertEqual(json.loads(self.manifest.read_bytes()), {
            "version": "1.0.0", "released_at": self.day, "source_commit": self.source,
            "files": {self.topic: hashlib.sha256(b"# Topic\n").hexdigest()},
        })
        first = self.commit("First release")
        self.publish()
        self.assertFalse(self.git("status", "--porcelain"))
        self.git("revert", "--no-edit", "HEAD")
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), self.git("rev-parse", self.source + "^{tree}"))
        self.tool("check_latest.py")
        self.tool("check_latest.py", "--release", reject=True)
        self.source = self.git("rev-parse", "HEAD")
        self.publish(day="2024-03-01", reject=True)
        self.assertFalse(self.git("status", "--porcelain"))
        self.assertEqual(self.git("show", first + ":latest/docs/topic.md"), "# Topic")

    def test_candidate_tag_binds_version_source_and_files(self):
        name = "1.0.0-rc.1"
        digest = hashlib.sha256(b"# Topic\n").hexdigest()
        self.git("tag", "-a", "standards/v" + name, self.source, "-m", f"{digest}  {self.topic}")
        self.publish()
        release = self.commit("Release")
        manifest = json.loads(self.manifest.read_bytes())
        check = """
import json, sys
sys.path.insert(0, 'tools')
from check_delivery import check_candidate
try:
    check_candidate(sys.argv[1], json.loads(sys.argv[2]))
except ValueError as error:
    sys.exit(str(error))
"""
        for change in ({}, {"version": "1.0.1"}, {"source_commit": release},
                       {"files": {self.guide: digest}}, {"files": {self.topic: "0" * 64}}):
            with self.subTest(change=change):
                result = subprocess.run(
                    [sys.executable, "-B", "-c", check, name, json.dumps({**manifest, **change})],
                    cwd=self.root, env=self.env, text=True, capture_output=True,
                )
                self.assertEqual(result.returncode, 1 if change else 0, result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_staged_snapshot_is_independent(self):
        (self.root / self.topic).write_bytes(b"Uncommitted draft")
        self.publish()
        copy = self.root / "latest" / self.topic
        self.assertEqual(copy.read_bytes(), b"# Topic\n")
        self.tool("check_latest.py", "--release")
        self.tool("check_latest.py", "--staged", "--release", reject=True)
        self.git("add", "latest")
        copy.write_bytes(b"Changed after staging")
        self.tool("check_latest.py", "--release", reject=True)
        self.tool("check_latest.py", "--staged", "--release")

    def test_tag_occupied_after_preparation(self):
        self.publish()
        self.git("add", "latest")
        self.git("tag", "standards/v1.0.0", self.source)
        self.tool("check_latest.py", "--staged", "--release", reject=True)
        self.publish(reject=True)

    def test_tag_identifies_published_snapshot(self):
        self.publish()
        release = self.commit("Published")
        self.git("tag", "-a", "standards/v1.0.0", release, "-m", "Stable")
        self.tool("check_latest.py", "--release")
        self.publish()

    def test_invalid_metadata_never_writes(self):
        for version in ("1.0", "v1.0.0", "1.0.0-rc.1", "1.0.0+build.1", "1.01.0", "１.0.0"):
            with self.subTest(version=version):
                self.publish(version, reject=True)
        for day in ("2023-02-29", "2024-2-29", "20240229"):
            with self.subTest(day=day):
                self.publish(day=day, reject=True)
        self.assertFalse(self.git("status", "--porcelain"))

    def test_checker_validates_manifest_independently(self):
        self.publish()
        good = json.loads(self.manifest.read_bytes())
        for change in ({"version": "1.0.0-beta.1"}, {"released_at": "2024-04-31"},
                       {"version": None}, {"unexpected": True}, {"files": {self.topic: "0" * 64}}):
            with self.subTest(change=change):
                self.manifest.write_text(json.dumps({**good, **change}), encoding="utf-8")
                self.tool("check_latest.py", "--release", reject=True)
        self.manifest.write_text('{"version":"1.0.0",' + json.dumps(good)[1:], encoding="utf-8")
        self.tool("check_latest.py", "--release", reject=True)

    def test_dependencies_and_removals(self):
        self.publish(paths=[self.guide], reject=True)
        self.assertFalse(self.git("status", "--porcelain"))
        self.publish(paths=[self.guide, self.topic])
        self.commit("Both pages")
        self.publish("2.0.0", reject=True)
        self.assertFalse(self.git("status", "--porcelain"))
        self.publish("2.0.0", remove=True)
        self.assertFalse((self.root / "latest" / self.guide).exists())
        self.tool("check_latest.py", "--release")

    def test_duplicate_paths_are_rejected_even_when_digests_match(self):
        self.publish(paths=[self.topic, self.guide])
        self.commit("Publish both topics")
        self.tool("check_latest.py", "--release")
        self.publish("1.1.0", paths=[self.topic, self.guide], write=False)
        original = self.manifest.read_bytes()
        digest = json.loads(original)["files"][self.guide]
        # Build the duplicate in raw JSON. A dict would discard the first entry.
        for first in (digest, "0" * 64):
            with self.subTest(first=first):
                duplicate = json.dumps({self.guide: first})[1:-1].encode()
                bad = original.replace(b'"files": {', b'"files": {' + duplicate + b',', 1)
                self.assertEqual(bad.count(json.dumps(self.guide).encode()), 2)
                self.assertEqual(json.loads(bad), json.loads(original))
                self.manifest.write_bytes(bad)
                error = f"重复字段：{self.guide}"
                self.assertIn(error, self.tool("check_latest.py", "--release", reject=True))
                self.assertIn(error, self.publish("1.1.0", paths=[self.topic, self.guide], reject=True))
                self.assertEqual(self.manifest.read_bytes(), bad)
                self.assertEqual(self.git("diff", "--name-only"), "latest/manifest.json")

    @unittest.skipUnless(shutil.which("bash") and shutil.which("python3"), "Bash example needs bash and python3")
    def test_upgrade_example_keeps_independent_topics(self):
        # Run the documented preview and write in the same shell, with no remote.
        tools = Path(__file__).parent
        section = (tools / "README.md").read_text(encoding="utf-8").split(
            "### 生成正式副本\n", 1
        )[1].split("\n### ", 1)[0]
        preview, write = re.findall(r"^```bash\n(.*?)^```$", section, re.M | re.S)
        shutil.copyfile(tools / "check_registry.py", self.root / "tools/check_registry.py")
        (self.root / "registry").mkdir()
        (self.root / "registry/projects.toml").write_text(
            '[projects.demo]\ndisplay_name = "Demo"\nname_source = "confirmed"\n'
            'repository = "https://example.org/test/demo"\n', encoding="utf-8",
        )
        self.tool("check_registry.py", "--write")
        # None of these is reachable from topic.md. Include a path requiring quoting.
        independent = ["docs/agent-collaboration.md", "docs/git-workflow.md"]
        others = [*independent, "docs/extra topic.md"]
        for path in others:
            (self.root / path).write_bytes(b"# Independent\n")
        self.source = self.commit("Add independent topics")
        self.publish("1.1.0", paths=[self.topic, *others])
        self.commit("Previous release")
        previous = json.loads(self.manifest.read_bytes())["files"]
        (self.root / self.topic).write_bytes(b"# Revised topic\n")
        self.source = self.commit("Revise only one topic")
        expected = {**previous, self.topic: hashlib.sha256(b"# Revised topic\n").hexdigest()}

        def example(number, *, omit=None, apply=False):
            candidate = f"1.2.0-rc.{number}"
            lines = [f"{digest}  {path}" for path, digest in sorted(expected.items()) if path != omit]
            self.git("tag", "-a", "standards/v" + candidate, self.source, "-m", "\n".join(lines))
            script = re.sub(r"^candidate=.*$", "candidate=" + candidate, preview, flags=re.M)
            if apply:
                script += "\n" + write
            env = {k: v for k, v in self.env.items() if k not in {"BASH_ENV", "ENV"}}
            return subprocess.run(
                ["bash", "--noprofile", "--norc", "-c", script], cwd=self.root, env=env,
                text=True, capture_output=True,
            )

        for number, missing in enumerate(independent, 1):
            with self.subTest(missing=missing):
                incomplete = example(number, omit=missing)
                self.assertNotEqual(incomplete.returncode, 0)
                self.assertIn("候选标签中的规范路径或摘要", incomplete.stderr)
                self.assertFalse(self.git("status", "--porcelain"))
        dry = example(3)
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertFalse(self.git("status", "--porcelain"))
        result = example(4, apply=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        actual = json.loads(self.manifest.read_bytes())
        self.assertEqual(actual["files"], expected)
        self.assertEqual(actual["source_commit"], self.source)
        self.assertEqual(actual["version"], "1.2.0")
        self.assertEqual(set(self.git("diff", "--name-only").splitlines()),
                         {"latest/" + self.topic, "latest/manifest.json"})

    def test_minor_upgrade_keeps_first_release_readable(self):
        self.publish()
        first_release = self.commit("Publish original topic")
        first = json.loads(self.manifest.read_bytes())
        (self.root / self.topic).write_bytes(b"# Topic\n\nAdditional example.\n")
        self.source = self.commit("Extend topic without moving it")
        self.publish("1.1.0", paths=[self.topic, self.guide])
        self.commit("Add optional guide")
        second = json.loads(self.manifest.read_bytes())
        self.assertEqual(set(first["files"]) | {self.guide}, set(second["files"]))

        # A task keeps its original manifest. Only a new task sees the new source.
        for manifest, expected in [(first, b"# Topic\n"), (second, b"# Topic\n\nAdditional example.\n")]:
            self.assertEqual(set(manifest), {"version", "released_at", "source_commit", "files"})
            self.assertRegex(manifest["version"], r"^1\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
            blob = subprocess.check_output(
                ["git", "cat-file", "blob", f"{manifest['source_commit']}:{self.topic}"],
                cwd=self.root, env=self.env,
            )
            self.assertEqual(blob, expected)
            self.assertEqual(hashlib.sha256(blob).hexdigest(), manifest["files"][self.topic])

        self.git("restore", "--source", first_release, "--staged", "--worktree", "--", "latest/")
        self.tool("check_latest.py", "--staged", "--release")
        self.assertEqual(json.loads(self.manifest.read_bytes()), first)
        self.assertFalse((self.root / "latest" / self.guide).exists())

    def test_version_binds_date_files_and_source(self):
        self.publish()
        self.commit("Release")
        self.publish(day="2024-03-01", reject=True)
        self.publish(paths=[self.topic, self.guide], reject=True)
        (self.root / self.topic).write_bytes(b"# Revised topic\n")
        self.source = self.commit("New source")
        self.publish(reject=True)
        self.assertFalse(self.git("status", "--porcelain"))

    def test_numeric_version_order(self):
        self.publish("1.9.0")
        self.commit("Release 1.9")
        self.publish("1.10.0")
        self.commit("Release 1.10")
        self.publish("1.9.1", reject=True)
        self.assertFalse(self.git("status", "--porcelain"))


if __name__ == "__main__":
    unittest.main()
