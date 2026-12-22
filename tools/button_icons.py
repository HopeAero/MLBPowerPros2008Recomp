"""Builds the Xbox button icons of the game's prompts (runtime/src/hle/mlb/button_icons.inc) and the Xbox
controller picture (runtime/src/hle/mlb/button_pictures.inc).

The game's help bars and button glyphs ("A ADVANCE  B BACK ...") take their icon from one chooser
(0x805D4DE0, hle/mlb/button_icons.cpp). With [ui] button_icons on PlayStation the runtime returns the PS2
icons that are still on the player's disc (env_common.pack, read at run time; never copied here). For Xbox
there is no art in the game, so these icons are our own: cut from an original sheet made with an AI image
generator for this project (no game data), in the PS2 atlas's cells (the same cell sizes and roles:
L/L1 -> LB, L2 -> LT, R/R1 -> RB, R2 -> RT, triangle -> Y, circle -> B, square -> X, cross -> A,
SELECT -> VIEW, START -> MENU, L3 -> LS, R3 -> RS, "R1" "+" -> "RB" "+", sticks and d-pads), plus a few
cells the PS2 atlas lacks (d-pad down, Guide, right stick).

Two sheets are understood (RGBA, magenta background keyed to transparency):
  tools/assets/buttons_xbox_grid.png  a strict 5 x 5 grid, row by row: LB, LT, Y, B, RB / RT, X, A, VIEW, MENU /
                                      LS, RS, "RB +", stick tilted L, stick top L / stick pressed L, d-pad,
                                      d-pad left+right, d-pad up+down, d-pad left / d-pad up, d-pad right,
                                      d-pad down, Guide, (empty). Used when it exists.
  tools/assets/buttons_xbox.png       the first, irregular sheet: each icon has an explicit box (BOXES).
Per icon: the box is cut to its alpha (> 8), the half-transparent edge takes the colour of the opaque outline
next to it (no magenta fringe), and the icon is scaled to ART_H pixels tall (premultiplied Lanczos) and packed
in an atlas, quantized to PALETTE colours (index 0 transparent) and stored as a palette PNG in base64 lines.
The runtime fits each icon into its cell at the frame buffer's density (button_icons.h FitIcon) and makes an
RGB5A3 texture of it.

The controller picture: the irregular sheet's controller drawing (top left), cut and defringed the same way,
scaled to PICTURE_W pixels wide and stored alone as a palette PNG (PICTURE_PALETTE colours) in button_pictures.inc.
The runtime shows it in the "controller detected" notice of the main menu in place of the GameCube controller
(hle/mlb/button_icons.cpp, button_icons.h kNoticeW x kNoticeH).

usage:
  python -I tools/button_icons.py [--sheet PNG] [out.inc]
      the .inc, button_pictures.inc beside it, and local/tmp/button_icons_preview.png (every cell as the runtime
      composes it at 4 texels a unit, 16:9, next to the PS2 cell names)
"""
import base64
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import port_letters as pl  # noqa: E402  (its defringe, resize, quantize and PNG writer)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "tools/assets"
GRID_SHEET = ASSETS / "buttons_xbox_grid.png"
IRREGULAR_SHEET = ASSETS / "buttons_xbox.png"
OUT = ROOT / "local/wiicompiled-mlb/src/runtime/src/hle/mlb/button_icons.inc"
PREVIEW = ROOT / "local/tmp/button_icons_preview.png"
PICTURES = "button_pictures.inc"  # written beside the icons' .inc
CONTROLLER_BOX = (0, 0, 512, 400)  # the controller drawing of the irregular sheet
PICTURE_W = 252   # the notice's picture is 126 x 105 units: 2 texels a unit
PICTURE_PALETTE = 256
ART_H = 96        # an icon's height in the atlas: a 25-unit cell at 4 texels a unit is 100, the icon ~92 % of it
PALETTE = 128     # colours of the atlas, index 0 transparent included
ATLAS_W = 1024
BASE64_LINE = 160  # under the 200 of tools/check_no_game_data.py's base64 rule

# The cells, in the runtime's order (button_icons.h Cell): the PS2 atlas's 26 SURFs, then ours. Width in the
# game's units (all are 25 tall), as the PS2 SURF's quad.
CELLS = [
    ("L", 28), ("L1", 28), ("L2", 28), ("R", 28), ("R1", 28), ("R2", 28),
    ("Triangle", 20), ("Circle", 20), ("Square", 20), ("Cross", 20), ("Select", 36), ("Start", 33),
    ("L3", 19), ("R3", 19), ("Dpad", 20), ("DpadLR", 20), ("DpadUD", 20), ("DpadRight", 20), ("DpadUp", 20),
    ("DpadLeft", 20), ("AnalogL", 19), ("R1Small", 22), ("StickRight", 20), ("StickUp", 20), ("StickLeft", 20),
    ("Plus", 11), ("DpadDown", 20), ("Guide", 20), ("AnalogR", 19),
]
CELL_H = 25
# Which art each cell shows; a list is tried in order (the first the sheet has).
CELL_ART = {
    "L": ["LB"], "L1": ["LB"], "L2": ["LT"], "R": ["RB"], "R1": ["RB"], "R2": ["RT"],
    "Triangle": ["Y"], "Circle": ["B"], "Square": ["X"], "Cross": ["A"], "Select": ["VIEW"], "Start": ["MENU"],
    "L3": ["LS"], "R3": ["RS"], "Dpad": ["DPAD"], "DpadLR": ["DPAD_LR"], "DpadUD": ["DPAD_UD"],
    "DpadRight": ["DPAD_RIGHT"], "DpadUp": ["DPAD_UP"], "DpadLeft": ["DPAD_LEFT"], "AnalogL": ["STICK_TOP_L", "LS"],
    "R1Small": ["RB_SMALL", "RB"], "StickRight": [], "StickUp": ["STICK_TILT_L"], "StickLeft": [],
    "Plus": ["PLUS"], "DpadDown": ["DPAD_DOWN"], "Guide": ["GUIDE"], "AnalogR": ["STICK_TOP_R", "RS"],
}
# The irregular sheet: (x0, y0, x1, y1) of each icon (VIEW and MENU with their word under the button).
BOXES = {
    "LB": (516, 31, 635, 162), "LT": (647, 29, 762, 168), "RB": (775, 31, 894, 162), "RT": (903, 29, 1018, 168),
    "A": (515, 223, 635, 366), "B": (643, 223, 763, 366), "X": (771, 223, 891, 366), "Y": (898, 223, 1018, 366),
    "VIEW": (42, 418, 222, 578), "MENU": (286, 418, 485, 579),
    "RB_SMALL": (518, 420, 676, 576), "PLUS": (686, 452, 764, 543),
    "STICK_TILT_L": (13, 607, 155, 799), "LS": (359, 611, 482, 796), "RS": (530, 611, 652, 796),
    "STICK_TOP_L": (687, 604, 829, 799), "STICK_TOP_R": (840, 604, 982, 799),
    "DPAD": (6, 816, 162, 978), "DPAD_LR": (174, 816, 330, 978), "DPAD_UD": (343, 816, 498, 978),
    "DPAD_UP": (511, 816, 666, 978), "DPAD_DOWN": (679, 816, 834, 978), "DPAD_RIGHT": (847, 816, 1002, 978),
}
# The grid sheet, row by row; "RB_PLUS" is split into its two parts.
GRID = ["LB", "LT", "Y", "B", "RB", "RT", "X", "A", "VIEW", "MENU", "LS", "RS", "RB_PLUS", "STICK_TILT_L",
        "STICK_TOP_L", "STICK_PRESSED_L", "DPAD", "DPAD_LR", "DPAD_UD", "DPAD_LEFT", "DPAD_UP", "DPAD_RIGHT",
        "DPAD_DOWN", "GUIDE", None]


def load(path):
    return np.asarray(Image.open(path).convert("RGBA")).astype(np.float32) / 255.0


def trim(g):
    ys, xs = np.nonzero(g[..., 3] > 8 / 255)
    if not len(xs):
        return None
    return g[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()


def split_columns(g):
    """The parts of an image separated by fully transparent columns, left to right."""
    used = (g[..., 3] > 8 / 255).any(0)
    parts, start = [], None
    for x, u in enumerate(list(used) + [False]):
        if u and start is None:
            start = x
        elif not u and start is not None:
            parts.append(trim(g[:, start:x]))
            start = None
    return [p for p in parts if p is not None]


def arts_of(sheet_path):
    sheet = load(sheet_path)
    arts = {}
    if sheet_path == GRID_SHEET:
        ch, cw = sheet.shape[0] // 5, sheet.shape[1] // 5
        for i, name in enumerate(GRID):
            if not name:
                continue
            g = trim(sheet[i // 5 * ch:(i // 5 + 1) * ch, i % 5 * cw:(i % 5 + 1) * cw])
            if g is None:
                continue
            if name == "RB_PLUS":
                parts = split_columns(g)
                if len(parts) >= 2:
                    arts["RB_SMALL"], arts["PLUS"] = parts[0], parts[-1]
                continue
            arts[name] = g
    else:
        for name, (x0, y0, x1, y1) in BOXES.items():
            g = trim(sheet[y0:y1, x0:x1])
            if g is not None:
                arts[name] = g
    if "DPAD_LEFT" not in arts and "DPAD_RIGHT" in arts:
        arts["DPAD_LEFT"] = arts["DPAD_RIGHT"][:, ::-1].copy()  # the sheet has no left alone: the right, mirrored
    return {k: pl.defringe(v) for k, v in arts.items()}


def scaled(arts):
    out = {}
    for name, g in arts.items():
        h = min(ART_H, g.shape[0])
        w = max(1, round(g.shape[1] * h / g.shape[0]))
        out[name] = pl.resize(g, w, h)
    return out


def pack(arts):
    names = sorted(arts)
    x = y = row = 0
    places = {}
    for n in names:
        h, w = arts[n].shape[:2]
        if x + w > ATLAS_W:
            x, y, row = 0, y + row + 1, 0
        places[n] = (x, y, w, h)
        x += w + 1
        row = max(row, h)
    atlas = np.zeros((y + row, ATLAS_W, 4), np.float32)
    for n, (px, py, w, h) in places.items():
        atlas[py:py + h, px:px + w] = arts[n]
    return atlas, places


def fit(art, cell_w, d, stretch):
    """button_icons.h FitIcon: the icon centred in a cell_w x 25 cell, as large as fits 96 % x 92 % of it as
    seen (the cell shown `stretch` times wider), at d texels a unit. Straight RGBA PIL image."""
    tw, th = round(cell_w * d), round(CELL_H * d)
    bw, bh = cell_w * stretch * 0.96, CELL_H * 0.92
    k = min(bw / art.shape[1], bh / art.shape[0])
    w, h = max(1, round(art.shape[1] * k / stretch * d)), max(1, round(art.shape[0] * k * d))
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    g = pl.resize(art, w, h)
    img.alpha_composite(Image.fromarray((g * 255 + 0.5).astype(np.uint8), "RGBA"), ((tw - w) // 2, (th - h) // 2))
    return img


def main():
    args = sys.argv[1:]
    sheet = GRID_SHEET if GRID_SHEET.exists() else IRREGULAR_SHEET
    if args[:1] == ["--sheet"]:
        sheet, args = Path(args[1]).resolve(), args[2:]
    out = Path(args[0]) if args else OUT
    arts = scaled(arts_of(sheet))
    atlas, places = pack(arts)
    pl.PALETTE = PALETTE
    indices, palette = pl.quantize(atlas)
    png = pl.png_of(indices, palette)
    decoded = pl.decoded(png)
    names = sorted(places)
    lines = [f"// Generated by tools/button_icons.py from tools/assets/{sheet.name} (original art made with an AI image",
             "// generator for this project; no game data). The Xbox icons of the game's prompts: each art's box in a",
             "// palette PNG atlas (base64), and the art each cell (button_icons.h Cell) shows, -1 for none.",
             f"constexpr int kArtHeight = {ART_H};",
             "struct IconArt { uint16_t x, y, w, h; };",
             "constexpr IconArt kXboxArts[] = {"]
    for n in names:
        x, y, w, h = places[n]
        lines.append(f"    {{{x}, {y}, {w}, {h}}},  // {n}")
    lines.append("};")
    lines.append(f"constexpr int8_t kXboxCellArt[{len(CELLS)}] = {{")
    shown = []
    for cell, _ in CELLS:
        art = next((a for a in CELL_ART[cell] if a in places), None)
        shown.append(art)
        lines.append(f"    {names.index(art) if art else -1},  // {cell}{' = ' + art if art else ''}")
    lines.append("};")
    text = base64.b64encode(png).decode()
    lines.append("constexpr const char* kXboxPng[] = {")
    for i in range(0, len(text), BASE64_LINE):
        lines.append(f'    "{text[i:i + BASE64_LINE]}",')
    lines.append("};")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{sheet.name}: {len(places)} icons, atlas {atlas.shape[1]} x {atlas.shape[0]}, {len(png)} bytes of PNG")
    print(f"{out}: {out.stat().st_size} bytes")

    # Preview: each cell as the runtime makes it at 4 texels a unit (16:9), on the help bar's blue, with its name.
    d, pad = 4, 12
    tiles = []
    for (cell, w), art in zip(CELLS, shown):
        if not art:
            continue
        x, y, aw, ah = places[art]
        tile = fit(decoded[y:y + ah, x:x + aw], w, d, 4 / 3)
        tiles.append((cell, tile.resize((round(tile.width * 4 / 3), tile.height), Image.LANCZOS)))  # as seen
    cols = 8
    cw = max(t.width for _, t in tiles) + pad
    chh = CELL_H * d + pad + 14
    bg = Image.new("RGBA", (cols * cw + pad, ((len(tiles) + cols - 1) // cols) * chh + pad), (40, 80, 160, 255))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(bg)
    for i, (cell, t) in enumerate(tiles):
        px, py = pad + i % cols * cw, pad + i // cols * chh
        bg.alpha_composite(t, (px, py + 14))
        draw.text((px, py), cell, fill=(255, 255, 255, 255))
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(PREVIEW)
    print(f"preview: {PREVIEW}")
    write_pictures(out.parent / PICTURES)


def write_pictures(path):
    """The Xbox controller drawing alone, as a palette PNG in base64 lines."""
    x0, y0, x1, y1 = CONTROLLER_BOX
    g = pl.defringe(trim(load(IRREGULAR_SHEET)[y0:y1, x0:x1]))
    h = max(1, round(g.shape[0] * PICTURE_W / g.shape[1]))
    g = pl.resize(g, PICTURE_W, h)
    pl.PALETTE = PICTURE_PALETTE
    indices, palette = pl.quantize(g)
    png = pl.png_of(indices, palette)
    text = base64.b64encode(png).decode()
    lines = [f"// Generated by tools/button_icons.py from tools/assets/{IRREGULAR_SHEET.name} (original art made with an AI",
             "// image generator for this project; no game data). The Xbox controller shown in the main menu's \"controller",
             f"// detected\" notice: a {PICTURE_W} x {h} palette PNG (base64).",
             "constexpr const char* kXboxControllerPng[] = {"]
    for i in range(0, len(text), BASE64_LINE):
        lines.append(f'    "{text[i:i + BASE64_LINE]}",')
    lines.append("};")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{path}: {PICTURE_W} x {h} picture, {len(png)} bytes of PNG, {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
