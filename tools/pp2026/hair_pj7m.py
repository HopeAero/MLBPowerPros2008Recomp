# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit head-0 EDIT hair to a rigid 2008 head and write a standalone PJ7M."""
import argparse
import json
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

TOOLS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TOOLS / "pp2026"), str(TOOLS), str(TOOLS / "blender")]
import packwii
import pp2026_parts as parts
from powerpros_stadium import pj7m, textures
from powerpros_stadium.pj7m_write import MeshData, P, PackWriter

PACKS = TOOLS.parent / "local/analysis/animations/character"
LODS = ("up", "middle", "long")
# Plane normals of the 12-sided base of the crown, in XZ.
ANGLES = np.arange(12) * np.pi / 6
PLANES = np.stack((np.cos(ANGLES), np.sin(ANGLES)))


def head(lod, met):
    data = (PACKS / f"PWM_mdl_main_{lod.title()}.pack").read_bytes()
    name = f"pM_{lod[0].upper()}_head_" + ("helmet" if met else "cap")
    for off in pj7m.find_models(data):
        if pj7m.cstr(data, pj7m.ptr(data, off + 8)) == name:
            return data, pj7m.parse_model(data, off)
    raise ValueError(f"missing {name}")


def skin():
    """The Up head-skin mesh (the material-0 mesh reaching y -1.95) and a centre inside it."""
    data, model = head("up", False)
    for mesh in model.meshes:
        pts = np.array(pj7m.array(data, mesh, "pos"))
        if pts[:, 1].min() < -1.5 and pts[:, 1].max() < 2:
            return pts, np.array([0.0, 1.05, 0.34])
    raise ValueError("no head-skin mesh in pM_U_head_cap")


def outside_skin(pos, gap=0.03):
    """Approximate the skin surface for legacy fits using six nearby directions."""
    global SKIN
    if SKIN is None:
        SKIN = skin()
    pts, centre = SKIN
    sdir = pts - centre
    sdist = np.linalg.norm(sdir, axis=1)
    sdir /= sdist[:, None]
    d = pos - centre
    dist = np.linalg.norm(d, axis=1)
    u = d / np.maximum(dist, 1e-8)[:, None]
    near = np.argsort(-(u @ sdir.T), axis=1)[:, :6]
    floor = sdist[near].mean(axis=1) + gap
    scale = np.where((dist < floor) & (pos[:, 1] > -0.5), floor / np.maximum(dist, 1e-8), 1.0)
    return centre + d * scale[:, None]


def bounds(p):
    return np.stack((np.min(p, axis=0), np.max(p, axis=0)))


def fit(models):
    data, cap = head("up", False)
    source = bounds(models["EDIT_model_face_0.geo"].positions.astype(float))
    face = bounds(pj7m.array(data, cap.meshes[0], "pos"))
    scale = np.ptp(face[:, 0]) / np.ptp(source[:, 0])
    # Centre at the symmetry plane rather than copying the 0.001 rounding skew.
    offset = [0., face[0, 1] - scale * source[0, 1],
              face[:, 2].mean() - scale * source[:, 2].mean()]
    crown = np.array(pj7m.array(data, cap.meshes[2], "pos"))
    rim = crown[(crown[:, 1] < 2) & (crown[:, 2] < 1.5)]
    radius = np.abs(rim[:, 0]).max()
    return dict(axes="XYZ, +Y up, +Z forward", scale=scale, translation=offset,
                source_face=source.tolist(), target_face=face.tolist(),
                rim_z=radius + rim[:, 2].min(), apothem=radius,
                tuck_y=1.32, clearance=0.03, outline=0.09)


def face_palette():
    data = (PACKS / "PWM_mdl_main_Common.pack").read_bytes()
    return np.frombuffer(data, ">u2", 256, pj7m.ptr(data, 0xB808))


def hair_texture(data, colour):
    """Parts texture selected by C+0x1B94, separate from the face TLUT."""
    if not 0 <= colour < 14:
        raise ValueError("hair colour must be in 0..13")
    off = 0x483E0 + colour * 0x4040
    if struct.unpack_from(">HHI", data, off) != (128, 32, 0x80000000):
        raise ValueError(f"unexpected hair texture at {off:#x}")
    return packwii.decode(data[pj7m.ptr(data, off + 8):], 32, 128, 6)


def hair_tint(data, colour):
    rgba = hair_texture(data, colour)
    return np.median(rgba[rgba[..., 3] == 255, :3], axis=0)


def bake_colour(image, primary, secondary):
    """Bake the hair shader's two-colour mix before lighting. Alpha is a weight."""
    bsm = np.asarray(image, dtype=float) / 255
    weight = bsm[..., 3:4]
    tint = weight * primary + (1 - weight) * secondary
    rgb = np.clip(bsm[..., :3] * tint, 0.02 * 255, 0.95 * 255).round().astype(np.uint8)
    indexed = Image.fromarray(rgb).quantize(256, dither=Image.Dither.NONE)
    colours = np.full((256, 4), 255, dtype=np.uint8)
    entries = np.array(indexed.getpalette(), np.uint8).reshape(-1, 3)
    colours[:len(entries), :3] = entries
    return np.asarray(indexed), packwii.to_rgb5a3(colours)


def split_rim(vertices, faces, height):
    """Insert shared edges at the bend, interpolating normals and UVs too."""
    rows = list(vertices)
    cuts = {}
    result = []
    for tri in faces.tolist():
        y = vertices[tri, 1]
        if not y.min() < height < y.max():
            result.append(tri)
            continue
        lower, upper = [], []
        for a, b in zip(tri, tri[1:] + tri[:1]):
            da, db = vertices[[a, b], 1] - height
            if da <= 0:
                lower.append(a)
            if da >= 0:
                upper.append(a)
            if da * db < 0:
                key = min(a, b), max(a, b)
                if key not in cuts:
                    cuts[key] = len(rows)
                    row = vertices[a] + (vertices[b] - vertices[a]) * (da / (da - db))
                    row[1] = height
                    rows.append(row)
                lower.append(cuts[key])
                upper.append(cuts[key])
        for poly in (lower, upper):
            for k in range(2, len(poly)):
                result.append((poly[0], poly[k-1], poly[k]))
    return np.array(rows), np.array(result)


SKIN = None  # (head-skin points, centre), loaded on first use
HEAD_TOP = 1.45  # top of the Up head-skin mesh (cap mesh 0 / helmet mesh 2)


def reach_rim(pos, rim_z, top=1.55, base=0.0, bins=180):
    """Legacy fit for other styles with uneven root heights."""
    angle = np.arctan2(pos[:, 0], pos[:, 2] - rim_z)
    sector = ((angle + np.pi) / (2 * np.pi) * bins).astype(int) % bins
    peak = np.full(bins, -np.inf)
    np.maximum.at(peak, sector, pos[:, 1])
    # A sector without vertices takes its neighbours' height (no stretch from an empty bin).
    filled = np.where(np.isfinite(peak), peak, top)
    need = np.clip((top - base) / np.maximum(filled - base, 1e-3), 1.0, 3.0)
    factor = need[sector]
    y = pos[:, 1]
    pos[:, 1] = np.where(y > base, base + (y - base) * factor, y)
    return pos


def tuck(pos, fit):
    """Constrain the upper band to the inside of the crown, including the outline."""
    start = fit["tuck_y"]
    y = pos[:, 1]
    above = np.maximum(0, y - start)
    y -= above - 0.6 * np.tanh(above / 0.6)
    center = [0, fit["rim_z"]]
    radial = pos[:, ::2] - center
    reach = (radial @ PLANES).max(1)
    limit = fit["apothem"] - fit["clearance"] - 0.2 * np.maximum(y - HEAD_TOP, 0)
    blend = np.clip(1 + (y - start) / 0.05, 0, 1)
    shrink = blend * np.maximum(0, 1 - limit / np.maximum(reach, 1e-8))
    pos[:, ::2] = center + radial * (1 - shrink[:, None])
    return pos


def clear_stock_hair(pos, rim_z):
    """Clear the stock hair 15-18 ridges below the helmet, leaving tips alone."""
    center = [0, rim_z]
    radial = pos[:, ::2] - center
    reach = (radial @ PLANES).max(1)
    # Stock peaks at 4.014. Allow a margin for chords between vertices.
    blend = np.clip((pos[:, 1] + 0.65) / 0.75, 0, 1)
    # The temples follow the narrower side of the cap. A full rear offset
    # here detaches the side locks from the face in the front view.
    floor = 4.09 - 0.23 * np.clip((radial[:, 1] + 1.8) / 1.8, 0, 1)
    grow = blend * np.maximum(0, floor / np.maximum(reach, 1e-8) - 1)
    pos[:, ::2] = center + radial * (1 + grow[:, None])


def geometry(part, models, transform, outline):
    faces, normals, uv = parts.mesh(part, models)
    uv[:, 1] = 1 - uv[:, 1]  # undo the OBJ convention
    pos = part.positions.astype(float) * transform["scale"] + transform["translation"]
    stock_fit = part.id == "001"
    if not stock_fit:
        pos = reach_rim(pos, transform["rim_z"])
    rows = np.column_stack((pos, normals, uv))
    if stock_fit:
        # Keep a full-width cross section just below the lowest outline rim.
        for height in (0.10, 1.17):
            rows, faces = split_rim(rows, faces, height)
        clear_stock_hair(rows[:, :3], transform["rim_z"])
    rows, faces = split_rim(rows, faces, transform["tuck_y"])
    used, remap = np.unique(faces.ravel(), return_inverse=True)
    faces = remap.reshape(-1, 3)
    pos, normals, uv = np.split(rows[used], [3, 6], axis=1)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-8)

    def mesh(slot, points, shading, order):
        points = tuck(points, transform)
        if not stock_fit:
            points = outside_skin(points)
        return MeshData(slot, points, shading, [(255,) * 4], uv,
                        [(i, i, 0, i) for i in order.ravel().tolist()])

    # EDIT cross products point out. GX faces are clockwise. Expand radially
    # rather than along split normals so coincident UV seams stay together.
    meshes = [mesh(0, pos.copy(), normals, faces[:, ::-1])]
    if outline:
        direction = pos - [0, transform["tuck_y"], transform["rim_z"]]
        direction /= np.maximum(np.linalg.norm(direction, axis=1, keepdims=True), 1e-8)
        hull = pos + transform["outline"] * direction
        meshes.append(mesh(1, hull, -normals, faces))
    return meshes


def write_model(name, meshes, pixels, colours, texmap, materials):
    """Make a one-node scene, then use the stadium writer for GX lists and arrays."""
    w = PackWriter(bytes(0x28))
    label = name.encode("ascii") + b"\0"
    node_name = w.append(label, 4)
    world = w.append(b"_Wmodel_" + label, 4)
    h, width = pixels.shape
    image = w.append(packwii.tile(pixels, 9).tobytes())
    pal = w.append(np.asarray(colours, dtype=">u2").tobytes())
    tex = w.append(struct.pack(">HHI5I8x", h, width, 0x82000000, P | image, *([0x82000000]*4)))
    desc = w.append(struct.pack(">III16x", 256 << 16, 0x81006000, P | pal), 4)
    textab = w.append(struct.pack(">I12x", P | tex), 8)
    paltab = w.append(struct.pack(">I12x", P | desc), 8)
    tm = bytearray(texmap)
    struct.pack_into(">HH", tm, 12, width - 1, h - 1)
    maps = w.append(tm, 4)
    mats = w.append(b"".join(materials), 4)
    # Single rigid matrix list for PNMTXIDX 0, as in pM_U_head_cap.
    matrix = w.append(bytes([1, 0, 0, 0]), 4)
    table = w.append(struct.pack(">I", P | matrix), 4)
    node = w.append(struct.pack(">8xI", P | node_name), 4)
    scene = w.append(struct.pack(">9I", 1, P | node, 1, P | table, 1, P | maps,
                                 len(materials), P | mats, 0x37), 4)
    root = w.append(struct.pack(">4I48xI", 9, P | scene, P | textab, P | paltab, P | world))
    struct.pack_into(">4s3I8xI", w.d, 0, b"PJ7M", 0x28, P | node_name, P | root, 1)
    w.set_meshes(pj7m.parse_model(w.d, 0), meshes)
    w.append(b"")
    return bytes(w.d)


def verify(data, meshes):
    model = pj7m.parse_model(data, 0)
    counts = [sum(pj7m.raw_triangle_count(m) for m in model.meshes if m.material == i)
              for i in range(len(meshes))]
    if (counts != [len(m.corners) // 3 for m in meshes] or
            sum(counts) != model.header["triangles"] or
            sum(m.counts["pos"] for m in model.meshes) != model.header["positions"]):
        raise ValueError("PJ7M count mismatch")
    box = bounds(np.concatenate([pj7m.array(data, m, "pos") for m in model.meshes]))
    if not np.allclose(box, bounds(np.concatenate([m.positions for m in meshes])), atol=1e-6, rtol=0):
        raise ValueError("PJ7M bounds mismatch")
    return model, box


def build(models, maps, transform, style, met, lod, colour=7, colour2=None):
    prefix = "EDIT_model_" + ("" if lod == "up" else "s_")
    stem = f"{prefix}hair_0_{style:03d}"
    if met and stem + "_met.geo" in models:
        stem += "_met"
    elif met:
        print(f"{style:03d} has no _met variant, using regular hair", file=sys.stderr)
    part = models[stem + ".geo"]
    image, _ = parts.colour(part, maps)
    if style == 1 and lod == "long":
        transform = dict(transform, tuck_y=1.27)
    # The open side locks of 001 expose the inside of a reversed black hull.
    meshes = geometry(part, models, transform, lod != "long" and style != 1)
    _, cap = head("up", False)
    mats = [cap.materials[i].raw for i in (0, 4)][:len(meshes)]
    name = f"pM_{lod[0].upper()}_hair_{style:03d}" + ("_met" if met else "")
    stock = (PACKS / "PWM_mdl_main_Parts.pack").read_bytes()
    primary = hair_tint(stock, colour)
    secondary = primary if colour2 is None else hair_tint(stock, colour2)
    pixels, colours = bake_colour(image, primary, secondary)
    data = write_model(name, meshes, pixels, colours, cap.texmaps[0].raw, mats)
    model, box = verify(data, meshes)
    print(f"{part.name} -> {name}, {len(model.meshes)} meshes, {model.header}, bbox {box.round(4).tolist()}")
    return data, model


def raster(canvas, depth, xyz, brightness, uv, texture):
    """Orthographic, clockwise in screen space. Greater depth is nearer."""
    (x, y, _), (bx, by, _), (cx, cy, _) = xyz
    det = (bx-x)*(cy-y) - (cx-x)*(by-y)
    if det <= 1e-8:
        return
    left, top = np.ceil(xyz[:, :2].min(0)).astype(int)
    right, bottom = np.floor(xyz[:, :2].max(0)).astype(int)
    if left > right or top > bottom:
        return
    dy, dx = np.ogrid[top:bottom+1, left:right+1]
    b = ((dx-x)*(cy-y) - (dy-y)*(cx-x)) / det
    c = ((dy-y)*(bx-x) - (dx-x)*(by-y)) / det
    a = 1 - b - c
    z = a*xyz[0, 2] + b*xyz[1, 2] + c*xyz[2, 2]
    area = np.s_[top:bottom+1, left:right+1]
    keep = (a >= -1e-7) & (b >= -1e-7) & (c >= -1e-7) & (z > depth[area])
    if not keep.any():
        return
    weights = np.column_stack((a[keep], b[keep], c[keep]))
    light = (weights @ brightness)[:, None]
    if texture is not None:
        size = np.array(texture.shape[1::-1])
        u, v = np.clip((weights @ uv * size).astype(int), 0, size-1).T
        samples = texture[v, u]
        # GX_GREATER 0 on the head. Rejected samples must leave depth intact.
        visible = samples[:, 3] > 0
        light = light[visible] * samples[visible, :3]
        keep[keep] = visible
    depth[area][keep] = z[keep]
    canvas[area][keep] = light.clip(0, 255)


def preview(hair, lod, met, stock_hair=None):
    stock = head(lod, met)
    face = (PACKS / "PWM_mdl_face_common01a_common01a.pack").read_bytes()
    face_map = packwii.decode(face[pj7m.ptr(face, 0x28):], 64, 32, 9, face_palette())
    sources = [stock]
    if stock_hair is not None:
        data = (PACKS / "PWM_mdl_main_Parts.pack").read_bytes()
        name = f"pM_hair{stock_hair:02d}"
        for offset in pj7m.find_models(data):
            if pj7m.cstr(data, pj7m.ptr(data, offset + 8)) == name:
                sources.append((data, pj7m.parse_model(data, offset)))
                break
        else:
            raise ValueError(f"missing {name}")
    sources.append(hair)
    layers = []
    for data, model in sources:
        for mesh in model.meshes:
            mat = model.materials[mesh.material]
            pos, normal, uv = [np.array(pj7m.array(data, mesh, k)) for k in ("pos", "nrm", "tex")]
            tri = np.array(pj7m.triangles(mesh))
            tex = None
            if mat.colors[1][:3] == (0, 0, 0):
                shade = 18
            elif model is hair[1]:
                tex = textures.rgba(data, model.textures[0])
                shade = 1
            elif model is not stock[1]:
                tex = hair_texture(data, 8)
                shade = 1
            elif pos[:, 1].min() < 0:
                tex = face_map
                shade = 1
            else:
                shade = 168
            layers.append((pos, normal, uv, tri, tex, shade))

    low, high = bounds(np.concatenate([layer[0] for layer in layers]))
    width, height = 896, 704
    scale = min((width-64)/max((high-low)[[0, 2]]), (height-64)/(high[1]-low[1]))
    sheet = Image.new("RGB", (3*width//2, height//2 + 28), (246,)*3)
    draw = ImageDraw.Draw(sheet)
    for i, (label, right, front) in enumerate((
            ("Front", [1, 0, 0], [0, 0, 1]), ("Side", [0, 0, -1], [1, 0, 0]),
            ("Back", [-1, 0, 0], [0, 0, -1]))):
        view = np.array([right, [0, -1, 0], front]).T
        canvas = np.full((height, width, 3), 246, np.uint8)
        depth = np.full(canvas.shape[:2], -np.inf)
        for pos, normal, uv, tri, tex, shade in layers:
            screen = (pos - (low+high)/2) @ view * scale + [width/2, height/2, 0]
            sun = normal @ view @ [-0.32, -0.6, 0.73]
            light = shade * (0.66 + 0.34 * sun.clip(0, 1))
            for t in tri:
                raster(canvas, depth, screen[t[:, 1]], light[t[:, 2]], uv[t[:, 4]], tex)
        sheet.paste(Image.fromarray(canvas).resize((width//2, height//2), Image.Resampling.LANCZOS),
                    (i*width//2, 0))
        draw.text(((2*i+1)*width//4, height//2+8), label, fill=(48,)*3, anchor="mm", font_size=15)
    return sheet


def output(path, extension):
    if path.suffix.lower() != extension or path.is_symlink() or (path.exists() and path.stat().st_nlink > 1):
        raise ValueError(f"expected a regular {extension} output under {parts.OUT}")
    return parts.output_dir(path.parent) / path.name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(required=True, dest="command")
    cmds.add_parser("fit")
    for command in ("build", "preview"):
        cmd = cmds.add_parser(command)
        cmd.add_argument("style", type=int)
        cmd.add_argument("--met", action="store_true", help="helmet variant if available")
        cmd.add_argument("--lod", choices=LODS, default="up")
        cmd.add_argument("--colour", type=int, default=7, help="Parts hair tint 0..13 (default 7)")
        cmd.add_argument("--colour2", type=int, help="secondary tint, defaults to the primary")
        if command == "preview":
            cmd.add_argument("--stock-hair", type=int, help="also draw a dark 2008 hair model, e.g. 15")
        cmd.add_argument("out", type=Path)
    args = parser.parse_args()
    try:
        models, tex = parts.read((parts.OUT.parent / "chk/PM_D_EDIT.CHK").read_bytes())
        transform = fit(models)
        if args.command == "fit":
            report = json.dumps(transform, indent=2) + "\n"
            print("Scale by face X span, align chin minima and Z midpoints, preserve X symmetry.")
            print("Up cap meshes 0 and 2 give the face and rim. Style 001 uses a single layer and a lower tuck for Long.")
            print(report)
            output(parts.OUT / "fit.json", ".json").write_text(report, encoding="ascii")
            return
        hair = build(models, parts.colour_maps(tex), transform, args.style, args.met, args.lod,
                     args.colour, args.colour2)
        if args.command == "build":
            output(args.out, ".pj7m").write_bytes(hair[0])
        else:
            preview(hair, args.lod, args.met, args.stock_hair).save(output(args.out, ".png"))
    except (OSError, ValueError, KeyError, struct.error, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
