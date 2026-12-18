"""Synthetic checks for the PM_D_EDIT converter. Run with python -I."""
from pathlib import Path
import struct
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pp2026_parts as parts


def fake_model(low):
    name = b"EDIT_model_" + (b"s_" if low else b"") + b"hair_0_001.geo"
    points = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1)]
    indices = (0, 1, 2, 3, 3, 1, 1, 4, 3, 5)
    payload = bytearray()
    for x, y in points:
        payload += struct.pack("<3f", x, y, 0)
        if not low:
            payload += struct.pack("<10e", 0, 0, 1, 0, x/2, y, 1, 0, 0, 0)
    h = bytearray(0xB0)
    struct.pack_into("<4sII4s", h, 0, b"GEOX", len(h), 0x50, b"P" if low else b"PVUD")
    struct.pack_into("<6f", h, 20, 2, 0, 0, 0, 1, 0)
    h[47] = len(name)
    h[48:48+len(name)] = name
    struct.pack_into("<4sI20xI", h, 0x50, b"GADR", 32, len(payload))
    for off, tag, count in [(0x70, b"MAT0", 0), (0x80, b"VTX0", len(points)),
                            (0x90, b"STRP", len(indices)), (0xA0, b"EOGE", 0)]:
        struct.pack_into("<4sII", h, off, tag, 16, count)
    payload += struct.pack("<10H", *indices)
    return bytes(h), bytes(payload)


def fake_chk(records):
    headers = bytearray()
    data = bytearray()
    for i, (header, payload) in enumerate(records):
        headers += struct.pack("<8sII", f"{i:08}".encode(), len(header)+32, len(header)+1)
        headers += header + b"\xff" + bytes(15)
        data += payload
    headers += b"CHUNKEND" + bytes(8)
    start = 0x30 + len(headers)
    table = bytearray(0x30)
    struct.pack_into("<4s8xIIII", table, 0, b"CHK ", start+len(data), 0x30, start, len(records))
    for i, (_, payload) in enumerate(records):
        struct.pack_into("<I", table, 28+4*i, len(payload))
    return bytes(table + headers + data)


class PartsTest(unittest.TestCase):
    def test_block_linear(self):
        # Independent byte addressing, including a partial last GOB.
        w, h = 44, 132
        linear = np.random.default_rng(7).bytes(w*h)
        for bh in (1, 2, 4):
            tiled = bytearray(3 * ((33+8*bh-1)//(8*bh)) * bh * 512)
            for i, value in enumerate(linear):
                y, x = divmod(i, 11*16)
                gob = (y//(8*bh)*3 + x//64)*bh + y//8 % bh
                offset = x//32%2*256 + y//2%4*64 + x//16%2*32 + y%2*16 + x%16
                tiled[gob*512 + offset] = value
            self.assertEqual(parts.deswizzle(tiled, w, h, bh), linear)

    def test_bc7(self):
        # Mode 6, both endpoints opaque magenta, p-bits 1, all indices zero.
        bits = 1 << 6
        for i, channel in enumerate((127, 127, 0, 0, 127, 127, 127, 127)):
            bits |= channel << (7 + 7*i)
        block = (bits | (3 << 63)).to_bytes(16, "little")
        image = parts.decode_bc7(block, 4, 4)
        self.assertEqual(image.tobytes(), bytes((255, 1, 255, 255))*16)

    def test_texture_lookup(self):
        h = bytearray(512)
        h[:8] = b"NX  SUR "
        struct.pack_into("<32s", h, 16, b"12345678IT_tex_hair_001_bsm.tsr")
        struct.pack_into("<II", h, 48, 32, 32)
        struct.pack_into("<I", h, 68, 0x4B)
        struct.pack_into("<I", h, 96, 1024)
        block = (1 << 6).to_bytes(16, "little")
        chk = fake_chk([(bytes(h), block*64), fake_model(False)])
        models, textures = parts.read(chk)
        image, name = parts.colour(next(iter(models.values())), parts.colour_maps(textures))
        self.assertEqual(name, "EDIT_tex_hair_001_bsm.tsr")
        self.assertEqual(image.size, (32, 32))
        self.assertEqual(image.tobytes(), bytes(32*32*4))

    def test_geometry(self):
        models, _ = parts.read(fake_chk([fake_model(True), fake_model(False)]))
        for part in models.values():
            faces, normals, uv = parts.mesh(part, models)
            np.testing.assert_array_equal(faces, [[0, 1, 2], [3, 2, 1], [1, 4, 3], [5, 3, 4]])
            np.testing.assert_array_equal(normals, [[0, 0, 1]]*6)
            np.testing.assert_array_equal(uv[[0, 3, 5]], [[0, 1], [.5, 0], [1, 0]])

    def test_invalid_index(self):
        h, payload = fake_model(False)
        with self.assertRaisesRegex(ValueError, "index"):
            parts.model(h, payload[:-2] + struct.pack("<H", 6))

    def test_output_boundary(self):
        with self.assertRaises(ValueError):
            parts.output_dir(parts.OUT / "..")


if __name__ == "__main__":
    unittest.main()
