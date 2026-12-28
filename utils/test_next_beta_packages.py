"""Validate new package assets, spatial ownership and Luigi's facial animation binding."""
import json,struct,unittest
from pathlib import Path
import numpy as np
from import_gta3d import archive,textures,texture_names,geometries,trim
from beta_bundle import original,digest,game_file
from retarget_lcs_peds import chunks,skin_data
from prepare_buskers import _read_npc,NATIVE_FRAME_ORDER
from fix_luigi_facial_rig import geometry_vertices
ROOT=Path(__file__).resolve().parents[1];GAME=ROOT/'artifacts/re3beta-win64-selettore';BASE=ROOT.parent/'gta3pcdata'

class NextPackages(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.peds=archive(GAME/'models/re3beta/gta3dpeds');cls.map=archive(GAME/'models/re3beta/gta3dmap');cls.actors=archive(GAME/'models/re3beta/betaml')
 def test_selected_early_peds_and_girls_use_complete_dictionaries_and_native_order(self):
  for name in ('cas_man','ct_man1','fatfemale01','gang05','gang06','li_man2','male03','prostitute','prostitute2'):
   with self.subTest(name=name):
    self.assertTrue(texture_names(self.peds[name+'.dff'])<=textures(self.peds[name+'.txd']).keys())
    parts=list(chunks(list(chunks(self.peds[name+'.dff']))[0][2]));frames=list(chunks(next(p for k,v,p in parts if k==14)))
    names=[next(p for k,v,p in chunks(p) if k==0x253F2FE).split(b'\0')[0].decode().lower() for k,v,p in frames[1:]]
    self.assertEqual(names[1:],list(NATIVE_FRAME_ORDER))
  self.assertNotIn('luigi.dff',self.peds);self.assertNotIn('maria.dff',self.peds)
  for n in ('busker1','busker2','busker3','busker4'):self.assertNotIn(n+'.dff',self.peds)
 def test_alex_models_preserve_supplied_meshes_and_cover_their_materials(self):
  source=ROOT.parent/'da aggiungere/betamapbyAlexMoreau888'
  imported=json.loads((ROOT/'beta-assets/sprp-integration.json').read_text())['models']
  for p in source.rglob('*.dff'):
   name=p.stem.lower();selected=ROOT.parent/'pacchettosprp'/imported[name]['source'] if name in imported else p
   self.assertEqual(digest(self.map[p.name.lower()]),digest(trim(selected.read_bytes())))
   txd={'clnm_stadium':'comstadium','com_hospital':'comhospital','com_land_128':'comhospital','redlightbuild08a':'indredlitblk1b','ind_mainten2':'maindragn'}[name]
   generic=textures((GAME/'models/re3beta/gta3dmapgen.txd').read_bytes())
   self.assertTrue(texture_names(self.map[name+'.dff'])<=textures(self.map[txd+'.txd']).keys()|generic.keys(),name)
 def test_stadium_collision_is_loaded_by_beta_map_without_duplicate_records(self):
  from prepare_beta_assets import collision_records
  dat=(GAME/'data/gta3dmap.dat').read_text();self.assertIn('COLFILE 2 DATA/GTA3DMAP/ALEX-STAUNTON.COL',dat)
  collision=collision_records(GAME/'data/gta3dmap/alex-staunton.col')
  source=collision_records(ROOT.parent/'pacchettosprp/Clnm_stadium_GTA3/Clnm_stadium.col')
  for n,d in source.items():self.assertEqual(collision[n],d)
 def test_luigi_beta_shape_has_native_facial_weights_and_animated_mouth(self):
  model=self.actors['luigih.dff'];native=original(BASE,'img:luigih.dff')
  def parts(d):return list(chunks(list(chunks(d))[0][2]))
  def geo(d):return next(p for k,v,p in chunks(next(p for k,v,p in parts(d) if k==26)) if k==15)
  self.assertEqual(next(p for k,v,p in parts(model) if k==14),next(p for k,v,p in parts(native) if k==14))
  gp=geo(model);_,inverses,indices,weights,_,_=skin_data(gp);self.assertEqual(len(inverses),19);self.assertTrue(np.allclose(weights.sum(1),1))
  # The beta model retains its own mesh while individual facial influences can
  # move vertices independently, unlike the former rigid Shead render path.
  raw=next(p for k,v,p in chunks(gp) if k==1);nv,_,vertices=geometry_vertices(raw)
  beta=geometries(self.actors['luigi.dff'])['shead'][0];self.assertEqual(nv,len(beta))
  rotation=np.array([[0,0,-1],[0,1,0],[1,0,0]],np.float32);self.assertTrue(np.allclose(vertices,beta@rotation.T))
  strongest=np.bincount(indices.flatten(),weights=weights.flatten(),minlength=19).argmax()
  independent=(indices!=strongest)*weights;self.assertGreater(np.count_nonzero(independent.sum(1)),40)
  self.assertTrue(texture_names(model)<=textures(self.actors['luigih.txd']).keys())
 def test_darkel_shared_handling_remains_unchanged(self):
  report=json.loads((ROOT/'beta-assets/next-beta-integration.json').read_text())['vehicles']
  rows={l.split()[0].decode():l for l in (GAME/'data/handling.cfg').read_bytes().splitlines() if l.split()}
  for key,line in report['protected_handling'].items():self.assertEqual(rows[key],line.encode('latin1').strip(),key)
 def test_device_language_is_not_overridden_by_shipped_preset(self):
  import configparser
  ini=configparser.ConfigParser();ini.read(ROOT/'gamefiles/re3-defaults.ini');self.assertFalse(ini.has_option('General','Language'))
  self.assertIn('GetUserDefaultLCID()', (ROOT/'src/skel/win/win.cpp').read_text())
if __name__=='__main__':unittest.main()
