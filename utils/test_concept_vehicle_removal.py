"""Keep the removed concept vehicle out of all shipped and regenerated data."""
import re,struct,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from update_beta_packages import Bundle,ROOT,BASE
from beta_bundle import original
from prepare_beta_assets import read_gxt,collision_records,BETA_VEHICLE_NAMES
from prepare_feature_options import IDS,MODEL_FEATURE,render_template

class ConceptVehicleRemoval(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.b=Bundle()
 def test_no_model_texture_member_or_distributed_credit(self):
  for row in self.b.manifest['files']:self.assertNotIn(Path(row['path']).name.lower(),('bug.dff','bug.txd'))
  for archive in self.b.manifest['archives']:
   for row in archive['members']:self.assertNotIn(row['name'].lower(),('bug.dff','bug.txd'))
  self.assertFalse((ROOT/'beta-assets/credits/beta maggiolino/BUG/Readme.txt').exists())
 def test_no_vehicle_physics_colour_or_template_span(self):
  for path in ('data/default.ide','data/handling.cfg','data/carcols.dat','models/Coll/vehicles.col'):
   data=self.b.load(path)
   if path.endswith('.col'):
    with TemporaryDirectory() as tmp:
     p=Path(tmp)/'vehicles.col';p.write_bytes(data);self.assertNotIn(b'bug',collision_records(p))
   else:self.assertNotRegex(data,rb'(?im)^\s*(155\s*,\s*bug\s*,|bug(?:\s|,))')
   template=self.b.load('features/templates/'+path+'.bin');pos=4
   while pos<len(template):
    f,n,m=struct.unpack_from('<III',template,pos);self.assertNotEqual(f,9);pos+=12+n+m
   self.assertEqual(render_template(template,lambda f:False),original(BASE,path))
   self.assertEqual(render_template(template,lambda f:True),data)
 def test_no_vehicle_or_retired_menu_key_in_any_language(self):
  for row in self.b.manifest['files']:
   path=row['path']
   if not path.lower().endswith('.gxt'):continue
   with TemporaryDirectory() as tmp:
    p=Path(tmp)/'text.gxt';p.write_bytes(self.b.load(path));values=read_gxt(p)
   self.assertNotIn(b'BUG'.ljust(8,b'\0'),values,path);self.assertNotIn(b'RBX09'.ljust(8,b'\0'),values,path)
   self.assertNotEqual(values.get(b'RCBANDT\0'),('Bug\0').encode('utf-16le'),path)
 def test_other_ids_and_separate_mission_vehicles_are_preserved(self):
  self.assertEqual(IDS['VehiclePack'],10);self.assertEqual(IDS['Faces'],11);self.assertEqual(IDS['ClassicLighting'],41)
  self.assertNotIn('bug',MODEL_FEATURE);self.assertNotIn('RCBANDT',BETA_VEHICLE_NAMES)
  members=self.b.members('beta')
  self.assertIn('buggys.dff',members);self.assertIn('dyablo.dff',members)
  generator=(ROOT/'utils/prepare_beta_assets.py').read_text()
  self.assertNotIn('models["bug.dff"]',generator);self.assertNotIn('HANDLING_BUG',(ROOT/'src/vehicles/HandlingMgr.h').read_text())

if __name__=='__main__':unittest.main()
