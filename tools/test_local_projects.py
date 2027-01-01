"""本机项目登记的隔离命令行回归。所有用户和项目资料均在临时目录。"""

from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
from types import SimpleNamespace
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import local_projects


CLI = Path(__file__).resolve().with_name("local_projects.py")


class PlatformSupport(unittest.TestCase):
    def test_missing_fcntl_keeps_discovery_and_reports_unsupported(self):
        code = """
import runpy, sys, unittest
sys.modules['fcntl'] = None
_, script, tools, home = sys.argv
loader = unittest.TestLoader()
suite = loader.discover(tools, pattern='test_local_projects.py')
assert not loader.errors and suite.countTestCases() > 1, loader.errors
sys.argv = [script, 'lookup', home]
runpy.run_path(script, run_name='__main__')
"""
        with TemporaryDirectory() as home:
            result = subprocess.run([sys.executable, "-I", "-B", "-c", code, CLI, CLI.parent, home],
                                    cwd=home, capture_output=True, timeout=15,
                                    env=dict(os.environ, HOME=home, USERPROFILE=home, TMPDIR=home))
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertNotIn(b"Traceback", result.stderr)
            self.assertEqual(json.loads(result.stdout), dict(result="error", reason="unsupported-platform"))
            self.assertFalse((Path(home) / ".xia").exists())


@unittest.skipUnless(local_projects.SUPPORTED, "登记表读写需要 POSIX 目录锁和原子替换")
class LocalProjects(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.table = self.home / ".xia/projects.json"
        self.work = self.home / "试用短片"
        self.art = self.home / "设计 库" / "动效"
        self.work.mkdir()
        self.art.mkdir(parents=True)

    def invoke(self, *args):
        env = dict(PATH=os.defpath, HOME=str(self.home), TMPDIR=str(self.home), PYTHONNOUSERSITE="1")
        return subprocess.run([sys.executable, "-B", CLI, *args], env=env, cwd=self.home,
                              capture_output=True, timeout=15)

    def cli(self, *args, ok=True):
        p = self.invoke(*args)
        if ok:
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)
        self.assertNotEqual(p.returncode, 0, args)
        self.assertNotIn(b"Traceback", p.stderr)

    def pair(self):
        left = self.cli("add", "muxia", "试用", self.work)["id"]
        right = self.cli("add", "yinxia", "试用", self.art)["id"]
        self.cli("link", left, right)
        return left, right

    def test_queries_do_not_initialize_and_init_is_private(self):
        self.assertEqual(self.cli("list"), [])
        self.assertFalse(self.table.parent.exists())
        self.cli("init")
        self.assertEqual(json.loads(self.table.read_bytes()), [])
        self.assertEqual(stat.S_IMODE(self.table.parent.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(self.table.stat().st_mode), 0o600)
        self.pair()
        before = self.table.read_bytes()
        self.cli("init")
        self.assertEqual(self.table.read_bytes(), before)
        self.assertEqual(stat.S_IMODE(self.table.stat().st_mode), 0o600)

    def test_creator_queries_in_isolated_python_leave_private_files_untouched(self):
        left, right = self.pair()
        native = ("--native-id", "work-a")
        self.cli("update", left, *native)
        config = self.table.with_name("project-query.json")
        config.write_text(json.dumps(dict(schema=1, tool=str(CLI), sha256=sha256(CLI.read_bytes()).hexdigest(),
                                          systems=["muxia", "yinxia"])), encoding="utf-8")
        config.chmod(0o600)

        def snapshot():
            return {p.name: (p.stat().st_ino, p.stat().st_mtime_ns, p.read_bytes())
                    for p in self.table.parent.iterdir()}

        def query(*args):
            raw = subprocess.check_output([sys.executable, "-I", "-B", CLI, *args], cwd=self.home,
                                          env=dict(HOME=str(self.home), TMPDIR=str(self.home), PATH=os.defpath),
                                          timeout=5)
            return json.loads(raw)

        before = snapshot()
        for root, system, key, identity, target, other in (
                (self.work, "muxia", left, native, "yinxia", right),
                (self.art, "yinxia", right, (), "muxia", left)):
            seen = query("lookup", root, "--system", system, *identity)
            self.assertEqual((seen["result"], seen["id"]), ("registered", key))
            item, = query("related", seen["id"], "--expect", seen["expect"], "--system", target, *identity)
            self.assertEqual((item["id"], item["status"], item["disabled"]), (other, "ok", False))
        self.assertEqual(snapshot(), before)

    def test_same_names_and_bidirectional_lookup_with_one_relation(self):
        left, right = self.pair()
        other = self.home / "另一份"
        other.mkdir()
        args = ("add", "muxia", "试用", other)
        third = self.cli(*args)["id"]
        self.assertEqual(self.cli(*args)["id"], third)
        self.assertEqual({r["id"] for r in self.cli("list", "--system", "muxia", "--name", "试用")},
                         {left, third})
        self.cli("link", left, left, ok=False)
        self.cli("link", right, left)
        self.assertEqual(sum(len(r["related"]) for r in json.loads(self.table.read_bytes())), 1)
        self.assertEqual([r["id"] for r in self.cli("related", self.work, "--system", "yinxia")], [right])
        self.assertEqual([r["id"] for r in self.cli("related", right)], [left])
        self.assertEqual(self.cli("related", third), [])
        self.cli("unlink", right, left)
        self.cli("unlink", left, right)
        self.assertEqual(self.cli("related", right), [])
        self.cli("link", third, right)
        self.assertEqual([r["id"] for r in self.cli("related", right)], [third])

    def test_move_replacement_and_explicit_update(self):
        left, right = self.pair()
        moved = self.home / "迁址"
        self.art.rename(moved)
        self.cli("related", left, ok=False)
        self.art.mkdir()  # 旧地址已经被另一个项目占用。
        self.cli("related", left, ok=False)
        self.cli("related", self.art, ok=False)
        self.cli("update", right, "--path", self.art, ok=False)
        self.cli("update", right, "--path", moved, "--name", "新名", "--note", "试排")
        row, = self.cli("related", left)
        self.assertEqual((row["id"], row["name"], row["path"], row["note"]),
                         (right, "新名", str(moved), "试排"))

    def test_remove_cleans_links_and_keeps_artifacts(self):
        left, right = self.pair()
        original = self.art / "原稿"
        original.write_bytes(b"original")
        self.cli("remove", right)
        self.assertEqual(self.cli("related", left), [])
        self.assertEqual(original.read_bytes(), b"original")
        self.assertEqual([r["id"] for r in self.cli("list")], [left])

    def test_corrupt_table_is_not_reinitialized(self):
        self.cli("init")
        for raw in (b"[", b"{}", b'[{"id":"missing"}]'):
            self.table.write_bytes(raw)
            self.cli("add", "muxia", "试用", self.work, ok=False)
            self.assertEqual(self.table.read_bytes(), raw)

    def test_linked_table_and_project_are_rejected(self):
        alias = self.home / "别名"
        alias.symlink_to(self.work, target_is_directory=True)
        self.cli("add", "muxia", "试用", alias, ok=False)
        self.cli("init")
        target = self.home / "other.json"
        self.table.rename(target)
        self.table.symlink_to(target)
        self.cli("add", "muxia", "试用", self.work, ok=False)
        self.assertTrue(self.table.is_symlink())
        self.assertEqual(json.loads(target.read_bytes()), [])

    def test_failed_replace_leaves_original_table_and_no_temporary_file(self):
        self.pair()
        before = self.table.read_bytes()
        args = SimpleNamespace(action="add", system="muxia", name="另一个",
                               path=self.home / "new", note=None)
        args.path.mkdir()
        with patch.dict(os.environ, HOME=str(self.home)), \
                patch.object(local_projects.os, "replace", side_effect=OSError("interrupted")):
            with self.assertRaisesRegex(OSError, "interrupted"):
                local_projects.run(args)
        self.assertEqual(self.table.read_bytes(), before)
        self.assertEqual(list(self.table.parent.iterdir()), [self.table])

    def test_unsafe_permissions_and_duplicate_fields_do_not_overwrite(self):
        self.cli("init")
        before = self.table.read_bytes()
        self.table.chmod(0o644)
        self.cli("add", "muxia", "样例", self.work, ok=False)
        self.assertEqual(self.table.read_bytes(), before)
        self.table.chmod(0o600)
        self.cli("add", "muxia", "原名", self.work)
        raw = self.table.read_bytes().replace(b'"name":', b'"name":"x","name":')
        self.table.write_bytes(raw)
        self.cli("init", ok=False)
        self.assertEqual(self.table.read_bytes(), raw)

    def test_parallel_adds_do_not_lose_rows(self):
        paths = [self.home / f"p{i}" for i in range(8)]
        for path in paths:
            path.mkdir()
        with ThreadPoolExecutor(max_workers=8) as pool:
            rows = list(pool.map(lambda p: self.cli("add", "muxia", p.name, p), paths))
        self.assertEqual(len({r["id"] for r in rows}), len(paths))
        self.assertEqual({r["path"] for r in self.cli("list")}, set(map(str, paths)))

    def test_lookup_and_sync_move_preserve_links_and_note(self):
        self.assertEqual(self.cli("lookup", self.art)["result"], "not_registered")
        self.assertFalse(self.table.parent.exists())
        left, right = self.pair()
        self.cli("update", right, "--note", "已有备注")
        before = self.table.read_bytes()
        self.assertEqual(self.cli("lookup", self.art, "--system", "yinxia")["result"], "registered")
        moved = self.art.rename(self.home / "新址")
        found = self.cli("lookup", moved)
        self.assertEqual((found["result"], found["id"]), ("moved", right))
        self.assertEqual(self.table.read_bytes(), before)
        command = ("sync", "yinxia", "新名", moved)
        result = self.cli(*command)
        self.assertEqual((result["result"], result["id"]), ("updated", right))
        peer, = self.cli("related", left)
        self.assertEqual((peer["path"], peer["name"], peer["note"]), (str(moved), "新名", "已有备注"))
        self.assertEqual(self.cli("related", moved)[0]["id"], left)
        prior = self.table.stat()
        self.assertEqual(self.cli(*command)["result"], "unchanged")
        self.assertEqual(self.table.stat().st_ino, prior.st_ino)

    def test_sync_same_name_conflicts_and_directory_replacement(self):
        native = ("--native-id", "work-a")
        first = self.cli("sync", "muxia", "同名", self.work, *native)
        second = self.cli("sync", "muxia", "同名", self.art, "--native-id", "work-b")
        self.assertNotEqual(first["id"], second["id"])
        before = self.table.read_bytes()
        for system, args in (("muxia", ()), ("muxia", ("--native-id", "wrong")), ("yinxia", native)):
            self.cli("sync", system, "错名", self.work, *args, ok=False)
        self.work.rename(self.home / "原目录")
        self.work.mkdir()
        self.cli("sync", "muxia", "同名", self.work, *native, ok=False)
        self.assertEqual(self.table.read_bytes(), before)

    def test_disable_detaches_both_directions_until_explicit_relink(self):
        third = self.home / "另一项"
        third.mkdir()
        low, middle, high = sorted(self.cli("sync", "muxia", p.name, p)["id"]
                                   for p in (self.work, self.art, third))
        self.cli("link", low, middle)
        self.cli("link", middle, high)
        path = next(r["path"] for r in self.cli("list") if r["id"] == middle)
        self.cli("disable", middle)
        before = self.table.read_bytes()
        self.cli("disable", middle)
        self.assertEqual(self.cli("lookup", path)["result"], "disabled")
        self.assertEqual(self.cli("sync", "muxia", "尝试重登", path)["result"], "disabled")
        self.cli("link", low, middle, ok=False)
        self.cli("related", middle, ok=False)
        self.assertEqual(self.table.read_bytes(), before)
        self.cli("enable", middle)
        for key in (low, middle, high):
            self.assertEqual(self.cli("related", key), [])
        self.cli("link", middle, high)
        self.assertEqual(self.cli("related", high)[0]["id"], middle)

    def test_copy_with_same_native_id_requires_explicit_registration(self):
        native = ("--native-id", "work-a")
        left = self.cli("sync", "muxia", "试用", self.work, *native)["id"]
        right = self.cli("sync", "yinxia", "动效", self.art)["id"]
        self.cli("link", left, right)
        copy = self.home / "副本"
        copy.mkdir()
        args = ("muxia", "试用", copy, *native)
        before = self.table.read_bytes()
        self.cli("sync", *args, ok=False)
        self.assertEqual(self.table.read_bytes(), before)
        other = self.cli("add", *args)["id"]
        self.assertNotEqual(other, left)
        self.assertEqual(self.cli("sync", *args)["id"], other)
        self.assertEqual(next(r["related"] for r in self.cli("list") if r["id"] == other), [])
        self.assertEqual(self.cli("related", right)[0]["id"], left)

    def test_parallel_sync_registers_exactly_once(self):
        command = ("sync", "muxia", "试用", self.work, "--native-id", "work-a")
        with ThreadPoolExecutor(max_workers=6) as pool:
            reports = list(pool.map(lambda _: self.cli(*command), range(6)))
        self.assertCountEqual([r["result"] for r in reports], ["created"] + ["unchanged"] * 5)
        row, = self.cli("list")
        self.assertEqual({r["id"] for r in reports}, {row["id"]})

    def conflict(self, reason, *args):
        before = self.table.read_bytes() if self.table.exists() else None
        result = self.invoke(*args)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(json.loads(result.stdout), dict(result="conflict", reason=reason))
        self.assertEqual(self.table.read_bytes() if self.table.exists() else None, before)

    def test_first_sync_must_match_lookup_system_and_native_id(self):
        native = ("--native-id", "work-a")
        seen = self.cli("lookup", self.work, "--system", "muxia", *native)["expect"]
        for system, supplied in (("yinxia", native), ("muxia", ()), ("muxia", ("--native-id", "work-b"))):
            self.conflict("stale-lookup", "sync", system, "别项", self.work, *supplied, "--expect", seen)
        unbound = self.cli("lookup", self.work, "--system", "muxia")["expect"]
        self.conflict("stale-lookup", "sync", "muxia", "别项", self.work, *native, "--expect", unbound)
        self.assertFalse(self.table.exists())
        created = self.cli("sync", "muxia", "原项", self.work, *native, "--expect", seen)
        self.assertEqual((created["result"], created["native_id"]), ("created", "work-a"))

    def test_delayed_related_after_reusing_an_address(self):
        for system, peer, native in (("yinxia", "muxia", ()), ("muxia", "yinxia", ("--native-id", "same"))):
            with self.subTest(system=system):
                a, b, x, y = [self.home / (system + name) for name in "ABXY"]
                for path in (a, b, x, y):
                    path.mkdir()
                for source, target in ((a, x), (b, y)):
                    key = self.cli("add", system, "同名", source, *native)["id"]
                    other = self.cli("add", peer, "同名", target)["id"]
                    self.cli("link", key, other)
                seen = self.cli("lookup", a, "--system", system, *native)
                self.cli("related", a, *native, "--expect", seen["expect"], ok=False)
                moved = a.rename(self.home / (system + "-new"))
                self.cli("sync", system, "同名", moved, *native)
                self.cli("sync", system, "同名", b.rename(a), *native)
                self.conflict("stale-lookup", "related", seen["id"], *native, "--expect", seen["expect"])
                self.assertEqual(self.cli("related", a, *native)[0]["path"], str(y))
                now = self.cli("lookup", moved, "--system", system, *native)
                self.assertEqual(seen["id"], now["id"])
                item, = self.cli("related", now["id"], "--system", peer, *native, "--expect", now["expect"])
                self.assertEqual(item["path"], str(x))
                reverse = self.cli("lookup", x, "--system", peer)
                self.cli("unlink", now["id"], item["id"])
                for source, identity in ((now, native), (reverse, ())):
                    self.conflict("stale-lookup", "related", source["id"], *identity, "--expect", source["expect"])

    def test_legacy_row_needs_explicit_native_binding(self):
        left, right = self.pair()
        original = self.table.read_bytes()
        self.assertNotIn(b"native_id", original)
        self.assertNotIn(b"disabled", original)
        self.assertEqual(self.cli("sync", "muxia", "试用", self.work)["result"], "unchanged")
        self.assertEqual(self.table.read_bytes(), original)
        native = ("--native-id", "work-id")
        self.conflict("native-id-unbound", "sync", "muxia", "试用", self.work, *native)
        self.cli("update", left, *native)
        self.conflict("native-id-required", "related", left)
        self.conflict("native-id-mismatch", "related", self.work, "--native-id", "other")
        self.conflict("native-id-mismatch", "update", left, "--native-id", "other")
        self.conflict("native-id-required", "sync", "muxia", "改名", self.work)
        self.assertEqual(self.cli("related", self.work, *native)[0]["id"], right)
        self.assertEqual(self.cli("related", right)[0]["native_id"], "work-id")

    def test_lookup_distinguishes_missing_conflict_and_new_copy(self):
        self.conflict("directory-unavailable", "lookup", self.home / "missing")
        self.assertFalse(self.table.parent.exists())
        self.cli("sync", "muxia", "试用", self.work, "--native-id", "a")
        self.conflict("system-mismatch", "lookup", self.work, "--system", "yinxia")
        self.conflict("another-copy", "lookup", self.art, "--system", "muxia", "--native-id", "a")
        self.conflict("another-copy", "sync", "muxia", "副本", self.art, "--native-id", "a")
        self.work.rename(self.home / "移走")
        self.work.mkdir()
        self.conflict("directory-replaced", "lookup", self.work)
        self.conflict("directory-replaced", "sync", "muxia", "原址", self.work, "--native-id", "a")

    def test_disabled_move_and_remove_are_different(self):
        native = ("--native-id", "w1")
        left = self.cli("sync", "muxia", "作品", self.work, *native)["id"]
        right = self.cli("add", "yinxia", "水印", self.art)["id"]
        self.cli("link", left, right)
        self.cli("disable", left)
        moved = self.work.rename(self.home / "迁址")
        command = ("sync", "muxia", "作品", moved, *native)
        before = self.table.read_bytes()
        self.assertEqual(self.cli(*command)["result"], "disabled")
        self.cli("enable", left, *native, ok=False)
        self.cli("add", "muxia", "作品", moved, *native, ok=False)
        self.assertEqual(self.table.read_bytes(), before)
        self.cli("update", left, "--path", moved, *native)
        self.conflict("native-id-required", "enable", left)
        self.cli("enable", left, *native)
        self.assertEqual(self.cli("related", left, *native), [])
        self.cli("remove", left)
        new = self.cli(*command)
        self.assertEqual(new["result"], "created")
        self.assertNotEqual(new["id"], left)
        self.assertEqual(self.cli("related", right), [])

    def test_invalid_optional_fields_or_disabled_link_not_repaired_silently(self):
        self.pair()
        rows = json.loads(self.table.read_bytes())
        for patch_row in (dict(disabled="false"), dict(native_id=""), dict(native_id=None),
                          dict(native_id=["id"]), dict(disabled=True)):
            changed = [rows[0] | patch_row, rows[1]]
            self.table.write_text(json.dumps(changed))
            before = self.table.read_bytes()
            self.cli("sync", "muxia", "试用", self.work, ok=False)
            self.assertEqual(self.table.read_bytes(), before)

    def test_racing_disable_and_sync_cannot_revive_links(self):
        left, right = self.pair()
        actions = [("sync", "muxia", "试用", self.work)] * 4 + [("disable", left)]
        with ThreadPoolExecutor(max_workers=len(actions)) as pool:
            list(pool.map(lambda args: self.cli(*args), actions))
        self.assertEqual(self.cli("lookup", self.work)["result"], "disabled")
        self.assertEqual(self.cli("related", right), [])

    def test_delayed_sync_cannot_switch_to_another_copy(self):
        for system, native in (("yinxia", ()), ("muxia", ("--native-id", "same"))):
            with self.subTest(system=system):
                a, b = self.home / (system + "-a"), self.home / (system + "-b")
                a.mkdir()
                b.mkdir()
                if native:
                    original = self.cli("add", system, "A", a, *native)
                other = self.cli("add", system, "B", b, *native)
                observed = self.cli("lookup", a, "--system", system, *native)
                moved = a.rename(self.home / (system + "-moved"))
                if native:
                    self.cli("update", original["id"], "--path", moved, *native)
                b.rename(a)
                self.conflict("stale-lookup", "sync", system, "迟到的 A", a,
                              *native, "--expect", observed["expect"])
                current = self.cli("lookup", a, "--system", system, *native)
                self.assertEqual((current["id"], current["name"]), (other["id"], "B"))
                result = self.cli("sync", system, "B", a, *native, "--expect", current["expect"])
                self.assertEqual(result["id"], other["id"])

    def test_creation_time_availability_changes_cannot_reactivate(self):
        row = self.cli("add", "yinxia", "原名", self.art)
        self.cli("disable", row["id"])
        data = json.loads(self.table.read_bytes())
        identity = data[0]["identity"]
        identity[2] = 1 if identity[2] is None else None
        self.table.write_text(json.dumps(data))
        moved = self.art.rename(self.home / "迁址")
        self.conflict("identity-uncertain", "lookup", moved)
        self.conflict("identity-uncertain", "sync", "yinxia", "迁址后", moved)
        self.assertEqual(len(self.cli("list")), 1)
        if identity[2] is None:
            fixed = self.cli("update", row["id"], "--path", moved, "--confirm-identity")
            self.assertTrue(fixed["disabled"])
            self.assertEqual(self.cli("lookup", moved)["result"], "disabled")

    def test_same_directory_spelling_depends_on_the_filesystem(self):
        for original, alternate in (("Design", "design"), ("Café", "Cafe\u0301")):
            with self.subTest(original=original):
                path, alias = self.home / original, self.home / alternate
                path.mkdir()
                row = self.cli("sync", "yinxia", "动效", path)
                if not alias.exists():
                    alias.mkdir()
                    self.assertEqual(self.cli("lookup", alias)["result"], "not_registered")
                    self.assertNotEqual(self.cli("sync", "yinxia", "动效", alias)["id"], row["id"])
                    continue
                self.assertTrue(path.samefile(alias))
                before = self.table.read_bytes()
                seen = self.cli("lookup", alias, "--system", "yinxia")
                self.assertEqual((seen["result"], seen["id"]), ("registered", row["id"]))
                sync = self.cli("sync", "yinxia", "动效", alias, "--expect", seen["expect"])
                self.assertEqual(sync["result"], "unchanged")
                self.assertEqual(self.cli("related", alias), [])
                self.assertEqual(self.table.read_bytes(), before)
                path.rename(self.home / (original + "-old"))
                path.mkdir()
                self.conflict("directory-replaced", "lookup", alias)
                self.conflict("directory-replaced", "sync", "yinxia", "另一个", alias)

    def test_confirm_creation_time_preserves_identity_and_links(self):
        left, right = self.pair()
        native = ("--native-id", "work-a")
        self.cli("update", left, "--note", "保留", *native)
        rows = json.loads(self.table.read_bytes())
        birth = rows[0]["identity"][2]
        if hasattr(self.work.stat(), "st_birthtime"):
            self.assertIsInstance(birth, int)
        # 不提供创建时间的平台也必须拒绝把已有值改回空值。
        rows[0]["identity"][2] = None if birth is not None else 1
        self.table.write_text(json.dumps(rows))
        before = self.table.read_bytes()
        self.conflict("identity-uncertain", "lookup", self.work)
        self.cli("update", left, "--confirm-identity", "--path", self.art, *native, ok=False)
        self.cli("update", left, "--confirm-identity", "--native-id", "wrong", ok=False)
        self.cli("update", left, "--confirm-identity", ok=False)
        self.assertEqual(before, self.table.read_bytes())
        if birth is None:
            self.cli("update", left, "--confirm-identity", *native, ok=False)
            self.assertEqual(before, self.table.read_bytes())
            return
        item = self.cli("update", left, "--confirm-identity", *native)
        self.assertEqual((item["id"], item["note"], item["related"]), (left, "保留", [right]))
        rows[0]["identity"][2] = birth
        self.assertEqual(json.loads(self.table.read_bytes()), rows)
        rows[0]["identity"][2] = birth + 1
        self.table.write_text(json.dumps(rows))
        self.cli("update", left, "--confirm-identity", *native, ok=False)
        self.assertEqual(json.loads(self.table.read_bytes()), rows)

    def test_existing_shared_parent_is_not_modified(self):
        self.table.parent.mkdir()
        self.table.parent.chmod(0o755)
        for args in (("lookup", self.art), ("sync", "yinxia", "试用", self.art)):
            result = self.invoke(*args)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(json.loads(result.stdout), dict(result="error", reason="private-directory-required"))
        self.assertEqual(stat.S_IMODE(self.table.parent.stat().st_mode), 0o755)
        self.assertEqual(list(self.table.parent.iterdir()), [])

    def test_lock_timeout_is_a_recoverable_error(self):
        import fcntl
        for invalid in ("-1", "nan", "inf"):
            self.cli("--lock-timeout", invalid, "init", ok=False)
            self.assertFalse(self.table.parent.exists())
        self.cli("init")
        before = self.table.read_bytes()
        fd = os.open(self.table.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            for args in (("lookup", self.art), ("sync", "yinxia", "试用", self.art)):
                result = self.invoke("--lock-timeout", "0.1", *args)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(json.loads(result.stdout), dict(result="error", reason="lock-timeout"))
        finally:
            os.close(fd)
        self.assertEqual(self.table.read_bytes(), before)
        self.assertEqual(self.cli("sync", "yinxia", "试用", self.art)["result"], "created")

    def test_registry_directory_lost_before_open_does_not_report_created(self):
        args = SimpleNamespace(action="sync", system="yinxia", name="试用", path=self.art)
        with patch.dict(os.environ, HOME=str(self.home)), \
                patch.object(local_projects.os, "open", side_effect=FileNotFoundError):
            with self.assertRaises(FileNotFoundError):
                local_projects.run(args)
        self.assertFalse(self.table.exists())


@unittest.skipUnless(local_projects.SUPPORTED, "登记表读写需要 POSIX 目录锁和原子替换")
class VolumeBinding(unittest.TestCase):
    """使用真实目录与锁，仅替换卷依据、设备号和平台缺失的创建时间。"""

    def setUp(self):
        home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, HOME=str(home)))
        self.table = home / ".xia/projects.json"
        self.work, self.art = home / "短片", home / "动效"
        self.work.mkdir()
        self.art.mkdir()
        self.shift, self.birth = {}, {}
        directory = local_projects.directory

        def observe(path):
            device, inode, birth = directory(path)
            path = Path(path)
            created = self.birth.get(path, birth if birth is not None else 100)
            return [device + self.shift.get(path, 0), inode, created]

        self.enterContext(patch.object(local_projects, "directory", observe))
        self.probe = self.enterContext(patch.object(local_projects, "volume_digest"))
        self.probe.side_effect = lambda path, identity, salt: sha256(salt.encode()).hexdigest()
        self.native = ("--native-id", "work-a")
        self.left = self.cli("add", "muxia", "试用", self.work, *self.native)["id"]
        self.right = self.cli("add", "yinxia", "试用", self.art, "--note", "保留")["id"]
        self.cli("link", self.left, self.right)

    def cli(self, *args, reject=False):
        before = self.table.read_bytes() if reject else None
        out, err = StringIO(), StringIO()
        with patch.object(sys, "argv", [str(CLI), *map(str, args)]), redirect_stdout(out), redirect_stderr(err):
            try:
                code = local_projects.main() or 0
            except SystemExit as exit:
                code = exit.code
        if reject:
            self.assertIn(code, (1, 2), args)
            self.assertNotIn("usage:", err.getvalue(), args)
            self.assertEqual(self.table.read_bytes(), before)
        else:
            self.assertEqual(code, 0, (args, out.getvalue(), err.getvalue()))
        return json.loads(out.getvalue()) if out.getvalue() else None

    def pin_pair(self):
        self.cli("update", self.left, "--pin-volume", *self.native)
        self.cli("update", self.right, "--pin-volume")

    def test_explicit_pin_requires_intact_active_registration(self):
        self.probe.assert_not_called()
        self.assertNotIn(b'"volume"', self.table.read_bytes())
        pin = ("update", self.left, "--pin-volume")
        for extra in ((), ("--native-id", "wrong"), (*self.native, "--name", "另名"),
                      (*self.native, "--path", self.work), (*self.native, "--confirm-identity")):
            self.cli(*pin, *extra, reject=True)
        self.cli("update", self.right, "--pin-volume", *self.native, reject=True)
        self.cli(*pin, *self.native)
        self.cli(*pin, *self.native, reject=True)
        self.shift[self.art] = 1
        self.cli("lookup", self.art, reject=True)
        self.cli("update", self.right, "--pin-volume", reject=True)
        self.shift.clear()
        self.cli("disable", self.right)
        self.cli("update", self.right, "--pin-volume", reject=True)

    def test_device_change_is_read_only_in_both_directions_until_explicit_refresh(self):
        self.pin_pair()
        saved = json.loads(self.table.read_bytes())
        self.assertNotEqual(saved[0]["volume"]["salt"], saved[1]["volume"]["salt"])
        for row in saved:
            row["identity"][0] += 1
        self.table.write_text(json.dumps(saved))
        before = self.table.read_bytes(), self.table.stat().st_ino
        for path, system, source, native, peer, target in (
                (self.work, "muxia", self.left, self.native, "yinxia", self.right),
                (self.art, "yinxia", self.right, (), "muxia", self.left)):
            seen = self.cli("lookup", path, "--system", system, *native)
            self.assertEqual((seen["result"], seen["id"]), ("registered", source))
            token = ("--expect", seen["expect"])
            item, = self.cli("related", source, "--system", peer, *native, *token)
            self.assertEqual((item["id"], item["status"]), (target, "ok"))
            self.assertNotIn("volume", item)
            self.assertEqual(self.cli("sync", system, "试用", path, *native, *token)["result"], "unchanged")
        self.cli("lookup", self.work, "--native-id", "wrong", reject=True)
        self.cli("related", self.left, reject=True)
        self.assertEqual((self.table.read_bytes(), self.table.stat().st_ino), before)
        self.cli("update", self.left, "--path", self.work, *self.native)
        saved[0]["identity"][0] -= 1
        self.assertEqual(json.loads(self.table.read_bytes()), saved)

    def test_expect_tracks_each_live_endpoint_even_without_a_registry_write(self):
        self.pin_pair()
        before = self.table.read_bytes()
        query = ("lookup", self.art, "--system", "yinxia")
        for path in (self.work, self.art):
            token = self.cli(*query)["expect"]
            self.shift[path] = 1
            result = self.cli("related", self.right, "--expect", token, reject=True)
            self.assertEqual(result, dict(result="conflict", reason="stale-lookup"))
            fresh = self.cli(*query)["expect"]
            self.assertNotEqual(token, fresh)
            self.assertEqual(self.cli("related", self.right, "--expect", fresh)[0]["id"], self.left)
        self.assertEqual(self.table.read_bytes(), before)

    def test_missing_or_different_volume_fails_even_with_identical_device_numbers(self):
        self.pin_pair()
        token = self.cli("lookup", self.art, "--system", "yinxia")["expect"]
        probe = self.probe.side_effect
        for unavailable in (OSError(), ValueError(), lambda *args: "f" * 64):
            self.probe.side_effect = unavailable
            self.cli("lookup", self.art, reject=True)
            self.cli("related", self.right, "--expect", token, reject=True)
            self.cli("sync", "yinxia", "试用", self.art, reject=True)
            self.cli("update", self.right, "--path", self.art, reject=True)
        moved = self.art.rename(self.art.with_name("迁址"))
        self.cli("lookup", moved, reject=True)
        self.cli("sync", "yinxia", "试用", moved, reject=True)
        self.probe.side_effect = probe
        self.assertEqual(self.cli("lookup", moved)["result"], "moved")

    def test_missing_birth_cannot_be_pinned_or_recovered(self):
        original = self.table.read_bytes()
        rows = json.loads(original)
        birth = rows[1]["identity"][2]
        rows[1]["identity"][2] = self.birth[self.art] = None
        self.table.write_text(json.dumps(rows))
        self.cli("update", self.right, "--pin-volume", reject=True)
        self.table.write_bytes(original)
        self.birth.clear()
        self.pin_pair()
        self.shift[self.art] = 1
        for changed in (None, 0, birth + 1):
            self.birth[self.art] = changed
            self.cli("lookup", self.art, reject=True)
            self.cli("sync", "yinxia", "试用", self.art, reject=True)

    def test_drift_after_disable_never_revives_or_registers_another_row(self):
        self.pin_pair()
        self.cli("disable", self.right)
        before = self.table.read_bytes()
        self.shift[self.art] = 1
        for action in ("lookup", "sync"):
            args = SimpleNamespace(action=action, path=self.art, name="试用", system="yinxia")
            try:
                result = local_projects.run(args)
            except local_projects.Conflict:
                continue
            self.assertEqual((result["result"], result["id"]), ("disabled", self.right))
        self.cli("add", "yinxia", "试用", self.art, reject=True)
        self.cli("enable", self.right, reject=True)
        self.cli("update", self.right, "--path", self.art, "--note", "不应覆盖", reject=True)
        self.assertEqual(self.cli("related", self.left, *self.native), [])
        self.assertEqual(self.table.read_bytes(), before)
        fixed = self.cli("update", self.right, "--path", self.art)
        self.assertTrue(fixed["disabled"])
        self.assertEqual(fixed["related"], [])
        expected = json.loads(before)
        expected[1]["identity"][0] += 1
        self.assertEqual(json.loads(self.table.read_bytes()), expected)
        self.cli("enable", self.right)
        self.assertEqual(self.cli("lookup", self.art)["id"], self.right)
        self.assertEqual(self.cli("related", self.right), [])

    def test_move_and_changed_time_precision_never_bypass_disable(self):
        self.pin_pair()
        self.cli("disable", self.right)
        moved = self.art.rename(self.art.with_name("迁址"))
        self.birth[moved] = json.loads(self.table.read_bytes())[1]["identity"][2] + 1
        for shift in (0, 1):
            self.shift[moved] = shift
            self.cli("lookup", moved, reject=True)
            self.cli("sync", "yinxia", "异名", moved, reject=True)
            self.cli("add", "yinxia", "试用", moved, reject=True)

    def test_legacy_move_and_device_change_require_unambiguous_identity(self):
        self.cli("disable", self.right)
        moved = self.art.rename(self.art.with_name("迁址"))
        self.shift[moved] = 1
        saved = json.loads(self.table.read_bytes())
        birth = saved[1]["identity"][2]
        for old, new in ((None, None), (None, birth), (birth, None), (birth, birth)):
            saved[1]["identity"][2] = old
            self.birth[moved] = new
            self.table.write_text(json.dumps(saved))
            self.cli("lookup", moved, reject=True)
            self.cli("sync", "yinxia", "异名", moved, reject=True)
            self.cli("update", self.right, "--path", moved, "--confirm-identity", reject=True)
        # 不同设备、创建时间明确不同的旧表候选可另登，绝不继承关系。
        self.birth[moved] = birth + 1_000_000_000
        other = self.cli("add", "yinxia", "独立副本", moved)
        self.assertNotEqual(other["id"], self.right)
        self.assertEqual(other["related"], [])

    def test_recheck_during_save_rejects_observation_change(self):
        self.pin_pair()
        self.shift[self.art] = 1
        sync = os.fsync

        def change(fd):
            sync(fd)
            self.shift[self.art] = 2

        with patch.object(os, "fsync", side_effect=change):
            self.cli("update", self.right, "--path", self.art, reject=True)
        self.assertEqual(list(self.table.parent.iterdir()), [self.table])

    def test_legacy_float_precision_change_does_not_bypass_disable(self):
        self.cli("disable", self.right)
        moved = self.art.rename(self.art.with_name("不同地址"))
        exact = 1_800_000_000_000_000_021
        rounded = round((exact / 1_000_000_000) * 1_000_000_000)
        self.assertEqual(exact - rounded, 21)
        saved = json.loads(self.table.read_bytes())
        for old, new in ((exact, rounded), (rounded, exact)):
            saved[1]["identity"][2] = old
            self.table.write_text(json.dumps(saved))
            self.birth[moved] = new
            for shift in (0, 1):
                self.shift[moved] = shift
                self.cli("lookup", moved, "--system", "yinxia", reject=True)
                self.cli("sync", "yinxia", "新名", moved, reject=True)
                self.cli("add", "yinxia", "独立副本", moved, reject=True)

    def test_other_volume_can_reuse_inode_with_distinct_creation_time(self):
        directory = local_projects.directory
        origin = directory(self.work)
        other = [origin[0] + 1, origin[1], origin[2] + 1_000_000_000]
        saved = json.loads(self.table.read_bytes())
        saved[1]["identity"] = other.copy()
        self.table.write_text(json.dumps(saved))
        with patch.object(local_projects, "directory", lambda p: other if Path(p) == self.art else directory(p)):
            self.cli("update", self.left, "--pin-volume", *self.native)
            self.assertEqual(self.cli("lookup", self.art)["id"], self.right)
            self.assertEqual(self.cli("related", self.right)[0]["id"], self.left)
            other[2] = origin[2] + 1
            self.cli("lookup", self.art, reject=True)
            other[2] = saved[1]["identity"][2]
            self.work.rename(self.work.with_name("原件移走"))
            self.cli("lookup", self.art, reject=True)

    def test_no_registering_or_relinking_after_move_with_device_change_or_replacement(self):
        self.pin_pair()
        token = self.cli("lookup", self.work, "--system", "muxia", *self.native)["expect"]
        moved = self.art.rename(self.art.with_name("新址"))
        self.art.mkdir()
        for path in (moved, self.art):
            self.shift[path] = 1
            self.cli("lookup", path, reject=True)
            for command in ("add", "sync"):
                self.cli(command, "yinxia", "试用", path, reject=True)
            self.cli("update", self.right, "--path", path, reject=True)
        self.cli("related", self.left, *self.native, "--expect", token, reject=True)

    def test_ambiguous_current_identity_and_malformed_evidence_are_not_repaired(self):
        self.cli("update", self.right, "--pin-volume")
        left, right = json.loads(self.table.read_bytes())
        volume = right["volume"]
        for bad in (None, {}, volume | {"extra": True}, volume | {"kind": "unknown"},
                    volume | {"salt": ""}, volume | {"digest": "f" * 63}):
            self.table.write_text(json.dumps([left, right | {"volume": bad}]))
            self.cli("init", reject=True)
        # 旧行保存的严格身份和增强行恢复后的身份指向同一目录。
        left["identity"] = right["identity"].copy()
        right["identity"][0] += 1
        self.table.write_text(json.dumps([left, right]))
        self.cli("lookup", self.art, reject=True)
        self.cli("sync", "yinxia", "试用", self.art, reject=True)


if __name__ == "__main__":
    unittest.main()
