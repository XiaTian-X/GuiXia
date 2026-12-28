"""面向视频创作者的规则和 Skill 回归。仅使用公开源码、临时目录与合成输入。"""

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
STANDARD = ROOT / "docs/special/video-notice"
READER = STANDARD / "reader.py"
SKILL = ROOT / "skills/apply-video-notice-standard"
FORWARD = Path("scripts/read_notice.py")
WORK = dict(project="demo", episode="01", version="b", entry="wide", text="line", sound="mix")


def changed_copy(record, **changes):
    """保留有效的内容校验，单独检验协议、来源及版本不匹配。"""
    payload = {k: v for k, v in record.items() if k != "digest"} | changes
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return dict(payload, digest=sha256(raw.encode()).hexdigest())


class VideoNotice(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.env = dict(HOME=str(self.home), TMPDIR=str(self.home), PATH=os.defpath)

    def call(self, *args, tool=READER, stdin=None, reject=False):
        proc = subprocess.run([sys.executable, "-I", "-B", tool, *args], cwd=self.home,
                              env=self.env, capture_output=True, timeout=15,
                              input=b"" if stdin is None else json.dumps(stdin).encode())
        self.assertNotIn(b"Traceback", proc.stderr)
        if reject:
            self.assertNotEqual(proc.returncode, 0, args)
            self.assertFalse(proc.stdout)
            return proc.stderr.decode()
        self.assertEqual(proc.returncode, 0, proc.stderr.decode())
        if "--check" in args or "--render" in args:
            return proc.stdout
        return json.loads(proc.stdout)

    def context(self, evidence, *args, work=WORK, session="here", facts=None, **options):
        facts = {"series": True} if facts is None else facts
        return self.call("--stage", "edit", "--facts", json.dumps(facts), "--work", json.dumps(work),
                         "--session", session, "--context", "-", *args, stdin=evidence, **options)

    def test_standalone_render_and_offline_skill(self):
        raw = (STANDARD / "standard.json").read_bytes()
        self.assertEqual(self.call("--render"), (STANDARD / "standard.md").read_bytes())
        self.call("--check")
        catalog = self.call("--catalog")
        self.assertEqual(catalog["edition"], json.loads(raw)["edition"])
        self.assertEqual(catalog["source"], sha256(raw).hexdigest())
        self.assertTrue({"narration", "character", "animation-code", "series", "ar", "review",
                         "materials", "resume", "sensory", "audio"} <= catalog["tasks"].keys())
        portable = shutil.copytree(SKILL, self.home / "单独 使用")
        entry = portable / FORWARD
        self.assertEqual(self.call("--catalog", tool=entry), catalog)
        self.call("--check", tool=entry)
        for rule in ("ar", "ai-role.narration"):
            query = ("--id", rule, "--session", rule)
            self.assertEqual(self.call(*query, tool=entry), self.call(*query, "--level", "core"))
        self.assertEqual(self.context({"open": ["voice"]}, tool=entry),
                         self.context({"open": ["voice"]}, "--level", "core"))
        self.assertFalse(list(portable.rglob("*.pyc")))

    def test_skill_rejects_modified_or_missing_dependency(self):
        portable = shutil.copytree(SKILL, self.home / "copy")
        for name in ("standard.json", "standard.md", "reader.py"):
            with self.subTest(name=name):
                file = portable / "references/standard" / name
                original = (STANDARD / name).read_bytes()
                self.assertEqual(file.read_bytes(), original)
                file.write_bytes(original + b" ")
                self.assertIn(name, self.call("--stage", "script", tool=portable / FORWARD, reject=True))
                file.unlink()
                self.assertIn(name, self.call("--check", tool=portable / FORWARD, reject=True))
                file.write_bytes(original)
        self.call("--check", tool=portable / FORWARD)

    def test_task_uses_only_relevant_rules_and_identifies_unknowns(self):
        args = ("--stage", "script", "--task", "narration")
        result = self.call(*args, "--facts", '{"ai":true,"series":true}')
        self.assertTrue({"ai-role.narration", "ai-role.disclosure", "truth"} <= result["rules"].keys())
        self.assertNotIn("ai-role.character", result["rules"])
        self.assertIn("ai-role.character", result["deferred"])
        self.assertIn("series", result["deferred"])
        self.assertIn("reality", result["pending_facts"])
        self.assertNotIn("truth", result["pending"])
        unknown = self.call(*args)
        self.assertIn("ai", unknown["pending_facts"])
        self.assertIn("ai-role.character", unknown["pending"])
        self.assertTrue(set(unknown["pending"]).isdisjoint(unknown["included"]))
        for applicable in (True, False):
            result = self.call("--stage", "publish", "--task", "entry", "--facts",
                               json.dumps(dict(cn=applicable, ai=applicable)))
            self.assertEqual("external" in result["included"], applicable)

    def test_explicit_core_matches_both_entries_and_legacy_groups_stay_readable(self):
        for args in (("--id", "ai-role"), ("--stage", "final", "--facts", '{"formal":true}')):
            with self.subTest(args=args):
                legacy = self.call(*args)
                self.assertIn("items", next(iter(legacy["rules"].values())))
                core = self.call(*args, "--level", "core")
                self.assertEqual(core["level"], "core")
                self.assertIn("source", core)
                self.assertIn("clauses", next(iter(core["rules"].values())))
                self.assertEqual(self.call(*args, "--level", "core", tool=SKILL / FORWARD), core)
                self.assertEqual(self.call(*args, tool=SKILL / FORWARD), core)

    def test_followups_target_only_confirmed_deferred_rules(self):
        for stage, task, fact, needed in (
            ("publish", "entry", "sensory", {"sensory", "residual", "flash"}),
            ("produce", "ar", "ai", {"packaging", "ai-role.disclosure"}),
        ):
            with self.subTest(stage=stage, task=task, fact=fact):
                args = ("--stage", stage, "--task", task, "--level", "core")
                result = self.call(*args, "--facts", json.dumps({fact: True}))
                self.assertEqual(result, self.call(*args, "--facts", json.dumps({fact: True}),
                                                   tool=SKILL / FORWARD))
                ids = []
                for item in result["required_followups"]:
                    self.assertEqual(item["fact"], fact)
                    self.assertTrue(item["reason"].strip())
                    ids.extend(item["rules"])
                self.assertTrue(needed <= set(ids) <= set(result["deferred"]))
                self.assertTrue(set(ids).isdisjoint(result["included"]))
                self.assertEqual(len(ids), len(set(ids)))
                flags = [part for key in ids for part in ("--id", key)]
                extra = self.call(*flags, "--level", "core")
                self.assertTrue(needed <= extra["rules"].keys())
                for facts in ({}, {fact: None}, {fact: False}):
                    local = self.call(*args, "--facts", json.dumps(facts))
                    self.assertEqual(local["required_followups"], [])

    def test_followups_respect_retained_and_forgotten_rules(self):
        args = ("--stage", "publish", "--facts", '{"sensory":true}', "--session", "same")
        full = self.call(*args)
        self.assertEqual(full["required_followups"], [])
        self.assertTrue({"sensory", "residual", "flash"} <= full["rules"].keys())
        partial = (*args, "--task", "entry", "--since", "-")
        held = self.call(*partial, stdin=full)
        self.assertEqual(held["required_followups"], [])
        lost = self.call(*partial, "--forget", "flash", stdin=held)
        self.assertEqual([rule for row in lost["required_followups"] for rule in row["rules"]], ["flash"])
        art = ("--stage", "produce", "--facts", '{"ai":true}', "--session", "art")
        whole = self.call(*art)
        missing = self.call(*art, "--task", "ar", "--since", "-", "--forget", "origin", stdin=whole)
        self.assertEqual(missing["required_followups"][0]["rules"], ["origin"])
        self.assertNotIn("origin", missing["receipt"]["loaded"])

    def test_group_lookup_incremental_read_and_reset(self):
        self.assertIn("ai-role", self.call("--id", "ai-role")["rules"])
        args = ("--id", "ai-role.narration", "--session", "demo")
        first = self.call(*args)
        more = self.call(*args, "--id", "ai-role.audio", "--id", "ai-role.audio",
                         "--since", "-", stdin=first["receipt"])
        self.assertEqual(list(more["rules"]), ["ai-role.audio"])
        self.assertEqual(len(more["included"]), len(set(more["included"])))
        again = self.call(*args, "--since", "-", "--forget", "ai-role.narration", stdin=more)
        self.assertEqual(list(again["rules"]), ["ai-role.narration"])
        self.call("--stage", "edit", "--session", "demo", "--since", "-", stdin=more, reject=True)

    def test_technical_and_example_reading(self):
        args = ("--id", "ar", "--session", "example")
        core = self.call(*args)
        tech = self.call(*args, "--level", "technical", "--since", "-", stdin=core)
        cases = self.call(*args, "--level", "examples", "--since", "-", stdin=tech)
        self.assertIn("methods", tech["rules"])
        self.assertNotIn("ar-case", tech["included"])
        self.assertIn("ar-case", cases["rules"])
        self.assertTrue(set(core["rules"]).isdisjoint(cases["rules"]))
        flash = self.call("--id", "flash", "--level", "core")["rules"]["flash"]["parameters"]
        self.assertEqual((flash["step"], flash["window"], flash["operator"], flash["threshold"]),
                         ("sliding", 1, ">", 3))
        self.assertEqual((flash["hit"], flash["unknown"]), ("reduce_or_assess", "pending"))

    def test_invalid_or_foreign_receipts_require_fresh_read(self):
        args = ("--stage", "script", "--session", "sample")
        original = self.call(*args)
        receipt = original["receipt"]
        self.assertEqual(receipt["protocol"], 3)
        for field, value in (("source", "0" * 64), ("edition", "other"), ("protocol", 2),
                             ("session", "other")):
            with self.subTest(field=field):
                prior = changed_copy(receipt, **{field: value})
                result = self.call(*args, "--since", "-", stdin=prior)
                self.assertEqual(result["context"], field + "_changed")
                self.assertFalse(result["reused"])
                self.assertEqual(result["rules"], original["rules"])
        damaged = self.call(*args, "--since", "-", stdin=dict(receipt, loaded=[]))
        self.assertEqual(damaged["context"], "invalid_receipt")
        self.assertFalse(damaged["reused"])

    def test_quick_guide_and_tool_examples(self):
        start = self.call("--id", "start", "--level", "core")["rules"]["start"]
        table = next(item for item in start["clauses"] if isinstance(item, dict))
        self.assertEqual([r["code"] for r in table["rows"]], ["daily", "targeted", "full"])
        self.assertNotIn("--context", str(start))
        page = (STANDARD / "standard.md").read_text()
        prose, guide = page.split("## 附录 F")
        self.assertNotIn("--session", prose)
        self.assertNotIn("--stage", prose)
        commands = re.findall(r"`python3 -B reader.py ([^`]+)`", guide)
        self.assertGreaterEqual(len(commands), 5)
        for line in commands:
            with self.subTest(example=line):
                query = shlex.split(line)
                answer = self.call(*query)
                self.assertEqual(answer["edition"], self.call("--catalog")["edition"])

    def test_check_depth_scope_and_region_are_independent(self):
        def query(stage, facts, *args):
            return self.call("--stage", stage, "--facts", json.dumps(facts), "--level", "core", *args)

        self.assertEqual(query("script", {})["check_plan"]["scope"], "planning")
        age = query("final", {"audience": True})
        self.assertEqual(age["check_plan"]["checks"], ["daily"])
        self.assertIn("audience", age["check_plan"]["consider"])
        self.assertIn("cn", age["pending_facts"])
        self.assertNotIn("external", age["included"])
        self.assertEqual(age["recheck"]["level"], 4)
        entry = query("publish", {"entry": True, "cn": False})
        self.assertEqual(entry["check_plan"]["checks"], ["daily"])
        self.assertIn("entry", entry["check_plan"]["consider"])
        self.assertNotIn("external", entry["included"])
        self.assertNotIn("cn", entry["pending_facts"])
        full = query("publish", {"cn": True, "formal": True, "sensory": True})
        self.assertEqual(full["check_plan"]["checks"], ["daily", "targeted", "full"])
        self.assertIn("external", full["included"])
        self.assertIn("sensory", full["check_plan"]["reasons"])
        local = query("final", {"ar": True}, "--task", "ar")
        self.assertEqual(local["check_plan"]["scope"], "local")
        self.assertEqual(local["check_plan"]["checks"], ["targeted"])
        self.assertNotIn("check_plan", self.call("--id", "ar"))

    def test_license_and_user_guidance_survive_partial_reading(self):
        rules = json.loads((STANDARD / "standard.json").read_bytes())
        rights = rules["license"]
        self.assertEqual(rights["sha256"], sha256((ROOT / "LICENSE.md").read_bytes()).hexdigest())
        self.assertEqual(rights["policy"], "follow")
        for page in (STANDARD / "standard.md", SKILL / "SKILL.md", SKILL / "references/standard/standard.md"):
            text = page.read_text(encoding="utf-8")
            for item in ("url", "version", "licensor", "attribution"):
                self.assertIn(rights[item], text)
            self.assertIn("任一后续正式版", text)
        self.assertIn(rights["notice"], (STANDARD / "standard.md").read_text(encoding="utf-8"))
        self.assertNotIn("icon_", (SKILL / "agents/openai.yaml").read_text(encoding="utf-8"))
        self.assertFalse((SKILL / "assets/icon.svg").exists())
        version = json.loads((STANDARD / "plans/skill.json").read_bytes())["version"]
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(version, entry)
        self.assertIn(rules["edition"], entry)
        if version.count(".") == 2:
            self.assertNotRegex(entry + rules["status"], "试读|工作稿|未发布|尚未正式发布|draft")
        for tool in (READER, SKILL / FORWARD):
            cases = self.call("--id", "cases", "--level", "examples", tool=tool)
            self.assertIn("可仅用可见文字。提示时机和是否重复", str(cases["rules"]))
            self.assertNotIn("可只用开场文字", str(cases["rules"]))

    def test_missing_or_unpinned_license_is_rejected(self):
        local = self.home / "reader.py"
        shutil.copyfile(READER, local)
        doc = json.loads((STANDARD / "standard.json").read_bytes())
        original = doc.pop("license")
        for notice in (None, dict(original, url=original["url"].rsplit("/", 2)[0] + "/main/LICENSE.md"),
                       dict(original, notice="")):
            sample = doc if notice is None else dict(doc, license=notice)
            (self.home / "standard.json").write_text(json.dumps(sample), encoding="utf-8")
            self.assertIn("许可", self.call("--catalog", tool=local, reject=True))

    def test_build_pair_from_approved_inputs(self):
        from test_special_adoption import paired_release

        plans = STANDARD / "plans"
        release = paired_release(plans)
        channel = ["--release"] if release else []
        cli = [sys.executable, "-B", ROOT / "tools/special_release.py"]

        def build(kind, root, *flags):
            dest = self.home / kind
            proc = subprocess.run([*cli, kind, *channel, "--plan", plans / (kind + ".json"), "--source", root,
                                   "--out", dest, *flags], cwd=self.home, env=self.env, capture_output=True,
                                  timeout=40, check=True)
            receipt = (dest / "release.json").read_bytes()
            meta = json.loads(receipt)
            self.assertEqual(meta["scope"], "release" if release else "internal-preview")
            pin = json.loads(proc.stdout)["manifest_sha256"]
            self.assertEqual(pin, sha256(receipt).hexdigest())
            with ZipFile(next(dest.glob("*.zip"))) as archive:
                name = "README.md" if kind == "standard" else "SKILL.md"
                page = archive.read(meta["id"] + "/" + name).decode()
                self.assertIn("standard.md#license", page)
                self.assertNotIn("assets/icon.svg", meta["files"])
            verify = [*cli, "verify", dest, "--sha256", pin]
            subprocess.run([*verify, *channel], cwd=self.home, env=self.env, capture_output=True,
                           timeout=40, check=True)
            wrong = subprocess.run([*verify, *([] if release else ["--release"])], cwd=self.home,
                                   env=self.env, capture_output=True, timeout=40)
            self.assertNotEqual(wrong.returncode, 0)
            self.assertIn(b"wrong-channel", wrong.stderr)
            return meta, pin

        std, pin = build("standard", STANDARD)
        skill, _ = build("skill", SKILL, "--standard", self.home / "standard")
        self.assertEqual(skill["standard"]["manifest_sha256"], pin)
        for k in ("id", "version", "protocol"):
            self.assertEqual(skill["standard"][k], std[k])
        for name, digest in skill["files"].items():
            self.assertEqual(sha256((SKILL / name).read_bytes()).hexdigest(), digest)

    def test_full_scope_preserves_minimum_without_automatic_formal_verdict(self):
        flags = self.call("--catalog")["facts"]
        for stage in ("final", "publish"):
            for facts in ({}, dict.fromkeys(flags, False), dict(formal=True)):
                result = self.call("--stage", stage, "--facts", json.dumps(facts), "--level", "core")
                self.assertTrue({"minimum", "flash", "checklist", "sensory", "release", "result"}
                                <= result["rules"].keys())
                self.assertEqual(result["recheck"]["level"], 4)
                self.assertEqual("formal" in result["rules"], facts.get("formal") is True)
            for option in (("--level", "index"), ("--brief",)):
                preview = self.call("--stage", stage, "--facts", '{"formal":true}', "--session", "a",
                                    *option)
                self.assertTrue({"rules", "receipt", "record"}.isdisjoint(preview))
                self.assertTrue(preview["recheck"]["needs_full_query"])

    def test_reject_invalid_arguments_and_partial_formal_reviews(self):
        for args in [
            ("--stage", "edit", "--facts", '{"ai":true,"ai":false}'),
            ("--stage", "script", "--facts", '{"ai":1}'),
            ("--stage", "script", "--stage", "publish"),
            ("--stage", "edit", "--session", "first", "--session", "second"),
            ("--id", "ar", "--facts", "{}"), ("--id", "ar", "--forget", "ar"),
            ("--stage", "edit", "--update", "partial"),
            ("--stage", "edit", "--facts", '{"formal":true}'),
            ("--stage", "final", "--facts", '{"formal":true}', "--task", "entry"),
            ("--stage", "publish", "--facts", '{"formal":true}', "--work", '{"target":"one"}'),
        ]:
            with self.subTest(args=args):
                self.call(*args, reject=True)

    def test_snapshot_missing_supplement_and_explicit_removal(self):
        initial = self.context({})
        self.assertEqual(set(initial["recheck"]["field_status"].values()), {"initial"})
        work = dict(WORK, text="new", picture="photo")
        del work["sound"]
        missing = self.context(dict(receipts=[initial]), work=work)
        status = missing["recheck"]["field_status"]
        self.assertEqual(status, {**dict.fromkeys(WORK, "unchanged"), "sound": "missing",
                                  "text": "changed", "picture": "supplement"})
        self.assertIn("field/sound", missing["record"]["open"])
        removed = self.context(dict(receipts=[missing]), "--removed", '{"sound":"evidence"}',
                               "--update", "partial", work=work)
        self.assertEqual(removed["recheck"]["field_status"]["sound"], "removed")
        self.assertEqual(removed["recheck"]["removed_fields"], ["sound"])

    def test_four_levels_and_retained_scope(self):
        prior = self.context({})
        for level, signal in enumerate(("bounded", "linked", "mix", "new_entry"), 1):
            work = dict(WORK, text=f"text-{level}")
            prior = self.context(dict(receipts=[prior]), "--impact", json.dumps({signal: "cue"}),
                                 work=work)
            self.assertEqual(prior["recheck"]["level"], level)
            self.assertEqual(prior["recheck"]["changed_fields"], ["text"])
            self.assertFalse(prior["rules"])
        self.assertTrue(prior["recheck"]["needs_full_query"])
        self.assertIn("minimum", prior["recheck"]["consult"])
        kept = self.context(dict(receipts=[prior]), "--impact", '{"bounded":"only-here"}', work=work)
        self.assertEqual(kept["recheck"]["level"], 4)
        resolved = ("--impact", '{"resolved":"checked"}')
        self.context(dict(receipts=[kept]), *resolved, "--update", "partial", work=work, reject=True)
        whole = self.context(dict(receipts=[kept]), *resolved, work=work)
        self.assertEqual(whole["recheck"]["level"], 1)

    def test_branch_selection_uses_object_not_order(self):
        whole = self.context({"open": ["voice"]}, "--impact", '{"requested":"whole"}')
        shot = self.context({"open": ["line"]}, work=dict(WORK, target="one"))
        vertical = self.context({"open": ["other"]}, work=dict(WORK, entry="vertical"))
        pool = [whole, whole["receipt"], shot, vertical]
        for candidates in (pool, pool[::-1]):
            result = self.context(dict(receipts=candidates))
            self.assertEqual(result["handoff"]["selection"], "current")
            self.assertEqual(result["record"]["open"], ["voice"])
            self.assertEqual(result["recheck"]["level"], 4)
            local = dict(WORK, target="one", text="edited")
            del local["sound"]
            partial = self.context(dict(receipts=candidates), "--update", "partial", work=local)
            self.assertEqual(partial["recheck"]["outside"], ["sound"])
            self.assertEqual(partial["record"]["open"], ["line"])
        for key in ("project", "episode", "version", "entry"):
            foreign = dict(WORK, **{key: "other"})
            self.context(dict(receipts=[whole]), "--update", "partial", work=foreign, reject=True)
        previous = self.context(dict(receipts=[whole], previous_version="b"), work=dict(WORK, version="c"))
        self.assertEqual(previous["handoff"]["selection"], "prior")

    def test_conflicting_candidates_retain_open_items(self):
        a = self.context({"open": ["a"]}, "--impact", '{"requested":"whole"}')
        b = self.context({"open": ["b"]}, work=dict(WORK, text="alternate"))
        for candidates in (dict(receipts=[a, b]), dict(records=[b["record"], a["record"]]),
                           dict(receipts=[b], records=[a["record"]])):
            result = self.context(candidates)
            self.assertEqual(result["handoff"]["selection"], "ambiguous")
            self.assertTrue({"a", "b"} <= set(result["handoff"]["open"]))
            self.assertEqual(result["recheck"]["level"], 4)
            self.assertTrue({"record", "receipt"}.isdisjoint(result))
            self.context(candidates, "--update", "partial", reject=True)

    def test_new_session_restores_issues_without_reusing_text(self):
        original = self.context({"open": ["mix"]}, "--impact", '{"mix":"new-track"}')
        record = original["record"]
        self.assertTrue({"receipt", "session", "rules", "loaded", "facts"}.isdisjoint(record))
        ctx = dict(records=[record], receipts=[original])
        result = self.context(ctx, work=dict(WORK, text="replacement"), session="next", tool=SKILL / FORWARD)
        self.assertEqual(result["handoff"]["recovery"], "current")
        self.assertEqual(result["recheck"]["changed_fields"], ["text"])
        self.assertEqual(result["recheck"]["level"], 3)
        self.assertEqual(result["record"]["open"], ["mix"])
        self.assertEqual(result["rules"], original["rules"])
        self.assertFalse(result["reused"])
        self.context(ctx, "--update", "partial", session="next", reject=True)
        self.context(dict(records=[dict(record, open=[])]), reject=True)
        changed = self.context(dict(records=[changed_copy(record, source="0" * 64)]))
        self.assertEqual(changed["handoff"]["recovery"], "different_rules")
        self.assertIn("mix", changed["handoff"]["open"])
        self.assertNotIn("record", changed)

    def test_version_change_restores_only_the_matching_view_and_keeps_scope(self):
        for tool in (READER, SKILL / FORWARD):
            def board(entry, version, history):
                work = dict(project="demo", episode="02", entry=entry, version=version,
                            evidence="draft" if version == "v1" else "revised")
                return self.call("--stage", "board", "--level", "core", "--facts", '{"series":true}',
                                 "--work", json.dumps(work), "--context", "-", stdin=history, tool=tool)

            pending = {"wide": "listen", "tall": "subtitle"}
            records = [board(entry, "v1", {"open": [issue]})["record"]
                       for entry, issue in pending.items()]
            for entry, issue in pending.items():
                with self.subTest(tool=tool.name, entry=entry):
                    # 只有前版记录而未说明版次时，不能按同名入口猜测继承关系。
                    fresh = board(entry, "v2", {"records": records})
                    self.assertEqual(fresh["handoff"]["recovery"], "none")
                    changed = board(entry, "v2", dict(records=records, previous_version="v1"))
                    self.assertEqual(changed["handoff"]["recovery"], "prior")
                    self.assertTrue(changed["recheck"]["version_changed"])
                    resumed = board(entry, "v2", {"records": [changed["record"]]})
                    self.assertEqual(resumed["handoff"]["recovery"], "current")
                    for result in (changed, resumed):
                        self.assertEqual(result["record"]["open"], [issue])
                        self.assertEqual(result["recheck"]["level"], 4)

    def test_same_standard_does_not_transfer_episode_issues_or_grants(self):
        for tool in (READER, SKILL / FORWARD):
            with self.subTest(tool=tool.name):
                first = self.context({"open": ["listen"]}, tool=tool)["record"]
                second = self.context({"records": [first]}, session="next", tool=tool,
                                      work=dict(WORK, episode="02"))
                self.assertEqual(second["record"]["source"], first["source"])
                self.assertEqual(second["handoff"]["recovery"], "none")
                self.assertEqual(second["record"]["open"], [])
                history = {"records": [second["record"], first]}
                back = self.context(history, session="back", tool=tool)
                self.assertEqual(back["handoff"]["recovery"], "current")
                self.assertEqual(back["record"]["open"], ["listen"])
                # 接入方自行核实操作权限。即使内容摘要有效，记录也不能夹带授权。
                for key in ("allow_save", "auto_close_delivery"):
                    self.context({**history, key: True}, tool=tool, reject=True)
                    forged = changed_copy(first, **{key: True})
                    self.context({"records": [forged]}, tool=tool, reject=True)

    def test_recovered_material_and_reduced_scope_do_not_close_issues(self):
        missing = dict(id="take", need="required", present=False)
        found = dict(missing, present=True, object="take", version="v1", ref="proof",
                     checks=dict(file=True, link=True, content=True, evidence=True))
        # 作品台账分别判断原件找回与实际试听。读取器只恢复核查线索。
        for tool in (READER, SKILL / FORWARD):
            with self.subTest(tool=tool.name):
                first = self.context(dict(materials=[missing], open=["listen"]),
                                     "--impact", '{"recut":"major"}', tool=tool)
                expected = {"material/take", "listen"}
                self.assertEqual(set(first["record"]["open"]), expected)
                history = dict(records=[first["record"]], materials=[found])
                narrow = ("--impact", '{"resolved":"scope-checked"}')
                self.context(history, *narrow, session="next", tool=tool, reject=True)
                current = self.context(history, session="next", tool=tool)
                self.assertEqual(current["handoff"]["materials"]["take"]["state"], "ready")
                self.assertFalse(current["reused"])
                self.assertEqual(current["recheck"]["level"], 4)
                same = dict(receipts=[current["receipt"]], materials=[found])
                reduced = self.context(same, *narrow, session="next", tool=tool)
                self.assertLess(reduced["recheck"]["level"], 4)
                for result in (current, reduced):
                    self.assertEqual(set(result["handoff"]["open"]), expected)
                    self.assertEqual(set(result["record"]["open"]), expected)

    def test_independent_work_with_episode_cannot_issue_or_resume(self):
        episode = self.context({"open": ["sound"]}, "--impact", '{"recut":"major"}')
        same = {"receipts": [episode["receipt"]]}
        history = {"records": [episode["record"]]}
        plain = ("--stage", "edit", "--work", json.dumps(WORK), "--session", "here")
        prior = self.call(*plain, "--facts", '{"series":true}')["receipt"]
        for tool in (READER, SKILL / FORWARD):
            for label, work, session, context, flags in (
                ("cold", WORK, "here", None, ()),
                ("brief", WORK, "here", None, ("--brief",)),
                ("shot", dict(WORK, target="one"), "here", {}, ("--level", "index")),
                ("same", WORK, "here", same, ()),
                ("partial", WORK, "here", same, ("--update", "partial")),
                ("restored", WORK, "next", history, ()),
                ("prior", dict(WORK, version="c"), "next", dict(history, previous_version="b"), ()),
                ("since", WORK, "here", prior, ("--since", "-")),
            ):
                with self.subTest(tool=tool.name, case=label):
                    args = ("--stage", "edit", "--work", json.dumps(work), "--session", session,
                            "--facts", '{"series":false}')
                    if context is not None and "--since" not in flags:
                        args += ("--context", "-")
                    error = self.call(*args, *flags, stdin=context, tool=tool, reject=True)
                    self.assertIn("series=false", error)
                    self.assertIn("episode", error)

            with self.subTest(tool=tool.name, case="corrected"):
                film = {k: v for k, v in WORK.items() if k != "episode"}
                result = self.context(history, work=film, facts={"series": False}, tool=tool)
                self.assertEqual(result["record"]["open"], [])
                for facts in ({"series": True}, {"series": None}, {}):
                    restored = self.context(history, facts=facts, session="next", tool=tool)
                    self.assertEqual(restored["record"]["open"], ["sound"])
                    self.assertEqual(restored["recheck"]["level"], 4)

    def test_conflicting_prior_identity_forces_fresh_read(self):
        args = ("--stage", "edit", "--work", json.dumps(WORK), "--session", "same",
                "--facts", '{"series":true}')
        for tool in (READER, SKILL / FORWARD):
            with self.subTest(tool=tool.name):
                initial = self.call(*args, tool=tool)
                conflict = changed_copy(initial["receipt"], facts={"series": False})
                result = self.call(*args, "--since", "-", stdin=conflict, tool=tool)
                self.assertEqual(result["context"], "invalid_receipt")
                self.assertFalse(result["reused"])
                self.assertEqual(result["rules"], initial["rules"])

    def test_missing_episode_does_not_erase_scope_or_issue_replacement(self):
        original = self.context({"open": ["inspect-sound"]}, "--impact", '{"recut":"major"}')
        unlocated = {key: value for key, value in WORK.items() if key != "episode"}
        for session, ctx, facts, tool in (
            ("here", {"receipts": [original["receipt"]]}, {}, READER),
            ("next", {"records": [original["record"]]}, {"series": None}, SKILL / FORWARD),
        ):
            with self.subTest(session=session):
                opts = dict(work=unlocated, session=session, facts=facts, tool=tool)
                doubtful = self.context(ctx, **opts)
                handoff = doubtful["handoff"]
                self.assertEqual(handoff["selection"], "missing_identity")
                self.assertEqual(handoff["recovery"], "missing_identity")
                self.assertEqual(doubtful["recheck"]["missing_identity"], ["episode"])
                self.assertEqual(doubtful["recheck"]["level"], 4)
                self.assertIn("inspect-sound", handoff["open"])
                self.assertFalse(doubtful["reused"])
                self.assertTrue({"record", "receipt"}.isdisjoint(doubtful))
                self.context(ctx, "--update", "partial", **opts, reject=True)
                self.context(ctx, "--impact", '{"resolved":"done"}', **opts, reject=True)
                restored = self.context(ctx, session=session, tool=tool)
                self.assertEqual(restored["record"]["open"], ["inspect-sound"])
                self.assertEqual(restored["recheck"]["level"], 4)

    def test_missing_episode_disambiguation_and_branch_isolation(self):
        a = self.context({"open": ["sound"]}, "--impact", '{"recut":"major"}')
        b = self.context({"open": ["subtitle"]}, work=dict(WORK, episode="02"))
        other = self.context({"open": ["vertical"]}, work=dict(WORK, entry="vertical"))
        ctx = {"receipts": [a], "records": [b["record"], other["record"]]}
        no_number = {key: value for key, value in WORK.items() if key != "episode"}
        self.context(ctx, work=no_number, facts={"series": True}, reject=True)
        unknown = self.context(ctx, work=no_number, facts={})
        self.assertTrue({"sound", "subtitle"} <= set(unknown["handoff"]["open"]))
        self.assertNotIn("vertical", unknown["handoff"]["open"])
        self.assertEqual(unknown["recheck"]["level"], 4)
        self.assertTrue({"record", "receipt"}.isdisjoint(unknown))
        self.assertEqual(self.context(ctx, work=dict(WORK, episode="02"))["record"]["open"], ["subtitle"])
        independent = self.context(ctx, work=no_number, facts={"series": False})
        self.assertEqual(independent["record"]["open"], [])
        self.assertEqual(independent["recheck"]["missing_identity"], [])
        self.assertEqual(self.context(ctx, work=dict(WORK, episode="03"))["record"]["open"], [])

    def test_incomplete_location_and_explicit_previous_version(self):
        old = self.context({"open": ["listen"]}, "--impact", '{"recut":"cut"}')
        history = dict(records=[old["record"]], previous_version=WORK["version"])
        current = dict(WORK, version="new")
        for key in ("version", "entry", "project"):
            with self.subTest(key=key):
                incomplete = {k: v for k, v in current.items() if k != key}
                self.context(history, work=incomplete, session="new", reject=True)
        unlocated = {k: v for k, v in current.items() if k != "episode"}
        result = self.context(history, work=unlocated, session="new", facts={})
        self.assertEqual(result["handoff"]["selection"], "missing_identity")
        self.assertIn("listen", result["handoff"]["open"])
        self.assertFalse({"receipt", "record"} & result.keys())
        restored = self.context(history, work=current, session="new")
        self.assertEqual(restored["handoff"]["recovery"], "prior")
        self.assertIn("listen", restored["handoff"]["open"])

    def test_unnumbered_match_cannot_silently_displace_episode(self):
        independent = {k: v for k, v in WORK.items() if k != "episode"}
        one = self.context({"open": ["film"]}, work=independent, facts={"series": False})
        episode = self.context({"open": ["episode"]}, "--impact", '{"recut":"major"}')
        ctx = {"receipts": [one], "records": [episode["record"]]}
        pending = self.context(ctx, work=independent, facts={})
        self.assertEqual(pending["handoff"]["selection"], "missing_identity")
        self.assertEqual(pending["recheck"]["level"], 4)
        self.assertTrue({"film", "episode"} <= set(pending["handoff"]["open"]))
        self.assertTrue({"record", "receipt"}.isdisjoint(pending))
        self.assertFalse(pending["reused"])
        resolved = self.context(ctx, work=independent, facts={"series": False})
        self.assertEqual(resolved["record"]["open"], ["film"])
        self.assertEqual(self.context(ctx)["record"]["open"], ["episode"])

    def test_handbook_distinguishes_approval_and_actual_use(self):
        page = (SKILL / "references/continuity.md").read_text(encoding="utf-8")
        command = shlex.split(re.search(r"```sh\n(.+?)\n```", page, re.S)[1])
        evidence = json.loads(re.search(r"```json\n(.+?)\n```", page, re.S)[1])
        self.assertEqual(command[:3], ["python3", "-B", FORWARD.as_posix()])
        result = self.call(*command[3:], stdin=evidence, tool=SKILL / FORWARD)
        self.assertEqual([v["status"] for v in result["handoff"]["versions"]],
                         ["supported", "supported", "pending"])
        self.assertEqual(result["handoff"]["materials"]["narration"]["state"], "planned")
        self.assertIn("version/ending/approved", result["record"]["open"])
        self.assertNotIn("decision-2", json.dumps(result["record"]))

    def test_named_files_only_and_reject_path_escape(self):
        tool = SKILL / "scripts/verify_files.py"
        file = self.home / "剪辑 A.txt"
        file.write_bytes(b"test material")
        (self.home / "linked").symlink_to(file)
        item = dict(id="source", path=file.name, sha256=sha256(file.read_bytes()).hexdigest())
        jobs = [item, dict(item, id="wrong", sha256="0" * 64), dict(id="new", path=file.name),
                dict(id="absent", path="missing"), dict(id="link", path="linked")]
        result = self.call("--root", self.home, stdin=jobs, tool=tool)
        self.assertEqual([row["result"] for row in result.values()],
                         ["matched", "different", "observed", "missing", "unreadable"])
        self.assertNotIn("test material", str(result))
        self.assertNotIn(str(self.home), str(result))
        for bad in ([item, item], [dict(item, path="../other")], [dict(item, path="/other")]):
            self.call("--root", self.home, stdin=bad, tool=tool, reject=True)

    def test_insertions_split_a_span_without_covering_cards(self):
        tool = SKILL / "scripts/map_insertions.py"
        result = self.call("--duration", "90", "--card", "0", "4.6", "--card", "58", "5.2",
                           "--span", "57", "59", tool=tool)
        self.assertEqual(result["output_duration"], "99.8")
        self.assertEqual(result["cards"][1]["output_range"], ["62.6", "67.8"])
        self.assertEqual([p["output_range"] for p in result["spans"][0]["pieces"]],
                         [["61.6", "62.6"], ["67.8", "68.8"]])
        self.call("--duration", "90", "--card", "91", "2", tool=tool, reject=True)


if __name__ == "__main__":
    unittest.main()
