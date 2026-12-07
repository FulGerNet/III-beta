"""Validate the independently installed GTA 3D assets against engine inputs."""
import re
import struct
import unittest
from pathlib import Path
from import_gta3d import ROOT, archive, texture_names, textures, trim
from prepare_buskers import children
from prepare_feature_options import render_template, IDS
from beta_bundle import original, game_file

PACKAGE = ROOT / 'artifacts/re3beta-win64-selettore'
BASE = ROOT.parent / 'gta3pcdata'


class GTA3D(unittest.TestCase):
    def test_callahan_bridge_preserves_save_pool_order_and_donor_mesh(self):
        donor = (PACKAGE / 'data/gta3dmap/maps/industsw/industsw.ipl').read_text().lower()
        # The closed-map blocker stays allocated but is disabled at runtime.
        self.assertEqual(len(re.findall(r',\s*sorry\s*,', donor)), 1)
        self.assertEqual(len(re.findall(r',\s*nbcom_roadkb01\s*,', donor)), 2)
        self.assertEqual(self.map['nbcom_roadkb01.dff'],
                         (ROOT / 'beta-assets/files/archive-members/gta3dmap/nbcom_roadkb01.dff').read_bytes())

    def test_hidden_packages_use_classic_model_and_texture(self):
        self.assertNotIn('package1.dff', self.map)
        self.assertEqual(self.map['classicpkg.txd'], original(BASE, 'img:drugs.txd'))
        definitions = (PACKAGE / 'data/gta3dmap/maps/generic/dynamic.ide').read_text()
        self.assertRegex(definitions, r'1321,\s*package1,\s*classicpkg,')
        self.assertTrue(texture_names(original(BASE, 'img:package1.dff')) <= textures(self.map['classicpkg.txd']).keys())

    @classmethod
    def setUpClass(cls):
        cls.peds = archive(PACKAGE / 'models/re3beta/gta3dpeds')
        cls.map = archive(PACKAGE / 'models/re3beta/gta3dmap')

    def test_pedestrians_are_complete_and_do_not_replace_claude(self):
        models = [n for n in self.peds if n.endswith('.dff')]
        self.assertEqual(len(models), 78)
        self.assertNotIn('player.dff', self.peds)
        self.assertNotIn('player.txd', self.peds)
        self.assertFalse(set(self.map) & set(self.peds))
        for name in models:
            txd = textures(self.peds[name[:-4] + '.txd'])
            self.assertTrue(texture_names(self.peds[name]) <= txd.keys(), name)

    def test_pedestrian_frame_traversal_matches_native_animation(self):
        expected = ['swaist', 'supperlegr', 'slowerlegr', 'sfootr', 'supperlegl',
                    'slowerlegl', 'sfootl', 'smid', 'storso', 'shead', 'supperarmr',
                    'slowerarmr', 'srhand', 'supperarml', 'slowerarml', 'slhand']
        for name, data in self.peds.items():
            if not name.endswith('.dff'):
                continue
            clump = next(v for k, v in children(data) if k == 16)
            frames = list(children(next(v for k, v in children(clump) if k == 14)))
            raw = frames[0][1]
            names = [next(v for k, v in children(ext) if k == 0x253F2FE).split(b'\0')[0].decode().lower() for _, ext in frames[1:]]
            parents = [struct.unpack_from('<i', raw, 4+i*56+48)[0] for i in range(len(names))]
            def walk(i):
                return [names[i]] + sum((walk(j) for j in reversed(range(len(names))) if parents[j] == i), [])
            self.assertEqual(walk(0)[1:], expected, name)

    def test_ped_dictionary_switch_preserves_retail_and_other_mods(self):
        template = (PACKAGE / 'features/templates/data/default.ide.bin').read_bytes()
        off = render_template(template, lambda f: False)
        self.assertEqual(off, original(BASE, 'data/default.ide'))
        no_peds = render_template(template, lambda f: f != IDS['GTA3DPeds']).decode('latin1')
        on = render_template(template, lambda f: True).decode('latin1')
        self.assertRegex(no_peds, r'1,\s*cop,\s*cop,')
        self.assertIn('85, busker1', no_peds)
        self.assertRegex(on, r'7,\s*male01,\s*male01,')
        self.assertRegex(no_peds, r'7,\s*male01,\s*male01,')
        # Swapping dictionaries must preserve every ped ID and behavioral field.
        def rows(text):
            return {int(t[0]): [t[1], *t[3:]] for line in text.splitlines() if re.match(r'^\s*\d+\s*,', line)
                    for t in [[s.strip() for s in line.split(',')]] if len(t) == 7}
        self.assertEqual(rows(on), rows(no_peds))

    def test_map_paths_and_instances_resolve(self):
        dat = (PACKAGE / 'data/gta3dmap.dat').read_text()
        import struct
        retail_names={n.split(b'\0')[0].decode().lower() for _,_,n in struct.iter_unpack('<II24s',(BASE/'models/gta3.dir').read_bytes())}
        definitions = {}
        instances = []
        for line in dat.splitlines():
            if not line or line.startswith('#'):
                continue
            command, *args = line.split()
            ref=args[-1].replace('\\', '/')
            path=game_file(PACKAGE,ref)
            if not path.exists():path=game_file(BASE,ref)
            if command == 'CDIMAGE':
                self.assertEqual(args[-1], 'MODELS\\RE3BETA\\GTA3DMAP.IMG')
                continue
            self.assertTrue(path.is_file(), line)
            if command == 'IDE':
                section = None
                for row in path.read_text(encoding='latin1').splitlines():
                    row = row.partition('#')[0].strip()
                    if row in ('objs', 'tobj', 'path', '2dfx', 'end'):
                        section = row
                    elif section in ('objs', 'tobj') and re.match(r'^\d+\s*,', row):
                        parts = [s.strip().lower() for s in row.split(',')]
                        definitions[int(parts[0])] = parts[1]
                        self.assertTrue(parts[1]+'.dff' in self.map or parts[1]+'.dff' in retail_names)
                        self.assertTrue(parts[2]=='generic' or parts[2]+'.txd' in self.map or parts[2]+'.txd' in retail_names)
            if command == 'IPL' and path.suffix.lower() == '.ipl' and path.name.lower() != 'cull.ipl':
                section = None
                for row in path.read_text(encoding='latin1').splitlines():
                    row = row.partition('#')[0].strip()
                    if row in ('inst', 'zone', 'cull', 'pick', 'path', 'end'):
                        section = row
                    elif section == 'inst' and row:
                        parts = [s.strip() for s in row.split(',')]
                        if len(parts) == 12:
                            instances.append((int(parts[0]), parts[1].lower()))
        self.assertGreater(len(instances), 1000)
        for ident, name in instances:
            # The engine resolves IPL instances by ID. Two donor tree rows
            # retain historical display names that differ from their IDE names.
            self.assertIn(ident, definitions, (ident, name))
        self.assertNotIn('HIERFILE', dat)
        self.assertNotIn('DEFAULT.IDE', dat)

    def test_alpha_mesh_is_unchanged(self):
        alpha = archive(PACKAGE / 'models/re3beta/alpha')
        source = ROOT / 'beta-assets/sources/alphaclaude/player.DFF'
        self.assertEqual(alpha['player.dff'], trim(source.read_bytes()))
        self.assertEqual(set(textures(alpha['player.txd'])), {'player128_8bit', 'blackjacket', 'blucombats', 'face-test', 'pupil2'})
        pristine = textures((ROOT / 'beta-assets/sources/GTA3D-selected/alpha-original.txd').read_bytes())
        current = textures(alpha['player.txd'])
        for name in ('face-test', 'pupil2', 'player128_8bit'):
            self.assertEqual(current[name], pristine[name])


if __name__ == '__main__':
    unittest.main()
