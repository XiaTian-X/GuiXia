"""核对随包规范文件，将查询和标准输入交给同版读取器。"""
import hashlib
from pathlib import Path
import subprocess
import sys


BUNDLE = Path(__file__).resolve().parents[1] / "references" / "standard"
READER = "reader.py"
RULES = "standard.json"
PAGE = "standard.md"
PINNED = {
    READER: "abd2ee40f13c3e20a9c39ed544014ee9da2e785abf711756b3f0d638fcbe6210",
    RULES: "4b68cc247ec06abc25009bd3e49f8cfd67349d5527de214c77e54cbc04550f1a",
    PAGE: "65146c94dd15239bb6d56b109e79cf880a50b2800528c6a4575fee80875510d2",
}


def main(args):
    for name, expected in PINNED.items():
        path = BUNDLE / name
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            sys.exit(f"随包资源与固定版本不符，请核实 {name}")

    # Default to the unit-based response even on a one-off query. Inherit
    # stdin unchanged so the pinned reader validates flags before --since -.
    flags = {arg.partition("=")[0] for arg in args}
    if flags.intersection({"--stage", "--id"}) and "--level" not in flags:
        args = [*args, "--level", "core"]
    command = [sys.executable, "-I", "-B", str(BUNDLE / READER), *args]
    return subprocess.run(command).returncode


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except OSError as exc:
        sys.exit(f"无法读取随包规范，请检查完整目录。{exc}")
