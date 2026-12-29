#!/usr/bin/env python3
"""Verify entry.png dimensions, PNG signature, and size constraints."""
import os, struct, sys

def check(path):
    try:
        with open(path, "rb") as f:
            d = f.read()
    except FileNotFoundError:
        print("FAIL: out/entry.png not found")
        return False

    size = len(d)
    if size >= 1024 * 1024:
        print(f"FAIL: {size} bytes (>= 1 MiB)")
        return False
    if d[:8] != b"\x89PNG\r\n\x1a\n":
        print("FAIL: not a PNG")
        return False
    w, h = struct.unpack(">II", d[16:24])
    if w != 1024 or h != 1024:
        print(f"FAIL: {w}x{h} (expected 1024x1024)")
        return False
    print(f"PASS — {size} bytes")
    return True

if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    cands = [os.path.join(env, "entry.png")] if env else []
    cands += [os.path.join(base, "out", "entry.png"), os.path.join(base, "output", "entry.png")]
    src = next((p for p in cands if os.path.exists(p)), cands[0])
    ok = check(src)
    sys.exit(0 if ok else 1)
