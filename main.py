#!/usr/bin/env python3
"""news-image-20261203 v2 entrypoint: hand the committed poster to the grader.

The poster (poster.png, 1024x1024) is drawn in code by gen.py, which
builds it twice in memory and refuses to save unless both renders are
byte-identical. This entrypoint re-renders it, then copies it into
$MAKEFUN_OUTPUT_DIR/entry.png when that variable is set (otherwise it
just leaves poster.png in place). Nothing is fetched, nothing is
random, so repeat runs give identical bytes.

Before returning, the delivered copy is verified three ways: the PNG
magic bytes, the exact byte size, and the width and height read back
out of the PNG header, so a corrupt or wrong-sized file can never
slip out.
"""

import hashlib
import os
import shutil
import struct
import sys

import gen

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
POSTER = "poster.png"


def read_png_size(path):
    """Width and height straight from the PNG IHDR chunk."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != PNG_MAGIC:
        raise ValueError("%s: not a PNG file" % path)
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def deliver():
    """Re-render the poster and hand it to the grader's output dir."""
    gen.main()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR unset; poster.png left in place")
        return
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(POSTER, target)
    with open(POSTER, "rb") as fh:
        source_bytes = fh.read()
    with open(target, "rb") as fh:
        target_bytes = fh.read()
    if source_bytes != target_bytes:
        raise RuntimeError("entry.png differs from poster.png after copy")
    width, height = read_png_size(target)
    if (width, height) != (1024, 1024):
        raise ValueError("entry.png is %dx%d, expected 1024x1024"
                         % (width, height))
    digest = hashlib.sha256(target_bytes).hexdigest()
    print("entry.png %d bytes %dx%d sha256=%s"
          % (len(target_bytes), width, height, digest))


if __name__ == "__main__":
    try:
        deliver()
    except (ValueError, RuntimeError, FileNotFoundError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        sys.exit(1)
