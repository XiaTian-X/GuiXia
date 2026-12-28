"""维护专项版本索引，按 Git 固定提交读取。只写新文件或新目录，不执行取得的代码。"""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import zipfile

from check_latest import validate_metadata, version_key
import special_release as pkg
from special_release import fields, require
from special_source import GitHubSource, GitSource, MANIFEST


FORMAT = "special-manifest-1"
TARGET = "docs/special"
GENERATED = {"README.md", "read.py", "manifest.json"}


def empty(scope):
    return dict(format=FORMAT, scope=scope, standards={})


def label(value):
    require(isinstance(value, str) and value.strip() == value and 0 < len(value) <= 120
            and value.isprintable(), "invalid-label")


def series(index, standard, skill=None):
    require(standard in index["standards"], "unknown-standard")
    root = index["standards"][standard]
    require(skill is None or skill in root["skills"], "unknown-skill")
    return root if skill is None else root["skills"][skill]


def records(index):
    for standard, row in index["standards"].items():
        yield standard, None, row
        for skill, sub in row["skills"].items():
            yield standard, skill, sub


def eligible(index, standard, skill, row):
    if row["status"] != "active":
        return False
    if skill:
        dep = series(index, standard)["releases"][row["standard_version"]]
        return dep["status"] == "active"
    return True


def validate(index, scope):
    fields(index, "format scope standards")
    require(index["format"] == FORMAT and index["scope"] == scope and
            isinstance(index["standards"], dict), "wrong-index")
    skills = set()
    for standard, skill, group in records(index):
        if skill is None:
            fields(group, "name current releases skills")
            label(group["name"])
            require(isinstance(group["skills"], dict), "invalid-skills")
        else:
            fields(group, "current releases")
            require(skill and skill not in skills, "duplicate-skill")
            skills.add(skill)
        releases = group["releases"]
        require(isinstance(releases, dict) and releases, "missing-releases")
        for version, row in releases.items():
            pkg.identity(dict(id=skill or standard, version=version, protocol=1))
            fields(row, "released_at source_commit manifest_sha256 status" +
                   (" standard_version" if skill else ""), "reason")
            validate_metadata(version if scope == pkg.RELEASE else "1.0.0", row["released_at"])
            require(re.fullmatch("[a-f0-9]{40}", row["source_commit"]) and
                    re.fullmatch("[a-f0-9]{64}", row["manifest_sha256"]), "invalid-reference")
            if row["status"] == "withdrawn":
                label(row["reason"])
            else:
                require(row["status"] == "active" and "reason" not in row, "invalid-status")
            if skill:
                dep = series(index, standard)["releases"][row["standard_version"]]
                require(dep["released_at"] <= row["released_at"], "dependency-date")
        current = group["current"]
        require(current is None or eligible(index, standard, skill, releases[current]), "invalid-current")
    return index


def compare_history(previous, index):
    """旧记录只能从有效变为撤回。回退只改变推荐指向。"""
    for std, skill, group in records(previous):
        current = series(index, std, skill)
        for version, old in group["releases"].items():
            new = current["releases"][version]
            if old["status"] == "active" and new["status"] == "withdrawn":
                new = dict(new, status="active")
                del new["reason"]
            require(old == new, "history-rewritten")


def receipt_path(kind, key, version):
    return f"{TARGET}/releases/{kind}/{key}/{version}/release.json"


def originals(meta):
    """规范归档的三个导航文件由打包器生成，Git 端只取源目录的三件。"""
    names = set(meta["files"])
    require(GENERATED <= names and len(names) == 6, "bad-standard-layout")
    parts = {Path(n).suffix: n for n in names - GENERATED}
    require(set(parts) == {".json", ".md", ".py"} and parts[".md"] == parts[".json"][:-5] + ".md"
            and all("/" not in n for n in parts.values()), "bad-standard-layout")
    return parts


def receipt(source, index, std, skill, version):
    row = series(index, std, skill)["releases"][version]
    kind, key = ("skill", skill) if skill else ("standard", std)
    path = receipt_path(kind, key, version)
    raw = source.read(row["source_commit"], path)
    meta = pkg.parse_receipt(raw, row["manifest_sha256"], index["scope"])
    require((meta["kind"], meta["id"], meta["version"]) == (kind, key, version), "wrong-release")
    if not skill:
        originals(meta)
        return meta
    sv = row["standard_version"]
    dep = series(index, std)["releases"][sv]
    standard = receipt(source, index, std, None, sv)
    require(meta["standard"] == dict(id=std, version=sv, protocol=standard["protocol"],
                                      manifest_sha256=dep["manifest_sha256"]), "dependency-mismatch")
    embedded = {n: h for n, h in meta["files"].items() if n.startswith(pkg.DESTINATION)}
    expected = {pkg.DESTINATION + n: standard["files"][n] for n in originals(standard).values()}
    require(embedded == expected, "wrong-embedded-files")
    return meta


def collect(source, index, std, skill, version, part, *, audit=False):
    row = series(index, std, skill)["releases"][version]
    require(audit or eligible(index, std, skill, row), "withdrawn")
    meta = receipt(source, index, std, skill, version)
    if skill:
        require(part == "skill", "use-complete-skill")
        names = sorted(meta["files"])
        root = "skills/" + skill
    else:
        parts = originals(meta)
        names = {"reader": sorted(parts.values()), "text": [parts[".md"]], "rules": [parts[".json"]]}[part]
        root = TARGET + "/" + std
    files, total = {}, 0
    for name in names:
        raw = source.read(row["source_commit"], root + "/" + name)
        total += len(raw)
        require(total <= pkg.LIMIT and pkg.sha(raw) == meta["files"][name], "source-mismatch")
        files[name] = raw
    if skill:
        pkg.validate(meta, files)
        require(pkg.sha(pkg.archive(skill, files)) == meta["zip_sha256"], "wrong-archive")
    elif part != "text":
        data = pkg.parse(files[parts[".json"]])
        require((data["id"], data["edition"]) == (std, version), "wrong-edition")
    return files


def register(index, source, args):
    meta, _ = pkg.verify(args.package, args.sha256, index["scope"])
    skill = meta["id"] if meta["kind"] == "skill" else None
    std = meta["standard"]["id"] if skill else meta["id"]
    version = meta["version"]
    row = dict(released_at=args.date, source_commit=args.source_commit,
               manifest_sha256=args.sha256, status="active")
    if skill:
        require(args.name is None, "unexpected-name")
        sv = meta["standard"]["version"]
        row["standard_version"] = sv
        parent = series(index, std)
        require(parent["releases"][sv]["status"] == "active", "unavailable-dependency")
        parent["skills"].setdefault(skill, dict(current=None, releases={}))
    else:
        book = index["standards"].setdefault(std, dict(name=args.name, current=None, releases={}, skills={}))
        require(args.name is None or args.name == book["name"], "name-conflict")
    group = series(index, std, skill)
    history = group["releases"]
    require(version not in history, "version-exists")
    if history:
        require(args.date >= max(r["released_at"] for r in history.values()), "older-date")
        if index["scope"] == pkg.RELEASE:
            require(version_key(version) > max(map(version_key, history)), "use-recommend-for-rollback")
    history[version] = row
    if args.current:
        group["current"] = version
    validate(index, index["scope"])
    collect(source, index, std, skill, version, "skill" if skill else "reader")


def change(index, args):
    group = series(index, args.standard, args.skill)
    row = group["releases"][args.version]
    require(row["status"] == "active", "withdrawn")
    if args.command == "recommend":
        require(eligible(index, args.standard, args.skill, row), "unavailable-dependency")
        group["current"] = args.version
    else:
        row.update(status="withdrawn", reason=args.reason)
        for std, skill, sub in records(index):
            v = sub["current"]
            if v and not eligible(index, std, skill, sub["releases"][v]):
                sub["current"] = None


def choose(index, args):
    std, skill = args.standard, args.skill
    require(skill or not (args.skill_version or args.skill_major is not None or args.skill_sha256), "missing-skill")
    for value in (skill, args.standard_version, args.skill_version):
        require(value is None or value, "empty-selector")
    sv = args.standard_version
    if skill:
        group = series(index, std, skill)
        skv = args.skill_version or group["current"]
        if not args.skill_version and sv and skv and group["releases"][skv]["standard_version"] != sv:
            # 已固定规范时允许唯一匹配，不擅自在多个历史 Skill 中选最新。
            options = [v for v, item in group["releases"].items()
                       if item["standard_version"] == sv and eligible(index, std, skill, item)]
            require(len(options) == 1, "ambiguous-skill" if options else "no-compatible-skill")
            skv = options[0]
        require(skv is not None, "no-recommendation")
        item = group["releases"][skv]
        require(eligible(index, std, skill, item), "withdrawn")
        require(not sv or sv == item["standard_version"], "incompatible-pair")
        sv = item["standard_version"]
    standard = series(index, std)
    sv = sv or standard["current"]
    require(sv is not None, "no-recommendation")
    record = standard["releases"][sv]
    require(record["status"] == "active", "withdrawn")
    result = {"scope": index["scope"]}
    selected = [("standard", std, sv, record, args.standard_major, args.standard_sha256)]
    if skill:
        selected.append(("skill", skill, skv, item, args.skill_major, args.skill_sha256))
    for key, ident, v, row, major, pin in selected:
        if major is not None:
            require(major > 0 and version_key(v)[0] == major, "incompatible-major")
        require(pin is None or row["manifest_sha256"] == pin, "wrong-pin")
        result[key] = dict(id=ident, version=v, **row, receipt=receipt_path(key, ident, v))
    return result


def write_new(path, data):
    path = path.absolute()
    require(path.parent.resolve(strict=True) == path.parent, "output-link")
    with path.open("xb") as output:
        try:
            output.write(data)
            output.flush()
        except OSError:
            path.unlink()
            raise


def load(raw, scope):
    return validate(pkg.parse(raw), scope)


def run(args):
    command = args.command
    require(getattr(args, "skill", None) != "", "empty-selector")
    scope = pkg.SCOPE if args.preview else pkg.RELEASE
    if command == "init":
        data = pkg.encode(empty(scope))
        write_new(args.out, data)
        return dict(scope=scope, index_sha256=pkg.sha(data))

    online = getattr(args, "github", False)
    repo = getattr(args, "repo", None)
    if online:
        require(not args.preview and not repo, "github-release-only")
        source = GitHubSource()
        raw = source.read("main", MANIFEST)
    else:
        source = GitSource(repo) if repo else None
        raw = pkg.source(args.index)
    pin = pkg.sha(raw)
    require(args.index_sha256 is None or args.index_sha256 == pin, "index-mismatch")
    index = load(raw, scope)
    if getattr(args, "previous", None):
        compare_history(load(pkg.source(args.previous), scope), index)

    if command in ("add", "recommend", "withdraw"):
        if command == "add":
            register(index, source, args)
        else:
            change(index, args)
            if command == "recommend":
                collect(source, index, args.standard, args.skill, args.version,
                        "skill" if args.skill else "reader")
        validate(index, scope)
        compare_history(pkg.parse(raw), index)
        data = pkg.encode(index)
        require(len(data) <= pkg.LIMIT, "index-too-large")
        write_new(args.out, data)
        return dict(scope=scope, previous_sha256=pin, index_sha256=pkg.sha(data))

    if command == "check":
        count = 0
        for std, skill, group in records(index):
            for version in group["releases"]:
                if source:
                    collect(source, index, std, skill, version, "skill" if skill else "reader", audit=True)
                count += 1
        require(count or not args.nonempty, "empty-index")
        return dict(scope=scope, index_sha256=pin, releases=count,
                    checked="sources" if source else "structure")

    result = choose(index, args)
    result["index_sha256"] = pin
    if command == "fetch":
        require(source is not None, "missing-source")
        require(bool(args.skill) == (args.part == "skill"), "part-mismatch")
        chosen = result["skill" if args.skill else "standard"]
        files = collect(source, index, args.standard, args.skill, chosen["version"], args.part)
        pkg.place(args.to, {chosen["id"] + "/" + name: data for name, data in files.items()})
        result.update(part=args.part, files=pkg.digests(files))
    return result


def parser():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = cli.add_subparsers(dest="command", required=True)
    for command, help_text in (
        ("init", "创建空清单"), ("add", "从固定提交和已核准的交付包登记"),
        ("recommend", "复核并切换推荐版本，含回退"), ("withdraw", "撤回并清除相关推荐"),
        ("check", "检查清单，带 --repo 时也核验固定提交"),
        ("resolve", "仅按清单选择版本，未核实原件"), ("fetch", "核验后取到新目录，不运行或安装"),
    ):
        cmd = commands.add_parser(command, help=help_text, allow_abbrev=False)
        cmd.add_argument("--preview", action="store_true", help="只接受本机内部预览")
        if command in ("init", "add", "recommend", "withdraw"):
            cmd.add_argument("--out", required=True, type=Path, help="新的清单文件路径")
        if command == "init":
            continue
        group = cmd.add_mutually_exclusive_group(required=True)
        group.add_argument("--index", type=Path, help="本地可信清单")
        if command in ("resolve", "fetch"):
            group.add_argument("--github", action="store_true", help="从规夏固定入口读取正式清单")
        cmd.add_argument("--index-sha256", help="锁定整份清单的原始字节")
        cmd.add_argument("--previous", type=Path, help="比较已核实的上版，拒绝删除、改写或恢复撤回项")
        if command in ("check", "add", "recommend", "fetch"):
            cmd.add_argument("--repo", type=Path, required=command in ("add", "recommend"))
        if command == "add":
            cmd.add_argument("--package", type=Path, required=True)
            cmd.add_argument("--sha256", required=True, help="独立核准的包外 release.json 摘要")
            cmd.add_argument("--source-commit", required=True)
            cmd.add_argument("--date", required=True, help="北京时间交付日期 YYYY-MM-DD")
            cmd.add_argument("--name", help="首次发布规范时提供")
            cmd.add_argument("--current", action="store_true", help="同时设为本对象推荐版")
        elif command == "check":
            cmd.add_argument("--nonempty", action="store_true")
        else:
            cmd.add_argument("--standard", required=True)
            cmd.add_argument("--skill")
            if command in ("recommend", "withdraw"):
                cmd.add_argument("--version", required=True)
                if command == "withdraw":
                    cmd.add_argument("--reason", required=True)
                continue
            for kind in ("standard", "skill"):
                cmd.add_argument(f"--{kind}-version")
                cmd.add_argument(f"--{kind}-major", type=int)
                cmd.add_argument(f"--{kind}-sha256", help="固定该版本包外清单摘要")
            if command == "fetch":
                cmd.add_argument("--part", choices=("text", "rules", "reader", "skill"), required=True)
                cmd.add_argument("--to", type=Path, required=True, help="未存在的目标目录")
    return cli


def main():
    cli = parser()
    args = cli.parse_args()
    try:
        print(json.dumps(run(args), ensure_ascii=False))
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError, OSError, RuntimeError,
            subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        code = str(exc) if isinstance(exc, ValueError) and re.fullmatch("[a-z-]+", str(exc)) else type(exc).__name__
        cli.exit(1, f"未完成专项清单操作，{code}\n")


if __name__ == "__main__":
    main()
