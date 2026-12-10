#!/usr/bin/env python3
"""Measure image bytes, frames, timing and alpha; never edit the input.

Requires Pillow. Exit 0: measurement completed and any explicit checks passed;
1: an explicit check failed; 2: usage, input, dependency, decoding, resource-limit
or report-write error. No requested checks means no acceptance verdict.
Pixel differences on black/white backgrounds do not prove perceptible motion,
correct transparent regions, content quality, observed playback or seamlessness.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import hashlib
import io
import json
import math
import os
from pathlib import Path
import stat
import struct
from typing import Any, NamedTuple
import warnings
import zlib

# Local resource guards, not model capabilities or delivery specifications.
MAX_BYTES = 128 * 1024 * 1024
MAX_FRAMES = 256
MAX_TOTAL_PIXELS = 100_000_000
FORMATS = ("GIF", "PNG", "JPEG", "WEBP", "TIFF")
SUFFIXES = {"GIF": (".gif",), "PNG": (".png",),
            "JPEG": (".jpg", ".jpeg"), "WEBP": (".webp",),
            "TIFF": (".tif", ".tiff")}


def _read_payload(path: Path) -> bytes:
    if not path.is_file():
        raise ValueError(f"Not a regular file: {path}")
    # Check the opened file as well; bounded reading also covers a growing file.
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Input must be a regular file")
        if info.st_size > MAX_BYTES:
            raise ValueError(f"Input exceeds local byte limit: {MAX_BYTES}")
        payload = source.read(MAX_BYTES + 1)
    if len(payload) > MAX_BYTES:
        raise ValueError(f"Input exceeds local byte limit: {MAX_BYTES}")
    return payload


def _finite_number(value: Any) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


def _digest(frame: Any) -> str:
    digest = hashlib.sha256(f"{frame.width}x{frame.height}:{frame.mode}:".encode())
    digest.update(frame.tobytes())
    return digest.hexdigest()


class _ApngFrame(NamedTuple):
    bbox: tuple[int, int, int, int]
    disposal: int
    blend: int


def _apng_source_payload(payload: bytes, size: tuple[int, int], count: int,
                         poster: bool) -> tuple[bytes, list[_ApngFrame]]:
    """Validate original controls, then change only blend bytes and their CRCs.

    Pillow still decodes PNG pixels. SOURCE decoding lets us crop each original
    frame rectangle without Pillow's alpha-masked APNG OVER paste. Do not use
    this rewritten copy for file identity, or its blend metadata for playback.
    """
    if size[0] * size[1] * count > MAX_TOTAL_PIXELS:
        raise ValueError(f"Decoded pixels exceed local limit: {MAX_TOTAL_PIXELS}")
    controls: list[_ApngFrame] = []
    rewrite_ranges: list[tuple[int, int]] = []
    original = memoryview(payload)
    offset, sequence = 8, 0
    seen_actl = seen_idat = idat_closed = frame_has_data = seen_iend = False
    while offset < len(payload):
        if offset + 12 > len(payload):
            raise ValueError("Truncated APNG chunk")
        length = struct.unpack_from(">I", payload, offset)[0]
        kind = payload[offset + 4:offset + 8]
        start, end = offset + 8, offset + 8 + length
        if end + 4 > len(payload):
            raise ValueError("Truncated APNG chunk data")
        # In particular, never replace the CRC of a corrupt original fcTL.
        expected_crc = struct.unpack_from(">I", payload, end)[0]
        if zlib.crc32(original[offset + 4:end]) & 0xffffffff != expected_crc:
            raise ValueError("APNG chunk CRC mismatch")
        if kind == b"IHDR":
            if offset != 8 or length != 13:
                raise ValueError("Invalid APNG IHDR")
            if payload[start + 8] == 16:
                raise ValueError("16-bit APNG is unsupported by this RGBA8 measurement path")
            if payload[start + 12] != 0:
                raise ValueError("Interlaced APNG is unsupported by this frame decoding path")
        elif kind == b"acTL":
            if seen_actl or seen_idat or length != 8:
                raise ValueError("Invalid APNG animation control")
            if struct.unpack_from(">I", payload, start)[0] + int(poster) != count:
                raise ValueError("APNG frame count differs from container header")
            seen_actl = True
        elif kind == b"fcTL":
            if not seen_actl or length != 26:
                raise ValueError("Invalid APNG frame control")
            if controls and not frame_has_data:
                raise ValueError("APNG frame has no data")
            if len(controls) + int(poster) >= MAX_FRAMES:
                raise ValueError(f"Frame count exceeds local limit: {MAX_FRAMES}")
            seq, width, height, x, y, _, _, disposal, blend = struct.unpack_from(
                ">IIIIIHHBB", payload, start)
            if seq != sequence:
                raise ValueError("APNG frame sequence error")
            sequence += 1
            if (width == 0 or height == 0 or x + width > size[0]
                    or y + height > size[1] or disposal not in (0, 1, 2)
                    or blend not in (0, 1)):
                raise ValueError("Invalid APNG frame rectangle, disposal or blend")
            if not controls:
                if seen_idat != poster:
                    raise ValueError("APNG poster/frame control mismatch")
                if not poster and (x, y, width, height) != (0, 0, *size):
                    raise ValueError("APNG default frame must cover the canvas")
            controls.append(_ApngFrame((x, y, x + width, y + height), disposal, blend))
            rewrite_ranges.append((start, end))
            frame_has_data = False
        elif kind == b"IDAT":
            if (not seen_actl or idat_closed
                    or (controls and (poster or len(controls) != 1))):
                raise ValueError("Invalid APNG IDAT frame ownership or order")
            seen_idat = True
            if controls:
                frame_has_data = True
        elif kind == b"fdAT":
            if (not seen_idat or not controls or length < 4
                    or (not poster and len(controls) == 1)):
                raise ValueError("Invalid APNG fdAT frame ownership")
            if struct.unpack_from(">I", payload, start)[0] != sequence:
                raise ValueError("APNG frame sequence error")
            sequence += 1
            frame_has_data = True
        elif kind == b"IEND":
            if length != 0:
                raise ValueError("Invalid APNG IEND")
            seen_iend = True
            break
        if seen_idat and kind != b"IDAT":
            idat_closed = True
        offset = end + 4
    if (not seen_iend or not seen_idat or not frame_has_data
            or len(controls) + int(poster) != count):
        raise ValueError("APNG frame data or count differs from container header")
    rewritten = bytearray(payload)
    for start, end in rewrite_ranges:
        rewritten[start + 25] = 0  # APNG_BLEND_OP_SOURCE; original controls retained.
        crc = zlib.crc32(memoryview(rewritten)[start - 4:end]) & 0xffffffff
        struct.pack_into(">I", rewritten, end, crc)
    return bytes(rewritten), controls


def inspect(path: Path) -> dict[str, Any]:
    """Read once, then verify and decode that same bounded byte snapshot."""
    try:
        from PIL import Image, ImageFile, __version__ as pillow_version
    except ImportError as exc:
        raise RuntimeError("Pillow is required; no image inspection was performed") from exc
    if ImageFile.LOAD_TRUNCATED_IMAGES:
        raise RuntimeError("Strict decoding requires LOAD_TRUNCATED_IMAGES=False; "
                           "run in a clean Python process")
    payload = _read_payload(Path(path))
    raw_hashes: list[str] = []
    visible_hashes: list[tuple[str, str]] = []
    durations: list[int | float | None] = []
    sizes: list[list[int]] = []
    alpha_stats: list[dict[str, Any]] = []
    total_pixels = 0
    with warnings.catch_warnings():
        # Reject decoder warnings instead of silently repairing malformed input.
        warnings.simplefilter("error")
        with Image.open(io.BytesIO(payload), formats=FORMATS) as check:
            check.verify()
        with ExitStack() as decoders:
            image = decoders.enter_context(Image.open(io.BytesIO(payload), formats=FORMATS))
            actual_format = image.format
            if actual_format not in FORMATS:
                raise ValueError(f"Unsupported decoded format: {actual_format}")
            initial_size = list(image.size)
            is_apng = (actual_format == "PNG"
                       and image.get_format_mimetype() == "image/apng")
            poster = bool(is_apng and image.info.get("default_image", False))
            animation_container = ("APNG" if is_apng else actual_format
                                   if actual_format in ("GIF", "WEBP") else None)
            loop = image.info.get("loop") if animation_container else None
            # PNG/WebP expose a header count. GIF/TIFF may scan the whole file
            # for n_frames, so iterate them with a bound instead.
            declared_count = image.n_frames if actual_format in ("PNG", "WEBP") else None
            if declared_count is not None and declared_count > MAX_FRAMES:
                raise ValueError(f"Frame count exceeds local limit: {MAX_FRAMES}")
            if is_apng:
                source_payload, controls = _apng_source_payload(
                    payload, image.size, declared_count, poster)
                image = decoders.enter_context(Image.open(io.BytesIO(source_payload), formats=FORMATS))
                del source_payload
                # The poster, if any, is not the initial animation buffer.
                canvas = Image.new("RGBA", initial_size, (0, 0, 0, 0))
            for frame_id in range(MAX_FRAMES + 1):
                try:
                    image.seek(frame_id)
                except EOFError:
                    break
                if frame_id == MAX_FRAMES:
                    raise ValueError(f"Frame count exceeds local limit: {MAX_FRAMES}")
                frame_size = image.size
                frame_pixels = frame_size[0] * frame_size[1]
                if frame_pixels <= 0 or total_pixels + frame_pixels > MAX_TOTAL_PIXELS:
                    raise ValueError(f"Decoded pixels exceed local limit: {MAX_TOTAL_PIXELS}")
                total_pixels += frame_pixels
                image.load()  # WebP duration becomes available only after load.
                frame = image.convert("RGBA")
                if frame.size != frame_size:
                    raise ValueError("Decoder changed the frame canvas during loading")
                if is_apng and frame_id >= int(poster):
                    control = controls[frame_id - int(poster)]
                    before = canvas.crop(control.bbox) if control.disposal == 2 else None
                    region = frame.crop(control.bbox)
                    if control.blend == 0:
                        canvas.paste(region, control.bbox)  # SOURCE replaces alpha too.
                    else:
                        canvas.alpha_composite(region, dest=control.bbox[:2])
                    frame = canvas.copy()  # Measure the displayed frame before disposal.
                    if control.disposal == 1:
                        canvas.paste((0, 0, 0, 0), control.bbox)
                    elif before is not None:
                        # First-frame PREVIOUS also restores transparent black.
                        canvas.paste(before, control.bbox)
                raw_hashes.append(_digest(frame))
                composite_hashes = []
                for color in ("black", "white"):
                    background = Image.new("RGBA", frame.size, color)
                    composite_hashes.append(_digest(Image.alpha_composite(background, frame)))
                visible_hashes.append(tuple(composite_hashes))
                raw_duration = image.info.get("duration")
                durations.append(raw_duration if _finite_number(raw_duration) else None)
                sizes.append(list(frame.size))
                alpha = frame.getchannel("A")
                histogram = alpha.histogram()
                alpha_stats.append({
                    "frame_index": frame_id, "alpha_range": list(alpha.getextrema()),
                    "fully_transparent_pixels": histogram[0],
                    "partially_transparent_pixels": sum(histogram[1:255]),
                    "opaque_pixels": histogram[255],
                })
            if declared_count is not None and len(sizes) != declared_count:
                raise ValueError("Decoded frame count differs from container header")
    if not sizes:
        raise ValueError("No frames decoded")
    playback_indices = list(range(int(poster), len(sizes))) if animation_container else []
    playback_durations = [durations[i] for i in playback_indices]
    timing_known = bool(playback_durations) and all(t is not None for t in playback_durations)
    positive_timing = timing_known and all(t > 0 for t in playback_durations)
    playback_raw = {raw_hashes[i] for i in playback_indices}
    playback_visible = {visible_hashes[i] for i in playback_indices}
    expected_suffixes = (".png", ".apng") if is_apng else SUFFIXES[actual_format]
    suffix_matches = path.suffix.lower() in expected_suffixes
    issues = []
    if not suffix_matches:
        issues.append("extension_encoding_mismatch")
    if len(playback_indices) > 1 and not timing_known:
        issues.append("playback_frame_duration_unknown_or_nonfinite")
    elif len(playback_indices) > 1 and not positive_timing:
        issues.append("zero_or_negative_playback_frame_duration")
    return {
        "measurement_status": "complete", "file": str(path), "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "signature_hex": payload[:12].hex(), "pillow_version": pillow_version,
        "actual_format": actual_format, "filename_suffix": path.suffix,
        "extension_matches_encoding": suffix_matches,
        "recognized_extensions": list(expected_suffixes), "size": initial_size,
        "frame_count": len(sizes), "is_multiframe": len(sizes) > 1,
        "decoded_unique_frames": len(set(raw_hashes)),
        "has_pixel_changes": len(set(raw_hashes)) > 1,
        "animation_container": animation_container,
        "default_image_is_poster": poster, "playback_frame_indices": playback_indices,
        "playback_frame_count": len(playback_indices),
        "has_raw_playback_changes": len(playback_raw) > 1,
        "has_visible_playback_changes": len(playback_visible) > 1,
        "pixel_measurement_mode": "RGBA8",
        "apng_compositing": ("Original frame controls; Pillow SOURCE rectangle decoding, "
                             "then RGBA SOURCE/OVER and NONE/BACKGROUND/PREVIOUS. "
                             "16-bit and interlaced APNG are rejected." if is_apng else None),
        "visible_change_basis": "Decoded RGBA composited onto solid black and white; "
                                "pixel differences, not observed or perceptible motion.",
        "frame_durations_ms": durations, "playback_frame_durations_ms": playback_durations,
        "positive_finite_playback_timing": bool(positive_timing),
        "total_duration_ms": sum(playback_durations) if timing_known else None,
        "loop_raw": loop, "loop_infinite_metadata": loop == 0,
        "frame_canvas_sizes": sizes, "total_decoded_pixels": total_pixels,
        "frame_alpha": alpha_stats, "issues": issues,
        "local_resource_limits": {"bytes": MAX_BYTES, "frames": MAX_FRAMES,
                                  "total_decoded_pixels": MAX_TOTAL_PIXELS},
        "visual_semantics_checked": False, "continuous_playback_observed": False,
        "seamless_loop_checked": False, "transparency_regions_checked": False,
        "note": "Pillow structural measurements only. Local limits are resource guards, "
                "not model or delivery specifications. Alpha counts do not verify the "
                "intended transparent regions or edges. Loop metadata does not prove "
                "seamlessness; decoding does not prove every encoding byte is canonical.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--expected-format", type=str.upper, choices=FORMATS,
                        help="Require decoded encoding; PNG includes APNG")
    parser.add_argument("--require-animation", action="store_true",
                        help="Require GIF/APNG/WebP, >=2 playback frames, finite positive "
                             "delays and pixel changes on black/white backgrounds")
    parser.add_argument("--require-matching-extension", action="store_true",
                        help="Require the suffix to match this tool's reported encoding "
                             "allowlist; otherwise suffix mismatch is only a warning")
    parser.add_argument("--out", type=Path,
                        help="Create a NEW JSON report; never replace any existing path. "
                             "Parent directory must already exist")
    args = parser.parse_args()
    try:
        result = inspect(args.path)
        checks: dict[str, bool] = {}
        if args.expected_format:
            checks["expected_format"] = result["actual_format"] == args.expected_format
        if args.require_matching_extension:
            checks["matching_extension"] = result["extension_matches_encoding"]
        if args.require_animation:
            checks["known_animation_container"] = result["animation_container"] is not None
            checks["at_least_two_playback_frames"] = result["playback_frame_count"] >= 2
            checks["positive_finite_playback_timing"] = result["positive_finite_playback_timing"]
            checks["visible_playback_changes"] = result["has_visible_playback_changes"]
        failures = [name for name, passed in checks.items() if not passed]
        result["requested_checks"] = checks
        result["requested_structural_checks_passed"] = not failures if checks else None
        result["structural_failures"] = failures
        rendered = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
        if args.out:
            # Exclusive creation rejects files, symlinks and hard links alike.
            with args.out.open("x", encoding="utf-8") as report:
                report.write(rendered + "\n")
        print(rendered)
        return 1 if failures else 0
    except Exception as exc:
        print(json.dumps({"measurement_status": "error", "error_type": type(exc).__name__,
                          "error": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
