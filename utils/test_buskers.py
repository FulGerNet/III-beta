"""Regression checks for NPC traversal and reconstructed performance anatomy."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from prepare_buskers import _read_npc, _rw_matrix, normalize_busker_model, prepare_buskers

ROOT = Path(__file__).resolve().parents[2]
PACKS = ROOT / 're3beta/beta-assets/sources'
NATIVE_TRAVERSAL = ['swaist', 'supperlegr', 'slowerlegr', 'sfootr', 'supperlegl',
                    'slowerlegl', 'sfootl', 'smid', 'storso', 'shead', 'supperarmr',
                    'slowerarmr', 'srhand', 'supperarml', 'slowerarml', 'slhand']


def read_poses(path):
    result = {}
    for line in path.read_text().splitlines():
        fields = line.split()
        if fields[0] == 'PERFORMER':
            performer = int(fields[1])
            result[performer] = (float(fields[3]), [])
        elif fields[0] == 'FRAME':
            result[performer][1].append(_rw_matrix(list(map(float, fields[4:]))))
    return result


def quaternion_roundtrip(matrix):
    """The same trace/largest-diagonal conversion used by CQuaternion::Set/Get."""
    trace = float(np.trace(matrix))
    if trace >= 0:
        s = np.sqrt(trace + 1)
        q = np.asarray((matrix[2, 1] - matrix[1, 2], matrix[0, 2] - matrix[2, 0],
                        matrix[1, 0] - matrix[0, 1], s * s)) * (0.5 / s)
    else:
        i = int(np.argmax(np.diag(matrix)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = np.sqrt(1 + matrix[i, i] - matrix[j, j] - matrix[k, k])
        q = np.zeros(4)
        q[i] = 0.5 * s
        q[j] = (matrix[i, j] + matrix[j, i]) * 0.5 / s
        q[k] = (matrix[i, k] + matrix[k, i]) * 0.5 / s
        q[3] = (matrix[k, j] - matrix[j, k]) * 0.5 / s
    x, y, z, w = q / np.linalg.norm(q)
    return np.asarray(((1 - 2 * (y*y + z*z), 2 * (x*y - z*w), 2 * (x*z + y*w)),
                       (2 * (x*y + z*w), 1 - 2 * (x*x + z*z), 2 * (y*z - x*w)),
                       (2 * (x*z - y*w), 2 * (y*z + x*w), 1 - 2 * (x*x + y*y))))


class BuskerAssets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (PACKS / 'musicians npcs').exists():
            raise unittest.SkipTest('Maintainer source packs unavailable')
        cls.temporary = TemporaryDirectory()
        cls.output = Path(cls.temporary.name)
        prepare_buskers(PACKS, cls.output)
        cls.poses = read_poses(cls.output / 'data/re3buskers_pose.dat')

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_native_locomotion_mapping_preserves_meshes_and_bind_pose(self):
        for number in range(1, 5):
            source = PACKS / 'musicians npcs' / f'busker{number}(pc).dff'
            normalized = normalize_busker_model(source.read_bytes())
            self.assertEqual(normalized, normalize_busker_model(normalized))
            target = self.output / f'busker{number}.dff'
            target.write_bytes(normalized)
            original, fixed = _read_npc(source), _read_npc(target)

            def visit(index):
                return [fixed[index]['name'].lower()] + sum(
                    (visit(i) for i in reversed(range(len(fixed))) if fixed[i]['parent'] == index), [])

            self.assertEqual(visit(0)[1:], NATIVE_TRAVERSAL)
            by_name = {f['name']: f for f in original}
            for frame in fixed:
                before = by_name[frame['name']]
                self.assertGreater(np.linalg.det(frame['local'][:3, :3]), 0)
                if 'geometry' in frame:
                    a = frame['geometry']['vertices'] @ frame['world'][:3, :3].T + frame['world'][:3, 3]
                    b = before['geometry']['vertices'] @ before['world'][:3, :3].T + before['world'][:3, 3]
                    np.testing.assert_allclose(a, b, atol=1e-6)
                    np.testing.assert_array_equal(frame['geometry']['uv'], before['geometry']['uv'])
                    self.assertEqual(frame['geometry']['triangles'], before['geometry']['triangles'])

    def test_rigid_bones_ground_contact_and_seated_leg_spread(self):
        for number, (height, matrices) in self.poses.items():
            source = (PACKS / 'musicians npcs' / f'busker{number}(pc).dff').read_bytes()
            frames = _read_npc(normalize_busker_model(source, reorder=False))
            world, vertices = [], []
            for index, (frame, matrix) in enumerate(zip(frames, matrices)):
                rotation = matrix[:3, :3]
                self.assertTrue(np.isfinite(matrix).all())
                np.testing.assert_allclose(rotation.T @ rotation, np.eye(3), atol=1e-6)
                self.assertAlmostEqual(np.linalg.det(rotation), 1, places=6)
                np.testing.assert_allclose(quaternion_roundtrip(rotation), rotation, atol=1e-7)
                if index > 1:
                    np.testing.assert_allclose(matrix[:3, 3], frame['local'][:3, 3], atol=1e-8)
                world.append(world[frame['parent']] @ matrix if frame['parent'] >= 0 else matrix)
                if 'geometry' in frame:
                    geometry = frame['geometry']['vertices']
                    vertices.extend(geometry @ world[-1][:3, :3].T + world[-1][:3, 3])
            self.assertAlmostEqual(float(np.asarray(vertices)[:, 2].min()) + height, 0, places=6)
            if number == 3:
                # The supplied seated reference has raised, bent knees and
                # shins dropping to the feet, not legs stretched along the floor.
                for upper, lower, foot, side in ((3, 5, 8, -1), (4, 7, 12, 1)):
                    hip, knee, ankle = [world[i][:3, 3] for i in (upper, lower, foot)]
                    self.assertGreater(side * (knee[0] - hip[0]), 0.10)
                    self.assertGreater(knee[1] - hip[1], 0.10)
                    self.assertGreater(knee[2] - hip[2], 0.20)
                    self.assertGreater(knee[2] - ankle[2], 0.25)
                    self.assertGreater(ankle[1], knee[1])
                    self.assertLess(ankle[1] - hip[1], 0.45)
                self.assertGreater(world[12][0, 3] - world[8][0, 3], 0.50)
                self.assertLess(world[12][0, 3] - world[8][0, 3], 0.85)


if __name__ == '__main__':
    unittest.main()
