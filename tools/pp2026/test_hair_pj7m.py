"""Synthetic checks for the standalone hair writer. No CHK or packs needed."""
from pathlib import Path
import struct
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hair_pj7m as hair
from powerpros_stadium import pj7m, textures


class HairTests(unittest.TestCase):
    def test_round_trip(self):
        points = [(-2, 0, -1), (1, 0, -1), (1, 2, -1), (-2, 2, -1)]
        mesh = hair.MeshData(0, points, [(0, 0, 1)], [(255,) * 4],
                             [(0, 1), (1, 1), (1, 0), (0, 0)],
                             [(i, 0, 0, i) for i in (0, 2, 1, 0, 3, 2)])
        # Cross both C8 block boundaries. A linear write would scramble the rows.
        grey = np.arange(128, dtype=np.uint8).reshape(8, 16) * 2
        pixels = grey
        colours = 0x8000 | np.arange(256, dtype=np.uint16)
        material = struct.pack(">HH24x8H8x", 3, 0, 0, *([0xffff] * 7))
        data = hair.write_model("test", [mesh], pixels, colours, bytes(0x4c), [material])
        model = pj7m.parse_model(data, 0)
        self.assertEqual(model.header, {"textures": 1, "positions": 4, "triangles": 2})
        self.assertEqual(len(model.meshes), 1)
        actual = model.meshes[0]
        self.assertEqual(len(pj7m.triangles(actual)), 2)
        np.testing.assert_array_equal(hair.bounds(pj7m.array(data, actual, "pos")),
                                      [[-2, 0, -1], [1, 2, -1]])
        self.assertEqual(actual.draws, [(0x90, [(0, *c) for c in mesh.corners])])
        self.assertEqual(model.materials[0].raw, material)
        tex = model.textures[0]
        self.assertEqual((tex.width, tex.height, tex.fmt, tex.palette_size), (16, 8, 9, 256))
        for off in (tex.palette, tex.pixels, actual.dl, actual.dl_size, *actual.arrays.values()):
            self.assertEqual(off % 32, 0)
        np.testing.assert_array_equal(textures.rgba(data, tex), hair.packwii.from_rgb5a3(colours[pixels]))
        root = pj7m.ptr(data, 12)
        for offset in (8, 12):
            table = pj7m.ptr(data, root + offset)
            self.assertEqual(data[table+8:table+16], bytes(8))

    def test_alpha_mixes_tints_without_cutout(self):
        image = np.array([[[255, 255, 255, a] for a in (255, 128, 0)] +
                          [[128, 128, 128, 255], [0, 0, 0, 0]]], np.uint8)
        tints = [np.array([200, 40, 60]), np.array([20, 200, 90])]
        pixels, palettes = hair.bake_colours(image, tints, np.array([40, 80, 200]))
        self.assertEqual([len(p) for p in palettes], [256, 256])
        first, second = (hair.packwii.from_rgb5a3(p[pixels]) for p in palettes)
        np.testing.assert_array_equal(first[..., 3], 255)
        np.testing.assert_allclose(first[0, :, :3], [[200, 40, 60], [120, 60, 130],
                                                    [40, 80, 200], [100, 20, 30], [5, 5, 5]], atol=5)
        # The same texels under the other colour: only the first edit colour changes.
        np.testing.assert_allclose(second[0, :3, :3], [[20, 200, 90], [30, 140, 145], [40, 80, 200]], atol=5)

    def test_colour_trailer(self):
        mesh = hair.MeshData(0, [(0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 0, 1)], [(255,) * 4],
                             [(0, 0)], [(i, 0, 0, 0) for i in range(3)])
        material = struct.pack(">HH24x8H8x", 3, 0, 0, *([0xffff] * 7))
        palettes = [np.full(256, 0x8000 + i, np.uint16) for i in range(14)]
        data = hair.write_model("test", [mesh], np.zeros((8, 8), np.uint8), palettes[7], bytes(0x4c),
                                [material], palettes)
        tag, count, first, zero = struct.unpack(">4s3I", data[-16:])
        self.assertEqual((tag, count, first % 32, zero), (b"HCOL", 14, 0, 0))
        for i in range(14):
            self.assertEqual(struct.unpack_from(">H", data, first + i * 512)[0], 0x8000 + i)
        self.assertEqual(pj7m.parse_model(data, 0).header["triangles"], 1)

    def test_only_an_afro_keeps_its_volume(self):
        fit = dict(tuck_y=1.3, rim_z=0, apothem=3.8, clearance=0.03)
        def ring(radius):  # a band from under the rim up to y 3
            turn = np.arange(12) * np.pi / 6
            low, high = [np.column_stack((radius*np.cos(turn), np.full(12, y), radius*np.sin(turn))) for y in (1.4, 3.)]
            faces = [f for i in range(12) for j in [(i+1) % 12] for f in ((i, j, 12+i), (j, 12+j, 12+i))]
            return np.vstack((low, high)), np.array(faces)
        for radius, afro in ((3.9, False), (6., True)):
            with self.subTest(radius=radius):
                pos, faces = ring(radius)
                outer = np.zeros(24, bool)
                self.assertEqual(hair.is_volume(pos, faces, fit, outer), afro)
                kept = np.allclose(hair.tuck(pos.copy(), fit, outer, afro), pos)
                self.assertEqual(kept, afro)

    def test_preview_rejects_zero_alpha_before_depth_write(self):
        canvas = np.zeros((3, 3, 3), np.uint8)
        depth = np.full((3, 3), -np.inf)
        xyz = np.array([[0, 0, 5], [2, 0, 5], [0, 2, 5]])
        uv = np.array([[0., 0], [1., 0], [0., 0]])
        tex = np.array([[[255, 0, 0, 0], [0, 80, 120, 255]]], np.uint8)
        hair.raster(canvas, depth, xyz, np.ones(3), uv, tex)
        self.assertTrue(np.isneginf(depth[0, 0]))
        np.testing.assert_array_equal(canvas[0, 0], 0)
        self.assertEqual(depth[0, 1], 5)
        np.testing.assert_array_equal(canvas[0, 1], [0, 80, 120])

    def lock(self, points, style="047"):
        positions = np.array(points, dtype=float)
        attrs = np.array([[0., 0, 1, 0, 0, 0], [0, 0, 1, 0, 1, 0], [0, 0, 1, 0, 0, 1]])
        part = hair.parts.Model("lock", "hair", "0", style, "high", positions,
                                np.arange(3), [slice(0, 3)], hair.bounds(positions), attrs)
        fit = dict(scale=1, translation=[0, 0, 0], tuck_y=1.32, rim_z=0,
                   apothem=3.8, clearance=0.03)
        return hair.geometry(part, {}, fit)

    def test_open_lock_has_only_textured_front(self):
        meshes = self.lock([[0, -1, -4], [1, -1, -4], [0, 0, -4]], "021")
        self.assertEqual([m.material for m in meshes], [0])
        self.assertEqual([c[0] for c in meshes[0].corners], [2, 1, 0])
        np.testing.assert_array_equal(meshes[0].uvs, [[0, 0], [1, 0], [0, 1]])

    def test_below_rim_preserves_tail_and_side_locks(self):
        for style, points in [("047", [[0, 0.6, -8], [1, 0.2, -7], [0, -1, -6]]),
                              ("001", [[0, 0.5, -3], [1, 0.5, -3], [0, 1, -3]])]:
            with self.subTest(style=style):
                np.testing.assert_allclose(self.lock(points, style)[0].positions, points)

    def test_high_ponytail_does_not_fold_into_cap(self):
        points = [[0, 3, -3.9], [1, 4, -7], [0, -1, -6]]
        mesh = self.lock(points, "038")[0]
        np.testing.assert_allclose(mesh.positions[1:3], points[1:3])

    def test_braid_sections_touch_without_stretching(self):
        # Three isolated triangles stand in for independently modelled beads.
        bead = np.array([[0., -1, -3], [0, -1, -4], [0, -2, -3.5]])
        points = np.vstack([bead - [0, 0, z] for z in (0, 1.06, 2.12)])
        attrs = np.tile([1., 0, 0, 0, 0, 0], (9, 1))
        part = hair.parts.Model("braid", "hair", "0", "047", "high", points,
                                np.arange(9), [slice(i, i+3) for i in (6, 0, 3)],
                                hair.bounds(points), attrs)
        fit = dict(scale=1, translation=[0, 0, 0], tuck_y=1.32, rim_z=0,
                   apothem=3.8, clearance=0.03)
        sections = hair.geometry(part, {}, fit)[0].positions.reshape(3, 3, 3)
        np.testing.assert_allclose(sections[0], bead)
        for first, second in zip(sections, sections[1:]):
            self.assertGreater(second[:, 2].max(), first[:, 2].min())
            np.testing.assert_allclose(second - second[0], bead - bead[0])

    def test_bend(self):
        # Two triangles share a crossing edge. Its midpoint must be shared too.
        vertices = np.array([[4., 0, 0, 0], [4, 2, 0, 1], [4, 2, 1, 1], [4, 0, 1, 0]])
        result, faces = hair.split_rim(vertices, np.array([[0, 1, 2], [0, 2, 3]]), 1)
        self.assertEqual((len(result), len(faces)), (7, 6))
        np.testing.assert_array_equal(result[4:, 3], [0.5]*3)
        y = result[faces, 1]
        self.assertFalse(((y.min(1) < 1) & (y.max(1) > 1)).any())
        fit = dict(tuck_y=1, rim_z=0, apothem=3.8, clearance=0.04)
        points = hair.tuck(result[:, :3], fit)
        self.assertLessEqual((points[points[:, 1] >= 1, ::2] @ hair.PLANES).max(), 3.760001)
        self.assertEqual(points[0, 0], 4)

    def test_output_scope(self):
        with self.assertRaises(ValueError):
            hair.output(Path(__file__).with_suffix(".pj7m"), ".pj7m")


if __name__ == "__main__":
    unittest.main()
