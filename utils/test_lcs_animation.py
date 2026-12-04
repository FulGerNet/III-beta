"""Exercise converted LCS rigid meshes with the game's actual walk/run keys."""
from pathlib import Path
import struct,unittest
import numpy as np
from prepare_buskers import _read_npc
from retarget_lcs_peds import chunks,skin_data,BONE_NAMES
ROOT=Path(__file__).resolve().parents[1]
def blocks(data):
 pos=0
 while pos+8<=len(data):
  tag,size=struct.unpack_from('<4sI',data,pos);start=pos+8
  if start+size>len(data):raise ValueError('Truncated IFP')
  yield tag,data[start:start+size];pos=start+(size+3)//4*4
def animations(path):
 root=next(p for k,p in blocks(path.read_bytes()) if k==b'ANPK');parts=list(blocks(root));result={};name=None
 for tag,data in parts:
  if tag==b'NAME':name=data.split(b'\0')[0].decode().lower()
  if tag!=b'DGAN':continue
  sequences={}
  for tag,cpan in blocks(data):
   if tag!=b'CPAN':continue
   seq=list(blocks(cpan));header=seq[0][1];bone=header[:24].split(b'\0')[0].decode().lower();count=struct.unpack_from('<I',header,28)[0]
   if not count:continue
   kind,raw=seq[1];width={b'KR00':5,b'KRT0':8,b'KRTS':11}[kind]
   keys=np.frombuffer(raw,dtype='<f4',count=count*width).reshape(count,width)
   sequences[bone]=(kind,keys)
  result[name]=sequences
 return result
def rotation(q):
 # LoadAnimFile conjugates IFP quaternions before the frame update.
 x,y,z,w=q*np.array([-1,-1,-1,1]);n=np.linalg.norm([x,y,z,w]);x,y,z,w=np.array([x,y,z,w])/n
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                  [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                  [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def pose_skin(data,sequences,fraction):
 parts=list(chunks(next(p for k,v,p in chunks(data) if k==16)))
 geometry=next(p for k,v,p in chunks(next(p for k,v,p in parts if k==26)) if k==15)
 _,inverses,indices,weights,_,_=skin_data(geometry)
 frames=_read_npc(data);vertices=frames[0]['geometry']['vertices']
 tables=[ep for k,v,p in chunks(next(p for k,v,p in parts if k==14)) if k==3
         for ek,ev,ep in chunks(p) if ek==0x11e and struct.unpack_from('<I',ep,8)[0]>0]
 table=np.frombuffer(tables[0],dtype='<u4',offset=20).reshape(-1,3)
 assert table[:,0].tolist()==list(range(16))
 parents=[-1];parent=0;stack=[0]
 for i in range(1,16):
  parents.append(parent);flags=int(table[i,2])
  if flags&2:stack.append(parent)
  parent=stack.pop() if flags&1 else i
 duration=max(k[-1,-1] for kind,k in sequences.values());time=duration*fraction;worlds=[];centres={}
 for i,name in enumerate(BONE_NAMES):
  bind=np.linalg.inv(inverses[i]);local=np.eye(4)
  local[:3,3]=(inverses[parents[i]]@bind)[:3,3] if parents[i]>=0 else 0
  seq=sequences.get(name)
  if seq:
   kind,keys=seq;key=keys[np.argmin(np.abs(keys[:,-1]-time))];local[:3,:3]=rotation(key[:4])
   if kind!=b'KR00':local[:3,3]=key[4:7]
  world=worlds[parents[i]]@local if parents[i]>=0 else local;worlds.append(world)
 xyz=np.zeros_like(vertices,dtype=float)
 for bone in range(16):
  factor=np.sum(weights*(indices==bone),axis=1)
  transform=worlds[bone]@inverses[bone]
  xyz+=(vertices@transform[:3,:3].T+transform[:3,3])*factor[:,None]
 for bone in (3,6,9,10,12,13,15):
  selected=np.sum(weights*(indices==bone),axis=1)>.5
  if not np.any(selected):selected=np.sum(weights*(indices==bone),axis=1)>.1
  if np.any(selected):centres[BONE_NAMES[bone]]=xyz[selected].mean(axis=0)
 return centres
class LcsAnimation(unittest.TestCase):
 def test_walk_and_run_keep_feet_under_head(self):
  path=ROOT/'artifacts/re3beta-win64-selettore/anim/ped.ifp'
  if not path.exists():path=ROOT.parent/'gta3pcdata/anim/ped.ifp'
  if not path.exists():self.skipTest('Original pedestrian IFP not present')
  clips=animations(path)
  names=[n for n in ('walk_civi','run_civi','woman_walknorm','woman_run','idle_stance') if n in clips]
  self.assertGreaterEqual(len(names),3)
  checked=0
  for file in (ROOT/'beta-assets/files/archive-members/lcspeds').glob('*.dff'):
   if file.stem in ('lcs_107','lcs_123'):continue # static corpse variants, never ambient walkers
   data=file.read_bytes()
   for name in names:
    for phase in (0,.2,.4,.6,.8):
     centres=pose_skin(data,clips[name],phase)
     head=centres['shead'][2];foot=max(centres['sfootl'][2],centres['sfootr'][2])
     self.assertGreater(head-foot,.35,(file.name,name,phase,head,foot))
     for hand in ('srhand','slhand'):
      if hand in centres:
       # Running legitimately raises a hand with the stride; walking must relax both arms.
       margin=.1 if 'run' in name else .45
       self.assertGreater(head-centres[hand][2],margin,(file.name,name,phase,hand,centres))
     checked+=1
  print('Native IFP pose samples checked:',checked,'clips:',names)
if __name__=='__main__':unittest.main()
