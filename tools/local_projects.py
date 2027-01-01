"""管理 ~/.xia/projects.json。只读项目目录身份，不在项目里写文件。"""

import argparse
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import secrets
import stat
import sys
import time

try:
    import fcntl
except ImportError:
    fcntl = None


SUPPORTED = (os.name == "posix" and hasattr(fcntl, "flock")
             and all(hasattr(os, key) for key in ("O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK"))
             and {os.open, os.rename, os.unlink} <= os.supports_dir_fd)
LOCK_TIMEOUT = 2.0

TABLE = "projects.json"
FIELDS = {"id", "system", "name", "path", "note", "related", "identity"}
OPTIONAL = {"native_id", "disabled", "volume"}
VOLUME_KIND = "macos-data-v1"


class Conflict(ValueError):
    """可由调用方直接识别的身份冲突。"""


class RegistryError(ValueError):
    """调用方须保留业务结果，暂停依赖登记的操作。"""

    def __init__(self, reason, message):
        super().__init__(message)
        self.reason = reason


def require(ok, reason="登记表格式错误，已停止操作"):
    if not ok:
        raise ValueError(reason)


def native_id(value):
    require(isinstance(value, str) and value and value.strip() == value and value.isprintable(),
            "原生 ID 必须是非空、无首尾空格的文本")
    return value


def directory(path):
    p = Path(path)
    require(p.is_absolute() and p != p.parent and p.resolve(strict=True) == p and p.is_dir(),
            "请指定实际项目目录的物理绝对路径，不能使用符号链接")
    return identity_of(p.stat())


def identity_of(info):
    # 同一文件系统内重命名保留身份。支持创建时间的平台另防目录编号复用。
    birth = getattr(info, "st_birthtime_ns", None)
    if birth is None and hasattr(info, "st_birthtime"):
        # macOS 的部分 Python 仅提供以秒计的浮点值，不以 ctime 代替创建时间。
        birth = round(info.st_birthtime * 1_000_000_000)
    return [info.st_dev, info.st_ino, birth]


def volume_digest(path, identity, salt):
    """只在本机启动数据卷取证。原始主机和卷标识不出此函数。"""
    missing = "无法核实本机启动数据卷和目录身份"
    require(sys.platform == "darwin" and identity[1] > 0 and (identity[2] or 0) > 0, missing)
    try:
        import ctypes
        import struct
        libc = ctypes.CDLL(None)
        read_attrs, get_host = libc.fgetattrlist, libc.gethostuuid
    except (ImportError, AttributeError) as error:
        raise ValueError(missing) from error

    # Darwin sys/attr.h。按返回掩码及实际长度验收，不能把缺失字段当作零。
    def attrs(common, volume):
        request = ctypes.create_string_buffer(struct.pack("=HH5I", 5, 0, 0x80000000 | common,
                                                          (0x80000000 | volume) if volume else 0, 0, 0, 0))
        data = ctypes.create_string_buffer(2048)
        require(read_attrs(fd, request, data, len(data), 0) == 0, missing)
        size, cm, vol, _, _, _ = struct.unpack_from("=6I", data.raw)
        require(24 <= size <= len(data) and cm == (0x80000000 | common) and vol == volume, missing)
        return data.raw[:size]

    def text_at(offset, value):
        delta, length = struct.unpack_from("=iI", data, offset)
        start = offset + delta
        require(start >= 60 and length == len(value) and data[start:start + length] == value, missing)

    data_root = "/System/Volumes/Data"
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        root = os.stat(data_root, follow_symlinks=False)
        require(stat.S_ISDIR(root.st_mode) and root.st_dev == identity[0]
                and identity_of(os.fstat(fd)) == identity, missing)
        # MOUNTPOINT、MOUNTFLAGS、UUID、FSTYPENAME。拒绝只读、联合、可移除和快照挂载。
        data = attrs(0, 0x00145000)
        require(len(data) >= 60, missing)
        text_at(24, os.fsencode(data_root) + b"\0")
        text_at(52, b"apfs\0")
        flags, volume = struct.unpack_from("=I16s", data, 32)
        require(flags & 0x1000 and not flags & 0x40000221, missing)
        # 另取内核创建时间，避免 Python 浮点秒舍入掩盖目录更换。
        created = attrs(0x200, 0)
        require(len(created) == 40, missing)
        seconds, nanos = struct.unpack_from("=qq", created, 24)
        require(seconds > 0 and 0 <= nanos < 1_000_000_000, missing)
        host = ctypes.create_string_buffer(16)
        require(get_host(host, (ctypes.c_long * 2)(1, 0)) == 0, missing)
        require(all(any(value) and value != b"\xff" * 16 for value in (volume, host.raw)), missing)
        require(identity_of(os.fstat(fd)) == identity and directory(path) == identity, missing)
        return sha256(VOLUME_KIND.encode() + bytes.fromhex(salt) + host.raw + volume
                      + str(identity[1]).encode() + created[24:]).hexdigest()
    finally:
        os.close(fd)


def ambiguous_birth(a, b):
    # 秒值及乘回纳秒各会舍入。用两个浮点间距保守拦截，绝不用近似值命中。
    if not a or not b:
        return True
    spacing = 1 << max(0, max(abs(a), abs(b)).bit_length() - sys.float_info.mant_dig)
    return abs(a - b) <= 2 * spacing


def compare_identity(saved, current):
    if saved == current:
        return "ok"
    if saved[:2] == current[:2] and ambiguous_birth(saved[2], current[2]):
        return "uncertain"
    return "changed"


def state_at(row, path, current, *, maintain=False):
    saved = row["identity"]
    state = compare_identity(saved, current)
    if "volume" not in row or saved[1] != current[1]:
        return state
    # 同编号的创建时间缺失、精度改变或同时迁址，都不能退回新建登记。
    if saved[2] != current[2]:
        # 不同卷可以复用编号。仅当原对象仍在原址且创建时间明确不同时排除。
        if path != row["path"] and not ambiguous_birth(saved[2], current[2]):
            original, live = observation(row, row["path"])
            if original == "ok" and live[0] != current[0]:
                return "changed"
        return "uncertain"
    if saved[0] != current[0]:
        if not same_address(row["path"], path, current):
            return "uncertain"
        if row.get("disabled") and not maintain:
            return "changed"
    pin = row["volume"]
    try:
        return "ok" if volume_digest(path, current, pin["salt"]) == pin["digest"] else "changed"
    except (OSError, RuntimeError, ValueError):
        return "uncertain"


def observation(row, path):
    try:
        current = directory(path)
        return ("ok" if row is None else state_at(row, path, current)), current
    except (OSError, RuntimeError, ValueError):
        return "unavailable", None


def status(row):
    return observation(row, row["path"])[0]


def check(rows):
    require(isinstance(rows, list))
    ids, paths, instances, disabled = set(), set(), set(), set()
    for row in rows:
        require(isinstance(row, dict) and FIELDS <= row.keys() <= FIELDS | OPTIONAL)
        if "native_id" in row:
            native_id(row["native_id"])
        require(type(row.get("disabled", False)) is bool)
        for key in ("id", "system", "name", "path", "note"):
            value = row[key]
            require(isinstance(value, str) and (key == "note" or value.strip())
                    and (not value or value.isprintable()))
        key, path, identity = row["id"], row["path"], row["identity"]
        require(re.fullmatch(r"p[0-9a-f]{12}", key) and key not in ids)
        require(re.fullmatch(r"[a-z][a-z0-9_-]*", row["system"]), "系统标识应为小写英文短名")
        require(Path(path).is_absolute() and ".." not in Path(path).parts and str(Path(path)) == path)
        require(isinstance(identity, list) and len(identity) == 3
                and all(type(n) is int for n in identity[:2])
                and (identity[2] is None or type(identity[2]) is int))
        if "volume" in row:
            pin = row["volume"]
            require(identity[1] > 0 and (identity[2] or 0) > 0 and isinstance(pin, dict)
                    and pin.keys() == {"kind", "salt", "digest"} and pin["kind"] == VOLUME_KIND
                    and all(isinstance(pin[k], str) and re.fullmatch(r"[0-9a-f]{%d}" % n, pin[k])
                            for k, n in (("salt", 32), ("digest", 64))))
        require(path not in paths and tuple(identity) not in instances, "此地址或实际目录已有登记")
        ids.add(key)
        if row.get("disabled"):
            disabled.add(key)
        paths.add(path)
        instances.add(tuple(identity))
    for row in rows:
        links = row["related"]
        # 每对关系只存在 ID 较小的一行。反向查询由同一张表推导。
        require(row["id"] not in disabled or not links)
        require(isinstance(links, list) and all(isinstance(k, str) and k in ids and k not in disabled
                and k > row["id"] for k in links) and len(set(links)) == len(links))


def unique(pairs):
    row = dict(pairs)
    require(len(row) == len(pairs))
    return row


def load(fd):
    try:
        table = os.open(TABLE, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    except FileNotFoundError:
        return None
    with os.fdopen(table, "rb") as f:
        info = os.fstat(table)
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid()
                and info.st_nlink == 1 and not info.st_mode & 0o077, "登记表应为本人独占的普通文件")
        rows = json.loads(f.read().decode("utf-8"), object_pairs_hook=unique)
    check(rows)
    return rows


def save(fd, rows, *, before_replace=None):
    check(rows)
    data = (json.dumps(rows, ensure_ascii=False, indent=2) + "\n").encode()
    tmp = ".projects-" + secrets.token_hex(10)
    file = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600, dir_fd=fd)
    try:
        with os.fdopen(file, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if before_replace is not None:
            before_replace()
        os.replace(tmp, TABLE, src_dir_fd=fd, dst_dir_fd=fd)
    finally:
        try:
            os.unlink(tmp, dir_fd=fd)
        except FileNotFoundError:
            pass


def verify_native(row, expected, *, required=False):
    saved = row.get("native_id")
    if expected is None:
        if required and saved is not None:
            raise Conflict("native-id-required")
    elif saved is None:
        raise Conflict("native-id-unbound")
    elif saved != expected:
        raise Conflict("native-id-mismatch")


def same_address(saved_path, path, identity):
    """保留仍有效的原拼写。由实际卷识别大小写和 Unicode 别名。"""
    if saved_path == path:
        return True
    try:
        return directory(saved_path) == identity
    except (OSError, RuntimeError, ValueError):
        return False


def locate(rows, path, identity, system, native, *, confirm=None, maintain=None):
    """按目录身份找回原登记。地址已被其他对象占用时不能用另一条件覆盖。"""
    match = None
    for row in rows:
        state = state_at(row, path, identity, maintain=row is maintain and row["path"] == path)
        if row is confirm:
            require(state == "uncertain" and row["identity"][2] is None and identity[2] is not None,
                    "只能为同一设备和目录编号的旧登记补录缺少的创建时间")
            state = "ok"
        if state == "uncertain":
            raise Conflict("identity-uncertain")
        if state != "ok" and (row["identity"] == identity or same_address(row["path"], path, identity)):
            raise Conflict("directory-replaced")
        if state == "ok":
            if match is not None:
                raise Conflict("identity-uncertain")
            match = row
    if match is not None:
        if system is not None and match["system"] != system:
            raise Conflict("system-mismatch")
        verify_native(match, native)
    else:
        # 旧行未取卷依据。换设备兼迁址且无法用创建时间排除原对象时不能另登。
        for row in rows:
            _, inode, birth = row["identity"]
            if inode == identity[1] and ambiguous_birth(birth, identity[2]):
                raise Conflict("identity-uncertain")
    return match


def expectation(path, identity, system, native, row):
    """同时绑定调用方所见的业务身份，未登记时也不能串用其他项目的核对值。"""
    evidence = json.dumps([path, identity, system, native, row], sort_keys=True, separators=(",", ":"))
    return sha256(evidence.encode()).hexdigest()


def apply(rows, args, *, checks=None):
    def get(key):
        row = next((r for r in rows if r["id"] == key), None)
        require(row is not None, "未找到登记项目")
        return row

    def watch(row, path, observed):
        if checks is not None:
            checks.append((row, path, observed))

    def current(row, *, allow_disabled=False):
        require(allow_disabled or not row.get("disabled"), "此项目已停用")
        path = row["path"]
        identity = directory(path)
        require(locate(rows, path, identity, None, None) is row, "项目目录失效或已被替换")
        watch(row, path, ("ok", identity))
        return identity

    def links(row):
        return sorted(row["related"] + [r["id"] for r in rows if row["id"] in r["related"]])

    def observed(path, identity, system, row):
        # 从关系的任意一端核对时，均应包含对端行中保存的关联。
        snapshot = None
        if row is not None:
            peers = []
            for key in links(row):
                peer = get(key)
                seen = observation(peer, peer["path"])
                watch(peer, peer["path"], seen)
                peers.append((peer, seen))
            snapshot = dict(row, related=peers)
        return expectation(path, identity, system, native, snapshot)

    def view(row, *, verified=False):
        return {k: row[k] for k in ("id", "system", "name", "path", "note")} | dict(
            related=links(row), status="ok" if verified else status(row), native_id=row.get("native_id"),
            disabled=row.get("disabled", False))

    def active_view(row):
        current(row)
        return view(row, verified=True)

    action = args.action
    native = getattr(args, "native_id", None)
    if native is not None:
        native_id(native)
    if action == "init":
        return {"count": len(rows)}
    if action == "list":
        return [view(r) for r in rows if (args.system is None or r["system"] == args.system)
                and (args.name is None or r["name"] == args.name)]
    if action in ("add", "lookup", "sync"):
        path = str(Path(args.path))
        try:
            identity = directory(path)
        except (OSError, ValueError, RuntimeError) as error:
            if action != "add":
                raise Conflict("directory-unavailable") from error
            raise
        row = locate(rows, path, identity, args.system, native)
        watch(row, path, ("ok", identity))
        if row is not None and row["path"] != path and same_address(row["path"], path, identity):
            path = row["path"]
            watch(row, path, ("ok", identity))
        if row is not None and row["identity"][0] != identity[0]:
            verify_native(row, native, required=True)
        if (action == "sync" and getattr(args, "expect", None) is not None
                and args.expect != observed(path, identity, args.system, row)):
            raise Conflict("stale-lookup")
        if row is None and action != "add" and native is not None and args.system and any(
                r["system"] == args.system and r.get("native_id") == native for r in rows):
            raise Conflict("another-copy")
        if action == "lookup":
            expected = observed(path, identity, args.system, row)
            if row is None:
                return {"result": "not_registered", "expect": expected}
            result = "registered" if row["path"] == path else "moved"
            return {k: row[k] for k in ("id", "system", "name", "path")} | {
                "result": "disabled" if row.get("disabled") else result,
                "native_id": row.get("native_id"), "expect": expected}
        if row is not None:
            if action == "add":
                require(path == row["path"] and args.name == row["name"]
                        and (args.note is None or args.note == row["note"]),
                        "此目录已有登记，请用 update 核对")
                return active_view(row)
            if row.get("disabled"):
                return {"result": "disabled", "id": row["id"]}
            verify_native(row, native, required=True)
            changed = (row["name"], row["path"]) != (args.name, path)
            require(not changed or row["identity"] == identity, "请先显式核对并刷新原址设备号")
            row.update(name=args.name, path=path)
            return active_view(row) | {"result": "updated" if changed else "unchanged"}
        row = dict(id="p" + secrets.token_hex(6), system=args.system, name=args.name,
                   path=path, note=getattr(args, "note", None) or "", related=[], identity=identity)
        if native is not None:
            row["native_id"] = native
        rows.append(row)
        return active_view(row) | ({"result": "created"} if action == "sync" else {})
    if action == "related":
        key = args.project
        expected = getattr(args, "expect", None)
        if Path(key).is_absolute():
            require(expected is None, "带核对值的查询请使用 lookup 返回的本机登记 ID")
            path = str(Path(key))
            identity = directory(path)
            row = locate(rows, path, identity, None, native)
            require(row is not None and same_address(row["path"], path, identity), "未登记此地址，请先核对迁址")
            watch(row, path, ("ok", identity))
            key = row["id"]
        source = get(key)
        identity = current(source)
        verify_native(source, native, required=True)
        if expected is not None and expected != observed(
                source["path"], identity, source["system"], source):
            raise Conflict("stale-lookup")
        items = [get(k) for k in links(source)]
        return [active_view(r) for r in items if args.system is None or r["system"] == args.system]

    row = get(args.id)
    if action == "update":
        confirm = getattr(args, "confirm_identity", False)
        if getattr(args, "pin_volume", False):
            require(not confirm and all(x is None for x in (args.path, args.name, args.note))
                    and "volume" not in row, "启用卷核验须单独执行，不重复绑定")
            verify_native(row, native, required=True)
            identity = current(row)
            require(identity == row["identity"] and (identity[2] or 0) > 0, "原目录身份不完整或已变化")
            salt = secrets.token_hex(16)
            digest = volume_digest(row["path"], identity, salt)
            row["volume"] = dict(kind=VOLUME_KIND, salt=salt, digest=digest)
            return active_view(row)
        require(confirm or any(x is not None for x in (args.path, args.name, args.note, native)), "请指定更新项")
        if args.path is not None or confirm:
            path = str(Path(args.path)) if args.path is not None else row["path"]
            identity = directory(path)
            found = locate(rows, path, identity, None, None, confirm=row if confirm else None, maintain=row)
            require(found is row, "新目录与登记身份不符，请分别核对")
            if identity[0] != row["identity"][0]:
                require(path == row["path"] and args.name is None and args.note is None,
                        "设备号变化时只能单独核对原址")
                verify_native(row, native, required=True)
            watch(row, path, ("ok", identity))
            row.update(path=path, identity=identity)
        require(current(row, allow_disabled=True) == row["identity"], "请先显式核对并刷新原址设备号")
        if native is not None and "native_id" not in row:
            row["native_id"] = native
        verify_native(row, native, required=True)
        for field in ("name", "note"):
            if getattr(args, field) is not None:
                row[field] = getattr(args, field)
        return view(row, verified=True)
    if action == "enable":
        verify_native(row, native, required=True)
        require(current(row, allow_disabled=True) == row["identity"], "恢复前请核实当前目录")
        row.pop("disabled", None)
        return view(row, verified=True)
    if action in ("disable", "remove"):
        for r in rows:
            if args.id in r["related"]:
                r["related"].remove(args.id)
        if action == "disable":
            row.update(related=[], disabled=True)
            return view(row)
        rows.remove(row)
        return {"removed": args.id}

    peer = get(args.other)
    require(row is not peer, "不能关联自身")
    owner, target = sorted((row, peer), key=lambda r: r["id"])
    linked = set(owner["related"])
    if action == "link":
        for item in (row, peer):
            require(current(item) == item["identity"], "关联前请先显式核对并刷新原址设备号")
        linked.add(target["id"])
    else:
        linked.discard(target["id"])
    owner["related"] = sorted(linked)
    return view(row)


def lock_directory(fd, write, timeout):
    mode = (fcntl.LOCK_EX if write else fcntl.LOCK_SH) | fcntl.LOCK_NB
    deadline = time.monotonic() + timeout
    while True:
        try:
            fcntl.flock(fd, mode)
            return
        except BlockingIOError:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise RegistryError("lock-timeout", "等待本机登记锁超时，请稍后重新核对") from None
            time.sleep(min(0.05, remaining))


def run(args):
    if not SUPPORTED:
        raise RegistryError("unsupported-platform", "本机项目表需要支持目录锁和原子替换的 POSIX 系统")
    timeout = getattr(args, "lock_timeout", LOCK_TIMEOUT)
    require(math.isfinite(timeout) and timeout >= 0, "锁等待秒数须为非负有限值")
    folder = Path.home() / ".xia"
    write = args.action not in ("list", "lookup", "related")
    if args.action in ("init", "add", "sync"):
        folder.mkdir(mode=0o700, exist_ok=True)
    try:
        fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except FileNotFoundError:
        if write:
            raise
        return apply([], args)
    try:
        info = os.fstat(fd)
        if info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise RegistryError("private-directory-required",
                                "请先核实 ~/.xia 归属和共享用途，登记需要本人独占目录（0700），未更改权限")
        # 锁目录，替换表文件时锁仍有效。只读查询不创建目录或锁文件。
        lock_directory(fd, write, timeout)
        require(os.path.samestat(info, folder.lstat()), "登记目录已变化，请重新核对")
        rows = load(fd)
        original = json.dumps(rows)
        if rows is None:
            rows = []
        checks = []
        result = apply(rows, args, checks=checks)

        def recheck():
            require(os.path.samestat(info, folder.lstat()), "登记目录已变化，请重新核对")
            for row, path, seen in checks:
                if observation(row, path) != seen:
                    raise Conflict("stale-lookup")
            if write and original != json.dumps(load(fd)):
                raise Conflict("stale-lookup")

        if write and original != json.dumps(rows):
            save(fd, rows, before_replace=recheck)
        else:
            recheck()
        require(os.path.samestat(info, folder.lstat()), "登记目录已变化，请重新核对")
        return result
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--lock-timeout", type=float, default=LOCK_TIMEOUT, metavar="秒",
                        help="等待登记锁的最长秒数，默认 %(default)s，0 表示只尝试一次")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("init", help="建空表，保留已有登记")
    listing = commands.add_parser("list", help="列出项目，可按系统和名称筛选")
    listing.add_argument("--system")
    listing.add_argument("--name")
    lookup = commands.add_parser("lookup", help="按实际目录身份只读定位，识别迁址")
    lookup.add_argument("path")
    lookup.add_argument("--system")
    lookup.add_argument("--native-id")
    for command, label in (("add", "显式登记实际项目"), ("sync", "按当前实际目录登记或同步")):
        sub = commands.add_parser(command, help=label)
        for field in ("system", "name", "path"):
            sub.add_argument(field)
        sub.add_argument("--native-id")
        if command == "add":
            sub.add_argument("--note")
        else:
            sub.add_argument("--expect", help="自动同步时传业务端先前 lookup 返回的 expect")
    related = commands.add_parser("related", help="按 ID 或已登记的实际绝对路径反查")
    related.add_argument("project")
    related.add_argument("--system")
    related.add_argument("--native-id")
    related.add_argument("--expect", help="自动反查用本机登记 ID 和本方 lookup 核对值")
    for command, label in (("link", "关联两项"), ("unlink", "解除关联"),
                           ("update", "更新名称、说明或迁址"), ("disable", "停用并解除所有关联"),
                           ("enable", "恢复登记，不恢复旧关联"), ("remove", "彻底注销，之后允许重新同步")):
        sub = commands.add_parser(command, help=label, allow_abbrev=command != "update")
        sub.add_argument("id")
        if command in ("link", "unlink"):
            sub.add_argument("other")
        if command in ("update", "enable"):
            sub.add_argument("--native-id")
        if command == "update":
            sub.add_argument("--pin-volume", action="store_true",
                             help="独立核准原登记后，单独为本机 macOS 启动数据卷启用设备号变化识别")
            sub.add_argument("--confirm-identity", action="store_true",
                             help="人工核实后，为同设备、同目录编号的旧登记补录创建时间")
            for field in ("name", "note", "path"):
                sub.add_argument("--" + field)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args), ensure_ascii=False, indent=2))
    except Conflict as error:
        print(json.dumps({"result": "conflict", "reason": str(error)}))
        return 2
    except RegistryError as error:
        print(json.dumps({"result": "error", "reason": error.reason}))
        parser.exit(1, f"操作失败，{error}\n")
    except (ValueError, OSError, RuntimeError) as error:
        if args.action in ("lookup", "sync"):
            print(json.dumps({"result": "error"}))
        parser.exit(1, f"操作失败，{error}\n")


if __name__ == "__main__":
    sys.exit(main())
