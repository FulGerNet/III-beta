"""Regressions for material recovery, isolated grille UVs and bank-only guns."""
import unittest
import numpy as np
from prepare_last_release_fixes import *
from geometry_materials import canonical_model
from import_gta3d import texture_names

class LastReleaseFixes(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.b=Bundle();cls.beta=cls.b.members('beta');cls.claude=cls.b.members('claudebeta')
 def test_bat_keeps_other_weapons_and_frames_exact(self):
  old=original(BASE,'models/generic/weapons.dff');new=self.b.load('models/generic/weapons.dff');idx=geometry_index(old,'bat_l0')
  self.assertEqual([i for i,(a,b) in enumerate(zip(geometry_list(old),geometry_list(new))) if a!=b],[idx])
  self.assertEqual([(k,v,p) for k,v,p in parts(old) if k!=26],[(k,v,p) for k,v,p in parts(new) if k!=26])
  donor=(RETAIN/'gta3d-weapons.dff').read_bytes();self.assertEqual(geometry_list(new)[idx],geometry_list(donor)[geometry_index(donor,'bat_l0')])
 def test_school_only_changes_four_grille_uv_vertices(self):
  old=canonical_model(trim((RETAIN/'school-before.dff').read_bytes()));new=self.beta['school.dff']
  a=geometries(old);b=geometries(new);self.assertEqual(a.keys(),b.keys())
  for key in a:
   for i in [0,2,3]:np.testing.assert_array_equal(a[key][i],b[key][i])
   changed=np.where((a[key][1]!=b[key][1]).any(1))[0]
   if key=='chassis_hi':
    self.assertEqual(len(changed),4);self.assertTrue((b[key][1][changed,0]<=.481).all());self.assertTrue((b[key][1][changed,0]>=.019).all())
   else:self.assertEqual(len(changed),0)
 def test_bank_guns_append_original_weapon_faces_to_right_hand_only(self):
  for base,armed,raster,donor in [(self.claude['playerp.dff'],self.claude['betplay.dff'],'shot_all','playerx'),(trim((RETAIN/'colrob-before.dff').read_bytes()),self.beta['betrob.dff'],'colt_all','colrob')]:
   base=canonical_model(trim(base));idx=geometry_index(base,'srhand')
   self.assertEqual([i for i,(a,b) in enumerate(zip(geometry_list(base),geometry_list(armed))) if a!=b],[idx])
   self.assertEqual([(k,v,p) for k,v,p in parts(base) if k!=26],[(k,v,p) for k,v,p in parts(armed) if k!=26])
   a=geometries(base)['srhand'];g=geometries(armed)['srhand'];original_gun=geometries(canonical_model(original(BASE,'img:'+donor+'.dff')))['srhand']
   weapon_id=next(i for i,m in enumerate(g[4]) if m[0]==raster);source_id=next(i for i,m in enumerate(original_gun[4]) if m[0]==raster)
   np.testing.assert_array_equal(g[0][:len(a[0])],a[0]);np.testing.assert_array_equal(g[2][:len(a[2])],a[2])
   np.testing.assert_array_equal(g[0][g[2][g[3]==weapon_id]],original_gun[0][original_gun[2][original_gun[3]==source_id]])
  self.assertNotIn('shot_all',texture_names(self.claude['player.dff']))
  self.assertNotIn('colt_all',texture_names(self.beta['colrob.dff']))
  self.assertTrue(texture_names(self.claude['betplay.dff'])<=textures(self.claude['betplay.txd']).keys())
  self.assertTrue(texture_names(self.beta['betrob.dff'])<=textures(self.beta['betrob.txd']).keys())
 def test_statue_preserves_original_material_groups(self):
  old=canonical_model(repair_legacy_clump((BUNDLE/'sources/liberty-statues/original-kb_scrap_6.dff').read_bytes()))
  a=next(iter(geometries(old).values()));b=next(iter(geometries(self.beta['kb_scrap_6.dff']).values()))
  self.assertEqual(len(set(a[3])),10);np.testing.assert_array_equal(a[3],b[3][:len(a[3])])
  np.testing.assert_array_equal(b[3],next(iter(geometries(canonical_model(self.beta['kb_scrap_6.dff'])).values()))[3])
 def test_selected_campus_tree_keeps_geometry_uv_and_material_assignments(self):
  old=canonical_model(trim((RETAIN/'rnc-details-before/treesuni1.dff').read_bytes()));new=canonical_model(self.b.members('gta3dmap')['treesuni1.dff'])
  a=next(iter(geometries(old).values()));b=next(iter(geometries(new).values()))
  for x,y in zip(a[:4],b[:4]):np.testing.assert_array_equal(x,y)
 def test_intro_wreck_colors_preserve_mesh_lighting_and_unrelated_materials(self):
  m=self.b.members('gta3dmap');old=(RETAIN/'bridgefukb-before.dff').read_bytes();new=m['bridgefukb.dff']
  self.assertEqual([(k,v,p) for k,v,p in parts(old) if k!=26],[(k,v,p) for k,v,p in parts(new) if k!=26])
  a=geometry_list(old)[0];b=geometry_list(new)[0]
  self.assertEqual([(k,v,p) for k,v,p in chunks(a) if k!=8],[(k,v,p) for k,v,p in chunks(b) if k!=8])
  am=[p for k,v,p in chunks(next(p for k,v,p in chunks(a) if k==8)) if k==7]
  bm=[p for k,v,p in chunks(next(p for k,v,p in chunks(b) if k==8)) if k==7]
  self.assertEqual([i for i,(x,y) in enumerate(zip(am,bm)) if x!=y],[3,14,16])
  own=textures(m['introbits.txd']);before=textures((RETAIN/'introbits-before.txd').read_bytes())
  for name,data in before.items():self.assertEqual(own[name],data)
  from fix_intro_wreck_colors import AQUA,BLUE
  from import_gta3d import decode
  np.testing.assert_array_equal(np.array(decode(own['intro_car_aqua']))[0,0],(*AQUA,255))
  pixels=np.array(decode(own['intro_police_blue']))[:,:,:3]
  self.assertTrue((pixels[:,:,2]>pixels[:,:,0]).any())
  self.assertTrue(texture_names(new)<=own.keys())

if __name__=='__main__':unittest.main()
