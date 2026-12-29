"""Lower/round Claude's hair cap, preserving the 16-bone native hierarchy.

The edited UV atlas is retained as a source PNG. Body meshes and other texture
rasters are copied exactly; the authored Blender base is never overwritten.
"""
import json,struct
import numpy as np
from PIL import Image
from update_beta_packages import Bundle,ROOT
from beta_bundle import digest
from retarget_lcs_peds import chunks,encode
from prepare_buskers import _read_npc
from import_gta3d import textures,dictionary,chunk

BASE=ROOT/'beta-assets/sources/claudebetatofix/fixed'
SOURCE=ROOT/'beta-assets/sources/claudebeta-head-v030/claudebeta_head.png'

def head_index(parts):
 frames=list(chunks(next(p for k,v,p in parts if k==14)))
 names=[next(p for k,v,p in chunks(ext) if k==0x253f2fe).split(b'\0')[0].decode() for k,v,ext in frames[1:]]
 for k,v,p in parts:
  if k==20:
   fi,gi=struct.unpack_from('<II',next(p for k,v,p in chunks(p) if k==1))
   if names[fi]=='Shead':return gi
 raise ValueError('Missing head')

def geometry(data):
 frame=next(f for f in _read_npc(data) if f['name']=='Shead')
 root=list(chunks(data));parts=list(chunks(root[0][2]));index=head_index(parts)
 geos=list(chunks(next(p for k,v,p in parts if k==26)))
 geo=[p for k,v,p in geos if k==15][index];children=list(chunks(geo))
 raw=bytearray(children[0][2]);flags,nt,nv,nm=struct.unpack_from('<4I',raw)
 assert flags==0x10036 and nm==1
 vertex_offset=28+nv*8+nt*8+24
 old=np.frombuffer(raw,'<f4',nv*3,vertex_offset).reshape(-1,3).copy()
 world=old@frame['world'][:3,:3].T+frame['world'][:3,3]
 before=world.copy();top=world[:,2].max();cap=np.clip((world[:,2]-(top-.065))/.065,0,1)
 # Reduce the pointed quiff and broaden the upper silhouette slightly,
 # keeping the eyes, nose, jaw, neck attachment and original bind pose.
 centre=(world[:,0].min()+world[:,0].max())*.5
 world[:,0]=centre+(world[:,0]-centre)*(1+.065*cap)
 world[:,2]-=.015*cap*cap
 back=np.clip((.025-world[:,1])/.08,0,1)
 world[:,1]-=.004*cap*back
 inv=np.linalg.inv(frame['world'])
 new=world@inv[:3,:3].T+inv[:3,3]
 raw[vertex_offset:vertex_offset+nv*12]=new.astype('<f4').tobytes()
 # Smooth normals across duplicate UV vertices only on the altered hair cap.
 rows=np.frombuffer(raw,'<u2',nt*4,28+nv*8).reshape(-1,4);tris=rows[:,[1,0,3]]
 normals=np.zeros_like(new)
 face=np.cross(new[tris[:,1]]-new[tris[:,0]],new[tris[:,2]]-new[tris[:,0]])
 for corner in range(3):np.add.at(normals,tris[:,corner],face)
 groups={}
 for i,p in enumerate(np.round(new,5)):groups.setdefault(tuple(p),[]).append(i)
 for ids in groups.values():normals[ids]=normals[ids].sum(axis=0)
 lengths=np.linalg.norm(normals,axis=1);valid=lengths>1e-10;normals[valid]/=lengths[valid,None]
 old_norm=np.frombuffer(raw,'<f4',nv*3,vertex_offset+nv*12).reshape(-1,3).copy()
 change=(cap>0)&valid;old_norm[change]=normals[change]
 raw[vertex_offset+nv*12:vertex_offset+nv*24]=old_norm.astype('<f4').tobytes()
 centre3=new.mean(axis=0);radius=np.linalg.norm(new-centre3,axis=1).max()
 struct.pack_into('<4f',raw,vertex_offset-24,*centre3,radius)
 newgeo=b''.join(encode(k,v,bytes(raw) if k==1 else p) for k,v,p in children)
 result=[];gindex=0
 for k,v,p in geos:
  if k==15:
   if gindex==index:p=newgeo
   gindex+=1
  result.append(encode(k,v,p))
 newlist=b''.join(result)
 output=encode(16,root[0][1],b''.join(encode(k,v,newlist if k==26 else p) for k,v,p in parts))
 assert np.allclose(before[cap==0],world[cap==0],atol=1e-7)
 return output,dict(changed_vertices=int(change.sum()),vertices=nv,cap_lowering_metres=.015,body_meshes_preserved=15,skeleton_preserved=True)

def prepare():
 b=Bundle();before=b.members('claudebeta')
 source=(BASE/'player.dff').read_bytes();dff,report=geometry(source)
 entries=textures((BASE/'player.txd').read_bytes());image=Image.open(SOURCE).convert('RGBA')
 width,height=image.size;pixels=image.tobytes('raw','BGRA')
 header=struct.pack('<II',8,0x1102)+b'claudebeta_head'.ljust(32,b'\0')+bytes(32)+struct.pack('<IIHHBBBBI',0x500,0,width,height,32,1,4,0,len(pixels))
 entries['claudebeta_head']=chunk(21,chunk(1,header+pixels)+chunk(3,b''));txd=dictionary(entries)
 members=dict(before)
 for n in ('player.dff','playerp.dff'):
  assert n in members;members[n]=dff
 for n in ('player.txd','playerp.txd'):
  assert n in members;members[n]=txd
 b.save_members('claudebeta',members);b.finish()
 report.update(source_sha256=digest(source),texture_sha256=digest(SOURCE.read_bytes()),members={n:digest(v) for n,v in members.items()},interpretation='Low taper and rounded shorter cap inspired by the requested Mafia NPC reference; not claimed to be a recovered original beta model')
 (ROOT/'beta-assets/claude-head-v030.json').write_text(json.dumps(report,indent=2)+'\n')
 print('Claude head rebuilt:',report)

if __name__=='__main__':prepare()
