"""Original value of every address the AR code sheet writes (MLB Power Pros 2008, RL8E54).

Reads main.dol and ovl_main.rel. The REL is laid out as the game loads it (the whole file at
0x80575580, BSS at 0x8102B0C0) and its relocations are applied, so jumps and pointers come out
as they are in memory. Addresses in BSS or the heap hold live game state and have no fixed original.

  python -I tools/action-replay/find_originals.py
  python -I tools/action-replay/find_originals.py ar_codes.csv main.dol ovl_main.rel <output folder>

Writes ar_originals.csv (opens in Excel) and ar_revert_codes.txt. Both hold words of the game's program, so they
are made on each PC from the player's own disc (the Setup and build.sh do it) and never committed; without
arguments they go to local/ar-codes, from the disc extracted in local/disc.
"""
import csv
import struct
import sys
from collections import OrderedDict
from pathlib import Path

REL_BASE = 0x80575580
REL_BSS = 0x8102B0C0


def u32(data, off):
    return struct.unpack_from(">I", data, off)[0]


def load_dol(path):
    dol = open(path, "rb").read()
    sections = []
    for i in range(18):
        off, addr, size = u32(dol, i * 4), u32(dol, 0x48 + i * 4), u32(dol, 0x90 + i * 4)
        if size:
            sections.append((addr, size, dol[off:off + size], "text" if i < 7 else "data"))
    return sections


def load_rel(path, dol_sections):
    rel = open(path, "rb").read()
    mem = bytearray(rel)
    num, info = u32(rel, 0x0C), u32(rel, 0x10)
    sec = []
    for i in range(num):
        off, size = u32(rel, info + i * 8), u32(rel, info + i * 8 + 4)
        if off:
            sec.append((REL_BASE + (off & ~1), size, bool(off & 1)))
        elif size:
            sec.append((REL_BSS, size, False))
        else:
            sec.append(None)
    imp_off, imp_size = u32(rel, 0x28), u32(rel, 0x2C)

    def put32(addr, value):
        struct.pack_into(">I", mem, addr - REL_BASE, value & 0xFFFFFFFF)

    def get32(addr):
        return u32(mem, addr - REL_BASE)

    def put16(addr, value):
        struct.pack_into(">H", mem, addr - REL_BASE, value & 0xFFFF)

    for i in range(imp_size // 8):
        module, rel_off = u32(rel, imp_off + i * 8), u32(rel, imp_off + i * 8 + 4)
        pos, where = rel_off, 0
        while True:
            offset, kind, section, addend = struct.unpack_from(">HBBI", rel, pos)
            pos += 8
            if kind == 203:  # R_DOLPHIN_END
                break
            if kind == 202:  # R_DOLPHIN_SECTION
                where = sec[section][0]
                continue
            where += offset
            if kind in (0, 201):  # NONE, R_DOLPHIN_NOP
                continue
            target = addend if module == 0 else sec[section][0] + addend
            if kind == 1:  # ADDR32
                put32(where, target)
            elif kind == 2:  # ADDR24
                put32(where, (get32(where) & ~0x03FFFFFC) | (target & 0x03FFFFFC))
            elif kind == 4:  # ADDR16_LO
                put16(where, target)
            elif kind == 5:  # ADDR16_HI
                put16(where, target >> 16)
            elif kind == 6:  # ADDR16_HA
                put16(where, (target >> 16) + (1 if target & 0x8000 else 0))
            elif kind == 10:  # REL24
                put32(where, (get32(where) & ~0x03FFFFFC) | ((target - where) & 0x03FFFFFC))
            elif kind == 11:  # REL14
                put32(where, (get32(where) & ~0x0000FFFC) | ((target - where) & 0x0000FFFC))
            else:
                raise ValueError(f"relocation type {kind} at {where:08X}")
    regions = [(a, s, bytes(mem[a - REL_BASE:a - REL_BASE + s]), "text" if x else "data")
               for a, s, x in (t for t in sec if t and t[0] != REL_BSS)]
    return regions, [(REL_BSS, sec[6][1])]


REVERT_HEADER = """Revert codes for the AR code sheet (MLB Power Pros 2008, RL8E54)
Each block writes the game's original values back. Turn a code off first, then turn on its revert
block for a moment. Lines that write live game state (stats, items, money, scores, settings in
memory) have no fixed original and are listed under the block, not in it.
"""


def revert_text(rows):
    blocks = OrderedDict()
    for cat, name, line, addr, _, original, _ in rows:
        words, missing = blocks.setdefault((cat, name), ([], []))
        if original:
            words.append(original)
        else:
            missing.append(f"line {line} {addr}")
    out = [REVERT_HEADER]
    for (cat, name), (words, missing) in blocks.items():
        out.append(f"== {cat} > {name}")
        out += words or ["(nothing to revert: every line is live game state)"]
        if words and missing:
            out.append("   not included (no fixed original): " + ", ".join(missing))
        out.append("")
    return "\n".join(out)


def main(codes_path, dol_path, rel_path, out_dir):
    dol = load_dol(dol_path)
    rel, bss = load_rel(rel_path, dol)
    regions = dol + rel

    def read(addr, size):
        for start, length, data, kind in regions:
            if start <= addr and addr + size <= start + length:
                return int.from_bytes(data[addr - start:addr - start + size], "big"), kind
        return None, None

    rows = list(csv.reader(open(codes_path, encoding="utf-8-sig")))
    head = [c.strip().lower() for c in rows[0]]
    out = [["Category", "Code", "Line", "Address", "AR code", "Original (revert) AR code", "Note"]]
    for row in rows[1:]:
        if len(row) < 5 or not row[4].strip():
            continue
        cat, name, line, _, ar = (c.strip() for c in row[:5])
        left, right = ar.split()
        cmd = int(left, 16)
        width = 1 << (cmd >> 25)
        addr = 0x80000000 | (cmd & 0x01FFFFFF)
        value = right.lower()
        count = 1
        if "x" not in value:
            v = int(value, 16)
            count = (v >> (8 * width)) + 1 if width < 4 else 1
        originals, note = [], ""
        for k in range(count):
            a = addr + k * width
            orig, kind = read(a, width)
            if orig is None:
                note = "live game state (heap/BSS): no fixed original"
                break
            if a in (0x8031A078, 0x8031A079, 0x8031A07A, 0x8031A07B):
                note = "random number generator state: changes constantly, no fixed original"
                break
            originals.append(f"{(cmd & 0xFE000000) | (a & 0x01FFFFFF):08X} {orig:08X}")
        out.append([cat, name, line, f"0x{addr:08X}", ar, "\n".join(originals) if not note else "", note])
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "ar_originals.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(out)
    (out_dir / "ar_revert_codes.txt").write_text(revert_text(out[1:]), encoding="utf-8", newline="\n")
    print(f"{len(out) - 1} code lines -> {out_dir}")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        here = Path(__file__).resolve().parent
        local = here.parents[1] / "local"
        disc = local / "disc/DATA"
        main(here / "ar_codes.csv", disc / "sys/main.dol", disc / "files/ovl_main.rel", local / "ar-codes")
    elif len(sys.argv) == 5:
        main(*sys.argv[1:])
    else:
        sys.exit(__doc__)
