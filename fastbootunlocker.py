#!/usr/bin/env python3
import argparse
import hashlib
import os
import struct
import sys

BASE = 0x50F00000
HDR = 0x200
PATCH_ADDR = 0x50F0A644
CAVE_ADDR = 0x50F00338
CAVE_LEN = 52

PATCH_FILE_OFF = HDR + (PATCH_ADDR - BASE)
CAVE_FILE_OFF = HDR + (CAVE_ADDR - BASE)

ORIG_PATCH_WORD = 0x2A1F03E0

CAVE_TAIL = bytes.fromhex(
    "787a0094" "e0000034" "40008052" "757a0094" "80000034"
    "680c8052" "88c20739" "ae280014" "00008052" "6f7a0094"
    "20180534" "ba280014"
)
assert len(CAVE_TAIL) == CAVE_LEN - 4


def mov_w0(imm):
    return 0x52800000 | ((imm & 0xFFFF) << 5)


def branch_word(src, dst):
    delta = dst - src
    if delta % 4 or not -(1 << 27) <= delta < (1 << 27):
        raise SystemExit(f"b {dst:#x} out of range from {src:#x}")
    return 0x14000000 | ((delta >> 2) & 0x03FFFFFF)


def diff_ranges(a, b):
    out = []
    i, n = 0, len(a)
    while i < n:
        if a[i] != b[i]:
            j = i
            while j < n and a[j] != b[j]:
                j += 1
            out.append((i, j))
            i = j
        else:
            i += 1
    return out


def main():
    ap = argparse.ArgumentParser(description="minimal manual lk.img patch")
    ap.add_argument("input", nargs="?", default="lk.img")
    ap.add_argument("output", nargs="?", default="out/lk_unlocked.img")
    ap.add_argument("--vol-minus-code", type=int, default=1, choices=(0, 1),
                    help="Vol- code: 1 (default) or 0")
    args = ap.parse_args()

    if os.path.realpath(args.input) == os.path.realpath(args.output):
        raise SystemExit("output must differ from input!")

    src = open(args.input, "rb").read()
    if len(src) < CAVE_FILE_OFF + CAVE_LEN:
        raise SystemExit("file is too small!")

    cave = struct.pack("<I", mov_w0(args.vol_minus_code)) + CAVE_TAIL
    entry = struct.pack("<I", branch_word(PATCH_ADDR, CAVE_ADDR))

    cur_entry = src[PATCH_FILE_OFF:PATCH_FILE_OFF + 4]
    cur_cave = src[CAVE_FILE_OFF:CAVE_FILE_OFF + CAVE_LEN]

    already = (cur_entry == entry and cur_cave == cave)
    if already:
        print("already patched with these parameters, copying unchanged!")
    else:
        word = struct.unpack("<I", cur_entry)[0]
        if word != ORIG_PATCH_WORD:
            raise SystemExit(
                f"at 0x{PATCH_FILE_OFF:x} expected e0031f2a!"
                f"(mov w0,wzr), but found {cur_entry.hex()} -- different image?")
        if cur_cave != b"\x00" * CAVE_LEN:
            raise SystemExit(
                f"cave 0x{CAVE_FILE_OFF:x} is not empty: {cur_cave.hex()}")

    data = bytearray(src)
    data[PATCH_FILE_OFF:PATCH_FILE_OFF + 4] = entry
    data[CAVE_FILE_OFF:CAVE_FILE_OFF + CAVE_LEN] = cave

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    open(args.output, "wb").write(data)

    if len(data) != len(src):
        raise SystemExit("size changed!")

    out_sha = hashlib.sha256(data).hexdigest()

    print(f"input      : {args.input}")
    print(f"output     : {args.output}")
    print(f"vol- code  : {args.vol_minus_code}")
    print(f"entry      : 0x{PATCH_FILE_OFF:x}  {cur_entry.hex()} -> {entry.hex()}"
          f"  (b 0x{CAVE_ADDR:X})")
    print(f"cave       : 0x{CAVE_FILE_OFF:x}  {CAVE_LEN} bytes")
    print(f"size       : {len(data)} (unchanged)")
    print(f"sha256     : {out_sha}")

    ranges = diff_ranges(src, data)
    changed = sum(e - s for s, e in ranges)
    print(f"changed    : {changed} bytes in {len(ranges)} ranges:")
    for s, e in ranges:
        print(f"  file[0x{s:x}..0x{e:x})  {e - s} bytes")
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
