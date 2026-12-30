import json,unittest
import numpy as np
from update_beta_packages import Bundle,BUNDLE,BASE
from import_gta3d import geometries,repair_legacy_clump,textures,texture_names
from fix_portland_surfaces import split_collision
from prepare_feature_options import render_template,IDS
from beta_bundle import original,digest
from geometry_materials import canonical_model

class LibertyStatues(unittest.TestCase):
 def test_original_sculpture_and_new_small_sculpture_have_matching_collision(self):
  b=Bundle();members=b.members('beta');model=members['kb_scrap_6.dff'];report=json.loads((BUNDLE/'liberty-statues.json').read_text())
  old=next(iter(geometries(canonical_model(repair_legacy_clump((BUNDLE/'sources/liberty-statues/original-kb_scrap_6.dff').read_bytes()))).values()))
  current=geometries(model);self.assertEqual(len(current),1)
  from retarget_lcs_peds import chunks
  parts=list(chunks(next(p for k,v,p in chunks(model) if k==16)))
  self.assertEqual(sum(k==20 for k,v,p in parts),1,'static loader must receive exactly one LOD-0 atomic')
  large=current['kb_scrap_6_l0']
  for a,c in zip(old[:4],large[:4]):np.testing.assert_array_equal(a,c[:len(a)])
  self.assertEqual(len(large[2])-len(old[2]),656)
  self.assertTrue((large[2][len(old[2]):]>=len(old[0])).all())
  self.assertTrue(texture_names(model)<=textures(members['avery.txd']).keys())
  for path in report['collision_paths']:
   record=split_collision(b.load(path))[b'kb_scrap_6'];self.assertEqual(digest(record),report['collision_sha256'])
  self.assertEqual(report['collision']['triangles'],len(large[2]))
 def test_sculpture_off_uses_retail_collision_without_removing_other_map_records(self):
  b=Bundle();report=json.loads((BUNDLE/'liberty-statues.json').read_text());path=report['collision_paths'][1]
  data=b.load('features/templates/'+path+'.bin');on=split_collision(render_template(data,lambda f:True))
  off=split_collision(render_template(data,lambda f:f!=IDS['Sculpture']))
  retail=split_collision(original(BASE,'data/maps/comnbtm/comnbtm.col'))
  self.assertEqual(off[b'kb_scrap_6'],retail[b'kb_scrap_6'])
  for n in on:
   if n!=b'kb_scrap_6':self.assertEqual(on[n],off[n])
if __name__=='__main__':unittest.main()
