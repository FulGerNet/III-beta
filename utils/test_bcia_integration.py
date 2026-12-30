"""Check selective replacement, complete texture coverage and package rollback."""
import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from beta_bundle import digest, original
from import_gta3d import archive, texture_names
from integrate_recovered_assets import dictionary
from prepare_beta_assets import collision_records, read_gxt
from prepare_feature_options import IDS, render_template

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'artifacts/re3beta-win64-selettore'
BASE = ROOT.parent / 'gta3pcdata'


class BCIAIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ROOT / 'beta-assets/next-beta-integration.json').read_text())['vehicles']
        cls.models = archive(PACKAGE / 'models/re3beta/beta')

    def test_existing_meshes_and_rasters_are_preserved(self):
        # Source archive padding is ignored by archive(); compare manifest hashes
        # for the complete original bytes, including their retained padding.
        entries = {e['path']: e for e in json.loads((ROOT / 'beta-assets/manifest.json').read_text())['files']}
        for name, checksum in self.report['protected'].items():
            if name == 'school.dff':
                # The final grille-only repair follows this import. Keep the
                # original protection chain and verify the resulting snapshot.
                from beta_bundle import digest
                before = ROOT / 'beta-assets/sources/last-release-fixes/school-before.dff'
                self.assertEqual(digest(before.read_bytes()), checksum)
                repair = json.loads((ROOT / 'beta-assets/last-release-fixes.json').read_text())
                self.assertEqual(entries['archive-members/beta/' + name]['sha256'], repair['school']['model_sha256'])
                continue
            self.assertEqual(entries['archive-members/beta/' + name]['sha256'], checksum, name)

    def test_new_models_have_complete_textures_and_existing_switch(self):
        routing = (ROOT / 'src/skel/win/BetaArchiveFeatures.inc').read_text()
        for row in self.report['updated']:
            name = row['target']
            required = texture_names(self.models[name + '.dff']) - {''}
            self.assertTrue(required <= dictionary(self.models[name + '.txd']).keys(), name)
            self.assertIn('"' + name + '.dff", BETA_', routing)
            self.assertIn('"' + name + '.txd", BETA_', routing)

    def test_disabled_package_restores_retail_physics_and_wheels(self):
        with TemporaryDirectory() as temporary:
            tmp = Path(temporary)
            for path in ('data/handling.cfg', 'data/default.ide', 'models/Coll/vehicles.col'):
                template = (PACKAGE / 'features/templates' / (path + '.bin')).read_bytes()
                off = render_template(template, lambda f: f != IDS['VehiclePack'])
                self.assertEqual(render_template(template, lambda f: True), (PACKAGE / path).read_bytes())
                self.assertEqual(render_template(template, lambda f: False), original(BASE, path))
                if path.endswith('.col'):
                    (tmp / 'off.col').write_bytes(off)
                    (tmp / 'retail.col').write_bytes(original(BASE, path))
                    a, b = collision_records(tmp / 'off.col'), collision_records(tmp / 'retail.col')
                    for name in [r['target'] for r in self.report['updated'] if r['target'] in ('stinger','banshee','mule')]:
                        self.assertEqual(a[name.encode()], b[name.encode()], name)
                else:
                    def rows(data):
                        return {re.split(rb'[,\s]+', line.strip())[0]: line for line in data.splitlines() if line.strip()}
                    a, b = rows(off), rows(original(BASE, path))
                    keys = [b'STINGER', b'BANSHEE', b'MULE'] if path.endswith('.cfg') else [b'95', b'104']
                    for key in keys:
                        self.assertEqual(a[key], b[key], (path, key))
            # The existing shared rows may contain earlier beta tweaks, but this
            # importer must not redirect either car to a different handling ID.
            ide = (PACKAGE / 'data/default.ide').read_text()
            for model, handling in [('sentinel', 'SENTINEL'), ('beamer', 'SENTINEL'), ('stallion', 'STALLION'), ('panto', 'STALLION')]:
                self.assertRegex(ide, r'(?m)^\d+,\s*' + model + r'\s*,[^\n]*\b' + handling + r'\b')

    def test_credits_are_present_once_in_every_language(self):
        for path in PACKAGE.rglob('*.gxt'):
            strings = read_gxt(path)
            for key, name in [(b'RB_MLC\0\0', 'rebeldavid2010'), (b'RB_BCIA\0', 'adv_enture1995')]:
                self.assertIn(name, strings[key].decode('utf-16le'), str(path))
                self.assertIn('BetaCarsInActionWIP', strings[key].decode('utf-16le'), str(path))
                self.assertEqual(sum(name in value.decode('utf-16le') for value in strings.values()), 1, str(path))
        credits = (ROOT / 'CREDITS.md').read_text(encoding='utf-8')
        for name in ('rebeldavid2010', 'adv_enture1995'):
            self.assertEqual(credits.count('**' + name + '**'), 1)


if __name__ == '__main__':
    unittest.main()
