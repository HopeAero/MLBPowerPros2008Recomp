"""Builds the "3rd" .. "10th" round labels of the draft screen (runtime/src/hle/mlb/draft_ordinals.inc).

The game's draft screen has two board pages, labelled "1st" and "2nd" (a small pill and the big banner
that flies in); from the 3rd round the runtime shows these pictures instead (season_draft.cpp).
The sources are original pictures generated with Antigravity's image generator (no game data):
- tools/assets/draft_banner_ordinals.png: bold italic, glossy violet, silver outline;
- tools/assets/draft_pill_ordinals.png: green fill, white outline;
both with "3rd 4th / 5th 6th / 7th 8th / 9th 10th" in a 2 x 4 grid on a magenta background. Each word is keyed out of the background, cropped and scaled:
- banner: a 154 x 62 RGBA picture, the word right-aligned like the game's own ordinals, its violet fill
  recoloured by brightness to the cream-to-orange gradient the game's banner shows (the silver outline kept),
  with a soft green-grey glow round it;
- pill: a 26 x 16 RGBA word, recoloured to the pill's blue text with a white outline (it is painted over
  the pill's own background at run time).
The colours are the ones the screen shows (the atlas palette in memory), measured on the game's pictures.
Each set is stored as 4-bit indices into a 16-colour RGBA palette, two texels a byte, runs of clear
pairs packed (0, n: n clear pairs).

usage: python -I tools/draft_ordinals.py [out.inc]
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
BANNER_SRC = ROOT / "tools/assets/draft_banner_ordinals.png"
PILL_SRC = ROOT / "tools/assets/draft_pill_ordinals.png"
OUT = ROOT / "local/wiicompiled-mlb/src/runtime/src/hle/mlb/draft_ordinals.inc"

BANNER_W, BANNER_H, BANNER_RIGHT, BANNER_TEXT_H = 154, 62, 148, 56
PILL_W, PILL_H = 26, 16
PILL_TEXT = (8, 33, 198)    # the pill text colour, measured on the game's pills
SHADOW = (102, 153, 119)    # the banner's glow colour, measured on the game's banner
# The banner fill from dark to bright (bottom edge to top), measured on the game's banner.
RAMP = [(0.35, (123, 57, 8)), (0.50, (206, 90, 8)), (0.60, (255, 123, 24)), (0.70, (255, 173, 99)),
        (0.82, (255, 206, 140)), (0.93, (255, 239, 181))]


def orange(r, g, b):
    """A violet fill pixel as the banner's orange: its brightness picks the colour on the ramp; grey and
    white (the outline) stay, with the saturation deciding how much of each."""
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    lum = (max(r, g, b) / 255.0 + lum) / 2.0
    if lum <= RAMP[0][0]:
        ramp = RAMP[0][1]
    elif lum >= RAMP[-1][0]:
        ramp = RAMP[-1][1]
    else:
        for (l0, c0), (l1, c1) in zip(RAMP, RAMP[1:]):
            if l0 <= lum <= l1:
                t = (lum - l0) / (l1 - l0)
                ramp = tuple(int(a + (b_ - a) * t) for a, b_ in zip(c0, c1))
                break
    sat = (max(r, g, b) - min(r, g, b)) / max(1, max(r, g, b))
    k = max(0.0, min(1.0, (sat - 0.08) / 0.25))
    return tuple(int(c * k + v * (1 - k)) for c, v in zip(ramp, (r, g, b)))


def key(image):
    """RGBA with the magenta background keyed out (alpha from the distance to magenta, colour unblended)."""
    image = image.convert("RGB")
    out = Image.new("RGBA", image.size)
    src, dst = image.load(), out.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b = src[x, y]
            d = ((255 - r) ** 2 + g ** 2 + (255 - b) ** 2) ** 0.5
            a = max(0.0, min(1.0, (d - 25.0) / 70.0))
            if a == 0.0:
                dst[x, y] = (0, 0, 0, 0)
                continue
            un = [max(0, min(255, int((c - (1.0 - a) * m) / a))) for c, m in ((r, 255), (g, 0), (b, 255))]
            dst[x, y] = (*un, int(a * 255))
    return out


def runs(profile, used):
    """(start, end) of the runs of `profile` above `used`."""
    out, start = [], None
    for k, v in enumerate(profile + [0]):
        if v > used and start is None:
            start = k
        elif v <= used and start is not None:
            out.append((start, k))
            start = None
    return out


def words(image):
    """The eight words of the 2 x 4 grid, in reading order, as cropped RGBA images."""
    alpha = image.getchannel("A")
    rows = [alpha.crop((0, y, image.width, y + 1)).getextrema()[1] for y in range(image.height)]
    bands = runs(rows, 40)
    bands = sorted(bands, key=lambda b: b[1] - b[0], reverse=True)[:4]  # the four text rows (drop specks)
    out = []
    for y0, y1 in sorted(bands):
        row = alpha.crop((0, y0, image.width, y1))
        cols = [row.crop((x, 0, x + 1, row.height)).getextrema()[1] for x in range(row.width)]
        parts = runs(cols, 40)
        gaps = [(parts[k + 1][0] - parts[k][1], k) for k in range(len(parts) - 1)]
        split = parts[max(gaps)[1]][1] + max(gaps)[0] // 2  # the widest gap parts the two words
        for x0, x1 in ((0, split), (split, image.width)):
            w = image.crop((x0, y0, x1, y1))
            out.append(w.crop(w.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()))
    return out


def scaled(word, height, max_width):
    scale = min(height / word.height, max_width / word.width)
    size = (max(1, round(word.width * scale)), max(1, round(word.height * scale)))
    # Premultiplied resampling keeps the keyed edges clean.
    pre = Image.new("RGBA", word.size)
    w, p = word.load(), pre.load()
    for y in range(word.height):
        for x in range(word.width):
            r, g, b, a = w[x, y]
            p[x, y] = (r * a // 255, g * a // 255, b * a // 255, a)
    pre = pre.resize(size, Image.LANCZOS)
    out = Image.new("RGBA", size)
    q, o = pre.load(), out.load()
    for y in range(size[1]):
        for x in range(size[0]):
            r, g, b, a = q[x, y]
            o[x, y] = (0, 0, 0, 0) if a == 0 else (min(255, r * 255 // a), min(255, g * 255 // a), min(255, b * 255 // a), a)
    return out


def banner(word):
    canvas = Image.new("RGBA", (BANNER_W, BANNER_H))
    w = scaled(word, BANNER_TEXT_H, BANNER_RIGHT - 4)
    px = w.load()
    for y in range(w.height):
        for x in range(w.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (*orange(r, g, b), a)
    at = (BANNER_RIGHT - w.width, (BANNER_H - w.height) // 2)
    ring = Image.new("L", canvas.size)
    ring.paste(w.getchannel("A"), at)
    ring = ring.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.0)).point(lambda v: v * 190 // 255)
    shadow = Image.new("RGBA", canvas.size, (*SHADOW, 0))
    shadow.putalpha(ring)
    canvas.alpha_composite(shadow)
    canvas.alpha_composite(w, at)
    return canvas


def pill(word):
    w = scaled(word, PILL_H, PILL_W)
    px = w.load()
    for y in range(w.height):
        for x in range(w.width):
            r, g, b, a = px[x, y]
            f = max(0.0, min(1.0, (255 - r) / 230.0))  # green fill against the white outline
            px[x, y] = tuple(int(255 + (c - 255) * f) for c in PILL_TEXT) + (a,)
    canvas = Image.new("RGBA", (PILL_W, PILL_H))
    canvas.alpha_composite(w, (0, (PILL_H - w.height) // 2))
    return canvas


def table(name, data):
    lines = [f"constexpr uint8_t {name}[{len(data)}] = {{"]
    for i in range(0, len(data), 24):  # 24 a line, as the other generated tables
        lines.append("    " + ", ".join(f"0x{v:02X}" for v in data[i:i + 24]) + ",")
    lines.append("};")
    return "\n".join(lines)


def emit(prefix, images, colors):
    """The pictures as 4-bit indices (0 clear) into one RGBA palette of `colors` (16 at most), two texels a
    byte, runs of clear pairs packed as 0, count."""
    sheet = Image.new("RGBA", (images[0].width, images[0].height * len(images)))
    for i, image in enumerate(images):
        sheet.paste(image, (0, i * image.height))
    quant = sheet.quantize(colors=colors - 1, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    palette = quant.getpalette("RGBA")[:(colors - 1) * 4]
    palette = [0, 0, 0, 0] + palette + [0] * ((colors - 1) * 4 - len(palette))
    alpha = sheet.getchannel("A").tobytes()
    index = [0 if a < 24 else v + 1 for v, a in zip(quant.tobytes(), alpha)]
    size = images[0].width * images[0].height  # even: two texels a byte, high nibble first
    data, starts = [], []
    for i in range(len(images)):
        starts.append(len(data))
        word = index[i * size:(i + 1) * size]
        pairs = [word[k] << 4 | word[k + 1] for k in range(0, size, 2)]
        k = 0
        while k < len(pairs):
            if pairs[k] == 0:  # a run of clear pairs: 0, count
                n = 1
                while k + n < len(pairs) and pairs[k + n] == 0 and n < 255:
                    n += 1
                data += [0, n]
                k += n
            else:
                data.append(pairs[k])
                k += 1
    starts.append(len(data))
    return "\n".join([table(f"k{prefix}Palette", palette), table(f"k{prefix}Data", data),
                      f"constexpr uint32_t k{prefix}Starts[{len(starts)}] = {{{', '.join(map(str, starts))}}};"])


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    banners = [banner(w) for w in words(key(Image.open(BANNER_SRC)))]
    pills = [pill(w) for w in words(key(Image.open(PILL_SRC)))]
    assert len(banners) == len(pills) == 8, (len(banners), len(pills))
    preview = Image.new("RGBA", (BANNER_W * 4, BANNER_H * 2 + PILL_H + 8), (0, 90, 200, 255))
    for i, b in enumerate(banners):
        preview.alpha_composite(b, ((i % 4) * BANNER_W, (i // 4) * BANNER_H))
    for i, p in enumerate(pills):
        preview.alpha_composite(p, (4 + i * (PILL_W + 6), BANNER_H * 2 + 4))
    preview.save(ROOT / "local/tmp/draft_ordinals_preview.png")
    text = ["// Generated by tools/draft_ordinals.py from tools/assets/draft_*_ordinals.png (original pictures made",
            "// with Antigravity's image generator; no game data). Per picture, row by row, an index into its RGBA",
            "// palette (0 clear), two a byte (high nibble first); 0, n is n clear pairs. Do not edit.",
            "#pragma once",
            "#include <cstdint>",
            f"constexpr int kBannerW = {BANNER_W}, kBannerH = {BANNER_H}, kPillW = {PILL_W}, kPillH = {PILL_H};",
            f"constexpr int kOrdinalCount = {len(banners)};  // \"3rd\" .. \"10th\"",
            emit("Banner", banners, 16), emit("Pill", pills, 16), ""]
    out.write_text("\n".join(text), encoding="utf-8", newline="\n")
    print(out, "and local/tmp/draft_ordinals_preview.png")


if __name__ == "__main__":
    main()
