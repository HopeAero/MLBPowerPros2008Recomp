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
        pixels, colours = hair.bake_colour(image, [200, 40, 60], [40, 80, 200])
        rgba = hair.packwii.from_rgb5a3(colours[pixels])
        np.testing.assert_array_equal(rgba[..., 3], 255)
        np.testing.assert_allclose(rgba[0, :, :3], [[200, 40, 60], [120, 60, 130],
                                                   [40, 80, 200], [100, 20, 30], [5, 5, 5]], atol=5)
        self.assertEqual(len(colours), 256)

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

    def test_stock_clearance(self):
        points = np.array([[0., -1, -3], [0, 0.1, -3], [2, 1.17, -3], [0, 1, -5]])
        before = points.copy()
        hair.clear_stock_hair(points, 0.05)
        np.testing.assert_array_equal(points[[0, 3]], before[[0, 3]])
        np.testing.assert_array_equal(points[:, 1], before[:, 1])
        reach = ((points[1:3, ::2] - [0, 0.05]) @ hair.PLANES).max(1)
        np.testing.assert_allclose(reach, 4.09)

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
