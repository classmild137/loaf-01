#!/usr/bin/env python3
"""Loaf Achieved: A Flour-Dusted Robot's First Sourdough -- entry.

The bounty asks for one picture: a tiny, earnest kitchen robot that
has clearly lost a fight with a bag of flour, hoisting a hilariously
lopsided sourdough loaf. My frame puts the two halves of the joke in
the centre and nothing else in their way. The robot stands on the
counter with both arms hoisted wide overhead, gripping a wooden
board that tilts under a loaf leaning hard to one side and drooping
off the edge like it might slide away. The robot does not notice:
one glowing amber eye squints with pride, the other stays wide and
hopeful, its apron and
face are dusted white, flour still hangs in the air, and a little
heart of steam curls off the crust. At the edges, the evidence
-- a tipped flour sack still spilling, a mixing bowl, a rolling pin
-- and a warm window to keep the kitchen cosy rather than cluttered.

The picture is drawn deterministically in code (render.py, PIL, flat
shapes at 2x downscaled to 1024x1024), so every run writes the same
bytes. This program renders it to /output/entry.png and checks the
gate itself: a whole PNG, at most 1 MiB and 1024 by 1024 pixels. If
PIL is unavailable in the grading sandbox it falls back to the
pre-rendered entry.png shipped in this repository, rendered by the
same render.py -- the same image either way.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024

HERE = os.path.dirname(os.path.abspath(__file__))


def check_gate(path):
    """Verify the written file holds the gate: PNG, <=1 MiB, <=1024x1024."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG file")
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    size = os.path.getsize(path)
    if size > MAX_BYTES or width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(
            "entry.png is %d bytes, %dx%d px - past the gate "
            "(max %d bytes, %dx%d px)" % (size, width, height,
                                          MAX_BYTES, MAX_SIDE, MAX_SIDE))
    return size, width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    rendered = False
    try:
        sys.path.insert(0, HERE)
        import render
        render.render(target)
        rendered = True
    except ImportError:
        source = os.path.join(HERE, "entry.png")
        if not os.path.isfile(source):
            raise SystemExit("PIL is unavailable and no entry.png is "
                             "shipped in the repository")
        shutil.copyfile(source, target)
    size, width, height = check_gate(target)
    print("wrote %s (%d bytes, %dx%d px, rendered=%s)"
          % (target, size, width, height, rendered))


if __name__ == "__main__":
    main()
