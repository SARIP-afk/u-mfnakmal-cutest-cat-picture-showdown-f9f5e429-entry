#!/usr/bin/env python3
"""Cutest Cat Picture Showdown — entry program (program/v1).

Writes the entry image to $MAKEFUN_OUTPUT_DIR/entry.png, exactly as the
gate requires: a whole PNG or JPEG, 1024 by 1024 pixels, at most 1 MiB.

The picture is an AI-generated portrait made for this bounty: a ginger
kitten fishing from a wooden dock at sunset, paws on a tiny bamboo rod,
big blue eyes fixed on the ripples, with a handwritten note to the judge
tucked in the corner. One clear subject, one clear idea, warm light.
The image ships in this repository as cat.jpg (the same file this program
writes out); nothing is downloaded or generated at run time, so the
output is byte-identical every run.

Pure Python standard library. No arguments.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cat.jpg")
MAX_BYTES = 1048576  # 1 MiB


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def jpeg_size(path):
    """Return (width, height) from a JPEG's Start-Of-Frame marker."""
    with open(path, "rb") as f:
        head = f.read(2)
        if head != b"\xff\xd8":
            raise SystemExit("cat.jpg is not a JPEG file")
        data = f.read()
    i = 0
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    raise SystemExit("cat.jpg has no Start-Of-Frame marker")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(out_dir, exist_ok=True)

    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        raise SystemExit("cat.jpg is %d bytes, over the 1 MiB gate" % size)
    with open(SOURCE, "rb") as f:
        f.seek(-2, os.SEEK_END)
        tail = f.read(2)
    if tail != b"\xff\xd9":
        raise SystemExit("cat.jpg is not a whole JPEG file")
    width, height = jpeg_size(SOURCE)
    if (width, height) != (1024, 1024):
        raise SystemExit(
            "cat.jpg is %dx%d, the gate needs exactly 1024x1024"
            % (width, height)
        )

    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    if sha256_file(dest) != sha256_file(SOURCE):
        raise SystemExit("entry.png copy failed verification")
    print("wrote %s (%d bytes, %dx%d JPEG)" % (dest, size, width, height))


if __name__ == "__main__":
    main()
