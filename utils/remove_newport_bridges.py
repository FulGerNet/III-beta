"""Remove only Newport's three skybridges from the Beta model and collision."""
from pathlib import Path
import json,struct,gzip
import numpy as np
from beta_bundle import original,delta,digest
from retarget_lcs_peds import chunks,encode
ROOT=Path(__file__).resolve().parents[1]
BANDS=((-34.5,-29.7),(-4.1,.7),(26.0,30.9))
def bridge_mask(points):
 points=np.asarray(points)
 xy=(np.abs(points[:,:,0]).max(axis=1)<12)&(np.abs(points[:,:,1]).max(axis=1)<10)
 z=np.zeros(len(points),dtype=bool)
 for low,high in BANDS:z|=(points[:,:,2].min(axis=1)>=low)&(points[:,:,2].max(axis=1)<=high)
 return xy&z

def remove_mesh(data):
 root=list(chunks(data));parts=list(chunks(root[0][2]));rebuilt=[];removed=0;counts=[0,0,0]
 for k,v,p in parts:
  if k==26:
   geos=[]
   for gk,gv,gp in chunks(p):
    if gk==15:
     entries=list(chunks(gp));raw=next(p for k,v,p in entries if k==1)
     flags,nt,nv,nm=struct.unpack_from('<4I',raw)
     uv=(flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0)
     start=28+(nv*4 if flags&8 else 0)+nv*8*uv
     rows=np.frombuffer(raw,dtype='<u2',count=nt*4,offset=start).reshape(-1,4).copy()
     verts=np.frombuffer(raw,dtype='<f4',count=nv*3,offset=start+nt*8+24).reshape(-1,3)
     points=verts[rows[:,[1,0,3]]];mask=bridge_mask(points)
     for i,(low,high) in enumerate(BANDS):counts[i]+=int(np.count_nonzero(mask&(points[:,:,2].mean(axis=1)>=low)&(points[:,:,2].mean(axis=1)<=high)))
     removed+=int(mask.sum());rows=rows[~mask]
     newraw=bytearray(raw[:start]+rows.astype('<u2').tobytes()+raw[start+nt*8:])
     struct.pack_into('<I',newraw,0,flags&~1);struct.pack_into('<I',newraw,4,len(rows))
     groups={}
     for a,b,material,c in rows:groups.setdefault(int(material),[]).extend((int(b),int(a),int(c)))
     binmesh=struct.pack('<III',0,len(groups),len(rows)*3)+b''.join(struct.pack('<II',len(ix),mat)+struct.pack('<%dI'%len(ix),*ix) for mat,ix in sorted(groups.items()))
     sub=[]
     for sk,sv,sp in entries:
      if sk==1:sp=newraw
      if sk==3:
       ext=[encode(ek,ev,ep) for ek,ev,ep in chunks(sp) if ek!=0x50e]
       sp=b''.join(ext)+encode(0x50e,gv,binmesh)
      sub.append(encode(sk,sv,sp))
     gp=b''.join(sub)
    geos.append(encode(gk,gv,gp))
   p=b''.join(geos)
  rebuilt.append(encode(k,v,p))
 assert counts==[16,16,16],counts
 return encode(root[0][0],root[0][1],b''.join(rebuilt)),counts

def remove_collision(data):
 pos=0;output=[];removed_tri=removed_box=0;found=0
 while pos<len(data):
  magic,size=struct.unpack_from('<4sI',data,pos);assert magic==b'COLL'
  record=data[pos+8:pos+8+size];name=record[:22].split(b'\0')[0].decode().lower()
  if name=='block4_scraperl0':
   found+=1;offset=24+40
   spheres=struct.unpack_from('<I',record,offset)[0];offset+=4+spheres*20
   lines=struct.unpack_from('<I',record,offset)[0];offset+=4;assert lines==0
   boxcount=struct.unpack_from('<I',record,offset)[0];boxstart=offset;offset+=4
   boxes=[record[offset+i*28:offset+(i+1)*28] for i in range(boxcount)];offset+=boxcount*28
   keep=[]
   for box in boxes:
    bounds=np.frombuffer(box,dtype='<f4',count=6).reshape(1,2,3)
    if bridge_mask(bounds)[0]:removed_box+=1
    else:keep.append(box)
   nv=struct.unpack_from('<I',record,offset)[0];vstart=offset;offset+=4
   verts=np.frombuffer(record,dtype='<f4',count=nv*3,offset=offset).reshape(-1,3);offset+=nv*12
   nt=struct.unpack_from('<I',record,offset)[0];tstart=offset;offset+=4
   faces=np.frombuffer(record,dtype='<u4',count=nt*4,offset=offset).reshape(-1,4).copy()
   mask=bridge_mask(verts[faces[:,:3]]);removed_tri+=int(mask.sum())
   record=record[:boxstart]+struct.pack('<I',len(keep))+b''.join(keep)+record[vstart:tstart]+struct.pack('<I',int((~mask).sum()))+faces[~mask].astype('<u4').tobytes()+record[offset+nt*16:]
  output.append(struct.pack('<4sI',magic,len(record))+record);pos+=8+size
 assert found==1
 return b''.join(output),dict(triangles=removed_tri,boxes=removed_box)

def integrate(base,bundle):
 manifestpath=bundle/'manifest.json';manifest=json.loads(manifestpath.read_text())
 colpath=next((e['path'] for e in manifest['files'] if e['path'].lower()=='data/maps/comnbtm/comnbtm.col'),'data/maps/comnbtm/comnbtm.col')
 entries={e['path']:e for e in manifest['files'] if e['path'].lower()!=colpath.lower() or e['path']==colpath}
 model,counts=remove_mesh(original(base,'img:block4_scraperl0.dff'))
 current=ROOT/'artifacts/re3beta-win64-selettore'/colpath
 collision,removed=remove_collision(current.read_bytes() if current.exists() else original(base,colpath))
 imported=[]
 def store(path,data,reference):
  source=original(base,reference);asset='patches/'+path+'.json.gz'
  target=bundle/asset;target.parent.mkdir(parents=True,exist_ok=True)
  target.write_bytes(gzip.compress(json.dumps(dict(operations=delta(source,data))).encode(),mtime=0))
  entries[path]=dict(path=path,sha256=digest(data),size=len(data),base=reference,base_sha256=digest(source),asset=asset)
  imported.append(path)
 store('archive-members/newportbeta/block4_scraperl0.dff',model,'img:block4_scraperl0.dff')
 store(colpath,collision,colpath)
 archive=dict(path='models/newportbeta/towers',members=[dict(name='block4_scraperl0.dff',path=imported[0])])
 manifest['files']=list(entries.values());manifest['archives']=[a for a in manifest['archives'] if a['path']!=archive['path']]+[archive]
 manifestpath.write_text(json.dumps(manifest,indent=2)+'\n')
 report=dict(model=2182,name='block4_scraperl0',placement=[238.968,-867.503,102.713],removed_render_triangles=counts,removed_collision=removed,files=imported,archive=archive)
 (bundle/'newport-bridges.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2))
if __name__=='__main__':integrate(ROOT.parent/'gta3pcdata',ROOT/'beta-assets')
