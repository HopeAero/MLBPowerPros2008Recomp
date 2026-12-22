"""Builds the PORT SETTINGS letters (runtime/src/hle/mlb/port_letters.inc).

The native PORT SETTINGS screen (hle/mlb/options_port.cpp: the game's OPTIONS screen in a mode of ours) shows its
row names, values, tab labels and title in high-resolution textures of its own, composed at run time from these
letters (hle/mlb/port_letters.cpp, include/port_letters.h). The source is three original sheets made with an AI
image generator for this project (no game data): tools/assets/letters_{blue,green,orange}.png, RGBA with the
magenta background already keyed to transparency, each a strict 8 x 6 grid of equal cells holding CHARS in that
order. Names are blue, values green (on, or any other value) or orange (off).

Per colour:
  1. Each cell is cut to its letter's box (alpha > 8).
  2. The sheet's capitals give the scale: cap top and baseline are the medians of A..Z's boxes, and the capitals
     become CAP pixels tall, outline included. Every glyph keeps its top relative to the cap top, so '-', '.',
     "'" and the brackets sit where the sheet drew them.
  3. Half-transparent edge pixels take the colour of the opaque outline next to them (no magenta fringe); the
     glyphs are scaled premultiplied (Lanczos) and packed in shelves of an atlas, one pixel apart.
  4. The atlas is quantized to PALETTE colours (k-means on premultiplied RGBA; index 0 is transparent) and stored
     as a palette PNG in base64 lines of BASE64_LINE characters (the runtime decodes it with libpng).
Lower case is drawn as small capitals (SMALL times a capital) at run time, so only CHARS are stored. The .inc
also holds the spacing the runtime uses: letters GAP pixels apart (negative: the outlines overlap, the later
letter on top) and a space SPACE pixels wide, both at CAP.

The full-size sheets (2048 x 1536, 3.4 MB each, over the repository's 2 MiB limit for tools/assets) are kept
outside the repository; tools/assets holds them downsized to 1024 x 768 (cells of 128, capitals ~90-100 pixels,
more than CAP) in 256 colours with alpha, which is all this script needs.

usage:
  python -I tools/port_letters.py [out.inc]       the .inc, and local/tmp/port_letters_preview.png (sample rows
                                                  composed as the runtime does, on the screen's light blue)
  python -I tools/port_letters.py --masters DIR   once: DIR/letters_*.png (the full-size sheets) downsized into
                                                  tools/assets/letters_*.png
"""
import base64
import io
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "tools/assets"
OUT = ROOT / "local/wiicompiled-mlb/src/runtime/src/hle/mlb/port_letters.inc"
PREVIEW = ROOT / "local/tmp/port_letters_preview.png"
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/:%+-.'&()!?"
COLOURS = ("blue", "green", "orange")  # the runtime's port_letters::Colour order
CAP = 72          # capital height in the atlases, outline included (4K shows ~90: a slight enlargement)
SMALL = 0.78      # a small capital's size
GAP = round(-0.05 * CAP)    # pixels between letters at CAP (the approved prototype: -6 at 120)
SPACE = round(0.28 * CAP)   # a space at CAP
PALETTE = 64      # colours per atlas, index 0 transparent included
ATLAS_W = 1024
BASE64_LINE = 160  # under the 200 of tools/check_no_game_data.py's base64 rule


def load(colour):
    img = Image.open(ASSETS / f"letters_{colour}.png").convert("RGBA")
    if img.width % 8 or img.height % 6:
        sys.exit(f"letters_{colour}.png: {img.size} is not an 8 x 6 grid of equal cells")
    return np.asarray(img).astype(np.float32) / 255.0


def cells(sheet):
    """(char, RGBA crop, box in the cell) for every cell, the box being its letter's alpha > 8."""
    ch, cw = sheet.shape[0] // 6, sheet.shape[1] // 8
    out = []
    for i, c in enumerate(CHARS):
        cell = sheet[i // 8 * ch:(i // 8 + 1) * ch, i % 8 * cw:(i % 8 + 1) * cw]
        ys, xs = np.nonzero(cell[..., 3] > 8 / 255)
        if not len(xs):
            sys.exit(f"cell {c!r} is empty")
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        out.append((c, cell[box[1]:box[3], box[0]:box[2]].copy(), box))
    return out


def defringe(g):
    """Edge pixels (alpha < 0.94) take the colour of the opaque pixels next to them, spread outwards."""
    rgb, a = g[..., :3].copy(), g[..., 3]
    known = a >= 0.94
    for _ in range(12):
        if known.all():
            break
        acc, n = np.zeros_like(rgb), np.zeros(a.shape, np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                k = np.roll(np.roll(known, dy, 0), dx, 1)
                acc += np.roll(np.roll(rgb, dy, 0), dx, 1) * k[..., None]
                n += k
        grow = ~known & (n > 0)
        rgb[grow] = acc[grow] / n[grow][:, None]
        known = known | grow
    g = g.copy()
    edge = a < 0.94
    g[edge, :3] = rgb[edge]
    return g


def resize(g, w, h):
    """Premultiplied Lanczos resize of straight RGBA floats."""
    pre = g.copy()
    pre[..., :3] *= pre[..., 3:4]
    chans = [np.asarray(Image.fromarray(pre[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)]
    out = np.clip(np.stack(chans, -1), 0.0, 1.0)
    a = out[..., 3:4]
    out[..., :3] = np.where(a > 1e-4, np.clip(out[..., :3] / np.maximum(a, 1e-4), 0.0, 1.0), 0.0)
    return out


def glyphs_of(colour):
    sheet = load(colour)
    cut = cells(sheet)
    letters = [box for c, _, box in cut if c.isalpha()]
    top = statistics.median(b[1] for b in letters)
    base = statistics.median(b[3] for b in letters)
    k = CAP / (base - top)
    out = []
    for c, g, box in cut:
        w, h = max(1, round(g.shape[1] * k)), max(1, round(g.shape[0] * k))
        out.append((c, resize(defringe(g), w, h), round((box[1] - top) * k)))
    return out


def pack(glyphs):
    """Shelves, one pixel apart: (atlas, [(char, x, y, w, h, top)])."""
    x = y = row = 0
    places = []
    for c, g, top in glyphs:
        h, w = g.shape[:2]
        if x + w > ATLAS_W:
            x, y, row = 0, y + row + 1, 0
        places.append((c, x, y, w, h, top))
        x += w + 1
        row = max(row, h)
    atlas = np.zeros((y + row, ATLAS_W, 4), np.float32)
    for (c, g, _), (_, px, py, w, h, _) in zip(glyphs, places):
        atlas[py:py + h, px:px + w] = g
    return atlas, places


def quantize(atlas):
    """(indices, palette RGBA 0..255): k-means on premultiplied RGBA, index 0 = transparent."""
    flat = atlas.reshape(-1, 4)
    seen = flat[:, 3] >= 8 / 255
    pre = flat[seen].copy()
    pre[:, :3] *= pre[:, 3:4]
    rng = np.random.default_rng(2026)
    k = PALETTE - 1
    centres = pre[rng.choice(len(pre), k, replace=False)]
    for _ in range(14):
        labels = np.empty(len(pre), np.int32)
        for s in range(0, len(pre), 65536):
            d = ((pre[s:s + 65536, None, :] - centres[None]) ** 2).sum(-1)
            labels[s:s + 65536] = d.argmin(1)
        for i in range(k):
            members = pre[labels == i]
            centres[i] = members.mean(0) if len(members) else pre[rng.integers(len(pre))]
    indices = np.zeros(len(flat), np.uint8)
    indices[seen] = labels + 1
    palette = [(0, 0, 0, 0)]
    for r, g, b, a in centres:
        a = max(a, 1e-4)
        palette.append(tuple(int(round(v)) for v in (min(1, r / a) * 255, min(1, g / a) * 255, min(1, b / a) * 255, a * 255)))
    return indices.reshape(atlas.shape[:2]), palette


def png_of(indices, palette):
    img = Image.fromarray(indices, "P")
    img.putpalette([v for p in palette for v in p[:3]])
    img.info["transparency"] = bytes(p[3] for p in palette)
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True, transparency=bytes(p[3] for p in palette))
    return buf.getvalue()


def decoded(png):
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGBA")).astype(np.float32) / 255.0


def compose(atlas, places, text, cap):
    """`text` as the runtime composes it (port_letters.h Compose), `cap` pixels tall, straight RGBA."""
    by = {p[0]: p for p in places}
    parts, x = [], 0.0
    for c in text:
        if c == " ":
            x += SPACE
            continue
        p = by.get(c.upper())
        if not p:
            continue
        _, px, py, w, h, top = p
        g = atlas[py:py + h, px:px + w]
        s = SMALL if c.islower() else 1.0
        if s != 1.0:
            g = resize(g, max(1, round(w * s)), max(1, round(h * s)))
        parts.append((round(x), CAP - round((CAP - top) * s), g))  # baseline at CAP
        x += g.shape[1] + GAP
    margin = round(CAP * 0.12)
    width = max(1, round(x - GAP))
    line = Image.new("RGBA", (width + 2, CAP + 2 * margin), (0, 0, 0, 0))
    for px, py, g in parts:
        line.alpha_composite(Image.fromarray((g * 255 + 0.5).astype(np.uint8), "RGBA"), (px + 1, py + margin))
    k = cap / CAP
    return line.resize((max(1, round(line.width * k)), max(1, round(line.height * k))), Image.LANCZOS)


def masters(src):
    for colour in COLOURS:
        img = Image.open(Path(src) / f"letters_{colour}.png").convert("RGBA")
        pre = np.asarray(img).astype(np.float32) / 255.0
        small = resize(pre, img.width // 2, img.height // 2)
        out = Image.fromarray((small * 255 + 0.5).astype(np.uint8), "RGBA")
        # 256 colours with alpha: a third of the bytes, and still far finer than the .inc's PALETTE.
        out.quantize(256, method=Image.Quantize.FASTOCTREE).save(ASSETS / f"letters_{colour}.png", optimize=True)
        print(f"tools/assets/letters_{colour}.png: {out.size}, {(ASSETS / f'letters_{colour}.png').stat().st_size} bytes")


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--masters":
        masters(sys.argv[2])
        return
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    lines = ["// Generated by tools/port_letters.py from tools/assets/letters_{blue,green,orange}.png (original art made",
             "// with an AI image generator for this project; no game data). Per colour: the glyphs' boxes in an atlas",
             "// (x, y, w, h) and their top relative to the capitals' top, at kCap; the atlas is a palette PNG, base64.",
             f"constexpr int kCap = {CAP}, kGap = {GAP}, kSpace = {SPACE}, kColours = {len(COLOURS)};",
             f"constexpr float kSmall = {SMALL}f;",
             f"constexpr const char kChars[] = \"{CHARS}\";",
             "struct GlyphBox { char c; uint16_t x, y, w, h; int16_t top; };"]
    atlases, total = [], 0
    for colour in COLOURS:
        atlas, places = pack(glyphs_of(colour))
        indices, palette = quantize(atlas)
        png = png_of(indices, palette)
        total += len(png)
        atlases.append((decoded(png), places))
        lines.append(f"constexpr GlyphBox kBoxes{colour.capitalize()}[] = {{")
        for c, x, y, w, h, top in places:
            char = "'\\''" if c == "'" else f"'{c}'"
            lines.append(f"    {{{char}, {x}, {y}, {w}, {h}, {top}}},")
        lines.append("};")
        text = base64.b64encode(png).decode()
        lines.append(f"constexpr const char* kPng{colour.capitalize()}[] = {{")
        for i in range(0, len(text), BASE64_LINE):
            lines.append(f'    "{text[i:i + BASE64_LINE]}",')
        lines.append("};")
        print(f"{colour}: atlas {atlas.shape[1]} x {atlas.shape[0]}, {len(png)} bytes of PNG")
    lines.append("struct Sheet { const GlyphBox* boxes; size_t count; const char* const* png; size_t lines; };")
    lines.append("constexpr Sheet kSheets[kColours] = {")
    for colour in COLOURS:
        n = colour.capitalize()
        lines.append(f"    {{kBoxes{n}, std::size(kBoxes{n}), kPng{n}, std::size(kPng{n})}},")
    lines.append("};")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{out}: {out.stat().st_size} bytes ({total} bytes of PNG)")

    # Preview: sample rows on the screen's light blue, at the size 1080p shows them (cap 45) and at 4K (90).
    rows = [(0, "Texture Filter"), (0, "Developer Mode"), (0, "12-Team Postseason"), (1, "Window"), (1, "1.5x"),
            (1, "D3D12"), (2, "Off"), (0, "Port Settings"), (1, "Audio/Control"), (0, "Force 16:9 (Q?) 100% & !")]
    imgs = [compose(*atlases[c], t, cap) for cap in (45, 90) for c, t in rows]
    width = max(i.width for i in imgs) + 40
    bg = Image.new("RGBA", (width, sum(i.height + 8 for i in imgs) + 32), (214, 232, 246, 255))
    y = 16
    for im in imgs:
        bg.alpha_composite(im, (20, y))
        y += im.height + 8
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(PREVIEW)
    print(f"preview: {PREVIEW}")


if __name__ == "__main__":
    main()
