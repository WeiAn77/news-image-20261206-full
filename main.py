#!/usr/bin/env python3
"""Entrypoint for the news-image-20261206 full edition.

Copies the rendered front page (entry.png) to $MAKEFUN_OUTPUT_DIR.
Stdlib only. Deterministic: the same entry.png bytes every run.

entry.png is pre-rendered by renderer.py (PIL, from data.json) and is
committed in the repo; this script does NOT render at submit time, it
only validates the PNG (magic, size, dimensions) and copies it.

Usage:
    python3 main.py [--verify]

--verify runs the copy twice and asserts byte-identical output.
"""
import argparse
import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def _png_size(path):
    """Read width/height from the PNG IHDR chunk (no PIL needed)."""
    with open(path, "rb") as f:
        header = f.read(33)
    if header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    w, h = struct.unpack(">II", header[16:24])
    return w, h


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_once(out_dir):
    if not os.path.isfile(SRC):
        raise FileNotFoundError(f"entry.png missing: {SRC}")
    size = os.path.getsize(SRC)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png {size} bytes exceeds 1 MiB cap")
    w, h = _png_size(SRC)
    if w > MAX_DIM or h > MAX_DIM:
        raise ValueError(f"entry.png {w}x{h} exceeds {MAX_DIM}x{MAX_DIM} cap")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    # Grader reads /output as another user: force world-readable mode
    # (copyfile alone would inherit the ambient umask).
    os.chmod(dst, 0o644)
    return dst, _sha256(dst)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify", action="store_true",
                    help="run twice and assert byte-identical output")
    args = ap.parse_args()

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = os.path.join(HERE, "out")
        print(f"MAKEFUN_OUTPUT_DIR not set; using {out_dir}", file=sys.stderr)

    dst, digest1 = run_once(out_dir)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes, sha256 {digest1[:16]}...)")

    if args.verify:
        dst2, digest2 = run_once(out_dir)
        assert digest1 == digest2, (
            f"non-deterministic output: {digest1} != {digest2}")
        print(f"verify: second run identical ({digest2[:16]}...)")


if __name__ == "__main__":
    main()
