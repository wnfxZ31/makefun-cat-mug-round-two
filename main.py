#!/usr/bin/env python3
"""Deliver the both-paws-down cat picture after checking its gates.

Revision pass: byte-identical copy is verified by hash, so the judged
picture is exactly the one that was visually checked.

The scene: a grey tabby sits bolt upright on a sunlit kitchen table,
both front paws planted neatly together, beside a mug lying on its
side in a glossy coffee spill. One wet paw print sits between the
spill and the cat. The shipped entry.png is validated (PNG magic,
1024x1024 canvas, under 1 MiB) and copied to the output directory,
which MAKEFUN_OUTPUT_DIR can relocate away from the /output default.
"""

import hashlib
import os
import sys
from pathlib import Path

TITLE = "BOTH PAWS DOWN"
SUBTITLE = "The mug fell. The grey tabby was merely present."
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
SIZE_CAP = 1024 * 1024
EDGE = 1024
SOURCE = Path(__file__).resolve().parent / "entry.png"


def check_picture(path):
    data = path.read_bytes()
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("entry.png lacks the PNG signature")
    if len(data) >= SIZE_CAP:
        raise ValueError(f"entry.png is {len(data)} bytes, at or over 1 MiB")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if (width, height) != (EDGE, EDGE):
        raise ValueError(f"canvas is {width}x{height}, expected 1024x1024")
    return data, width, height


def main():
    try:
        data, width, height = check_picture(SOURCE)
    except (OSError, ValueError) as err:
        print(f"refusing to deliver: {err}", file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    if target.resolve() != SOURCE.resolve():
        target.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    assert hashlib.sha256(target.read_bytes()).hexdigest() == digest
    print(TITLE)
    print(SUBTITLE)
    print(f"{width}x{height} PNG, {len(data)} bytes, sha256 {digest}")
    print(f"delivered to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
