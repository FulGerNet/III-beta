"""Behavioral checks for independently selected mod assets."""
import json, struct, unittest
from pathlib import Path
from beta_bundle import original, digest
from prepare_feature_options import FEATURES, IDS, render_template
from prepare_beta_assets import read_gxt, CUT_AUDIO_TEXT_KEYS
from test_lcs_animation import animations
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT.parent/'gta3pcdata'
PACKAGE=ROOT/'artifacts/re3beta-win64-selettore'
class FeatureOptions(unittest.TestCase):
 def test_distributed_package_defaults_match_menu(self):
  import configparser,re
  defaults=configparser.ConfigParser();defaults.optionxform=str
  defaults.read(ROOT/'gamefiles/beta-defaults.ini')
  registry=(ROOT/'src/skel/win/BetaFeatures.h').read_text().split('#define RE3_BETA_PACKAGES(X)')[1]
  packages=set(re.findall(r'X\((\w+),',registry))
  names={'PS2Hud':'E3Hud','GTA3DPeds':'BetaPeds','GTA3DMap':'BetaMap'}
  self.assertEqual(list(defaults['BetaExperience']), ['Skin','GraphicStyle','OnScreenLogo']+[names.get(n,n) for n in re.findall(r'X\((\w+),',registry)])
  for name in packages:self.assertTrue(defaults.getboolean('BetaExperience',names.get(name,name)))
  self.assertFalse(defaults.getboolean('ExtraAddons','FirstPerson'))
  self.assertFalse(defaults.getboolean('ExtraAddons','TrainWindowLights'))
  self.assertEqual(list(defaults['ExtraAddons']),['LCSPedsAddon','Passengers','TrafficEnhanced','PedestriansEnhanced','FirstPerson','TrainWindowLights'])
 def test_e3_hud_preserves_icons_with_sprp_overlays_and_native_gold(self):
  source=ROOT.parent/'da aggiungere/The Beta Collection/HUD and UI/E3/HUD.TXD'
  from import_gta3d import textures
  hud=textures((PACKAGE/'models/re3beta/HUD.TXD').read_bytes())
  expected=textures(source.read_bytes())
  for path in ('art.txd','e3-mission-portraits.txd'):
   expected.update(textures((ROOT.parent/'pacchettosprp'/path).read_bytes()))
  for key,value in expected.items():self.assertEqual(hud[key],value,key)
  from extract_original_screens import images
  from collections import Counter
  colours=Counter(pixel for pixel in images(source)['pistol'].get_flattened_data() if pixel[3]==255 and max(pixel[:3])>0)
  self.assertEqual(colours.most_common(1)[0][0],(248,177,0,255))
  hud=(ROOT/'src/renderer/Hud.cpp').read_text()
  self.assertNotIn('BETA_WEAPON_ICON_TINT',hud)
  self.assertIn('BETA_AMMO_COLOR(248, 177, 0, 255)',hud)
  self.assertIn('wastedColor=CRGBA(BETA_MONEY_COLOR.r,BETA_MONEY_COLOR.g,BETA_MONEY_COLOR.b,BigMessageAlpha[2])',hud)
 def data(self,name):return (PACKAGE/'features/templates'/('data/'+name+'.bin')).read_bytes()
 def test_all_on_and_all_off_reconstruct_exact_data(self):
  for path in (PACKAGE/'features/templates').rglob('*.bin'):
   relative=str(path.relative_to(PACKAGE/'features/templates'))[:-4]
   with self.subTest(path=relative):
    data=path.read_bytes()
    self.assertEqual(render_template(data,lambda f:True),(PACKAGE/relative).read_bytes())
    if not relative.replace('\\','/').lower().startswith('data/gta3dmap/'):
     self.assertEqual(render_template(data,lambda f:False),original(BASE,relative))
    # Map-local shared collision templates have record-level owner checks in
    # test_liberty_statues; with BetaMap Off this entire path is not loaded.
 def test_buskers_and_darkel_have_independent_definitions(self):
  data=self.data('default.ide')
  no_buskers=render_template(data,lambda f:f!=IDS['Buskers']).decode('latin1')
  no_darkel=render_template(data,lambda f:f!=IDS['Darkel']).decode('latin1')
  self.assertIn('83, novy',no_buskers)
  self.assertNotIn('85, busker1',no_buskers)
  self.assertIn('85, busker1',no_darkel)
  self.assertNotIn('83, novy',no_darkel)
 def test_custom_vehicles_can_be_disabled_separately(self):
  data=self.data('default.ide')
  for feature,model in [('SchoolBus','school'),('PantoLuton','panto'),('BeamerHachura','hachura')]:
   with self.subTest(feature=feature):
    text=render_template(data,lambda f:f!=IDS[feature]).decode('latin1')
    import re
    self.assertIsNone(re.search(r'^\d+,\s*'+model+r'\s*,',text,re.M))
 def test_menu_ids_match_array_positions_and_all_links(self):
  import re
  header=(ROOT/'src/core/Frontend.h').read_text()
  source=(ROOT/'src/core/MenuScreensCustom.cpp').read_text()
  enum=header[header.index('MENUPAGE_RE3_OPTIONS,'):header.index('MENUPAGE_ENHANCEMENTS,')]
  ids=re.findall(r'MENUPAGE_\w+',enum)
  section=source[source.index('{ "R3_OPT",'):source.index('// MENUPAGE_ENHANCEMENTS')]
  pages=re.findall(r'^\s*\{ "([^"]+)", MENUPAGE_',section,re.M)
  mapping=dict(zip(ids,pages))
  self.assertEqual(len(ids),len(pages))
  self.assertEqual(mapping['MENUPAGE_RE3BETA_MULTIPLAYER'],'FEM_MP')
  self.assertEqual(mapping['MENUPAGE_RE3BETA_EXPERIENCE'],'RB_EXP')
  self.assertEqual(mapping['MENUPAGE_RE3BETA_EXTRAS'],'RB_EXT')
  parent=section[section.index('{ "RB_OPT",'):section.index('{ "RB_SKIN",')]
  self.assertEqual(re.findall(r'MENUACTION_(?:CFO_DYNAMIC|CHANGEMENU), "([^"]+)"',parent),['RB_ON','RB_EXP','RB_EXT','RB_INFO','FEDS_TB'])
  experience=section[section.index('{ "RB_EXP",'):section.index('{ "FEM_MP",')]
  self.assertIn('RE3_BETA_PACKAGES(BETA_ENTRY)',experience)
  self.assertNotIn('RE3_BETA_FEATURES(BETA_ENTRY)',experience)
  self.assertNotIn('"RB_ON"',experience)
  self.assertEqual(re.findall(r'MENUACTION_(?:CFO_DYNAMIC|CHANGEMENU), "([^"]+)"',experience)[:3],['RB_SKIN','RB_GFX','RB_LOGO'])
  registry=(ROOT/'src/skel/win/BetaFeatures.h').read_text().split('#define RE3_BETA_PACKAGES(X)')[1]
  packages=re.findall(r'X\((\w+),',registry)
  self.assertEqual(len(packages),len(set(packages)))
  self.assertEqual(packages[:5],['Darkel','RoadCrimes','VehiclePack','WeaponTextures','GTA3DPeds'])
  self.assertEqual(packages[-3:],['BirdsMenu','Airtrain','Gesture'])
  self.assertTrue({'Noclip','Gesture','GTA3DPeds','GTA3DMap'}.issubset(packages))
  self.assertNotIn('FirstPerson',packages)
  self.assertNotIn('Red3DArrow',packages)
  self.assertIn('PS2Menu',packages)
  extras=section[section.index('{ "RB_EXT", MENUPAGE_RE3BETA_OPTIONS'):section.index('{ "RB_EXP", MENUPAGE_RE3BETA_OPTIONS')]
  self.assertIn('DrawFeatureFirstPerson',extras)
  self.assertNotIn('DrawFeatureGTA3DPeds',extras)
  self.assertFalse({'MariaLuigi','PoliceTexture','Newport','LoadingScreens'}.intersection(packages))
 def test_all_languages_contain_every_option_in_classic_and_beta(self):
  for folder in ('TEXT','classic/TEXT'):
   for path in (PACKAGE/folder).glob('*.gxt'):
    with self.subTest(path=path):
     entries=read_gxt(path)
     self.assertEqual(entries[b'FEM_MP\0\0'],('MULTIPLAYER\0').encode('utf-16le'))
     for name,key,label in FEATURES:
      if name=='Reserved09':self.assertNotIn(key.encode().ljust(8,b'\0'),entries)
      else:self.assertEqual(entries[key.encode().ljust(8,b'\0')],(label+'\0').encode('utf-16le'))
     for key in ('RB_EXT','RB_EXP','RB_PASS'):self.assertIn(key.encode().ljust(8,b'\0'),entries)
     self.assertLessEqual(path.stat().st_size,0x80000)
 def test_names_and_restored_subtitles_are_independent(self):
  for path in (PACKAGE/'TEXT').glob('*.gxt'):
   on=read_gxt(path);classic=read_gxt(PACKAGE/'classic/TEXT'/path.name)
   no_names=read_gxt(PACKAGE/'features/text-01/TEXT'/path.name)
   no_audio=read_gxt(PACKAGE/'features/text-10/TEXT'/path.name)
   for key in CUT_AUDIO_TEXT_KEYS:
    if key in classic:
     self.assertEqual(no_audio[key],classic[key]);self.assertEqual(no_names[key],on[key])
   self.assertEqual(no_audio[b'MANANA\0\0'],on[b'MANANA\0\0'])
   self.assertEqual(no_names[b'MANANA\0\0'],classic[b'MANANA\0\0'])
 def test_ps2_animation_covers_every_pc_clip(self):
  self.assertEqual(set(animations(PACKAGE/'anim/ped.ifp')),set(animations(BASE/'anim/ped.ifp')))
  self.assertNotEqual(digest((PACKAGE/'anim/ped.ifp').read_bytes()),digest((BASE/'anim/ped.ifp').read_bytes()))
  source=ROOT.parent/'da aggiungere/ps2 animation/ped.ifp'
  if source.exists():self.assertEqual(source.read_bytes(),(PACKAGE/'anim/ped.ifp').read_bytes())
if __name__=='__main__':unittest.main()
