"""Validate the independently packaged PS2 menu and its supplied replacement artwork."""
import unittest,re
from pathlib import Path
from PIL import Image
from extract_original_screens import images
from import_gta3d import archive,textures,texture_names,trim
from prepare_feature_options import PS2_MENU_LABELS
from prepare_beta_assets import read_gxt
ROOT=Path(__file__).resolve().parents[1];GAME=ROOT/'artifacts/re3beta-win64-selettore';SOURCE=ROOT.parent/'da aggiungere'
class PS2Menu(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.menu=images(GAME/'models/re3beta/ps2menu.txd')
 def test_background_preserves_pixels_and_logo_is_main_menu_only(self):
  bg=images(ROOT.parent/'gta3pcdata/txd/splash3.txd')['splash3']
  actual=self.menu['ps2bg'];self.assertEqual(actual.size,bg.size);self.assertEqual(actual.tobytes(),bg.tobytes())
  logo=Image.open(ROOT/'gta3betalogo_real.png').convert('RGBA');logo=logo.crop(logo.getbbox())
  self.assertEqual(self.menu['ps2logo'].tobytes(),logo.tobytes())
  source=(ROOT/'src/core/FrontendPS2Beta.inc').read_text()
  self.assertIn('m_bGameNotLoaded && m_nCurrScreen==MENUPAGE_START_MENU',source)
  opaque=source.index('CSprite2d::DrawRect(CRect(0,0,SCREEN_WIDTH,SCREEN_HEIGHT)')
  panel=source.index('ps2MenuSprites[8].Draw')
  self.assertIn('SetPS2OverlayState();',source[opaque:panel])
 def test_every_illustration_has_a_real_transparent_matte(self):
  for i in range(7):
   image=self.menu['ps2art'+str(i)];alpha=image.getchannel('A')
   self.assertEqual(alpha.getextrema(),(0,180));self.assertGreater(sum(a>0 for a in alpha.get_flattened_data()),100)
  self.assertEqual(set(self.menu),{'ps2bg','ps2panel','ps2logo'}|{'ps2art'+str(i) for i in range(7)})
 def test_panel_is_one_seamless_composition_of_original_corners(self):
  original=images(ROOT.parent/'gta3pcdata/models/frontend.txd')
  expected=Image.new('RGBA',(512,512))
  for corner,pos in [('ul',(0,0)),('ur',(256,0)),('dl',(0,256)),('dr',(256,256))]:expected.paste(original['fe2_mainpanel_'+corner],pos)
  expected=expected.crop((24,42,488,488))
  actual=self.menu['ps2panel'];self.assertEqual(actual.size,(464,446));self.assertEqual(actual.tobytes(),expected.tobytes())
  # The source quadrants meet inside the body without transparent cracks.
  for x in range(230,235):
   for y in range(210,218):self.assertGreater(actual.getpixel((x,y))[3],0)
 def test_loading_replacements_and_fatfemale_match_requested_sources(self):
  expected=images(SOURCE/'The Beta Collection/HUD and UI/E3/loading screens/greyscale/without text/mainsc1.txd')['mainsc1']
  for name in ('loadsc0','mainsc1','mainsc2'):
   actual=images(GAME/('txd/'+name+'.txd'))[name];self.assertEqual(actual.size,expected.size);self.assertEqual(actual.tobytes(),expected.tobytes())
  peds=archive(GAME/'models/re3beta/gta3dpeds')
  source=SOURCE/'fatfemale01.txd'
  if not source.exists():source=ROOT/'beta-assets/files/archive-members/gta3dpeds/fatfemale01.txd'
  self.assertEqual(peds['fatfemale01.txd'],trim(source.read_bytes()))
  self.assertTrue(texture_names(peds['fatfemale01.dff'])<=textures(peds['fatfemale01.txd']).keys())
 def test_all_menu_languages_include_multiplayer_preview_labels(self):
  for path in GAME.rglob('*.gxt'):
   entries=read_gxt(path)
   for key,label in PS2_MENU_LABELS.items():self.assertEqual(entries[key.encode().ljust(8,b'\0')],(label+'\0').encode('utf-16le'))
 def test_multiplayer_preview_routes_preserve_the_real_exploration_page(self):
  text=(ROOT/'src/core/MenuScreensCustom.cpp').read_text();section=text[text.index('{ "FEM_MP", MENUPAGE_START_MENU'):text.index('// MENUPAGE_ENHANCEMENTS')]
  for page in ('HOST','FIND','CONNECT','PLAYER','MAPS'):self.assertIn('MENUPAGE_RE3BETA_MP_'+page,section)
  for i in range(5):self.assertIn('StartBetaMap('+str(i)+', a)',section)
  self.assertEqual(section.count('MultiplayerPreviewAction'),4)
  source=(ROOT/'src/core/FrontendPS2Beta.inc').read_text()
  self.assertIn('ps2panel',source)
  self.assertNotIn('FE2_MAINPANEL_UL].Draw',source)
if __name__=='__main__':unittest.main()
