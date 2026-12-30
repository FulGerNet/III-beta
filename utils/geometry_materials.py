"""Read authoritative triangle-list binmeshes from legacy RenderWare exports."""
import struct
from collections import defaultdict, deque
import numpy as np
from retarget_lcs_peds import chunks, encode

def layout(payload, version):
 entries=list(chunks(payload));raw=next(p for k,v,p in entries if k==1)
 flags,nt,nv,nm=struct.unpack_from('<4I',raw)
 rw=(((version>>14)&0x3ff00)+0x30000|((version>>16)&0x3f)) if version&0xffff0000 else version<<8
 head=28 if rw<0x34000 else 16
 nuv=(flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0)
 offset=head+(nv*4 if flags&8 else 0)+nv*8*nuv
 return entries,raw,flags,nt,nv,head,offset

def restore_material_ids(payload,version):
 def key(t):
  a,b,c=map(int,t)
  return min((a,b,c),(b,c,a),(c,a,b))
 entries,raw,flags,nt,nv,head,offset=layout(payload,version)
 tri=np.frombuffer(raw,'<u2',nt*4,offset).reshape(-1,4).copy()
 bins=[p for k,v,ext in entries if k==3 for k,v,p in chunks(ext) if k==0x50e]
 if not bins:return payload
 blob=bins[0];mode,n,total=struct.unpack_from('<III',blob);assert mode==0
 groups=defaultdict(deque);pos=12
 for _ in range(n):
  count,mat=struct.unpack_from('<II',blob,pos);pos+=8;assert count%3==0
  for t in np.frombuffer(blob,'<u4',count,pos).reshape(-1,3):groups[key(t)].append(mat)
  pos+=count*4
 assert pos==len(blob) and total==nt*3
 for t in tri:
  triangle=key(t[[1,0,3]]);assert groups[triangle],triangle
  t[2]=groups[triangle].popleft()
 assert all(not q for q in groups.values())
 raw=raw[:offset]+tri.astype('<u2').tobytes()+raw[offset+nt*8:]
 return b''.join(encode(k,v,raw if k==1 else p) for k,v,p in entries)

def canonical_model(data):
 def visit(blob):
  return b''.join(encode(k,v,restore_material_ids(p,v) if k==15 else visit(p) if k in (16,26) else p) for k,v,p in chunks(blob))
 return visit(data)
