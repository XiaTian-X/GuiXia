"""Verify the exact GuiXia Git archive with the separately installed YunXia CLI."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from check_latest import MANIFEST, VERSION, check, parse_manifest
from repository import ROOT, git, read_file


def check_candidate(name: str, manifest: dict) -> None:
    version, separator, number = name.partition("-rc.")
    if not VERSION.fullmatch(version) or not separator or not re.fullmatch(r"[1-9][0-9]*", number):
        raise ValueError("候选号应为 X.Y.Z-rc.N")
    if manifest["version"] != version:
        raise ValueError("候选的目标版本与正式清单不符")
    tag = f"refs/tags/standards/v{name}"
    if git("rev-parse", "--verify", f"{tag}^{{commit}}").decode().strip() != manifest["source_commit"]:
        raise ValueError("候选标签与规范源提交不符")
    message = git("cat-file", "tag", tag).decode().partition("\n\n")[2]
    # The annotated tag freezes the reviewed set as well as the source revision.
    recorded = [line for line in message.splitlines() if re.match(r"^[0-9a-f]{64}  ", line)]
    expected = [f"{digest}  {path}" for path, digest in manifest["files"].items()]
    if sorted(recorded) != sorted(expected):
        raise ValueError("候选标签中的规范路径或摘要与正式清单不符")


def verify(engine: Path, staged: bool, candidate: str | None) -> None:
    tree = git("write-tree").decode().strip()
    if not staged and tree != git("rev-parse", "HEAD^{tree}").decode().strip():
        raise ValueError("暂存区与 HEAD 不同。核验待提交内容请使用 --staged")
    print(check(staged=True, release=candidate is not None))
    if candidate is not None:
        check_candidate(candidate, parse_manifest(read_file(MANIFEST, staged=True)))
    with TemporaryDirectory() as tmp:
        archive = Path(tmp) / "GuiXia.zip"
        git("archive", "--format=zip", f"--output={archive}", tree)
        process = subprocess.run(
            [sys.executable, "-B", str(engine.resolve()), "project", "--root", str(ROOT),
             "verify-all", "--artifact", str(archive)],
            stdout=subprocess.PIPE, check=False,
        )
        if not process.stdout:
            raise ValueError("未取得允夏核验结果，请检查 --engine 路径")
        result = json.loads(process.stdout)
        if not isinstance(result, dict):
            raise ValueError("无法识别允夏核验结果")
        if (process.returncode or result.get("artifact_checked") is not True
                or result.get("structure_valid") is not True or result.get("pending_units") != []
                or result.get("all_units_ready") is not True or result.get("issues") != []):
            issues = result.get("issues") or []
            detail = result.get("error") or "仍有未完成的采用单元或缺少核验证据"
            if issues:
                detail = f"共 {len(issues)} 项，首项为 {issues[0]}"
            raise ValueError(f"允夏交付核验未通过：{detail}")
    if tree != git("write-tree").decode().strip():
        raise ValueError("核验期间暂存区发生变化，请重新核对")
    print(f"交付归档与许可记录一致，Git 树 {tree}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="使用本地允夏记录核验规夏源码交付")
    parser.add_argument("--engine", type=Path, required=True, help="可信安装版的 scripts/yunxia.py 路径")
    parser.add_argument("--staged", action="store_true", help="核验暂存区，默认要求暂存区与 HEAD 相同")
    parser.add_argument("--candidate", help="转正式时，核对已冻结的 X.Y.Z-rc.N 标签与正式清单")
    args = parser.parse_args()
    try:
        verify(args.engine, args.staged, args.candidate)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
