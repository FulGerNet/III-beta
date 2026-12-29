"""Validate the requested 0.3.0 rendering/asset fixes against real bundle data."""
import json,struct,unittest
import numpy as np
from update_beta_packages import Bundle,ROOT
from prepare_buskers import _read_npc
from import_gta3d import geometries,textures
from retarget_lcs_peds import chunks
from scm import validate

class Release030(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.b=Bundle()
 def test_original_darkel_story_unlock_is_shared_by_both_campaign_revisions(self):
  for path in ('data/main.scm','data/re3beta-story-legacy.scm'):
   parts=validate(self.b.load(path));main={i.offset:i for i in parts[0]}
   self.assertEqual(main[64900].args[0][1].rstrip(b'\0'),b'DARK_PH')
   self.assertEqual(main[61182].opcode,1)
   self.assertTrue(any(i.opcode==0x4f and struct.unpack_from('<i',i.args[0][1],1)[0]==64900 for i in parts[30]))
   self.assertTrue(any(i.opcode==4 and i.args==[('a',b'\x02\x70\x43'),('a',b'\x04\x01')] for i in parts[81]))
 def test_all_map_objects_have_explicit_deterministic_flags(self):
  for path in self.b.rows:
   if not path.startswith('data/gta3dmap/') or not path.endswith('.ide'):continue
   section=None
   for line in self.b.load(path).decode('latin1').splitlines():
    line=line.partition('#')[0].strip()
    if line in ('objs','tobj','end','path','2dfx'):section=line
    if section!='objs' or not line or not line[0].isdigit():continue
    v=[s.strip() for s in line.split(',')];count=int(v[3]);self.assertGreaterEqual(len(v),5+count,(path,line))
 def test_portland_underpass_terrain_keeps_physical_surface_and_renders_backfaces(self):
  path='data/gta3dmap/maps/industne/industne.ide';seen=set()
  for line in self.b.load(path).decode().splitlines():
   v=[s.strip() for s in line.split(',')]
   if len(v)<6 or v[1] not in ('ind_land089a','ind_land089b','ind_land089c'):continue
   self.assertEqual(int(v[-1])&0x200000,0);self.assertGreaterEqual(float(v[4]),300);seen.add(v[1])
  self.assertEqual(len(seen),3)
  for name in seen:
   v,uv,t,ids,mats=next(iter(geometries(self.b.members('gta3dmap')[name+'.dff']).values()))
   half=len(t)//2;self.assertEqual(len(t),half*2)
   np.testing.assert_array_equal(t[:half,0],t[half:,1]);np.testing.assert_array_equal(t[:half,1],t[half:,0]);np.testing.assert_array_equal(t[:half,2],t[half:,2])
 def test_claude_body_and_skeleton_are_unchanged(self):
  before=(ROOT/'beta-assets/sources/claudebetatofix/fixed/player.dff').read_bytes();after=self.b.members('claudebeta')['player.dff']
  a=list(chunks(next(p for k,v,p in chunks(before) if k==16)));b=list(chunks(next(p for k,v,p in chunks(after) if k==16)))
  for x,y in zip(a,b):
   if x[0]!=26:self.assertEqual(x,y)
  old=geometries(before);new=geometries(after)
  for name,geo in old.items():
   if name!='shead':np.testing.assert_array_equal(geo[0],new[name][0])
  frame=next(f for f in _read_npc(after) if f['name']=='Shead');v=frame['geometry']['vertices'];self.assertTrue(np.isfinite(v).all())
  self.assertNotEqual(old['shead'][0].tobytes(),new['shead'][0].tobytes())
  oldtex=textures((ROOT/'beta-assets/sources/claudebetatofix/fixed/player.txd').read_bytes());newtex=textures(self.b.members('claudebeta')['player.txd'])
  for name in ('blackjacket','blucombats'):self.assertEqual(oldtex[name],newtex[name])
 def test_early_train_has_dedicated_glass_not_bodywork(self):
  v,uv,t,ids,mats=next(iter(geometries(self.b.members('beta')['train.dff']).values()))
  glass=[i for i,(name,color) in enumerate(mats) if name is None and color.tolist()==[0,0,0,76]]
  self.assertEqual(len(glass),1);self.assertEqual(int(sum(ids==glass[0])),48)
 def test_defaults_and_credit_layout(self):
  self.assertIn('GraphicStyle=Classic',(ROOT/'gamefiles/beta-defaults.ini').read_text())
  settings=(ROOT/'gamefiles/re3-defaults.ini').read_text();self.assertIn('MotionBlur=0',settings);self.assertIn('AspectRatio=1',settings)
  source=(ROOT/'src/core/Frontend.cpp').read_text();a=source.index('if (m_nCurrScreen == MENUPAGE_RE3BETA_CREDITS)');b=source.index('Re3BetaSkinSaveFailed',a);credits=source[a:b]
  self.assertNotIn('CSprite2d::DrawRect',credits)
  self.assertLess(credits.index('BETA III by FulGer'),credits.index('SP:RP Team'))
  self.assertGreaterEqual(credits.count('y+=64'),2)

if __name__=='__main__':unittest.main()
