"""Asset and render-order regressions for the December 29 corrections."""
import unittest
import numpy as np
from pathlib import Path
from update_beta_packages import Bundle,ROOT,BASE
from beta_bundle import original
from import_gta3d import archive,trim,textures
from retarget_lcs_peds import chunks
from fix_portland_surfaces import MODELS,split_collision,retail_model
from prepare_beta_assets import collision_records

class SceneRepairs(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.b=Bundle();cls.player=cls.b.members('claudebeta')
  cls.release=archive(ROOT/'artifacts/releases/Beta-III-v0.2.0-windows-x64/beta-assets/files/models/re3beta/claudebeta')
 def test_original_player_rasters_are_preserved_with_new_head_texture(self):
  expected=textures(trim(self.release['player.txd']))
  for name in ('player.txd','playerp.txd'):
   actual=textures(self.player[name])
   for raster,data in expected.items():self.assertEqual(actual[raster],data)
   self.assertIn('claude_beta_final',actual)
 def test_only_head_geometry_changes_from_release020(self):
  from install_claude_user_head import parts,geometry_list,head_index
  for name in ('player.dff','playerp.dff'):
   before=trim(self.release[name]);after=self.player[name]
   self.assertEqual([(k,v,p) for k,v,p in parts(before) if k!=26],[(k,v,p) for k,v,p in parts(after) if k!=26])
   self.assertEqual([i for i,(a,b) in enumerate(zip(geometry_list(before),geometry_list(after))) if a!=b],[head_index(before)])
 def test_shoreline_tile_uses_compatible_beta_geometry_and_collision(self):
  release=ROOT/'artifacts/releases/Beta-III-v0.2.0-windows-x64/beta-assets/files'
  self.assertEqual(self.b.members('gta3dmap')['ind_land104.dff'],(release/'archive-members/gta3dmap/ind_land104.dff').read_bytes())
  path='data/gta3dmap/maps/industsw/industsw.col'
  self.assertEqual(split_collision(self.b.load(path))[b'ind_land104'],split_collision((release/path).read_bytes())[b'ind_land104'])
 def test_terminal_and_terrain_are_exact_retail_assets(self):
  members=self.b.members('gta3dmap')
  for name in MODELS:self.assertEqual(members[name+'.dff'],retail_model(name+'.dff'),name)
  actual=textures(members['inddbridge.txd'])['newall10'];expected=textures(original(BASE,'img:inddbridge.txd'))['newall10'];self.assertEqual(actual,expected)
 def test_terminal_and_terrain_collisions_are_retail(self):
  for district in ('indroads','industsw','industse'):
   donor=collision_records(BASE/('data/maps/'+district+'/'+district+'.col'))
   actual=split_collision(self.b.load('data/gta3dmap/maps/'+district+'/'+district+'.col'))
   for name in MODELS:
    key=name.encode()
    if key in donor:self.assertEqual(actual[key],donor[key],name)
 def test_light_pass_follows_sorted_glass_draw(self):
  code=(ROOT/'src/renderer/Renderer.cpp').read_text();start=code.index('CRenderer::RenderOneNonRoad(');end=code.index('CRenderer::RenderFirstPersonVehicle(',start);code=code[start:end]
  self.assertLess(code.index('CVisibilityPlugins::RenderAlphaAtomics();'),code.index('RenderWindowLights();'))
if __name__=='__main__':unittest.main()
