"""Read-only decoded RGBA comparison for the agreed edit region."""
import argparse
import json
import sys

from PIL import Image, ImageOps


def compare(base_path, output_path, mask_path):
    with Image.open(base_path) as base, Image.open(output_path) as result, Image.open(mask_path) as mask:
        if result.format != "PNG" or mask.format != "PNG":
            raise ValueError("成品与遮罩必须是 PNG。")
        for path, img in ((base_path, base), (output_path, result), (mask_path, mask)):
            if img.format == "PNG":
                with open(path, "rb") as stream:
                    header = stream.read(26)
                if len(header) != 26 or header[24] > 8:
                    raise ValueError("不比较超过 8 位精度的 PNG。")
        if any(getattr(img, "n_frames", 1) != 1 for img in (base, result, mask)):
            raise ValueError("仅支持单帧文件。")
        if any(img.mode not in {"1", "L", "LA", "P", "RGB", "RGBA"} for img in (base, result, mask)):
            raise ValueError("不能无歧义地比较该模式，请先准备统一的 8 位图片。")
        if base.info.get("icc_profile") != result.info.get("icc_profile") or any(
            base.info.get(k) != result.info.get(k) for k in ("srgb", "gamma", "chromaticity")
        ):
            raise ValueError("色彩元数据不同，不作严格比较；请先核实共同色彩解释。")
        if result.getexif().get(40961) != base.getexif().get(40961):
            raise ValueError("EXIF 色彩空间标记不同，请先核实共同色彩解释。")
        src, dst, selection = (ImageOps.exif_transpose(i).convert("RGBA") for i in (base, result, mask))
        if src.size != dst.size or src.size != selection.size:
            raise ValueError("方向归正后宽高不一致。")
        allowed = inside = outside = 0
        for a, b, mark in zip(src.getdata(), dst.getdata(), selection.getdata()):
            if mark not in {(0, 0, 0, 255), (255, 255, 255, 255)}:
                raise ValueError("遮罩必须为不透明、纯黑或纯白。")
            if mark[0]:
                allowed += 1
                inside += a != b
            else:
                outside += a != b
        if not 0 < allowed < src.width * src.height:
            raise ValueError("必须同时有可改区域与可核对的保留区域。")
        return {
            "size": list(src.size), "editable_pixels": allowed,
            "changed_inside": inside, "changed_outside": outside,
            "pixel_check_passed": outside == 0 and inside > 0,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "output", "mask"):
        parser.add_argument(name)
    args = parser.parse_args()
    try:
        result = compare(args.base, args.output, args.mask)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["pixel_check_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
