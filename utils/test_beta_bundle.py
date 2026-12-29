import base64
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from beta_bundle import delta, digest, install_bundle, restore, store_payload


class BundleTests(unittest.TestCase):
    def test_split_payload_is_reassembled_and_corruption_blocks_install(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            bundle, base, output = root / 'bundle', root / 'base', root / 'output'
            bundle.mkdir()
            base.mkdir()
            data = bytes(range(256)) * 3
            with patch('beta_bundle.ASSET_PART_SIZE', 200):
                assets = store_payload(bundle, 'files/audio/test.wav', data)
            self.assertEqual(len(assets['assets']), 4)
            entry = dict(path='audio/test.wav', sha256=digest(data), size=len(data), **assets)
            (bundle / 'manifest.json').write_text(json.dumps(
                {'version': 2, 'files': [entry], 'archives': []}), encoding='utf-8')
            install_bundle(bundle, base, output)
            self.assertEqual((output / 'audio/test.wav').read_bytes(), data)
            (bundle / assets['assets'][1]).write_bytes(b'corrupt')
            with self.assertRaisesRegex(ValueError, 'Corrupt resource'):
                install_bundle(bundle, base, root / 'failed')
            self.assertFalse((root / 'failed').exists())

    def test_shifted_binary_ranges_and_literals(self):
        source = bytes(range(256)) * 20
        for target in (source, b'new' + source[13:] + b'end', b'', b'changed'):
            with self.subTest(size=len(target)):
                self.assertEqual(restore(source, delta(source, target)), target)

    def test_wrong_original_or_corrupt_payload_does_not_install(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            bundle, base, output = root / 'bundle', root / 'base', root / 'output'
            bundle.mkdir()
            base.mkdir()
            (base / 'test.dat').write_bytes(b'wrong original')
            target = b'expected original modded'
            entry = {'path': 'test.dat', 'asset': 'patch.gz', 'base': 'test.dat',
                     'base_sha256': digest(b'expected original'),
                     'sha256': digest(target), 'size': len(target)}
            (bundle / 'manifest.json').write_text(json.dumps(
                {'version': 1, 'files': [entry], 'archives': []}), encoding='utf-8')
            (bundle / 'patch.gz').write_bytes(gzip.compress(json.dumps(
                {'operations': [[0, len(b'expected original')], base64.b64encode(b' modded').decode('ascii')]}).encode()))
            with self.assertRaisesRegex(ValueError, 'Original data differs'):
                install_bundle(bundle, base, output)
            self.assertFalse(output.exists())
            (base / 'test.dat').write_bytes(b'expected original')
            (bundle / 'patch.gz').write_bytes(gzip.compress(json.dumps(
                {'operations': [base64.b64encode(b'corrupt').decode('ascii')]}).encode()))
            with self.assertRaisesRegex(ValueError, 'Corrupt resource'):
                install_bundle(bundle, base, output)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
