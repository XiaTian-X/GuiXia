"""离线生成、核验及拆包专项规范和配套 Skill。默认内部试用，不操作发布引用。"""

import argparse
import ast
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile

import check_links
from check_latest import version_key


LIMIT = 16 << 20
FORMAT = "special-release-1"
DESTINATION = "references/standard/"
SCOPE = "internal-preview"
RELEASE = "release"


def require(condition, error="invalid-release"):
    if not condition:
        raise ValueError(error)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()


def parse(raw):
    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), "duplicate-key")
        return obj

    def reject(_):
        raise ValueError("invalid-number")

    data = json.loads(raw.decode(), object_pairs_hook=unique, parse_constant=reject)
    require(isinstance(data, dict))
    return data


def fields(obj, required, optional=""):
    keys = set(required.split())
    require(isinstance(obj, dict) and keys <= obj.keys() <= keys | set(optional.split()), "invalid-fields")


def identity(data):
    require(re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", data["id"]) and
            re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.+_-]{0,79}", data["version"])
            and ".." not in data["version"], "invalid-identity")
    require(type(data["protocol"]) is int and data["protocol"] > 0, "invalid-protocol")
    return {k: data[k] for k in ("id", "version", "protocol")}


def clean(name):
    p = PurePosixPath(name)
    require(p.parts and not p.is_absolute() and p.as_posix() == name and
            all(v not in (".", "..") and v.isprintable() and not v.startswith(".")
                and not v.endswith((" ", ".")) and ":" not in v and "\\" not in v
                for v in p.parts), "unsafe-path")
    return name


def source(path):
    """只接受指定的普通原件，不通过链接到其他目录补件。"""
    path = path.absolute()
    require(path.resolve(strict=True) == path, "source-link")
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= LIMIT, "invalid-source")
    data = path.read_bytes()
    require(len(data) == info.st_size, "source-changed")
    return data


def digests(files):
    return {name: sha(raw) for name, raw in files.items()}


def inventory_digest(pins):
    return sha("".join(f"{value}  {name}\n" for name, value in sorted(pins.items())).encode())


def tree_digest(files):
    return inventory_digest(digests(files))


def inputs(root, pins):
    require(isinstance(pins, dict) and pins, "missing-inputs")
    result = {}
    for name, expected in pins.items():
        data = source(root / clean(name))
        require(sha(data) == expected, "source-mismatch")
        result[name] = data
    return result


def place(folder, files):
    """一次只建新目录。构建和验证均在调用前完成。"""
    folder = folder.absolute()
    require(folder.parent.resolve(strict=True) == folder.parent, "output-link")
    folder.mkdir(mode=0o700)
    try:
        for name, raw in sorted(files.items()):
            path = folder / clean(name)
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with path.open("xb") as sink:
                sink.write(raw)
    except Exception:
        shutil.rmtree(folder)
        raise


def reader_entry(reader, hashes):
    # 内容来自本次核准清单，入口路径固定。首次使用前仍须从包外核对归档。
    return f'''"""按固定的规范版本转发参数和标准输入。"""
from pathlib import Path
from hashlib import sha256
import subprocess
import sys

root = Path(__file__).resolve().parent
try:
    for name, expected in {dict(sorted(hashes.items()))!r}.items():
        file = root / name
        if file.is_symlink() or sha256(file.read_bytes()).hexdigest() != expected:
            sys.exit("专项规范文件与指定版本不符")
except OSError:
    sys.exit("专项规范不完整")
sys.exit(subprocess.call([sys.executable, "-I", "-B", "-S", str(root / {reader!r}), *sys.argv[1:]]))
'''.encode()


def run_pinned(cwd, script, *args):
    """构建专用。仅对已核准输入执行，不从交付清单推断可执行入口。"""
    proc = subprocess.run([sys.executable, "-I", "-B", "-S", script, *args], cwd=cwd,
                          env={"HOME": str(cwd), "TMPDIR": str(cwd), "PATH": os.defpath},
                          input=b"", capture_output=True, timeout=30)
    require(not proc.returncode and len(proc.stdout) <= LIMIT, "reader-failed")
    return proc.stdout


def check_queries(cwd, reader, rule, expected, raw, entry=None):
    """实际读取两个条款，分别核对目标和会话。装配时再逐项比对转发结果。"""
    rules = parse(raw)["rules"]
    require(isinstance(rules, dict) and rule in rules, "unknown-probe")
    other = next((name for name in rules if name != rule), rule)
    sessions = set()
    for key, session in ((rule, "probe"), (other, "probe-next")):
        args = ("--id", key, "--level", "core", "--session", session)
        response = parse(run_pinned(cwd, reader, *args))
        receipt = response["receipt"]
        require(response["source"] == sha(raw) and response["edition"] == expected["version"]
                and type(receipt["protocol"]) is int
                and receipt["protocol"] == expected["protocol"], "protocol-mismatch")
        require(response["direct"] == [key] and response["level"] == "core"
                and isinstance(response["rules"], dict) and response["rules"].get(key)
                and isinstance(receipt["session"], str) and receipt["session"], "wrong-response")
        sessions.add(receipt["session"])
        if entry:
            require(parse(run_pinned(cwd, entry, *args)) == response, "forwarding-mismatch")
    require(len(sessions) == 2, "session-lost")


def generate(plan, root, scope=SCOPE):
    """仅运行由维护者独立固定、明确指定的本地读取器。"""
    fields(plan, "id version protocol rules reader probe files")
    spec = identity(plan)
    reader, rules = plan["reader"], plan["rules"]
    require(all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", s) for s in (reader, rules)))
    require(rules.endswith(".json") and reader.endswith(".py") and
            rules not in {"manifest.json", "README.json"} and reader != "read.py"
            and set(plan["files"]) == {reader, rules}, "invalid-layout")
    page = rules[:-5] + ".md"
    payload = inputs(root, plan["files"])
    data = parse(payload[rules])
    require(data["id"] == spec["id"] and data["edition"] == spec["version"], "wrong-edition")

    with tempfile.TemporaryDirectory() as temp:
        cwd = Path(temp).resolve() / "stage"
        place(cwd, payload)

        payload[page] = run_pinned(cwd, reader, "--render")
        require(payload[page].strip(), "empty-page")
        with (cwd / page).open("xb") as output:
            output.write(payload[page])
        run_pinned(cwd, reader, "--check")
        check_queries(cwd, reader, plan["probe"], spec, payload[rules])
        require(all(source(cwd / n) == v for n, v in payload.items()), "reader-changed-input")

    manifest = dict(**spec, rules=rules, reader=reader, page=page, files=digests(payload))
    payload["read.py"] = reader_entry(reader, manifest["files"])
    payload["manifest.json"] = encode(manifest)
    notice = f" · [许可与署名]({page}#license)" if b'<a id="license"></a>' in payload[page] else ""
    payload["README.md"] = (
        f"# {spec['id']} · {spec['version']}\n\n"
        f"[规范正文]({page}) · [结构化规则]({rules}) · [版本清单](manifest.json){notice}\n\n"
        f"{'内部试用。' if scope == SCOPE else ''}按独立摘要验件后，从解包目录运行 `python3 -I -B read.py --check`。"
        "可使用 `--catalog` 查看目录，按条款使用 `--id`。无需安装 Skill。\n\n"
        "正文保留成稿时的说明。配套关系按实际取得的 Skill 交付清单核对。"
        "读取回执不能代替作品核查或批准记录。\n"
    ).encode()
    return payload


def standard_parts(files, spec):
    """只提取正文、规则和读取器。核验阶段不运行归档中的任何程序。"""
    manifest = parse(files["manifest.json"])
    fields(manifest, "id version protocol rules reader page files")
    require(identity(manifest) == identity(spec), "standard-mismatch")
    names = [clean(manifest[k]) for k in ("rules", "reader", "page")]
    require(len(set(names)) == 3 and all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", n) for n in names)
            and names[0].endswith(".json") and names[1].endswith(".py")
            and names[2] == names[0][:-5] + ".md", "invalid-standard")
    require(len(files) == 6 and set(files) == {*names, "manifest.json", "README.md", "read.py"})
    contents = {n: files[n] for n in names}
    require(digests(contents) == manifest["files"], "standard-content")
    require(files["read.py"] == reader_entry(manifest["reader"], manifest["files"]), "invalid-entry")
    data = parse(contents[names[0]])
    require(data["id"] == spec["id"] and data["edition"] == spec["version"], "wrong-edition")
    return manifest, contents


def bind(template, manifest):
    """在指定的转发脚本中生成固定名称和摘要。拒绝猜测非约定的绑定区。"""
    lines = template.decode().splitlines(keepends=True)
    assignments = [n for n in ast.parse(template).body if isinstance(n, ast.Assign) and
                   len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                   and n.targets[0].id in ("READER", "RULES", "PAGE", "PINNED")]
    keys = ["READER", "RULES", "PAGE"]
    require([n.targets[0].id for n in assignments] == keys + ["PINNED"]
            and all(a.end_lineno + 1 == b.lineno for a, b in zip(assignments, assignments[1:])),
            "invalid-binding-template")
    fragment = "".join(f'{k} = "{manifest[k.lower()]}"\n' for k in keys)
    fragment += "PINNED = {\n" + "".join(
        f'    {k}: "{manifest["files"][manifest[k.lower()]]}",\n' for k in keys) + "}\n"
    lines[assignments[0].lineno - 1:assignments[-1].end_lineno] = [fragment]
    return "".join(lines).encode()


def assemble(plan, root, standard):
    fields(plan, "id version standard files entry probe", "binding tree_sha256")
    dependency = plan["standard"]
    fields(dependency, "id version protocol manifest_sha256")
    require(identity(dependency) == identity(standard[0]) and standard[0]["kind"] == "standard",
            "wrong-standard")
    manifest, parts = standard_parts(standard[1], dependency)
    require(not any(name.casefold().startswith(DESTINATION) for name in plan["files"]),
            "duplicate-standard-source")
    files = inputs(root, plan["files"])
    if "binding" in plan:
        target = plan["binding"]
        require(target.startswith("scripts/") and target.endswith(".py"))
        files[target] = bind(files[target], manifest)
    files.update({DESTINATION + k: v for k, v in parts.items()})
    if "tree_sha256" in plan:
        require(plan["tree_sha256"] == tree_digest(files), "wrong-skill-tree")
    entry = plan["entry"]
    require(entry in plan["files"] and entry.startswith("scripts/") and entry.endswith(".py"),
            "invalid-skill-entry")
    with tempfile.TemporaryDirectory() as temp:
        cwd = Path(temp).resolve() / plan["id"]
        place(cwd, files)
        check_queries(cwd, DESTINATION + manifest["reader"], plan["probe"], dependency,
                      parts[manifest["rules"]], entry)
        require(all(source(cwd / n) == v for n, v in files.items()), "skill-changed-input")
    return files


def validate(meta, files):
    identity(meta)
    require(meta["format"] == FORMAT and meta["scope"] in (SCOPE, RELEASE) and
            len(files) == len({n.casefold() for n in files}), "invalid-inventory")
    require(meta["tree_sha256"] == tree_digest(files) and meta["files"] == digests(files),
            "member-mismatch")
    if meta["kind"] == "standard":
        standard_parts(files, meta)
        check_links.check_links(files)
    else:
        require(meta["kind"] == "skill")
        dep = meta["standard"]
        fields(dep, "id version protocol manifest_sha256")
        identity(dep)
        require(dep["protocol"] == meta["protocol"] and
                re.fullmatch("[0-9a-f]{64}", dep["manifest_sha256"]))
        embedded = {p: v for p, v in files.items() if p.startswith(DESTINATION)}
        require(len(embedded) == 3 and sorted(Path(p).suffix for p in embedded) == [".json", ".md", ".py"])
        rules = parse(next(v for p, v in embedded.items() if p.endswith(".json")))
        require(rules["edition"] == dep["version"] and rules["id"] == dep["id"], "wrong-rules")
        tree = {f"skills/{meta['id']}/{name}": data for name, data in files.items()}
        require(check_links.check_skill_files(tree) == 1, "invalid-skill")
        check_links.check_links(tree)


def archive_name(meta):
    identity(meta)
    return meta["id"] + "-" + meta["version"] + ".zip"


def archive(name, files):
    out = BytesIO()
    with zipfile.ZipFile(out, "w") as bundle:
        for relative, data in sorted(files.items()):
            info = zipfile.ZipInfo(name + "/" + clean(relative), (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            bundle.writestr(info, data)
    require(len(out.getvalue()) <= LIMIT, "too-large")
    return out.getvalue()


def read_archive(meta, raw):
    require(sha(raw) == meta["zip_sha256"], "archive-mismatch")
    files = {}
    prefix = meta["id"] + "/"
    with zipfile.ZipFile(BytesIO(raw)) as bundle:
        require(len(bundle.infolist()) == len(meta["files"]) <= 512, "wrong-count")
        for info in bundle.infolist():
            require(info.orig_filename == info.filename and info.filename.startswith(prefix)
                    and info.compress_type == zipfile.ZIP_STORED and info.file_size <= LIMIT
                    and info.file_size == info.compress_size and info.flag_bits in (0, 0x800)
                    and info.external_attr >> 16 == stat.S_IFREG | 0o644, "invalid-member")
            name = clean(info.filename[len(prefix):])
            require(name in meta["files"] and name not in files, "unexpected-member")
            files[name] = bundle.read(info)
    validate(meta, files)
    require(archive(meta["id"], files) == raw, "noncanonical-archive")
    return files


def parse_receipt(receipt, expected, scope):
    """核实包外清单。索引读取单份文件时不必下载归档。"""
    require(sha(receipt) == expected, "manifest-mismatch")
    meta = parse(receipt)
    fields(meta, "format scope kind id version protocol plan_sha256 files zip_sha256 tree_sha256",
           "standard" if meta["kind"] == "skill" else "")
    identity(meta)
    require(meta["format"] == FORMAT and meta["scope"] == scope and scope in (SCOPE, RELEASE)
            and meta["kind"] in ("standard", "skill"), "wrong-channel")
    if scope == RELEASE:
        version_key(meta["version"])
    if meta["kind"] == "skill":
        dep = meta["standard"]
        fields(dep, "id version protocol manifest_sha256")
        identity(dep)
        require(dep["protocol"] == meta["protocol"] and re.fullmatch("[0-9a-f]{64}", dep["manifest_sha256"]))
        if scope == RELEASE:
            version_key(dep["version"])
    files = meta["files"]
    require(isinstance(files, dict) and 0 < len(files) <= 512
            and len({clean(n).casefold() for n in files}) == len(files), "invalid-inventory")
    require(all(re.fullmatch("[0-9a-f]{64}", v) for v in (
        meta["plan_sha256"], meta["zip_sha256"], meta["tree_sha256"], *files.values())), "bad-digest")
    require(meta["tree_sha256"] == inventory_digest(files), "wrong-inventory")
    return meta


def verify(folder, expected, scope=SCOPE):
    meta = parse_receipt(source(folder / "release.json"), expected, scope)
    return meta, read_archive(meta, source(folder / archive_name(meta)))


def build(args):
    require(not os.path.lexists(args.out), "output-exists")
    recipe = source(args.plan)
    plan = parse(recipe)
    scope = RELEASE if getattr(args, "release", False) else SCOPE
    if scope == RELEASE:
        version_key(plan["version"])
    extra = {}
    if args.action == "standard":
        spec = identity(plan)
        files = generate(plan, args.source, scope)
    else:
        dep = plan["standard"]
        identity(dep)
        spec = identity(dict(id=plan["id"], version=plan["version"], protocol=dep["protocol"]))
        files = assemble(plan, args.source, verify(args.standard, dep["manifest_sha256"], scope))
        extra = dict(standard=dep)
    raw = archive(spec["id"], files)
    meta = dict(format=FORMAT, scope=scope, kind=args.action, **spec, **extra,
                plan_sha256=sha(recipe), zip_sha256=sha(raw), tree_sha256=tree_digest(files),
                files=digests(files))
    read_archive(meta, raw)
    receipt = encode(meta)
    place(args.out, {archive_name(meta): raw, "release.json": receipt})
    return meta, sha(receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("standard", "skill"):
        cmd = actions.add_parser(action, allow_abbrev=False)
        cmd.add_argument("--release", action="store_true", help="生成三段正式号的本地交付件，不发布")
        for arg in ("plan", "source", "out"):
            cmd.add_argument("--" + arg, type=Path, required=True)
        if action == "skill":
            cmd.add_argument("--standard", type=Path, required=True)
    check = actions.add_parser("verify", allow_abbrev=False)
    check.add_argument("--release", action="store_true", help="仅接受正式交付格式")
    check.add_argument("folder", type=Path)
    check.add_argument("--sha256", required=True, help="独立取得的 release.json 文件摘要")
    check.add_argument("--to", type=Path, help="仅在验件通过后解到新的目录")
    args = parser.parse_args()
    try:
        if args.action == "verify":
            meta, files = verify(args.folder, args.sha256, RELEASE if args.release else SCOPE)
            if args.to:
                place(args.to, {meta["id"] + "/" + k: v for k, v in files.items()})
            expected = args.sha256
        else:
            meta, expected = build(args)
        print(json.dumps(dict(archive=archive_name(meta), zip_sha256=meta["zip_sha256"],
                              manifest_sha256=expected, files=len(meta["files"]))))
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError, SyntaxError,
            OSError, RuntimeError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        code = str(exc) if isinstance(exc, ValueError) and re.fullmatch("[a-z-]+", str(exc)) else type(exc).__name__
        parser.exit(1, f"未完成验件或交付，{code}\n")


if __name__ == "__main__":
    main()
