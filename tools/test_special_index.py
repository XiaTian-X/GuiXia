"""用虚构的两代正式格式和离线 Git 源检验专项发布、回退及发现。"""

from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import special_index as idx
import special_release as pkg
import test_special_release as sample


CLI = Path(idx.__file__)
PACK = Path(pkg.__file__)
STD = ["--standard", "demo"]
BOTH = [*STD, "--skill", "apply-demo"]


class Lifecycle(unittest.TestCase):
    @classmethod
    def call(cls, *args, reject=False):
        result = subprocess.run(args, env=cls.env, cwd=cls.home, input=b"", capture_output=True, timeout=35)
        if (result.returncode == 0) == reject or b"Traceback" in result.stderr:
            raise AssertionError((args, result.stderr[-500:]))
        return result.stdout

    @classmethod
    def run_cli(cls, *args, reject=False):
        raw = cls.call(sys.executable, "-B", CLI, *args, reject=reject)
        if not reject:
            return json.loads(raw)

    @classmethod
    def setUpClass(cls):
        cls.home = Path(cls.enterClassContext(TemporaryDirectory())).resolve()
        cls.env = dict(HOME=str(cls.home), TMPDIR=str(cls.home), PATH=os.defpath,
                       GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="")
        cls.repo = cls.home / "repository"
        cls.git = ("git", "-C", cls.repo, "-c", "user.name=Tester", "-c", "user.email=test@example.invalid")
        cls.repo.mkdir()
        cls.call(*cls.git, "init", "-q", "--template=")
        cls.blank = cls.home / "initial"
        cls.run_cli("init", "--out", cls.blank)
        cls.latest = cls.blank
        cls.packs = {}
        cls.one = cls.publish("standard", "1.0.0")
        cls.pair = cls.publish("skill", "1.0.0", "1.0.0")
        cls.ahead = cls.publish("standard", "1.1.0")
        cls.revised = cls.publish("skill", "1.0.1", "1.0.0")
        cls.updated = cls.publish("skill", "1.1.0", "1.1.0")

    @classmethod
    def publish(cls, kind, version, dep=None):
        key = "apply-demo" if dep else "demo"
        base = cls.repo / ("skills/apply-demo" if dep else "docs/special/demo")
        base.mkdir(parents=True, exist_ok=True)
        plan = dict(id=key, version=version, probe="intro")
        flags, opt = [], []
        if not dep:
            (base / "render.py").write_bytes(sample.READER)
            data = dict(id=key, edition=version, title="Example", rules={"intro":version, "end":"End"})
            (base / "example.json").write_bytes(pkg.encode(data))
            plan.update(protocol=3, reader="render.py", rules="example.json",
                        files={n: sample.digest(base / n) for n in ["render.py", "example.json"]})
            opt = ["--name", "合成示例"]
        else:
            (base / "scripts").mkdir(exist_ok=True)
            (base / "scripts/ask.py").write_bytes(sample.ASK)
            (base / "SKILL.md").write_bytes(sample.SKILL + version.encode() + b"\n")
            package = cls.packs["standard", dep]
            plan.update(entry="scripts/ask.py", standard=dict(id="demo", version=dep, protocol=3,
                        manifest_sha256=sample.digest(package / "release.json")),
                        files={n: sample.digest(base / n) for n in ["SKILL.md", "scripts/ask.py"]})
            flags = ["--standard", package]
        package = cls.home / (kind + version)
        recipe = cls.home / "recipe.json"
        recipe.write_bytes(pkg.encode(plan))
        result = json.loads(cls.call(sys.executable, "-B", PACK, kind, "--release", "--source", base,
                                     "--plan", recipe, "--out", package, *flags))
        receipt = cls.repo / idx.receipt_path(kind, key, version)
        receipt.parent.mkdir(parents=True)
        raw = (package / "release.json").read_bytes()
        receipt.write_bytes(raw)
        _, files = pkg.verify(package, result["manifest_sha256"], pkg.RELEASE)
        for name, data in files.items():
            if not dep and name in idx.GENERATED:
                continue
            target = base / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        cls.call(*cls.git, "add", "--", "docs", *(["skills"] if dep else []))
        cls.call(*cls.git, "commit", "-qm", kind + version)
        commit = cls.call(*cls.git, "rev-parse", "HEAD").decode().strip()
        target = package / "index.json"
        cls.run_cli("add", "--repo", cls.repo, "--index", cls.latest, "--out", target,
                    "--package", package, "--sha256", result["manifest_sha256"], "--source-commit", commit,
                    "--date", "2025-05-24", "--current", *opt)
        cls.latest = target
        cls.packs[kind, version] = package
        return target

    def setUp(self):
        self.out = Path(self.enterContext(TemporaryDirectory(dir=self.home)))

    def resolve(self, path, *args, **kw):
        return self.run_cli("resolve", "--index", path, *args, **kw)

    def test_formal_entry_and_channel_boundaries(self):
        base = CLI.parents[1] / idx.MANIFEST
        self.run_cli("check", "--index", base)
        self.run_cli("check", "--index", self.blank, "--nonempty", reject=True)
        self.run_cli("check", "--index", self.updated, "--preview", reject=True)
        duplicate = self.out / "duplicate"
        duplicate.write_text('{"format":"special-manifest-1","scope":"release","standards":{},'
                             '"standards":{}}')
        self.run_cli("check", "--index", duplicate, reject=True)
        data = json.loads(self.one.read_bytes())
        group = idx.series(data, "demo")
        record = group["releases"]["1.0.0"]
        for bad in ({"released_at": "9999-12-31"}, {"released_at": "2025-02-29"},
                    {"source_commit": "HEAD"}, {"manifest_sha256": "../bad"}):
            with self.subTest(change=bad), self.assertRaises(ValueError):
                group["releases"]["1.0.0"] = record | bad
                idx.validate(data, pkg.RELEASE)
        group.update(current="v0.1-draft.15", releases={"v0.1-draft.15": record})
        with self.assertRaises(ValueError):
            idx.validate(data, pkg.RELEASE)

    def test_lifecycle_with_independent_sources(self):
        self.assertEqual(self.run_cli("check", "--repo", self.repo, "--index", self.updated,
                                      "--nonempty", "--previous", self.pair)["releases"], 5)
        self.resolve(self.one, *BOTH, reject=True)
        self.assertEqual(self.resolve(self.ahead, *STD)["standard"]["version"], "1.1.0")
        chosen = self.resolve(self.ahead, *BOTH)
        self.assertEqual(chosen["standard"]["version"], "1.0.0")
        self.assertNotEqual(chosen["standard"]["source_commit"], chosen["skill"]["source_commit"])
        self.resolve(self.ahead, *BOTH, "--standard-version", "1.1.0", reject=True)
        self.assertEqual(self.resolve(self.revised, *BOTH)["skill"]["version"], "1.0.1")
        self.assertEqual(self.resolve(self.updated, *BOTH)["standard"]["version"], "1.1.0")
        self.resolve(self.updated, *BOTH, "--standard-version", "1.0.0", reject=True)
        self.resolve(self.updated, *BOTH, "--standard-version", "1.0.0", "--skill-version", "1.1.0",
                     reject=True)
        pin = chosen["standard"]["manifest_sha256"]
        locked = self.resolve(self.updated, *BOTH, "--skill-version", "1.0.0", "--standard-sha256", pin)
        self.assertEqual(locked["skill"], chosen["skill"])
        self.resolve(self.updated, *BOTH, "--standard-sha256", pin, reject=True)
        self.resolve(self.updated, *BOTH, "--skill-major", "2", reject=True)
        self.resolve(self.updated, *BOTH, "--index-sha256", "0" * 64, reject=True)

    def test_rollback_is_per_object(self):
        first, second = self.out / "s", self.out / "sk"
        self.run_cli("recommend", "--repo", self.repo, "--index", self.updated, *STD,
                     "--version", "1.0.0", "--out", first)
        self.assertEqual(self.resolve(first, *STD)["standard"]["version"], "1.0.0")
        self.assertEqual(self.resolve(first, *BOTH)["skill"]["version"], "1.1.0")
        self.run_cli("recommend", "--repo", self.repo, "--index", first, *BOTH,
                     "--version", "1.0.1", "--out", second)
        result = self.resolve(second, *BOTH)
        self.assertEqual(result["skill"]["version"], "1.0.1")
        self.assertEqual(result["standard"]["version"], "1.0.0")
        self.run_cli("check", "--index", second, "--previous", self.updated)
        dest = self.out / "got"
        self.run_cli("fetch", "--repo", self.repo, "--index", second, *BOTH, "--part", "skill", "--to", dest)
        self.assertIn("1.0.1", (dest / "apply-demo/SKILL.md").read_text())
        self.run_cli("fetch", "--repo", self.repo, "--index", self.updated, *BOTH, "--part", "skill",
                     "--to", dest, reject=True)
        self.assertIn("1.0.1", (dest / "apply-demo/SKILL.md").read_text())

    def test_withdraw_block_dependencies_without_silent_fallback(self):
        target = self.out / "recalled"
        self.run_cli("withdraw", "--index", self.updated, *STD, "--version", "1.1.0",
                     "--reason", "test", "--out", target)
        self.run_cli("check", "--index", target, "--previous", self.updated)
        self.run_cli("check", "--index", self.updated, "--previous", target, reject=True)
        self.resolve(target, *STD, reject=True)
        self.resolve(target, *BOTH, reject=True)
        self.resolve(target, *BOTH, "--skill-version", "1.1.0", reject=True)
        self.resolve(target, *BOTH, "--skill-version", "1.0.1")
        self.run_cli("recommend", "--index", target, "--repo", self.repo, *BOTH, "--version", "1.1.0",
                     "--out", self.out / "forbidden", reject=True)
        for flags in (["withdraw","--reason","test"],["recommend","--repo",self.repo]):
            self.run_cli(*flags, "--index", self.updated, *STD, "--skill", "", "--version", "1.0.0",
                         "--out", self.out / "invalid", reject=True)
            self.assertFalse((self.out / "invalid").exists())

    def test_skill_only_withdrawal_and_stale_index(self):
        known = self.out / "known"
        self.run_cli("withdraw", "--index", self.updated, *BOTH, "--version", "1.1.0",
                     "--reason", "test", "--out", known)
        self.run_cli("check", "--index", known, "--repo", self.repo, "--previous", self.updated)
        self.assertEqual(self.resolve(known, *STD)["standard"]["version"], "1.1.0")
        self.run_cli("fetch", "--index", known, "--repo", self.repo, *STD, "--part", "rules",
                     "--to", self.out / "still-usable")
        self.resolve(known, *BOTH, reject=True)
        self.resolve(known, *BOTH, "--skill-version", "1.1.0", reject=True)
        self.resolve(self.updated, *BOTH, "--previous", known, reject=True)
        self.run_cli("fetch", "--index", self.updated, "--previous", known, "--repo", self.repo,
                     *BOTH, "--part", "skill", "--to", self.out / "stale", reject=True)
        self.assertFalse((self.out / "stale").exists())
        # 已锁定的旧摘要不能绕开当前撤回状态。
        prior = self.resolve(self.updated, *BOTH)["skill"]["manifest_sha256"]
        self.resolve(known, *BOTH, "--skill-sha256", prior, "--skill-version", "1.1.0", reject=True)
        with self.assertRaisesRegex(ValueError, "withdrawn"):
            idx.collect(None, json.loads(known.read_bytes()), "demo", "apply-demo", "1.1.0", "skill")

    def test_invalid_history_and_forged_binding(self):
        self.run_cli("check", "--index", self.one, "--previous", self.pair, reject=True)
        old = json.loads(self.updated.read_bytes())
        for key, value in (("source_commit", "0"*40), ("manifest_sha256", "0"*64),
                           ("standard_version", "1.0.0")):
            data = deepcopy(old)
            idx.series(data, "demo", "apply-demo")["releases"]["1.1.0"][key] = value
            changed = self.out / "bad-index"
            changed.write_bytes(pkg.encode(data))
            self.run_cli("check", "--index", changed, "--previous", self.updated, reject=True)
            dest = self.out / "unused"
            self.run_cli("fetch", "--index", changed, "--repo", self.repo, *BOTH, "--part", "skill",
                         "--to", dest, reject=True)
            self.assertFalse(dest.exists())
        folder = self.packs["standard", "1.0.0"]
        with self.assertRaises(ValueError):
            pkg.verify(folder, sample.digest(folder / "release.json"))
        bad = json.loads((folder / "release.json").read_bytes())
        raw = pkg.encode(dict(bad,tree_sha256="0"*64))
        with self.assertRaises(ValueError):
            pkg.parse_receipt(raw, pkg.sha(raw), pkg.RELEASE)

    def test_online_discovery_read_once_and_pin(self):
        git = idx.GitSource(self.repo)
        reads = []
        def fake(commit, path):
            reads.append((commit, path))
            if commit == "main":
                self.assertEqual(path, idx.MANIFEST)
                return self.updated.read_bytes()
            return git.read(commit, path)
        with patch.object(idx, "GitHubSource") as remote:
            remote.return_value.read.side_effect = fake
            dest = self.out / "text"
            args = idx.parser().parse_args(["fetch", "--github", *STD, "--standard-major", "1",
                                            "--part", "text", "--to", str(dest)])
            result = idx.run(args)
            self.assertEqual(result["index_sha256"], sample.digest(self.updated))
            self.assertEqual(len(reads), 3)
            self.assertEqual(reads[0], ("main", idx.MANIFEST))
            self.assertEqual({c for c, p in reads[1:]}, {result["standard"]["source_commit"]})
            self.assertEqual([path.name for path in (dest / "demo").iterdir()], ["example.md"])
            args.preview = True
            with self.assertRaises(ValueError):
                idx.run(args)


if __name__ == "__main__":
    unittest.main()
