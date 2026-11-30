import base64
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from beta_bundle import delta, digest, install_bundle, restore


class BundleTests(unittest.TestCase):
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
            target = b'modded'
            entry = {'path': 'test.dat', 'asset': 'patch.gz', 'base': 'test.dat',
                     'base_sha256': digest(b'expected original'),
                     'sha256': digest(target), 'size': len(target)}
            (bundle / 'manifest.json').write_text(json.dumps(
                {'version': 1, 'files': [entry], 'archives': []}), encoding='utf-8')
            (bundle / 'patch.gz').write_bytes(gzip.compress(json.dumps(
                {'operations': [base64.b64encode(target).decode('ascii')]}).encode()))
            with self.assertRaisesRegex(ValueError, 'Dati originali diversi'):
                install_bundle(bundle, base, output)
            self.assertFalse(output.exists())
            (base / 'test.dat').write_bytes(b'expected original')
            (bundle / 'patch.gz').write_bytes(gzip.compress(json.dumps(
                {'operations': [base64.b64encode(b'corrupt').decode('ascii')]}).encode()))
            with self.assertRaisesRegex(ValueError, 'Risorsa corrotta'):
                install_bundle(bundle, base, output)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
