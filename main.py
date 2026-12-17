#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame picture entry: a faceless orange cat caught sitting on a
keyboard, one pink-padded paw raised in a "stop" gesture, a crooked
halo and a big "NOT ME." speech bubble, while its other paw stays
planted on a glowing yellow key and the monitor behind it glows with
the gibberish it just typed.

Pure Python standard library, no network, deterministic. The finished
1024x1024 picture ships beside this file as preview.png; this program
copies it to /output/entry.png (or ./entry.png when /output is not
writable), so it runs in a bare sandbox with no third-party packages.
"""
import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def find_preview():
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, "preview.png"),
                 os.path.join(os.getcwd(), "preview.png"),
                 "preview.png"):
        if os.path.isfile(cand):
            return cand
    return None


def main():
    src = find_preview()
    if src is None:
        print("preview.png not found", file=sys.stderr)
        return 1
    with open(src, "rb") as fh:
        data = fh.read()
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) < 24:
        print("preview.png is not a PNG", file=sys.stderr)
        return 1
    # Gate self-check: whole PNG, at most 1 MiB and 1024x1024 (IHDR).
    width, height = struct.unpack(">II", data[16:24])
    if len(data) > MAX_BYTES or width > MAX_SIDE or height > MAX_SIDE:
        print(f"preview.png {width}x{height} {len(data)}B breaks the gate",
              file=sys.stderr)
        return 1
    print(f"entry {width}x{height} {len(data)} bytes, inside the gate")
    for dest in ("/output/entry.png", "entry.png"):
        try:
            parent = os.path.dirname(dest)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(dest, "wb") as fh:
                fh.write(data)
            print(f"wrote {dest} ({len(data)} bytes)")
            return 0
        except OSError:
            continue
    print("no writable output path", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
