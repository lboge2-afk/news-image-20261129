#!/usr/bin/env python3
"""news-image-20261129 — entrypoint (standard library only).

Copies the entry image beside this file to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR outside the grader). The image was rendered by
draw.py from the verified story list for Sunday 29 November 2026;
this program only copies bytes, so both graded runs write identical
output. No network, no clock, no randomness.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def main():
    os.makedirs(OUT, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(OUT, "entry.png")
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    print(f"wrote {dst}: {size} bytes")
    if size > 1048576:
        raise SystemExit("entry.png exceeds 1 MiB")


if __name__ == "__main__":
    main()
