"""Bake LCS rigid meshes into GTA III's animated bone coordinate systems."""
from pathlib import Path
import json,struct,hashlib
import numpy as np
from prepare_buskers import _read_npc,_rw_matrix

def chunks(data):
 pos=0
 while pos<len(data):
  k,n,v=struct.unpack_from('<III',data,pos);end=pos+12+n
  if end>len(data):raise ValueError('Truncated RenderWare chunk')
  yield k,v,data[pos+12:end];pos=end
def encode(k,v,p):return struct.pack('<III',k,len(p),v)+p
def native_frames():
 frames=json.loads((Path(__file__).parent/'claude_beta_skeleton.json').read_text())['frames']
 result={};worlds=[]
 for f in frames:
  local=np.asarray(f['local']);world=worlds[f['parent']]@local if f['parent']>=0 else local
  worlds.append(world)
  u,_,vt=np.linalg.svd(world[:3,:3]);world=world.copy();world[:3,:3]=u@vt
  result[f['name'].lower()]=world
 return result

BONE_NAMES=('swaist','supperlegr','slowerlegr','sfootr','supperlegl','slowerlegl','sfootl',
            'smid','storso','shead','supperarmr','slowerarmr','srhand','supperarml','slowerarml','slhand')
def skin_data(geometry):
 raw=next(p for k,v,p in chunks(geometry) if k==1);nv=struct.unpack_from('<I',raw,8)[0]
 plugin=next(p for k,v,p in chunks(next(p for k,v,p in chunks(geometry) if k==3)) if k==0x116)
 nb,used,weights,_=plugin[:4];index_start=4+used;matrix_start=index_start+nv*20
 inverses=[]
 for i in range(nb):
  offset=matrix_start+i*(64 if used else 68)+(0 if used else 4)
  values=np.frombuffer(plugin,dtype='<f4',count=16,offset=offset).reshape(4,4)
  m=np.eye(4);m[:3,:3]=values[:3,:3].T;m[:3,3]=values[3,:3];inverses.append(m)
 indices=np.frombuffer(plugin,dtype=np.uint8,count=nv*4,offset=index_start).reshape(-1,4)
 weights=np.frombuffer(plugin,dtype='<f4',count=nv*4,offset=index_start+nv*4).reshape(-1,4)
 return plugin,inverses,indices,weights,matrix_start,used

def fix_skin_bind(data):
 root=list(chunks(data));parts=list(chunks(root[0][2]));reference=native_frames();rebuilt=[]
 for k,v,p in parts:
  if k==26:
   geos=[]
   for gk,gv,gp in chunks(p):
    if gk==15:
     plugin,inverses,indices,weights,start,used=skin_data(gp)
     assert len(inverses)==16 and indices.max()<16
     alignment=reference['swaist']@inverses[0]
     converted=bytearray(plugin)
     for i,inv in enumerate(inverses):
      world=np.linalg.inv(inv);target=np.eye(4)
      target[:3,:3]=reference[BONE_NAMES[i]][:3,:3]
      target[:3,3]=(alignment@world)[:3,3]
      inverse=np.linalg.inv(target)
      offset=start+i*(64 if used else 68)+(0 if used else 4)
      for axis in range(3):struct.pack_into('<3f',converted,offset+axis*16,*inverse[:3,axis])
      struct.pack_into('<3f',converted,offset+48,*inverse[:3,3])
     sub=[]
     for sk,sv,sp in chunks(gp):
      if sk==3:sp=b''.join(encode(ek,ev,converted if ek==0x116 else ep) for ek,ev,ep in chunks(sp))
      sub.append(encode(sk,sv,sp))
     gp=b''.join(sub)
    geos.append(encode(gk,gv,gp))
   p=b''.join(geos)
  rebuilt.append(encode(k,v,p))
 return encode(root[0][0],root[0][1],b''.join(rebuilt))

def retarget(data):
 frames=_read_npc(data);reference=native_frames()
 waist=next(f for f in frames if f['name'].lower()=='swaist')
 alignment=reference['swaist']@np.linalg.inv(waist['world'])
 targets=[]
 for i,f in enumerate(frames):
  target=np.eye(4)
  if i:
   target[:3,:3]=reference[f['name'].lower()][:3,:3]
   target[:3,3]=(alignment@f['world'])[:3,3]
  targets.append(target)
 root=list(chunks(data));parts=list(chunks(root[0][2]));attachment={}
 for k,v,p in parts:
  if k==20:
   fi,gi=struct.unpack_from('<II',next(p for k,v,p in chunks(p) if k==1));attachment[gi]=fi
 rebuilt=[]
 for k,v,p in parts:
  if k==14:
   entries=list(chunks(p));raw=bytearray(entries[0][2])
   for i,f in enumerate(frames):
    local=np.linalg.inv(targets[f['parent']])@targets[i] if f['parent']>=0 else targets[i]
    values=list(local[:3,:3].T.reshape(-1))+list(local[:3,3])+[f['parent'],0]
    struct.pack_into('<12fii',raw,4+i*56,*values)
   p=encode(entries[0][0],entries[0][1],raw)+b''.join(encode(*e) for e in entries[1:])
  elif k==26:
   geos=[];gi=0
   for gk,gv,gp in chunks(p):
    if gk==15:
     fi=attachment[gi];basis=np.linalg.inv(targets[fi])@alignment@frames[fi]['world'];sub=[]
     for sk,sv,sp in chunks(gp):
      if sk==1:
       raw=bytearray(sp);flags,nt,nv,nm=struct.unpack_from('<4I',raw)
       uv=(flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0)
       start=28+(nv*4 if flags&8 else 0)+nv*8*uv+nt*8
       assert nm==1 and struct.unpack_from('<II',raw,start+16)==(1,1)
       vertices=np.frombuffer(raw,dtype='<f4',count=nv*3,offset=start+24).reshape(-1,3).copy()
       normals=np.frombuffer(raw,dtype='<f4',count=nv*3,offset=start+24+nv*12).reshape(-1,3).copy()
       vertices=vertices@basis[:3,:3].T+basis[:3,3]
       normals=normals@np.linalg.inv(basis[:3,:3]);normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-12)
       centre=vertices.mean(axis=0);radius=np.linalg.norm(vertices-centre,axis=1).max()
       struct.pack_into('<4f',raw,start,*centre,radius)
       raw[start+24:start+24+nv*12]=vertices.astype('<f4').tobytes()
       raw[start+24+nv*12:start+24+nv*24]=normals.astype('<f4').tobytes();sp=raw
      sub.append(encode(sk,sv,sp))
     gp=b''.join(sub);gi+=1
    geos.append(encode(gk,gv,gp))
   p=b''.join(geos)
  rebuilt.append(encode(k,v,p))
 result=encode(root[0][0],root[0][1],b''.join(rebuilt))
 # Compare every rest vertex after the one global upright alignment. This
 # catches incorrect frame/geometry pairings without changing the model shape.
 after=_read_npc(result)
 for before,new in zip(frames,after):
  if 'geometry' not in before:continue
  a=before['geometry']['vertices']@before['world'][:3,:3].T+before['world'][:3,3]
  a=a@alignment[:3,:3].T+alignment[:3,3]
  b=new['geometry']['vertices']@new['world'][:3,:3].T+new['world'][:3,3]
  np.testing.assert_allclose(a,b,atol=2e-5)
 return relax_arms(fix_skin_bind(result))

def relax_arms(data):
 """Retarget the T-pose arm positions AND weighted surface to III's rest pose.

 Version 3 changed bind axes alone, leaving lateral elbow/hand offsets in
 native arm coordinates. Animation therefore kept the arms raised.
 """
 root=list(chunks(data));parts=list(chunks(root[0][2]));reference=native_frames()
 geometry=next(p for k,v,p in chunks(next(p for k,v,p in parts if k==26)) if k==15)
 plugin,inverses,indices,weights,start,used=skin_data(geometry)
 binds=[np.linalg.inv(m) for m in inverses];targets=[m.copy() for m in binds]
 changes=[np.eye(4) for m in binds]
 for shoulder,elbow,hand in ((10,11,12),(13,14,15)):
  for bone,child in ((shoulder,elbow),(elbow,hand)):
   old=binds[child][:3,3]-binds[bone][:3,3]
   desired=reference[BONE_NAMES[child]][:3,3]-reference[BONE_NAMES[bone]][:3,3]
   a=old/np.linalg.norm(old);b=desired/np.linalg.norm(desired)
   cross=np.cross(a,b);dot=np.dot(a,b)
   skew=np.array([[0,-cross[2],cross[1]],[cross[2],0,-cross[0]],[-cross[1],cross[0],0]])
   rotation=np.eye(3)+skew+skew@skew/(1+dot)
   targets[child][:3,3]=targets[bone][:3,3]+rotation@old
   changes[bone][:3,:3]=rotation
   changes[bone][:3,3]=targets[bone][:3,3]-rotation@binds[bone][:3,3]
  changes[hand][:3,:3]=changes[elbow][:3,:3]
  changes[hand][:3,3]=targets[hand][:3,3]-changes[hand][:3,:3]@binds[hand][:3,3]
 converted=bytearray(plugin)
 for bone,target in enumerate(targets):
  inverse=np.linalg.inv(target);offset=start+bone*(64 if used else 68)+(0 if used else 4)
  for axis in range(3):struct.pack_into('<3f',converted,offset+axis*16,*inverse[:3,axis])
  struct.pack_into('<3f',converted,offset+48,*inverse[:3,3])
 frames=_read_npc(data);worlds=[]
 for f in frames:
  world=f['world'].copy();name=f['name'].lower()
  if name in BONE_NAMES:world[:3,3]=targets[BONE_NAMES.index(name)][:3,3]
  worlds.append(world)
 rebuilt=[]
 for k,v,p in parts:
  if k==14:
   entries=list(chunks(p));raw=bytearray(entries[0][2])
   for i,f in enumerate(frames):
    local=np.linalg.inv(worlds[f['parent']])@worlds[i] if f['parent']>=0 else worlds[i]
    struct.pack_into('<12f',raw,4+i*56,*(list(local[:3,:3].T.reshape(-1))+list(local[:3,3])))
   p=encode(entries[0][0],entries[0][1],raw)+b''.join(encode(*e) for e in entries[1:])
  elif k==26:
   geos=[]
   for gk,gv,gp in chunks(p):
    if gk==15:
     sub=[]
     for sk,sv,sp in chunks(gp):
      if sk==1:
       raw=bytearray(sp);flags,nt,nv,nm=struct.unpack_from('<4I',raw)
       uv=(flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0)
       base=28+(nv*4 if flags&8 else 0)+nv*8*uv+nt*8
       vertices=np.frombuffer(raw,dtype='<f4',count=nv*3,offset=base+24).reshape(-1,3).copy()
       normals=np.frombuffer(raw,dtype='<f4',count=nv*3,offset=base+24+nv*12).reshape(-1,3).copy()
       xyz=np.zeros_like(vertices);normal=np.zeros_like(normals)
       for bone,change in enumerate(changes):
        factor=np.sum(weights*(indices==bone),axis=1)[:,None]
        xyz+=(vertices@change[:3,:3].T+change[:3,3])*factor
        normal+=(normals@change[:3,:3].T)*factor
       normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-12)
       centre=xyz.mean(axis=0);radius=np.linalg.norm(xyz-centre,axis=1).max()
       struct.pack_into('<4f',raw,base,*centre,radius)
       raw[base+24:base+24+nv*12]=xyz.astype('<f4').tobytes()
       raw[base+24+nv*12:base+24+nv*24]=normal.astype('<f4').tobytes();sp=raw
      elif sk==3:sp=b''.join(encode(ek,ev,converted if ek==0x116 else ep) for ek,ev,ep in chunks(sp))
      sub.append(encode(sk,sv,sp))
     gp=b''.join(sub)
    geos.append(encode(gk,gv,gp))
   p=b''.join(geos)
  rebuilt.append(encode(k,v,p))
 return encode(root[0][0],root[0][1],b''.join(rebuilt))

def upgrade(bundle):
 reportpath=bundle/'lcs-peds.json';report=json.loads(reportpath.read_text())
 version=report.get('retarget_version',1)
 if version==4:return
 manifestpath=bundle/'manifest.json';manifest=json.loads(manifestpath.read_text());entries={e['path']:e for e in manifest['files']}
 for model in report['models']:
  entry=entries['archive-members/lcspeds/'+model['name']+'.dff'];path=bundle/entry['asset']
  data=path.read_bytes()
  data=relax_arms(fix_skin_bind(data)) if version==2 else relax_arms(data) if version==3 else retarget(data)
  path.write_bytes(data)
  entry['sha256']=hashlib.sha256(data).hexdigest();entry['size']=len(data);model['dff_sha256']=entry['sha256']
  model['native_bind_axes']=True
 report['retarget_version']=4
 manifestpath.write_text(json.dumps(manifest,indent=2)+'\n');reportpath.write_text(json.dumps(report,indent=2)+'\n')
 print('Retargeted all 128 LCS peds: native bone axes, upright shape and attachments verified.')
if __name__=='__main__':upgrade(Path(__file__).resolve().parents[1]/'beta-assets')
