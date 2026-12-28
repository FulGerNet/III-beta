"""Check recovered vehicle rasters, radio integrity and packaged credit strings."""
import gzip
import json
import struct
import unittest
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

from beta_bundle import original, restore, digest
from import_beta_vehicles import chunks, textures
from integrate_recovered_assets import dictionary
from prepare_beta_assets import prepare_beta_radios, read_gxt

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / 'beta-assets'
BASE = ROOT.parent / 'gta3pcdata'


class RecoveredAssetsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (BASE / 'models/gta3.img').exists():
            raise unittest.SkipTest('Local original game data unavailable')
        cls.entries = {e['path']: e for e in json.loads((BUNDLE / 'manifest.json').read_text())['files']}

    def load(self, entry):
        payload = b''.join((BUNDLE / a).read_bytes() for a in entry.get('assets', [entry.get('asset')]))
        data = restore(original(BASE, entry['base']), json.loads(gzip.decompress(payload))['operations']) if 'base' in entry else payload
        self.assertEqual(digest(data), entry['sha256'])
        self.assertEqual(len(data), entry['size'])
        return data

    def test_texture_coverage_and_original_rasters_preserved(self):
        unresolved = {}
        report = json.loads((BUNDLE / 'vehicle-pack.json').read_text())
        updated={r['target'] for r in json.loads((BUNDLE/'next-beta-integration.json').read_text())['vehicles']['updated']}
        for row in report:
            if row['status'] != 'added':
                continue
            name = Path(row['target']).with_suffix('.txd').name
            entry = self.entries.get('archive-members/beta/' + name)
            data = self.load(entry) if entry else original(BASE, 'img:' + name)
            rasters = dictionary(data)
            if Path(row['target']).stem in updated:
                # Refreshed models intentionally replace the old mesh/UV/raster set.
                required=set(textures((BUNDLE/'files/archive-members/beta'/row['target']).read_bytes()))
                self.assertTrue(required<=rasters.keys(),name)
                continue
            old = dictionary(original(BASE, 'img:' + name))
            for key, raster in old.items():
                self.assertEqual(rasters[key], raster, (name, key))
            required = set(textures((BUNDLE / 'files/archive-members/beta' / row['target']).read_bytes()))
            missing = sorted(required - rasters.keys())
            resolved = {key for item in json.loads((BUNDLE / 'bcia-integration.json').read_text())['support_textures'] if item['model'] == row['target'] for key in item['textures']}
            self.assertEqual(missing, sorted(set(row.get('unresolved_texture_names', [])) - resolved), name)
            if missing:
                unresolved[name] = missing
            end = struct.unpack_from('<I', data, 4)[0] + 12
            count = next(struct.unpack_from('<H', data, a)[0] for k, a, z in chunks(data, 12, end) if k == 1)
            self.assertEqual(count, len(rasters), name)
            for key in row.get('recovered_textures', {}):
                raster = rasters[key]
                _, x, y = next(chunks(raster, 12, len(raster)))
                platform = struct.unpack_from('<I', raster, x)[0]
                self.assertEqual(platform, 8)
                width, height, depth, levels = struct.unpack_from('<HHBB', raster, x + 80)
                self.assertIn(depth, (8, 32))
                # The downloaded Esperanto dictionary also contains a valid
                # paletted D3D8 raster. Preserve its 256-entry RGBA palette.
                cursor = x + 88 + (1024 if depth == 8 else 0)
                for level in range(levels):
                    size = struct.unpack_from('<I', raster, cursor)[0]
                    pitch = max(4, width) if depth == 8 else width * 4
                    self.assertEqual(size, pitch * height, (name, key, level))
                    cursor += 4 + size
                    width, height = max(1, width // 2), max(1, height // 2)
                self.assertEqual(cursor, y)
        self.assertEqual(unresolved, {})

    def test_radios_survive_regeneration_with_exact_hashes_and_valid_pcm(self):
        with TemporaryDirectory() as temporary:
            output = Path(temporary)
            prepare_beta_radios(output)
            for row in json.loads((BUNDLE / 'beta-radios.json').read_text()):
                path = output / row['path']
                self.assertEqual(digest(path.read_bytes()), row['sha256'])
                with wave.open(str(path), 'rb') as audio:
                    self.assertEqual((audio.getnchannels(), audio.getsampwidth(), audio.getframerate()), (2, 2, 32000))
                    self.assertEqual(audio.getnframes(), row['frames'])

    def test_all_packaged_languages_include_new_author_credits(self):
        with TemporaryDirectory() as temporary:
            path = Path(temporary) / 'text.gxt'
            for relative, entry in self.entries.items():
                if relative.lower().endswith('.gxt'):
                    path.write_bytes(self.load(entry))
                    strings = read_gxt(path)
                    self.assertIn('Pedro Alvarez', strings[b'RB_C19\0\0'].decode('utf-16-le'), relative)
                    self.assertIn('Derrick Keno', strings[b'RB_C20\0\0'].decode('utf-16-le'), relative)


if __name__ == '__main__':
    unittest.main()
