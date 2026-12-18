"""List and export Switch PM_D_EDIT.CHK parts for inspection in Blender."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import struct
import sys

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "local/pp2026/out"


def u32(buf, offset):
    return struct.unpack_from("<I", buf, offset)[0]


def chunks(data):
    if data[:4] != b"CHK " or u32(data, 12) != len(data):
        raise ValueError("invalid CHK signature or file size")
    header, payload, count = struct.unpack_from("<3I", data, 16)
    if 28 + count * 4 > header or not header <= payload <= len(data):
        raise ValueError("invalid CHK table")
    end = payload - 16
    for i in range(count):
        size = u32(data, 28 + 4*i)
        step, used = struct.unpack_from("<II", data, header + 8)
        if not 1 < used <= step - 16 or header + step > end or payload + size > len(data):
            raise ValueError(f"invalid CHK entry {i}")
        # The descriptor length includes a trailing FF byte.
        start = header + 16
        yield data[start:start + used - 1], memoryview(data)[payload:payload + size]
        header += step
        payload += size
    if header != end or data[end:end+8] != b"CHUNKEND" or payload != len(data):
        raise ValueError("CHK table does not cover the file")


@dataclass
class Model:
    name: str
    kind: str
    head: str
    id: str
    lod: str
    positions: np.ndarray
    indices: np.ndarray
    strips: list
    bounds: np.ndarray
    attributes: np.ndarray | None


def model(h, data):
    size, start, layout = struct.unpack_from("<II4s", h, 4)
    name = h[48:48+h[47]].decode("ascii")
    m = re.fullmatch(r"EDIT_model_(s_)?([a-z_]+)_(\d)(?:_(\d+(?:_\d+)?))?(_met|_L|_R)?\.geo", name)
    if not m or size != len(h) or h[start:start+4] != b"GADR" or h[-16:-12] != b"EOGE":
        raise ValueError(f"invalid GEOX header: {name!r}")
    low, kind, head, number, variant = m.groups()
    stride = {b"PVUD": 32, b"P\0\0\0": 12}.get(layout)
    if not stride or bool(low) != (stride == 12):
        raise ValueError(f"unsupported layout for {name}")
    offset = u32(h, start + 28)
    nv = ni = 0
    strips = []
    first_lod = None
    p = start + 32
    while p < size - 16:
        tag, step, count = struct.unpack_from("<4sII", h, p)
        if step < 16 or p + step > size - 16:
            raise ValueError(f"invalid GEOX section in {name}")
        if tag.startswith(b"VTX"):
            nv += count
        elif tag == b"LODI":
            first_lod = struct.unpack_from("<II", h, p + 24)
        elif tag == b"STRP":
            begin, length = first_lod or (0, count)
            if begin + length > count:
                raise ValueError(f"invalid LOD range in {name}")
            strips.append(slice(ni + begin, ni + begin + length))
            ni += count
            first_lod = None
        elif not tag.startswith(b"MAT"):
            raise ValueError(f"unknown section {tag!r} in {name}")
        p += step
    if not nv or not ni or offset != nv * stride or offset + 2*ni != len(data):
        raise ValueError(f"vertex/index size mismatch in {name}")
    pos = np.ndarray((nv, 3), "<f4", data, 0, (stride, 4))
    idx = np.frombuffer(data, "<u2", ni, offset)
    bounds = np.sort(np.frombuffer(h, "<f4", 6, 20).reshape(2, 3), axis=0)
    if idx.max() >= nv or not np.allclose([pos.min(0), pos.max(0)], bounds, atol=1e-6, rtol=0):
        raise ValueError(f"invalid index or bounds in {name}")
    attrs = None
    if stride == 32:
        # Three half normals, one unused half, then UV.
        attrs = np.ndarray((nv, 6), "<f2", data, 12, (32, 2))
    return Model(name, kind + (variant or ""), head, number or "-", "low" if low else "high",
                 pos, idx, strips, bounds, attrs)


def triangles(part):
    faces = []
    for span in part.strips:
        strip = part.indices[span]
        tri = np.lib.stride_tricks.sliding_window_view(strip, 3).copy()
        tri[1::2] = tri[1::2, ::-1]  # Connector indices also advance parity.
        faces.append(tri)
    faces = np.concatenate(faces)
    a, b, c = part.positions[faces].transpose(1, 0, 2)
    area = np.cross(b - a, c - a)
    keep = np.any(area != 0, axis=1)
    if not keep.any():
        raise ValueError(f"no triangles in {part.name}")
    return faces[keep], area[keep]


def mesh(part, models):
    faces, area = triangles(part)
    source = part
    n = len(part.positions)
    if part.lod == "low":
        # P stores no shading data. Prefer a matching PVUD vertex sequence.
        high = part.name.replace("model_s_", "model_")
        source = models[high]
        if not np.array_equal(part.positions, source.positions[:n]):
            base = models[high.replace(f"_{part.head}_", "_0_", 1)]
            if np.array_equal(part.positions, base.positions) and np.array_equal(part.indices, base.indices):
                source = base
            elif n != len(source.positions) or not np.array_equal(part.indices, source.indices):
                raise ValueError(f"no corresponding PVUD vertices for {part.name}")
    attrs = source.attributes[:n].astype(np.float32)
    normals, uv = attrs[:, :3], attrs[:, 4:6]
    if not np.array_equal(part.positions, source.positions[:n]):
        # Same topology but deformed positions. Rebuild the normals on this mesh.
        normals = np.zeros_like(part.positions)
        np.add.at(normals, faces, area[:, None, :])
    # A few vertices only occur in degenerate connectors and have zero normals.
    normals[~normals.any(axis=1)] = (0, 1, 0)
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    uv[:, 1] = 1 - uv[:, 1]
    return faces, normals, uv


@dataclass
class Texture:
    name: str
    kind: str
    id: str
    width: int
    height: int
    fmt: int
    block_height: int
    data: memoryview


def texture(h, data):
    # The eight hexadecimal characters overwrite the start of the name.
    tail = h[24:48].split(b"\0")[0].decode("ascii")
    if "ex_" not in tail:
        raise ValueError("expected an EDIT texture name")
    name = "EDIT_tex_" + tail.split("ex_", 1)[1]
    m = re.fullmatch(r"EDIT_tex_([a-z_]+?)(?:_(c?\d+(?:_\d+)?|s))?[_.](bsm|dfs|nrm|spe|mtm)\.tsr", name)
    if not m or u32(h, 96) != len(data):
        raise ValueError(f"invalid texture {name!r}")
    w, height = struct.unpack_from("<II", h, 48)
    log_height = u32(h, 204)
    if not w or not height or log_height > 5:
        raise ValueError(f"invalid surface dimensions for {name}")
    return Texture(name, m[1], m[2] or "-", w, height, u32(h, 68), 1 << log_height, data)


def deswizzle(data, w, h, bh):
    """Mip zero, 16-byte BC blocks. A GOB is 4 blocks wide by 8 rows."""
    cols, rows = (w+3)//4, (h+3)//4
    across = (cols+3)//4
    down = (rows+8*bh-1)//(8*bh)
    # Storage axes: tile y, tile x, GOB y, x1, y2:y1, x0, y0, byte.
    blocks = np.frombuffer(data, "u1", down*across*bh*512)
    tiled = blocks.reshape(down, across, bh, 2, 4, 2, 2, 16)
    linear = tiled.transpose(0, 2, 4, 6, 1, 3, 5, 7).reshape(down*bh*8, across*4, 16)
    return linear[:rows, :cols].tobytes()


def decode_bc7(data, w, h):
    return Image.frombytes("RGBA", (w, h), data, "bcn", (7, "BC7"))


def colour_maps(textures):
    result = {}
    for name, tex in textures.items():
        if name.endswith(("bsm.tsr", "dfs.tsr")):
            # The lens_00 suffix uses a dot instead of the usual underscore.
            key = re.sub(r"[_.](bsm|dfs)\.tsr$", "", name.removeprefix("EDIT_tex_"))
            result[key] = tex
    return result


def colour(part, textures):
    kind = re.sub(r"_(met|L|R)$", "", part.kind)
    key = kind + "_" + part.id.split("_")[0]
    if kind in ("face", "eye_black"):
        key = "skin" if kind == "face" else kind
    if key not in textures:
        # The eye/brow expression and shared lens/frame selection are unknown.
        fallback = {"eye": "eye_000_0", "brow": "brow_000_0",
                    "glasses": "glasses_s", "lens": "lens_00"}.get(kind)
        if fallback not in textures:
            raise ValueError(f"no colour map for {part.name}")
        print(f"{part.name}: preview only, using {fallback}", file=sys.stderr)
        key = fallback
    tex = textures[key]
    if tex.fmt != 0x4B:
        raise ValueError(f"unsupported colour format {tex.fmt:#x}")
    raw = deswizzle(tex.data, tex.width, tex.height, tex.block_height)
    return decode_bc7(raw, tex.width, tex.height), tex.name


def read(data):
    models, textures = {}, {}
    for h, payload in chunks(data):
        if h.startswith(b"GEOX"):
            part = model(h, payload)
            models[part.name] = part
        elif h.startswith(b"NX  SUR "):
            tex = texture(h, payload)
            textures[tex.name] = tex
        else:
            raise ValueError("expected PM_D_EDIT.CHK descriptors")
    return models, textures


def output_dir(path):
    path = path.resolve()
    if OUT.resolve() != OUT or not path.is_relative_to(OUT):
        raise ValueError(f"export directory must be under {OUT}")
    path.mkdir(parents=True, exist_ok=True)
    return path


def export(part, models, textures, folder):
    faces, normals, uv = mesh(part, models)
    image, name = colour(part, textures)
    stem = part.name[:-4]
    obj, mtl, png = (folder / (stem + ext) for ext in (".obj", ".mtl", ".png"))
    for path in (obj, mtl, png):
        if path.is_symlink() or (path.exists() and path.stat().st_nlink > 1):
            raise ValueError(f"refusing to overwrite link {path}")
    image.save(png)
    mtl.write_text(f"# {name}\nnewmtl colour\nKd 1 1 1\nmap_Kd {png.name}\n", encoding="ascii")
    with obj.open("w", encoding="ascii") as out:
        out.write(f"mtllib {mtl.name}\no {stem}\n")
        np.savetxt(out, part.positions, fmt="v %.9g %.9g %.9g")
        np.savetxt(out, uv, fmt="vt %.9g %.9g")
        np.savetxt(out, normals, fmt="vn %.9g %.9g %.9g")
        out.write("usemtl colour\n")
        for a, b, c in (faces + 1).tolist():
            out.write(f"f {a}/{a}/{a} {b}/{b}/{b} {c}/{c}/{c}\n")
    print(f"{stem}: {len(part.positions)} vertices, {len(faces)} triangles, {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list").add_argument("file", type=Path)
    cmd = commands.add_parser("export")
    cmd.add_argument("file", type=Path)
    cmd.add_argument("out", type=Path)
    cmd.add_argument("--kind")
    cmd.add_argument("--head", choices=list("01234"))
    cmd.add_argument("--lod", choices=("high", "low"))
    cmd.add_argument("--limit", type=int)
    args = parser.parse_args()
    try:
        models, textures = read(args.file.read_bytes())
        if args.command == "list":
            for p in models.values():
                print(f"{p.name} kind={p.kind} head={p.head} id={p.id} lod={p.lod} "
                      f"vertices={len(p.positions)} indices={len(p.indices)}")
            for t in textures.values():
                fmt = " BC7" if t.fmt == 0x4B else ""
                print(f"{t.name} kind={t.kind} head=- id={t.id} {t.width}x{t.height} format={t.fmt:#x}{fmt}")
            return
        selected = [p for p in models.values() if (args.kind is None or p.kind == args.kind)
                    and (args.head is None or p.head == args.head) and (args.lod is None or p.lod == args.lod)]
        if not selected or (args.limit is not None and args.limit < 1):
            parser.error("no models selected or non-positive limit")
        folder = output_dir(args.out)
        maps = colour_maps(textures)
        for part in selected[:args.limit]:
            export(part, models, maps, folder)
    except (OSError, ValueError, struct.error, KeyError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
