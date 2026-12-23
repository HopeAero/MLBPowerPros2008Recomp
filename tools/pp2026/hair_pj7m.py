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
                tuck_y=1.32, clearance=0.03)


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


def bake_colours(image, tints, secondary=None):
    """C8 texels shared by every hair colour, and one RGB5A3 palette per tint.

    The hair shader multiplies the grey map by a mix of two edit colours, its alpha the weight of the first.
    Quantizing (grey, weight) instead of the tinted result keeps the same texels for all of them."""
    bsm = np.asarray(image)
    pairs = np.dstack((bsm[..., :3].mean(axis=2).round().astype(np.uint8), bsm[..., 3], np.zeros_like(bsm[..., 3])))
    indexed = Image.fromarray(pairs).quantize(256, dither=Image.Dither.NONE)
    entries = np.zeros((256, 3))
    used = np.array(indexed.getpalette(), np.uint8).reshape(-1, 3)
    entries[:len(used)] = used
    grey, weight = entries[:, :1] / 255, entries[:, 1:2] / 255
    palettes = []
    for tint in tints:
        rgb = grey * (weight * tint + (1 - weight) * (tint if secondary is None else secondary))
        rgba = np.full((256, 4), 255, np.uint8)
        rgba[:, :3] = np.clip(rgb, 0.02 * 255, 0.95 * 255).round()
        palettes.append(packwii.to_rgb5a3(rgba))
    return np.asarray(indexed), palettes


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


HEAD_TOP = 1.45  # top of the Up head-skin mesh (cap mesh 0 / helmet mesh 2)


def components(pos, faces):
    """Yield the original indices of each connected surface."""
    # Weld UV seams for connectivity only. Propagate the lowest vertex
    # index across each triangle until every component has a single label.
    points, index = np.unique(pos, axis=0, return_inverse=True)
    index = index.ravel()
    triangles = index[faces]
    labels = np.arange(len(points))
    while True:
        lowest = labels[triangles].min(axis=1)
        if np.all(labels[triangles] == lowest[:, None]):
            break
        np.minimum.at(labels, triangles, lowest[:, None])
        labels = labels[labels]
    for group in np.unique(labels[triangles]):
        yield np.flatnonzero(labels[index] == group)


def join_braid(pos, groups, fit):
    """Close the two source gaps of 047 with rigid translations only."""
    # In both EDIT levels only the three braid sections lie wholly below
    # the rim. Start at the nape and line up adjacent nearest vertices.
    braid = [g for g in groups if pos[g, 1].max() < fit["tuck_y"]]
    if len(braid) != 3:
        return
    braid.sort(key=lambda g: -pos[g, 2].mean())
    for root, tip in zip(braid, braid[1:]):
        delta = pos[root, None] - pos[tip]
        distance = np.linalg.norm(delta, axis=2)
        closest = delta[np.unravel_index(distance.argmin(), distance.shape)]
        # A single point of contact can still rasterize as a gap.
        axis = pos[root].mean(0) - pos[tip].mean(0)
        pos[tip] += closest + fit["clearance"] * axis / max(np.linalg.norm(axis), 1e-8)


def outer_locks(pos, groups, fit):
    """Keep distant, independently modelled ponytails out of the scalp tuck."""
    radius = fit["apothem"]
    radial = pos[:, ::2] - [0, fit["rim_z"]]
    reach = (radial @ PLANES).max(1)
    outer = np.zeros(len(pos), dtype=bool)
    for group in groups:
        # Short fringes can straddle the rim too. Require both an external
        # centre and a tip at least half a crown radius beyond the rim.
        if reach[group].max() > 1.5 * radius and (radial[group].mean(0) @ PLANES).max() > radius:
            outer[group] = True
    return outer


def is_volume(pos, faces, fit, outer):
    """An afro: most of the surface above the rim stands well clear of the crown (053: 71 %, the next one 12 %)."""
    tri = pos[faces]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    centre = tri.mean(axis=1)
    above = (centre[:, 1] > fit["tuck_y"]) & ~outer[faces].all(axis=1)
    reach = ((centre[:, ::2] - [0, fit["rim_z"]]) @ PLANES).max(axis=1)
    return bool(area[above & (reach > 1.25 * fit["apothem"])].sum() > 0.5 * area[above].sum())


def tuck(pos, fit, outer=None, volume=False):
    """Tuck scalp roots under the crown while preserving external locks."""
    start = fit["tuck_y"]
    y = pos[:, 1]
    above = np.maximum(0, y - start)
    near = 1.
    if volume:  # keep what stands clear of the crown, from 1.4 radii out
        reach = ((pos[:, ::2] - [0, fit["rim_z"]]) @ PLANES).max(axis=1)
        near = np.clip((1.4 - reach / fit["apothem"]) / 0.25, 0, 1)
        above *= near
    if outer is not None:
        above[outer] = 0
    y -= above - 0.6 * np.tanh(above / 0.6)
    center = [0, fit["rim_z"]]
    radial = pos[:, ::2] - center
    reach = (radial @ PLANES).max(1)
    limit = fit["apothem"] - fit["clearance"] - 0.2 * np.maximum(y - HEAD_TOP, 0)
    blend = np.clip(1 + (y - start) / 0.05, 0, 1) * near
    if outer is not None:
        # Anchor the near end at its original height. Fade the radial
        # adjustment to zero at the outer edge of the fitting band.
        blend[outer] *= np.clip(3 - 2 * reach[outer] / fit["apothem"], 0, 1)
    shrink = blend * np.maximum(0, 1 - limit / np.maximum(reach, 1e-8))
    pos[:, ::2] = center + radial * (1 - shrink[:, None])
    return pos


def geometry(part, models, transform):
    faces, normals, uv = parts.mesh(part, models)
    uv[:, 1] = 1 - uv[:, 1]  # undo the OBJ convention
    pos = part.positions.astype(float) * transform["scale"] + transform["translation"]
    groups = list(components(pos, faces))
    if part.id == "047":
        join_braid(pos, groups, transform)
    outer = outer_locks(pos, groups, transform)
    volume = is_volume(pos, faces, transform, outer)
    rows = np.column_stack((pos, normals, uv, outer))
    rows, faces = split_rim(rows, faces, transform["tuck_y"])
    used, remap = np.unique(faces.ravel(), return_inverse=True)
    faces = remap.reshape(-1, 3)
    pos, normals, uv, outer = np.split(rows[used], [3, 6, 8], axis=1)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-8)
    tuck(pos, transform, outer.ravel().astype(bool), volume)

    # GX fronts are clockwise. The EDIT locks are open surfaces, so an
    # inverted outline would expose solid black backs through the fringe.
    corners = [(i, i, 0, i) for i in faces[:, ::-1].ravel().tolist()]
    return [MeshData(0, pos, normals, [(255,) * 4], uv, corners)]


def write_model(name, meshes, pixels, colours, texmap, materials, palettes=()):
    """Make a one-node scene, then use the stadium writer for GX lists and arrays.

    `palettes` go after the model, 512 bytes each, with a 16-byte trailer at the very end of the file:
    "HCOL", count, offset of the first, 0. The runtime binds the one of the player's hair colour."""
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
    if len(palettes):
        first = w.append(np.asarray(palettes, dtype=">u2").tobytes())
        w.append(struct.pack(">4s3I", b"HCOL", len(palettes), first, 0), 16)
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
    # 14 styles have a mesh made for headgear. A 2008 player always wears a cap or a helmet, and the
    # bare-headed one leaves the nape bald (045, 068) or pokes through (046, 049).
    if stem + "_met.geo" in models:
        stem += "_met"
    part = models[stem + ".geo"]
    image, _ = parts.colour(part, maps)
    if style == 1 and lod == "long":
        transform = dict(transform, tuck_y=1.27)
    meshes = geometry(part, models, transform)
    _, cap = head("up", False)
    mats = [cap.materials[0].raw]
    name = f"pM_{lod[0].upper()}_hair_{style:03d}" + ("_met" if met else "")
    stock = (PACKS / "PWM_mdl_main_Parts.pack").read_bytes()
    tints = [hair_tint(stock, i) for i in range(14)]
    pixels, palettes = bake_colours(image, tints, None if colour2 is None else tints[colour2])
    data = write_model(name, meshes, pixels, palettes[colour], cap.texmaps[0].raw, mats, palettes)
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
        cmd.add_argument("--met", action="store_true", help="preview under the batting helmet")
        cmd.add_argument("--lod", choices=LODS, default="up")
        cmd.add_argument("--colour", type=int, default=7, help="Parts hair tint 0..13 (default 7)")
        cmd.add_argument("--colour2", type=int, help="secondary tint, defaults to the primary")
        if command == "preview":
            cmd.add_argument("--stock-hair", type=int, help="also draw a dark 2008 hair model, e.g. 15")
        cmd.add_argument("out", type=Path)
    cmd = cmds.add_parser("pack", help="folder for MLBPP_HEAD_EXTRA_DIR")
    cmd.add_argument("out", type=Path)
    cmd.add_argument("pairs", nargs="+", metavar="GAME=STYLE", help="2008 hairstyle 1..21 = 2026 style, e.g. 9=53")
    args = parser.parse_args()
    try:
        models, tex = parts.read((parts.OUT.parent / "chk/PM_D_EDIT.CHK").read_bytes())
        transform = fit(models)
        if args.command == "fit":
            report = json.dumps(transform, indent=2) + "\n"
            print("Scale by face X span, align chin minima and Z midpoints, preserve X symmetry.")
            print("Up cap meshes 0 and 2 give the face and rim. Long 001 uses a lower tuck.")
            print(report)
            output(parts.OUT / "fit.json", ".json").write_text(report, encoding="ascii")
            return
        if args.command == "pack":
            maps = parts.colour_maps(tex)
            for pair in args.pairs:
                game, style = map(int, pair.split("="))
                if not 1 <= game <= 21:
                    raise ValueError("the game's hairstyles are 1..21")
                data = build(models, maps, transform, style, False, "up")[0]
                output(args.out / f"{game:02d}.pj7m", ".pj7m").write_bytes(data)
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
