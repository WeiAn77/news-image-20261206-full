#!/usr/bin/env python3
"""Entrypoint for the news-image-20261206 full edition.

Copies the rendered front page (entry.png) to $MAKEFUN_OUTPUT_DIR.
Standard library only. Deterministic: the same entry.png bytes on every
run, because the file is pre-rendered by renderer.py and committed in
the repository — this script never draws anything, it only checks the
PNG (magic bytes, size, dimensions) and copies it.

Usage:
    python3 main.py [--verify]

--verify copies twice and asserts both copies are byte-identical.
"""
import argparse
import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def measure_png(path):
    """Read width and height from a PNG's IHDR chunk (no Pillow needed)."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def digest_file(path):
    """SHA-256 hex digest of a file, streamed in 64 KiB blocks."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            hasher.update(block)
    return hasher.hexdigest()


def produce_once(out_dir):
    """Validate entry.png and copy it to out_dir/entry.png; return its digest."""
    if not os.path.isfile(SOURCE):
        raise FileNotFoundError("entry.png missing: %s" % SOURCE)
    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        raise ValueError("entry.png %d bytes exceeds 1 MiB cap" % size)
    width, height = measure_png(SOURCE)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError("entry.png %dx%d exceeds %dx%d cap"
                         % (width, height, MAX_DIM, MAX_DIM))
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    # The grader reads /output as another user: force world-readable mode
    # (copyfile alone would inherit the ambient umask).
    os.chmod(dest, 0o644)
    return dest, digest_file(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true",
                        help="copy twice and assert byte-identical output")
    args = parser.parse_args()

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = os.path.join(HERE, "out")
        print("MAKEFUN_OUTPUT_DIR not set; using %s" % out_dir,
              file=sys.stderr)

    try:
        dest, first = produce_once(out_dir)
    except (FileNotFoundError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        sys.exit(1)
    print("wrote %s (%d bytes, sha256 %s...)"
          % (dest, os.path.getsize(dest), first[:16]))

    if args.verify:
        try:
            _, second = produce_once(out_dir)
        except (FileNotFoundError, ValueError) as exc:
            print("error: %s" % exc, file=sys.stderr)
            sys.exit(1)
        if first != second:
            print("error: non-deterministic output: %s != %s"
                  % (first, second), file=sys.stderr)
            sys.exit(1)
        print("verify: second run identical (%s...)" % second[:16])


if __name__ == "__main__":
    main()
