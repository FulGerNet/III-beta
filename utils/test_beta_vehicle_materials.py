import struct
import unittest

from fix_beta_vehicle_materials import normalize

BUILD = 0x0c02ffff  # RW 3.3, including geometry surface properties


def chunk(kind, payload):
    return struct.pack('<III', kind, len(payload), BUILD) + payload


def material(colour, texture=''):
    body = chunk(1, struct.pack('<I4BIIfff', 0, *colour, 0, bool(texture), 1.0, 1.0, 1.0))
    if texture:
        body += chunk(6, chunk(1, bytes(4)) + chunk(2, texture.encode() + b'\0') + chunk(2, b'\0'))
    return chunk(7, body)


class VehicleMaterialTests(unittest.TestCase):
    def test_window_tint_preserves_alpha_and_unrelated_opaque_materials(self):
        glass = material((255, 255, 255, 51), 'allcolor')
        paint = material((60, 255, 0, 255))
        light = material((255, 255, 255, 128), 'carlites64a')
        source = chunk(16, glass + paint + light)
        fixed, stats = normalize(source)
        colour_offset = 12 + 12 + 12 + 4
        self.assertEqual(fixed[colour_offset:colour_offset + 4], bytes((60, 68, 76, 51)))
        self.assertTrue(fixed.endswith(paint + light))
        self.assertEqual(stats['glass_materials'], 1)
        self.assertEqual(normalize(fixed)[0], fixed)

    def test_invisible_material_is_not_made_visible(self):
        source = chunk(16, material((255, 255, 255, 0), 'allcolor'))
        self.assertEqual(normalize(source)[0], source)

    def test_full_vehicle_profile_preserves_paint_markers_and_caps_body_reflections(self):
        source = chunk(16, material((60, 255, 0, 255)) + material((255, 255, 255, 255), 'allcolor'))
        fixed, stats = normalize(source, whole_body=True)
        first_struct = 12 + 12 + 12
        self.assertEqual(fixed[first_struct + 4:first_struct + 8], bytes((60, 255, 0, 255)))
        self.assertAlmostEqual(struct.unpack_from('<f', fixed, first_struct + 20)[0], 0.25)
        self.assertEqual(stats['reflection_materials'], 2)
        self.assertEqual(len(fixed), len(source))
        self.assertEqual(normalize(fixed, whole_body=True)[0], fixed)

    def test_cabbie_removes_only_additive_rgb_preserves_vertex_alpha_and_geometry_tail(self):
        colours = bytes((70, 70, 70, 21, 70, 70, 70, 255))
        tail = b'UVs-triangles-morph-targets-normals'
        header = struct.pack('<HBBIIIfff', 0x7c, 1, 0, 0, 2, 1, 1, 1, 1)
        source = chunk(16, chunk(15, chunk(1, header + colours + tail)))
        self.assertEqual(normalize(source)[0], source)  # other cars keep their lighting
        fixed, stats = normalize(source, whole_body=True)
        self.assertIn(bytes((0, 0, 0, 21, 0, 0, 0, 255)) + tail, fixed)
        self.assertEqual(len(fixed), len(source))
        self.assertEqual(stats['prelit_vertices'], 2)
        self.assertEqual(normalize(fixed, whole_body=True)[0], fixed)

    def test_authored_nonuniform_vertex_lighting_is_preserved(self):
        colours = bytes((70, 70, 70, 255, 50, 50, 50, 255))
        header = struct.pack('<HBBIIIfff', 0x7c, 1, 0, 0, 2, 1, 1, 1, 1)
        source = chunk(16, chunk(15, chunk(1, header + colours)))
        self.assertEqual(normalize(source, whole_body=True)[0], source)

    def test_matte_geometry_keeps_authored_material_colour_without_envmap(self):
        header = struct.pack('<HBBIIIfff', 0x34, 1, 0, 0, 0, 1, 1, 1, 1)
        source = chunk(16, chunk(15, chunk(1, header)))
        fixed, stats = normalize(source, whole_body=True)
        self.assertEqual(struct.unpack_from('<H', fixed, 36)[0], 0x74)
        self.assertEqual(fixed[38:], source[38:])
        self.assertEqual(stats['material_modulation_geometries'], 1)
        self.assertEqual(normalize(fixed, whole_body=True)[0], fixed)


if __name__ == '__main__':
    unittest.main()
