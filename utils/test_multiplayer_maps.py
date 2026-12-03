"""Offline validation of map packaging; never launches the game."""
import json
from pathlib import Path
import struct
import unittest

from beta_bundle import digest
from import_multiplayer_maps import section_rows

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / 'beta-assets'

class MultiplayerMaps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((BUNDLE / 'manifest.json').read_text())
        cls.report = json.loads((BUNDLE / 'multiplayer-maps.json').read_text())
        cls.entries = {e['path']: e for e in cls.manifest['files']}
        cls.archive = next(a for a in cls.manifest['archives'] if a['path'].startswith('models/mpbeta/'))
        cls.members = {m['name']: m['path'] for m in cls.archive['members']}

    def data(self, name):
        entry = self.entries[name]
        data = (BUNDLE / entry['asset']).read_bytes()
        self.assertEqual(len(data), entry['size'], name)
        self.assertEqual(digest(data), entry['sha256'], name)
        return data

    def test_map_payload_integrity_and_scope(self):
        for name in self.report['files']:
            self.data(name)
            self.assertTrue(name.startswith(('data/mpbeta/', 'archive-members/mpbeta/')), name)
        self.assertEqual(len(self.members), self.report['archive_members'])
        for name, path in self.members.items():
            self.assertLessEqual(len(name.encode('ascii')), 23)
            self.assertTrue(name.endswith(('.dff', '.txd')))
            data = self.data(path)
            kind, length, _ = struct.unpack_from('<III', data)
            self.assertIn(kind, (0x10, 0x16), name)
            self.assertLessEqual(length + 12, len(data), name)

    def test_five_maps_have_complete_model_dependencies(self):
        definitions = {}
        for path in (BUNDLE / 'files/data/mpbeta').rglob('*.ide'):
            for row in section_rows(path, {'objs', 'tobj'}):
                ident = int(row[0])
                self.assertNotIn(ident, definitions)
                definitions[ident] = row
        for n in range(1, 6):
            path = BUNDLE / f'files/data/mpbeta/multi{n}/multi{n}.ipl'
            instances = list(section_rows(path, {'inst'}))
            self.assertGreater(len(instances), 50)
            for row in instances:
                definition = definitions[int(row[0])]
                self.assertEqual(row[1].lower(), definition[1].lower())
                if definition[1].lower().startswith('plane') and definition[2] == 'CHANGEME':
                    self.assertLess(float(definition[4]), 2)
                    continue
                self.assertIn(definition[1].lower() + '.dff', self.members)
                if definition[2].lower() != 'generic':
                    self.assertIn(definition[2].lower() + '.txd', self.members)

    def test_dat_paths_are_packaged_and_only_selected_ipl_loaded(self):
        for n in range(1, 6):
            dat = self.data(f'data/mpbeta/multi{n}.dat').decode('ascii')
            self.assertIn(f'IPL DATA\\MPBETA\\MULTI{n}\\MULTI{n}.IPL', dat)
            self.assertEqual(dat.count('.IPL'), 1)
            for line in dat.splitlines():
                if not line or line.startswith('#'):
                    continue
                path = line.split()[-1].replace('\\', '/').lower()
                if path == 'data/map.zon':  # Original GTA III zone partition.
                    continue
                self.assertIn(path, self.entries)

    def test_collision_chunks_remain_aligned_after_name_repair(self):
        found = set()
        for path in (BUNDLE / 'files/data/mpbeta').rglob('*.col'):
            data = path.read_bytes()
            offset = 0
            while offset < len(data):
                magic, size = struct.unpack_from('<4sI', data, offset)
                self.assertEqual(magic, b'COLL', str(path))
                name = data[offset + 8:offset + 30].split(b'\0')[0]
                found.add(name)
                offset += size + 8
            self.assertEqual(offset, len(data))
        self.assertIn(b'mpceilfloor1', found)
        self.assertIn(b'mpceilfloor2', found)
        self.assertIn(b'Plane01', found)

if __name__ == '__main__':
    unittest.main()
