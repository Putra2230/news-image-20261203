#!/usr/bin/env python3
"""news-image-20261203 entry: hand the committed poster to the grader.

The poster itself (poster.png, 1024x1024, drawn in code by gen.py) is
committed next to this file. All this program does at grade time is
copy it into $MAKEFUN_OUTPUT_DIR/entry.png. No rendering happens here,
no network is touched, nothing is random, so two runs give the same
bytes. Before it returns, the copy is verified three ways: the PNG
magic, the exact byte size, and the width and height read back out of
the PNG header, so a corrupt or wrong-sized file can never slip out.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
POSTER = HERE / "poster.png"
MAGIC = b"\x89PNG\r\n\x1a\n"
LIMIT = 1048576
WANT = (1024, 1024)


def read_png_size(path):
    """Width and height from the IHDR chunk, without decoding pixels."""
    with open(path, "rb") as handle:
        head = handle.read(8 + 4 + 4 + 13)
    if head[:8] != MAGIC or head[12:16] != b"IHDR":
        raise ValueError("not a PNG file with an IHDR chunk")
    return struct.unpack(">II", head[16:24])


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "output")
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(POSTER, "rb") as handle:
        if handle.read(len(MAGIC)) != MAGIC:
            sys.exit("poster.png is not a PNG file")
    target = out_dir / "entry.png"
    shutil.copyfile(POSTER, target)
    got, want = target.stat().st_size, POSTER.stat().st_size
    if got != want:
        sys.exit(f"copy incomplete: {got} bytes, expected {want}")
    if got > LIMIT:
        sys.exit(f"entry.png is {got} bytes, over the 1 MiB gate")
    size = read_png_size(target)
    if size != WANT:
        sys.exit(f"entry.png is {size[0]}x{size[1]}, expected "
                 f"{WANT[0]}x{WANT[1]}")


if __name__ == "__main__":
    main()
