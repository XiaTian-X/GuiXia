"""从临时 Git 源取得视频规范和配套 Skill，按各自入口完成离线试读。"""

from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.request import HTTPSHandler
from urllib.response import addinfourl

from check_latest import VERSION
from special_source import GitHubSource, RAW


ROOT = Path(__file__).resolve().parents[1]
STANDARD = Path("docs/special/video-notice")
SKILL = Path("skills/apply-video-notice-standard")
TRIO = ("standard.json", "standard.md", "reader.py")
CLI = ROOT / "tools/special_index.py"


def paired_release(plans):
    """按已核准的配方选取渠道，不将混合版本或错误的正式号降为预览。"""
    standard = json.loads((plans / "standard.json").read_bytes())["version"]
    skill = json.loads((plans / "skill.json").read_bytes())
    if skill["standard"]["version"] != standard:
        raise AssertionError("Skill 依赖与规范配方版本不符")
    if VERSION.fullmatch(standard) and VERSION.fullmatch(skill["version"]):
        return True
    if re.fullmatch(r"v[0-9]+\.[0-9]+-draft\.[0-9]+", standard) and re.fullmatch(r"r[0-9]+", skill["version"]):
        return False
    raise AssertionError("规范和 Skill 应同时采用工作稿或三段式正式号")


def snapshot(folder):
    return {p.relative_to(folder).as_posix(): sha256(p.read_bytes()).hexdigest()
            for p in folder.rglob("*") if p.is_file()}


class SpecialAdoption(unittest.TestCase):
    @classmethod
    def invoke(cls, *args, reject=False):
        run = subprocess.run(args, cwd=cls.home, env=cls.env, input=b"", capture_output=True, timeout=40)
        if (run.returncode == 0) == reject or b"Traceback" in run.stderr:
            raise AssertionError((args, run.returncode, run.stderr[-500:]))
        return run.stdout

    @classmethod
    def index(cls, *args, reject=False):
        return cls.invoke(sys.executable, "-B", CLI, *args, reject=reject)

    @classmethod
    def setUpClass(cls):
        cls.home = Path(cls.enterClassContext(TemporaryDirectory())).resolve()
        cls.env = dict(HOME=str(cls.home), TMPDIR=str(cls.home), PATH=os.defpath,
                       GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="")
        cls.repo = cls.home / "本地源"
        cls.repo.mkdir()
        git = ("git", "-C", cls.repo, "-c", "user.name=Offline", "-c", "user.email=test@example.invalid")
        cls.invoke(*git, "init", "-q", "--template=")
        if cls.invoke(*git, "remote"):
            raise AssertionError("隔离仓库不应有远端")

        # 仅复制两套配方指定的源码、已生成的正文和三件固定依赖。
        cls.release = paired_release(ROOT / STANDARD / "plans")
        cls.channel = [] if cls.release else ["--preview"]
        cls.metadata = {}
        for kind, path in (("standard", STANDARD), ("skill", SKILL)):
            plan = STANDARD / "plans" / (kind + ".json")
            cfg = json.loads((ROOT / plan).read_bytes())
            files = list(cfg["files"])
            if kind == "standard":
                files.extend(["standard.md", "README.md"])
            else:
                files.extend("references/standard/" + name for name in TRIO)
            for relative in [plan, *(path / item for item in files)]:
                target = cls.repo / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, target)
            package = cls.home / kind
            extra = ["--standard", cls.home / "standard"] if kind == "skill" else []
            if cls.release:
                extra.append("--release")
            cls.invoke(sys.executable, "-B", ROOT / "tools/special_release.py", kind, "--plan",
                       cls.repo / plan, "--source", cls.repo / path, "--out", package, *extra)
            receipt = (package / "release.json").read_bytes()
            meta = json.loads(receipt)
            cls.metadata[kind] = meta
            location = Path("docs/special/releases") / kind / meta["id"] / meta["version"] / "release.json"
            if cls.release and (ROOT / location).read_bytes() != receipt:
                raise AssertionError(f"正式包外清单与隔离构建不一致 {location}")
            (cls.repo / location).parent.mkdir(parents=True)
            (cls.repo / location).write_bytes(receipt)

        def commit(message):
            cls.invoke(*git, "add", "--", "docs", "skills")
            cls.invoke(*git, "commit", "-qm", message)
            return cls.invoke(*git, "rev-parse", "HEAD").decode().strip()

        reader = cls.repo / STANDARD / "reader.py"
        reader.unlink()
        cls.incomplete = commit("Missing reader")
        shutil.copyfile(ROOT / STANDARD / "reader.py", reader)
        source = commit("Complete input")
        cls.blank = cls.home / "empty.json"
        cls.solo = cls.home / "solo.json"
        cls.both = cls.home / "both.json"
        cls.index("init", *cls.channel, "--out", cls.blank)
        cls.register("standard", cls.blank, source, cls.solo)
        cls.register("skill", cls.solo, source, cls.both)
        # 再用两个不同的提交测试远端定位。保留相同的已核验内容。
        cls.standard_commit = source
        cls.invoke(*git, "commit", "-qm", "Independent Skill source", "--allow-empty")
        cls.skill_commit = cls.invoke(*git, "rev-parse", "HEAD").decode().strip()
        cls.split = cls.home / "split.json"
        cls.register("skill", cls.solo, cls.skill_commit, cls.split)
        # 已登记的源提交仍需在工作区变化和构建产物移走后可读。
        reader.write_bytes(b"raise RuntimeError('wrong source')\n")
        (cls.repo / SKILL / "SKILL.md").unlink()
        (cls.home / "skill").rename(cls.home / "unused-build")
        cls.frozen = snapshot(cls.repo / "docs"), snapshot(cls.repo / "skills")

    @classmethod
    def register(cls, kind, index, source, out, reject=False):
        package = cls.home / kind
        pin = sha256((package / "release.json").read_bytes()).hexdigest()
        name = ["--name", "通用内容提示标识显示规范"] if kind == "standard" else []
        cls.index("add", *cls.channel, "--index", index, "--repo", cls.repo, "--source-commit",
                  source, "--package", package, "--sha256", pin, "--date", "2024-02-29",
                  "--current", *name, "--out", out, reject=reject)

    def tearDown(self):
        self.assertEqual((snapshot(self.repo / "docs"), snapshot(self.repo / "skills")), self.frozen)

    def fetch(self, index, part, *flags, wrong_channel=False, reject=False):
        out = Path(self.enterContext(TemporaryDirectory(dir=self.home))) / "接收"
        preview = self.release if wrong_channel else not self.release
        self.index("fetch", *(["--preview"] if preview else []), "--index", index, "--repo", self.repo,
                   "--standard", STANDARD.name, "--part", part, "--to", out, *flags, reject=reject)
        if reject:
            self.assertFalse(out.exists())
            return
        name = SKILL.name if part == "skill" else STANDARD.name
        files = self.metadata["skill" if part == "skill" else "standard"]["files"]
        names = {"text": ("standard.md",), "rules": ("standard.json",), "reader": TRIO,
                 "skill": files.keys()}[part]
        self.assertEqual(snapshot(out), {name + "/" + n: files[n] for n in names})
        return out / name

    def test_only_requested_material_is_delivered(self):
        version = self.metadata["standard"]["version"]
        for selection in ((), ("--standard-version", version)):
            self.fetch(self.solo, "text", *selection)
            self.fetch(self.both, "rules", *selection)
        self.fetch(self.solo, "skill", "--skill", SKILL.name, reject=True)
        self.fetch(self.both, "reader", wrong_channel=True, reject=True)
        self.fetch(self.both, "skill", "--skill", SKILL.name, wrong_channel=True, reject=True)

    def test_registered_sources_match_nonempty_history(self):
        result = json.loads(self.index("check", *self.channel, "--index", self.both, "--repo", self.repo,
                                       "--previous", self.blank, "--nonempty"))
        self.assertEqual(result["scope"], "release" if self.release else "internal-preview")
        self.assertEqual(result["releases"], 2)
        self.assertEqual(result["checked"], "sources")
        self.assertEqual(result["index_sha256"], sha256(self.both.read_bytes()).hexdigest())

    def test_incomplete_source_rejected_before_publication(self):
        failed = self.home / "invalid.json"
        self.register("standard", self.blank, self.incomplete, failed, reject=True)
        self.assertFalse(failed.exists())

    def test_github_paths_use_only_selected_commits_and_parts(self):
        from special_index import collect

        # 从已验本地索引出发，仅模拟取得指定提交的文件，不向外部服务发请求。
        index = json.loads(self.split.read_bytes())
        std = self.metadata["standard"]
        skill = self.metadata["skill"]
        files, receipts = {}, {}
        for meta, commit, root, names in (
                (std, self.standard_commit, STANDARD, TRIO),
                (skill, self.skill_commit, SKILL, skill["files"])):
            base = RAW + commit + "/"
            receipt = f"docs/special/releases/{meta['kind']}/{meta['id']}/{meta['version']}/release.json"
            receipts[meta["kind"]] = base + receipt
            files[base + receipt] = (self.repo / receipt).read_bytes()
            for name in names:
                files[base + (root / name).as_posix()] = (ROOT / root / name).read_bytes()

        std_base = RAW + self.standard_commit + "/"
        skill_base = RAW + self.skill_commit + "/"
        std_receipt = receipts["standard"]
        text = std_base + (STANDARD / "standard.md").as_posix()
        rules = std_base + (STANDARD / "standard.json").as_posix()
        expected = [receipts["skill"], std_receipt]
        expected.extend(skill_base + (SKILL / n).as_posix() for n in sorted(skill["files"]))
        requests = []

        def respond(req):
            requests.append(req.full_url)
            response = addinfourl(BytesIO(files[req.full_url]), {}, req.full_url, 200)
            response.msg = "OK"
            return response

        with patch.dict(os.environ, no_proxy="*"), patch.object(HTTPSHandler, "https_open", side_effect=respond):
            collect(GitHubSource(), index, STANDARD.name, None, std["version"], "text")
            self.assertEqual(requests, [std_receipt, text])
            requests.clear()
            collect(GitHubSource(), index, STANDARD.name, SKILL.name, skill["version"], "skill")
            self.assertEqual(requests, expected)
            for url in (std_receipt, rules):
                with self.subTest(url=url), patch.dict(files, {url: files[url] + b" "}):
                    requests.clear()
                    with self.assertRaises(ValueError):
                        collect(GitHubSource(), index, STANDARD.name, None, std["version"], "rules")
                    self.assertEqual(requests, [std_receipt] if url == std_receipt else [std_receipt, rules])

    def test_independent_design_and_production(self):
        edition = self.metadata["standard"]["version"]
        design = self.fetch(self.solo, "reader", "--standard-version", edition)
        production = self.fetch(self.both, "skill", "--skill", SKILL.name, "--standard-version",
                                edition, "--skill-version", self.metadata["skill"]["version"])
        # 仅在确认与已核准本地源码逐字节一致后，由测试显式调用读取器。
        for name in TRIO:
            self.assertEqual((design / name).read_bytes(), (ROOT / STANDARD / name).read_bytes())
        self.assertEqual(snapshot(production), self.metadata["skill"]["files"])
        for name in snapshot(production):
            self.assertEqual((production / name).read_bytes(), (ROOT / SKILL / name).read_bytes())
        before = snapshot(design), snapshot(production)

        def read(script, *args):
            raw = self.invoke(sys.executable, "-I", "-B", "-S", script, *args, "--level", "core")
            result = json.loads(raw)
            self.assertEqual(result["edition"], edition)
            self.assertEqual(result["source"], self.metadata["standard"]["files"]["standard.json"])
            return result

        query = ("--id", "channels", "--id", "sensory", "--id", "recovery", "--id", "packaging")
        icon = read(design / "reader.py", *query)
        self.assertTrue({"reading", "flash", "packaging"} <= icon["rules"].keys())
        self.assertNotIn("minimum", icon["included"])
        entry = production / "scripts/read_notice.py"
        self.assertEqual(icon, read(entry, *query))
        final = read(entry, "--stage", "final", "--facts", '{"ai":true,"series":true,"notice":true}')
        self.assertTrue({"series", "minimum", "checklist", "packaging"} <= final["rules"].keys())
        self.assertEqual((snapshot(design), snapshot(production)), before)


if __name__ == "__main__":
    unittest.main()
