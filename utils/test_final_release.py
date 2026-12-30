"""Final source/asset/package invariants, without launching the game."""
import json,re,struct,unittest
from pathlib import Path
from PIL import Image
from update_beta_packages import Bundle,ROOT,BASE,BUNDLE
from beta_bundle import original,digest
from import_gta3d import textures,texture_names,decode
from install_claude_user_head import geometry_list,head_index,parts
from retarget_lcs_peds import chunks
from extract_original_screens import images
from integrate_sprp import rows

class FinalRelease(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.b=Bundle();cls.map=cls.b.members('gta3dmap')
 def test_all_seven_map_groups_have_matching_models_and_materials(self):
  report=json.loads((BUNDLE/'rnc-map-integration.json').read_text())
  self.assertEqual(len(report['groups']),7);self.assertEqual(len(report['models']),31)
  for n,row in report['models'].items():
   self.assertEqual(digest(self.map[n+'.dff']),row['sha256'])
   self.assertTrue(texture_names(self.map[n+'.dff'])-{''}<=textures(self.map[row['txd']]).keys(),n)
  for n,sha in report['preserved_models'].items():self.assertEqual(digest(self.map[n]),sha,n)
  from import_gta3d import geometries
  from remove_newport_bridges import bridge_mask
  for _,(v,uv,t,ids,mats) in geometries(self.map['block4_scraperl0.dff']).items():self.assertFalse(bridge_mask(v[t]).any())
 def test_placements_resolve_current_ids_and_keep_other_districts(self):
  report=json.loads((BUNDLE/'rnc-map-integration.json').read_text());dat=self.b.load('data/gta3dmap.dat').decode('latin1');defs={}
  for line in dat.splitlines():
   if line.upper().startswith('IDE '):
    p=line[4:].replace('\\','/');key=next((k for k in self.b.rows if k.lower()==p.lower()),None)
    for n,(_,f) in rows(self.b.load(key) if key else original(BASE,p)).items():defs[n]=int(f[0])
  self.assertEqual(set(report['placements']),{'comsw.ipl','comnbtm.ipl','comse.ipl','landne.ipl','landsw.ipl'})
  for name,row in report['placements'].items():
   self.assertIn(row['path'],dat);count=0
   for line in self.b.load(row['path']).decode('latin1').splitlines():
    f=[v.strip() for v in line.split(',')]
    if len(f)==12 and f[0].isdigit():self.assertEqual(int(f[0]),defs[f[1].lower()]);count+=1
   self.assertEqual(count,row['instances'])
  for suffix in ('sprp/comntop.ipl','maps/industsw/industsw.ipl','maps/industne/industne.ipl'):
   self.assertIn(suffix,dat.replace('\\','/').lower())
 def test_head_matches_user_export_and_body_is_unchanged(self):
  members=self.b.members('claudebeta');baseline=BUNDLE/'sources/claude-final-user/before'
  export=(ROOT/'build/claude-final-user-export/player.dff').read_bytes()
  for name in ('player.dff','playerp.dff'):
   old=(baseline/name).read_bytes();new=members[name]
   self.assertEqual(geometry_list(new)[head_index(new)],geometry_list(export)[head_index(export)])
   self.assertEqual([i for i,(a,b) in enumerate(zip(geometry_list(old),geometry_list(new))) if a!=b],[head_index(old)])
   self.assertEqual([(k,v,p) for k,v,p in parts(old) if k!=26],[(k,v,p) for k,v,p in parts(new) if k!=26])
  for name in ('player.txd','playerp.txd'):
   raster=textures(members[name])['claude_beta_final'];actual=decode(raster)
   expected=decode(textures((ROOT/'build/claude-final-user-export/player.txd').read_bytes())['claude_beta_final'])
   self.assertEqual(actual.tobytes(),expected.tobytes())
   native=next(p for k,v,p in chunks(next(p for k,v,p in chunks(raster) if k==21)) if k==1)
   self.assertEqual(struct.unpack_from('<I',native,4)[0],0x2202)
   report=json.loads((ROOT/'build/claude-final-user-export/conversion-report.json').read_text())
   self.assertEqual(digest(native[92:]),report['texture_bgra_sha256']['Claude_Beta_Final'])
 def test_complete_loading_set_and_textless_startup(self):
  game=ROOT/'artifacts/re3beta-win64-selettore';source=BUNDLE/'sources/loading-final'
  for index in range(1,26):
   name='loadsc'+str(index);donor=25 if index==24 else index
   actual=images(game/f'txd/{name}.txd')[name];expected=images(source/f'loadsc{donor}.txd')['loadsc'+str(donor)]
   self.assertEqual(actual.tobytes(),expected.tobytes())
  expected=images(source/'mainsc1.txd')['mainsc1']
  for name in ('mainsc1','mainsc2','loadsc0'):self.assertEqual(images(game/f'txd/{name}.txd')[name].tobytes(),expected.tobytes())
  for island,donor in ((1,1),(2,13),(3,25)):
   self.assertEqual(images(game/f'txd/splash{island}.txd')['splash'+str(island)].tobytes(),images(source/f'loadsc{donor}.txd')['loadsc'+str(donor)].tobytes())
  code=(ROOT/'src/core/main.cpp').read_text();code=code[code.index('ShowRe3BetaLoadingScreen()'):code.index('LoadingIslandScreen(',code.index('ShowRe3BetaLoadingScreen()'))]
  self.assertEqual(set(re.findall(r'"loadsc(\d+)"',code)),set(map(str,range(1,26))))
 def test_weapon_and_vehicle_rasters_have_four_independent_variants(self):
  overlay=textures((BUNDLE/'sources/rnc-selected/modloader/Alpha Colt and Uzi/texture-overlays/models/misc.txd').read_bytes())
  overlay['bat_all']=textures((BUNDLE/'sources/last-release-fixes/gta3d-misc.txd').read_bytes())['bat_all']
  vehicle=textures((BUNDLE/'sources/rnc-selected/before/vehicle-misc.txd').read_bytes());retail=textures(original(BASE,'models/misc.txd'))
  for cars in (0,1):
   for weapons in (0,1):
    actual=textures(self.b.load(f'features/misc-{cars}{weapons}/models/misc.txd'));expected=dict(vehicle if cars else retail)
    if weapons:expected.update(overlay)
    self.assertEqual(actual,expected)
 def test_ini_organizer_preserves_new_package_and_train_preference(self):
  import configparser,tempfile
  from prepare_e3_options import organize
  defaults=configparser.ConfigParser();defaults.optionxform=str;defaults.read(ROOT/'gamefiles/beta-defaults.ini')
  with tempfile.TemporaryDirectory() as temp:
   p=Path(temp)/'re3betamod.ini';p.write_text('[BetaExperience]\nWeaponTextures=0\nBetaMap=0\n[ExtraAddons]\nTrainWindowLights=1\n')
   organize(p,defaults);parsed=configparser.ConfigParser();parsed.read(p)
   self.assertFalse(parsed.getboolean('BetaExperience','WeaponTextures'))
   self.assertFalse(parsed.getboolean('BetaExperience','BetaMap'))
   self.assertTrue(parsed.getboolean('ExtraAddons','TrainWindowLights'))
   self.assertFalse(parsed.has_option('BetaExperience','TrainWindowLights'))
if __name__=='__main__':unittest.main()
