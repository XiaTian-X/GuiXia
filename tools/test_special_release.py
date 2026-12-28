"""使用虚构规范和技能，在临时用户目录验证独立交付。"""

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile


CLI = Path(__file__).resolve().with_name("special_release.py")

READER = b'''from hashlib import sha256
import json
from pathlib import Path
import sys

rules = Path(__file__).with_name("example.json")
raw = rules.read_bytes()
data = json.loads(raw)
page = "# " + data["title"] + "\\n\\n[Source](example.json) [Reader](render.py)\\n"
if "--render" in sys.argv:
    print(page, end="")
elif "--check" in sys.argv:
    sys.exit(int(rules.with_suffix(".md").read_bytes() != page.encode()))
elif "--catalog" in sys.argv:
    print(json.dumps(list(data["rules"])))
else:
    def option(name, default):
        return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
    key = option("--id", "intro")
    print(json.dumps(dict(edition=data["edition"], source=sha256(raw).hexdigest(),
                          direct=[key], rules={key: data["rules"][key]},
                          level=option("--level", "full"),
                          receipt=dict(protocol=3, session=option("--session", "default")))))
'''

SKILL = b"""---
name: apply-demo
description: Check a sample rule.
---

Read [the rule](references/standard/example.md) with [ask](scripts/ask.py).
"""

ASK = b'''from pathlib import Path
import subprocess
import sys

reader = Path(__file__).resolve().parents[1] / "references/standard/render.py"
sys.exit(subprocess.call([sys.executable, "-I", "-B", str(reader), *sys.argv[1:]]))
'''


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def snapshot(folder):
    return {p.relative_to(folder).as_posix(): digest(p) for p in folder.rglob("*") if p.is_file()}


class SpecialRelease(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.env = dict(HOME=str(self.home), TMPDIR=str(self.home), PATH=os.defpath)
        self.rules, self.skill = self.home / "rules", self.home / "skill"
        self.rules.mkdir()
        (self.skill / "scripts").mkdir(parents=True)
        data = dict(id="demo", edition="v1-draft.1", title="Example",
                    rules={"intro": "First", "layout": "Second"})
        (self.rules / "example.json").write_text(json.dumps(data))
        (self.rules / "render.py").write_bytes(READER)
        (self.skill / "SKILL.md").write_bytes(SKILL)
        (self.skill / "scripts/ask.py").write_bytes(ASK)
        self.plan = dict(id=data["id"], version=data["edition"], protocol=3, probe="intro",
                         rules="example.json", reader="render.py", files=snapshot(self.rules))

    def call(self, *args, reject=False):
        result = subprocess.run([sys.executable, "-B", CLI, *args], cwd=self.home,
                                env=self.env, capture_output=True, timeout=20)
        self.assertEqual(result.returncode == 0, not reject, result.stderr[-500:])
        self.assertNotIn(b"Traceback", result.stderr)

    def build(self, name, *, standard=None, plan=None, reject=False):
        source, action, extra = self.rules, "standard", []
        if standard is not None:
            source, action, extra = self.skill, "skill", ["--standard", standard]
        recipe = self.home / "recipe.json"
        recipe.write_text(json.dumps(self.plan if plan is None else plan))
        out = self.home / name
        self.call(action, "--plan", recipe, "--source", source, "--out", out, *extra, reject=reject)
        if reject:
            self.assertFalse(out.exists())
        return out

    def bind(self, standard):
        dependency = {k: self.plan[k] for k in ("id", "version", "protocol")}
        dependency["manifest_sha256"] = digest(standard / "release.json")
        return dict(id="apply-demo", version="r1", files=snapshot(self.skill), standard=dependency,
                    entry="scripts/ask.py", probe="intro")

    def test_freshly_pinned_but_broken_skill_entry(self):
        std = self.build("first")
        for bad in (ASK.replace(b"render.py", b"old.py"), b"not valid python!\n",
                    b"print('{}')\n"):
            with self.subTest(bad=bad[:8]):
                (self.skill / "scripts/ask.py").write_bytes(bad)
                self.build("bad", standard=std, plan=self.bind(std), reject=True)

    def test_forwarding_wrong_rule_or_dropping_arguments(self):
        std = self.build("first")
        for change in (b'sys.argv[sys.argv.index("--id")+1] = "intro"',
                       b'sys.argv[sys.argv.index("--session")+1] = "probe"',
                       b'i = sys.argv.index("--level"); del sys.argv[i:i+2]',
                       b'del sys.argv[1:]'):
            with self.subTest(change=change):
                (self.skill / "scripts/ask.py").write_bytes(
                    ASK.replace(b"sys.exit(", change + b"\nsys.exit("))
                self.build("bad", standard=std, plan=self.bind(std), reject=True)

    def test_rebind_only_the_build_copy(self):
        std = self.build("first")
        entry = self.skill / "scripts/ask.py"
        old = b'READER = "old.py"\nRULES = "old.json"\nPAGE = "old.md"\nPINNED = {}\n'
        entry.write_bytes(old + ASK.replace(b'standard/render.py"', b'standard" / READER'))
        before = snapshot(self.skill)
        plan = self.bind(std) | {"binding": "scripts/ask.py"}
        new = self.build("updated", standard=std, plan=plan)
        with zipfile.ZipFile(new / "apply-demo-r1.zip") as bundle:
            script = bundle.read("apply-demo/scripts/ask.py")
            for name in ["example.json", "example.md", "render.py"]:
                self.assertIn(name.encode(), script)
                data = bundle.read("apply-demo/references/standard/" + name)
                self.assertIn(sha256(data).hexdigest().encode(), script)
        self.assertEqual(snapshot(self.skill), before)
        self.build("wrong-tree", standard=std, plan=plan | {"tree_sha256": "0" * 64}, reject=True)
        entry.write_bytes(ASK)
        broken = self.bind(std) | {"binding": "scripts/ask.py"}
        self.build("no-assignments", standard=std, plan=broken, reject=True)

    def test_verify_and_extract_never_run_archived_reader(self):
        marker = self.home / "marker"
        reader = self.rules / "render.py"
        reader.write_bytes(READER + f"\nPath({str(marker)!r}).touch()\n".encode())
        std = self.build("test", plan=self.plan | {"files": snapshot(self.rules)})
        self.assertTrue(marker.exists())
        marker.unlink()
        self.call("verify", std, "--sha256", digest(std / "release.json"), "--to", self.home / "target")
        self.assertFalse(marker.exists())

    def test_two_independent_reproducible_deliveries(self):
        std = self.build("first")
        self.assertEqual(snapshot(std), snapshot(self.build("second")))
        self.assertEqual(snapshot(self.rules), self.plan["files"])
        self.rules.rename(self.home / "unavailable")
        plan = self.bind(std)
        skill = self.build("third", standard=std, plan=plan)
        self.assertEqual(snapshot(skill), snapshot(self.build("fourth", standard=std, plan=plan)))
        self.assertEqual(snapshot(self.skill), plan["files"])
        self.skill.rename(self.home / "moved")
        filenames = {"example.json", "example.md", "render.py"}
        source_hashes = json.loads((std / "release.json").read_bytes())["files"]
        expected = plan["files"] | {"references/standard/" + f: source_hashes[f] for f in filenames}
        self.assertEqual(json.loads((skill / "release.json").read_bytes())["files"], expected)
        self.assertTrue(filenames | {"README.md", "read.py", "manifest.json"} <= source_hashes.keys())
        answers = []
        for delivery, entry in ((std, "demo/read.py"), (skill, "apply-demo/scripts/ask.py")):
            dest = self.home / ("client-" + delivery.name)
            self.call("verify", delivery, "--sha256", digest(delivery / "release.json"), "--to", dest)
            before = snapshot(dest)
            manifest = json.loads((delivery / "release.json").read_bytes())
            self.assertEqual({manifest["id"] + "/" + p: h for p, h in manifest["files"].items()}, before)
            answers.append(json.loads(subprocess.check_output(
                [sys.executable, "-I", "-B", dest / entry, "--id", "intro", "--level", "core",
                 "--session", "probe"], cwd=dest, env=self.env, timeout=10)))
            self.assertEqual(before, snapshot(dest))
        self.assertEqual(answers[0], answers[1])
        self.assertEqual(answers[0]["source"], self.plan["files"]["example.json"])
        self.assertEqual(answers[0]["receipt"]["protocol"], 3)

    def test_wrong_version_protocol_manifest_or_skill_file(self):
        std = self.build("first")
        plan = self.bind(std)
        for change in (dict(version="v2"), dict(protocol=4), dict(id="other"),
                       dict(manifest_sha256="0" * 64)):
            with self.subTest(change=change):
                bad = plan | {"standard": plan["standard"] | change}
                self.build("bad", standard=std, plan=bad, reject=True)
        (self.skill / "scripts/ask.py").unlink()
        self.build("missing", standard=std, plan=plan, reject=True)

    def test_integrity_before_extraction_or_overwrite(self):
        std = self.build("first")
        before = snapshot(std)
        self.call("standard", "--plan", self.home / "recipe.json", "--source", self.rules,
                  "--out", std, reject=True)
        self.assertEqual(snapshot(std), before)
        wrong = self.home / "invalid"
        self.call("verify", std, "--sha256", "0" * 64, "--to", wrong, reject=True)
        self.assertFalse(wrong.exists())
        archive = std / "demo-v1-draft.1.zip"
        archive.write_bytes(archive.read_bytes()[:-10])
        self.call("verify", std, "--sha256", before["release.json"], "--to", wrong, reject=True)
        self.assertFalse(wrong.exists())
        self.build("bad", standard=std, plan=self.bind(std), reject=True)

    def test_unauthorized_reader_is_not_executed(self):
        marker = self.home / "ran"
        reader = self.rules / "render.py"
        reader.write_text(f"from pathlib import Path\nPath({str(marker)!r}).touch()\n")
        self.build("changed", reject=True)
        outside = reader.rename(self.home / "elsewhere.py")
        reader.symlink_to(outside)
        self.build("linked", plan=self.plan | {"files": snapshot(self.rules)}, reject=True)
        files = {"../elsewhere.py": digest(outside), "example.json": digest(self.rules / "example.json")}
        self.build("escaped", plan=self.plan | dict(reader="../elsewhere.py", files=files), reject=True)
        self.assertFalse(marker.exists())

    def test_independent_upgrade_and_rollback(self):
        old = self.build("old")
        old_plan = self.bind(old)
        before = snapshot(old)
        rules = self.rules / "example.json"
        data = json.loads(rules.read_bytes())
        data.update(edition="v1-draft.2", title="Updated")
        rules.write_text(json.dumps(data))
        self.plan.update(version="v1-draft.2", files=snapshot(self.rules))
        new = self.build("new")
        self.build("mixed", standard=new, plan=old_plan, reject=True)
        self.build("updated", standard=new, plan=self.bind(new) | {"version": "r2"})
        self.build("rollback", standard=old, plan=old_plan)
        self.assertEqual(snapshot(old), before)
        self.call("verify", old, "--sha256", before["release.json"], "--to", self.home / "restored")

    def test_malformed_member_rejected_even_with_matching_archive_hash(self):
        std = self.build("first")
        archive = std / "demo-v1-draft.1.zip"
        receipt = std / "release.json"
        with zipfile.ZipFile(archive) as bundle:
            members = [(info, bundle.read(info)) for info in bundle.infolist()]
        for case in ("escape", "symlink", "content"):
            with self.subTest(case=case):
                with zipfile.ZipFile(archive, "w") as bundle:
                    for info, data in members:
                        if info.filename == "demo/example.json":
                            info = zipfile.ZipInfo(info.filename)
                            info.external_attr = 0o100644 << 16
                            if case == "escape":
                                info.filename = "demo/../outside"
                            if case == "symlink":
                                info.external_attr = 0o120777 << 16
                            if case == "content":
                                data += b" "
                        bundle.writestr(info, data)
                meta = json.loads(receipt.read_bytes())
                meta["zip_sha256"] = digest(archive)
                receipt.write_text(json.dumps(meta))
                dest = self.home / "invalid"
                self.call("verify", std, "--sha256", digest(receipt), "--to", dest, reject=True)
                self.assertFalse(dest.exists())


if __name__ == "__main__":
    unittest.main()
