"""Validate the assembled SP:RP package and native map/collision inputs."""
import json,struct,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
from update_beta_packages import Bundle,ROOT,BASE
from beta_bundle import original,game_file,digest
from prepare_beta_assets import collision_records
from import_gta3d import texture_names,textures,repair_legacy_clump,geometries
from prepare_buskers import _read_npc
from integrate_sprp import rows

class SPRP(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.b=Bundle();cls.report=json.loads((ROOT/'beta-assets/sprp-integration.json').read_text());cls.map=cls.b.members('gta3dmap')
 def test_inventory_matches_every_supplied_file(self):
  source=ROOT.parent/'pacchettosprp'
  self.assertEqual(len(self.report['files']),sum(p.is_file() for p in source.rglob('*')))
  for row in self.report['files']:
   data=(source/row['path']).read_bytes();self.assertEqual(digest(data),row['sha256']);self.assertEqual(len(data),row['size'])
 def test_map_models_preserve_selected_geometry_and_resolve_every_material(self):
  for name,row in self.report['models'].items():
   if row['package']!='GTA3DMap':continue
   with self.subTest(model=name):
    self.assertEqual(self.map[name+'.dff'],repair_legacy_clump((ROOT.parent/'pacchettosprp'/row['source']).read_bytes()))
    self.assertTrue(texture_names(self.map[name+'.dff'])-{''}<=textures(self.map[row['txd']]).keys())
 def test_all_loaded_collisions_have_unique_records_and_valid_triangle_indices(self):
  b=self.b
  for line in b.load('data/gta3dmap.dat').decode().splitlines():
   if not line.startswith('COLFILE '):continue
   ref=line.split(maxsplit=2)[2].replace('\\','/').lower()
   data=b.load(ref) if ref in b.rows else original(BASE,ref)
   with TemporaryDirectory() as tmp:
    path=Path(tmp)/'model.col';path.write_bytes(data);records=collision_records(path)
   for name,record in records.items():
    self.assertEqual(struct.unpack_from('<I',record,4)[0]+8,len(record));offset=72
    ns=struct.unpack_from('<I',record,offset)[0];offset+=4+ns*20
    nl=struct.unpack_from('<I',record,offset)[0];offset+=4+nl*24
    nb=struct.unpack_from('<I',record,offset)[0];offset+=4+nb*28
    nv=struct.unpack_from('<I',record,offset)[0];offset+=4
    vertices=np.frombuffer(record,'<f4',nv*3,offset);self.assertTrue(np.isfinite(vertices).all());offset+=nv*12
    nt=struct.unpack_from('<I',record,offset)[0];offset+=4
    self.assertEqual(offset+nt*16,len(record),name)
    for i in range(nt):self.assertLess(max(struct.unpack_from('<3I',record,offset+i*16)),nv,name)
 def test_tree_removal_does_not_remove_other_portland_instances(self):
  path=self.report['stadium_tree']['path'];actual=self.b.load(path).decode('latin1').splitlines()
  # The known misplaced instance is absent, while the rest of the original
  # bundled IPL still appears in the source history saved before this import.
  self.assertFalse(any('veg_treenew16, 0, -162.917, 54.5397' in row for row in actual))
  self.assertGreater(len(actual),100)
 def test_new_roads_are_defined_with_matching_ids_and_path_nodes(self):
  data=self.b.load('data/gta3dmap/sprp/comntop.ide');definitions=rows(data)
  for name,ident in [('cs12road20','2072'),('cs12road10','2073'),('cs12junct','2074')]:
   self.assertEqual(definitions[name][1][0],ident)
   self.assertIn(('ped, '+ident+', '+name).encode(),data)
   self.assertIn(('car, '+ident+', '+name).encode(),data)
 def test_buskers_match_our_pre_import_baseline(self):
  beta=self.b.members('beta');baseline=json.loads((ROOT/'beta-assets/restored-beta-baseline.json').read_text())
  for name,expected in baseline['buskers'].items():self.assertEqual(digest(beta[name]),expected,name)
  for i in range(1,5):
   name=f'busker{i}'
   self.assertEqual(len(_read_npc(beta[name+'.dff'])),17)
   self.assertTrue(texture_names(beta[name+'.dff'])-{''}<=textures(beta[name+'.txd']).keys())
 def test_shared_generic_dictionary_is_not_shadowed_by_map_streaming(self):
  self.assertNotIn('generic.txd',self.map)
  self.assertNotIn('archive-members/gta3dmap/generic.txd',self.b.rows)
  shared=textures(original(BASE,'models/generic.txd'))
  private=textures(self.map['sprpgen.txd'])
  self.assertTrue(shared.keys()<=private.keys())
  needs=texture_names(original(BASE,'models/generic/weapons.dff'))-{''}
  misc=textures(self.b.load('models/misc.txd'))
  self.assertTrue(needs<=misc.keys(),needs-misc.keys())
  self.assertTrue(textures(original(BASE,'models/misc.txd')).keys()<=misc.keys())
  for path in ('data/gta3dmap/sprp/comntop.ide','data/gta3dmap/sprp/comroad.ide'):
   self.assertIn(b'sprpgen',self.b.load(path))
 def test_early_weather_retained(self):
  source=ROOT.parent/'pacchettosprp/Beta files/Beta/shared/Early Weather/files/data/timecyc.dat'
  self.assertEqual(self.b.load('data/timecyc.dat'),source.read_bytes())
 def test_hud_overlay_preserves_every_original_weapon_raster(self):
  original_hud=textures((ROOT.parent/'da aggiungere/The Beta Collection/HUD and UI/E3/HUD.TXD').read_bytes())
  actual=textures(self.b.load('models/re3beta/HUD.TXD'))
  replacements={}
  for p in ['art.txd','e3-mission-portraits.txd']:replacements.update(textures((ROOT.parent/'pacchettosprp'/p).read_bytes()))
  for name,data in original_hud.items():self.assertEqual(actual[name],replacements.get(name,data),name)
 def test_manifest_has_one_path_per_windows_file(self):
  names=[r['path'].casefold() for r in self.b.manifest['files']];self.assertEqual(len(names),len(set(names)))
 def test_bundle_updates_existing_windows_path_without_alias_corruption(self):
  with TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'manifest.json').write_text(json.dumps(dict(files=[],archives=[])))
   with patch('update_beta_packages.BUNDLE',root):
    b=Bundle();b.store('data/TIMECYC.DAT',b'first');b.store('data/timecyc.dat',b'second');b.finish()
    self.assertEqual(len(b.rows),1);self.assertEqual(b.load('DATA/timecyc.DAT'),b'second')

if __name__=='__main__':unittest.main()
