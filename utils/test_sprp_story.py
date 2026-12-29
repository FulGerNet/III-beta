"""Check real assembled bytecode, supplied scenes and legacy campaign isolation."""
import json,struct,unittest,wave
import numpy as np
from update_beta_packages import Bundle,ROOT
from beta_bundle import digest
from scm import validate,header
from test_lcs_animation import animations,blocks

class Story(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.b=Bundle();cls.new=cls.b.load('data/main.scm');cls.old=cls.b.load('data/re3beta-story-legacy.scm')
  cls.parts=validate(cls.new);cls.previous=validate(cls.old)
 def test_all_typed_branches_and_globals_resolve(self):
  self.assertEqual(len(self.parts),87)
  a,b=header(self.old),header(self.new)
  self.assertEqual(a['variables'],b['variables']);self.assertEqual(a['main'],b['main'])
  self.assertEqual(a['largest'],b['largest']);self.assertEqual(a['offsets'],b['offsets'])
 def test_all_six_existing_darkel_missions_and_unrelated_missions_preserved(self):
  changed={-1,0,11,19,20,21,23}
  for index,(old,new) in enumerate(zip(self.previous,self.parts)):
   if index-1 not in changed:self.assertEqual(b''.join(i.raw for i in old),b''.join(i.raw for i in new),index-1)
  self.assertEqual(digest(self.old),'9a6078e6a1c26ca8e4483c8bb8fc062cdd77580a5d205c416c92df847e6869a4')
 def test_patch_audit_and_school_bus_conflicts(self):
  report=json.loads((ROOT/'beta-assets/sprp-story-merge.json').read_text())
  self.assertEqual(report['sha256'],digest(self.new));self.assertEqual(len(report['patches']),13)
  self.assertEqual(len(report['conflict_resolutions']),4)
 def test_two_donor_mains_only_change_campus_height(self):
  root=ROOT.parent/'pacchettosprp/Beta files/Beta/GTA III Beta Story'
  a=(root/'Beta Story Cars/files/data/main.scm').read_bytes();b=(root/'Campus Story Heights/files/data/main.scm').read_bytes()
  self.assertEqual([i for i,(x,y) in enumerate(zip(a,b)) if x!=y],[71144,71513])
  for offset in (71144,71513):
   self.assertEqual(a[offset-1],6)
   self.assertAlmostEqual((struct.unpack_from('<h',a,offset)[0]-struct.unpack_from('<h',b,offset)[0])/16,3.9375)
 def test_scene_animation_audio_camera_and_dialogue_timelines(self):
  folder=ROOT/'beta-assets/files/anim/beta-darkel'
  for name in ('dk01','dk03'):
   with wave.open(str(folder/(name+'.wav')),'rb') as audio:
    self.assertEqual(audio.getsampwidth(),2);duration=audio.getnframes()/audio.getframerate()
    self.assertAlmostEqual(duration,31,delta=.1)
   data=(folder/(name+'.ifp')).read_bytes();root=next(v for k,v in blocks(data) if k==b'ANPK')
   info=next(v for k,v in blocks(root) if k==b'INFO');self.assertIn(name.encode(),info)
   anim=animations(folder/(name+'.ifp'));self.assertEqual(set(anim),{'darkel','player'})
   for sequences in anim.values():
    self.assertEqual(len(sequences),16)
    for kind,keys in sequences.values():self.assertTrue(np.isfinite(keys).all());self.assertLessEqual(keys[-1,-1],31.1)
   camera=(folder/(name+'.dat')).read_bytes().rstrip(b'\0\r\n').decode().split(';')
   lists=[np.array([float(v) for v in group.split(',')]) for group in camera if group]
   self.assertEqual(len(lists),4)
   for values in lists:self.assertTrue(np.isfinite(values).all());self.assertLessEqual(values[0],800)
   previous=0
   for line in (folder/(name+'.lines')).read_text().splitlines():
    start,end,text=line.split('|',2);start,end=int(start),int(end)
    self.assertGreaterEqual(start,previous);self.assertLess(start,end);self.assertLessEqual(end,duration*1000);self.assertLess(len(text),256);previous=end

if __name__=='__main__':unittest.main()
