"""Append the reference's smaller statue and give both sculptures mesh collision.

Keep the existing Face of Liberty building/large sculpture and its rasters.
The reference's small statue is a distinct 656-triangle part of kb_scrap_6.
"""
import json,struct
import numpy as np
from update_beta_packages import Bundle,ROOT,BASE,BUNDLE
from beta_bundle import original,digest
from retarget_lcs_peds import chunks,encode
from import_gta3d import geometries,textures,dictionary,repair_legacy_clump,texture_names
from integrate_sprp import mesh_collision
from fix_portland_surfaces import split_collision
from prepare_feature_options import IDS,render_template
from geometry_materials import canonical_model

SOURCE=BUNDLE/'sources/rnc-selected/modloader/City & Roads/Portland/City'

def filter_geometry(data):
 root=list(chunks(data))[0];parts=list(chunks(root[2]));glist=next(p for k,v,p in parts if k==26)
 gk,gv,geometry=next((k,v,p) for k,v,p in chunks(glist) if k==15)
 entries=list(chunks(geometry));raw=next(p for k,v,p in entries if k==1)
 flags,nt,nv,nm=struct.unpack_from('<4I',raw);assert nm==1
 v,uv,t,ids,mats=next(iter(geometries(data).values()));pts=v[t]
 mask=(pts[:,:,0].min(1)>-73)&(pts[:,:,0].max(1)<-65)&(pts[:,:,1].min(1)>-15)&(pts[:,:,1].max(1)<-7)&(pts[:,:,2].min(1)>-54)&(pts[:,:,2].max(1)<-43)
 assert int(mask.sum())==656
 version=(((gv>>14)&0x3ff00)+0x30000|((gv>>16)&0x3f)) if gv&0xffff0000 else gv<<8
 head=28 if version<0x34000 else 16
 nuv=(flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0)
 pos=head;arrays=[]
 if flags&8:arrays.append((pos,4));pos+=nv*4
 for _ in range(nuv):arrays.append((pos,8));pos+=nv*8
 triangles=np.frombuffer(raw,'<u2',nt*4,pos).reshape(-1,4).copy()[mask]
 used=np.unique(triangles[:,[0,1,3]]).astype(np.int64);remap=np.full(nv,-1);remap[used]=np.arange(len(used))
 for col in (0,1,3):triangles[:,col]=remap[triangles[:,col]]
 morph=pos+nt*8;hasv,hasn=struct.unpack_from('<II',raw,morph+16);assert hasv
 selected=v[used];center=(selected.min(0)+selected.max(0))/2;radius=np.linalg.norm(selected-center,axis=1).max()
 header=bytearray(raw[:head]);struct.pack_into('<II',header,4,len(triangles),len(used))
 newraw=bytes(header)+b''.join(b''.join(raw[offset+i*width:offset+(i+1)*width] for i in used) for offset,width in arrays)
 newraw+=triangles.astype('<u2').tobytes()+struct.pack('<4fII',*center,radius,hasv,hasn)
 points=morph+24;newraw+=b''.join(raw[points+i*12:points+(i+1)*12] for i in used)
 if hasn:
  points+=nv*12;newraw+=b''.join(raw[points+i*12:points+(i+1)*12] for i in used)
 groups={}
 for a,b,material,c in triangles:groups.setdefault(int(material),[]).extend((int(b),int(a),int(c)))
 binmesh=struct.pack('<III',0,len(groups),len(triangles)*3)+b''.join(struct.pack('<II',len(ix),mat)+struct.pack('<%dI'%len(ix),*ix) for mat,ix in sorted(groups.items()))
 # Rename the appended material's rasters so the existing statue stays intact.
 def rename(k,v,p):
  if k in (8,7,6):
   out=[];first=True
   for ck,cv,cp in chunks(p):
    if k==6 and ck==2 and first:
     name=cp.split(b'\0')[0].decode();name='rncsm_'+name
     cp=name.encode()+b'\0';cp+=bytes(-len(cp)%4);first=False
    out.append(rename(ck,cv,cp))
   p=b''.join(out)
  return encode(k,v,p)
 output=[]
 for k,v,p in entries:
  if k==1:p=newraw
  if k==3:p=b''.join(encode(ek,ev,ep) for ek,ev,ep in chunks(p) if ek!=0x50e)+encode(0x50e,gv,binmesh)
  output.append(rename(k,v,p))
 return encode(15,gv,b''.join(output)),dict(triangles=656,vertices=len(used),local_bounds=[selected.min(0).tolist(),selected.max(0).tolist()])

def merge_geometry(large,small):
 # Static map loading stores one atomic per LOD slot. Two atomics at LOD 0
 # overwrite one another, so append the small statue inside the original mesh.
 def unpack(blob):
  k,version,body=list(chunks(blob))[0];entries=list(chunks(body));raw=next(p for k,v,p in entries if k==1)
  flags,nt,nv,nm=struct.unpack_from('<4I',raw);assert nm==1
  rw=(((version>>14)&0x3ff00)+0x30000|((version>>16)&0x3f)) if version&0xffff0000 else version<<8
  head=28 if rw<0x34000 else 16;pos=head;arrays=[]
  if flags&8:arrays.append(raw[pos:pos+nv*4]);pos+=nv*4
  nuv=(flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0)
  for _ in range(nuv):arrays.append(raw[pos:pos+nv*8]);pos+=nv*8
  tri=np.frombuffer(raw,'<u2',nt*4,pos).reshape(-1,4).copy();pos+=nt*8
  hasv,hasn=struct.unpack_from('<II',raw,pos+16);assert hasv==1
  points=raw[pos+24:pos+24+nv*12];normals=raw[pos+24+nv*12:pos+24+nv*24] if hasn else b''
  mats=list(chunks(next(p for k,v,p in entries if k==8)));material=[(k,v,p) for k,v,p in mats if k==7]
  return version,entries,raw[:head],flags,nt,nv,arrays,tri,points,normals,material,mats[0][1]
 av,ae,ah,af,at,an,aa,atr,ap,ann,am,amv=unpack(large)
 bv,be,bh,bf,bt,bn,ba,btr,bp,bnn,bm,bmv=unpack(small)
 assert af==bf and bool(ann)==bool(bnn) and len(aa)==len(ba) and an+bn<65536
 for col in (0,1,3):btr[:,col]+=an
 btr[:,2]+=len(am);tri=np.concatenate((atr,btr));header=bytearray(ah);struct.pack_into('<II',header,4,at+bt,an+bn)
 points=ap+bp;vertices=np.frombuffer(points,'<f4').reshape(-1,3);center=(vertices.min(0)+vertices.max(0))/2;radius=np.linalg.norm(vertices-center,axis=1).max()
 raw=bytes(header)+b''.join(a+b for a,b in zip(aa,ba))+tri.astype('<u2').tobytes()+struct.pack('<4fII',*center,radius,1,int(bool(ann)))+points+ann+bnn
 mats=am+bm;matlist=encode(1,amv,struct.pack('<I',len(mats))+struct.pack('<%di'%len(mats),*([-1]*len(mats))))+b''.join(encode(k,v,p) for k,v,p in mats)
 groups={}
 for a,b,mat,c in tri:groups.setdefault(int(mat),[]).extend((int(b),int(a),int(c)))
 binmesh=struct.pack('<III',0,len(groups),len(tri)*3)+b''.join(struct.pack('<II',len(ix),mat)+struct.pack('<%dI'%len(ix),*ix) for mat,ix in sorted(groups.items()))
 out=[]
 for k,v,p in ae:
  if k==1:p=raw
  if k==8:p=matlist
  if k==3:p=b''.join(encode(ek,ev,ep) for ek,ev,ep in chunks(p) if ek!=0x50e)+encode(0x50e,av,binmesh)
  out.append(encode(k,v,p))
 return encode(15,av,b''.join(out))

def main():
 b=Bundle();members=b.members('beta');retained=BUNDLE/'sources/liberty-statues';retained.mkdir(parents=True,exist_ok=True)
 before=retained/'original-kb_scrap_6.dff'
 if not before.exists():before.write_bytes(members['kb_scrap_6.dff'])
 old=canonical_model(repair_legacy_clump(before.read_bytes()));small,details=filter_geometry(canonical_model(repair_legacy_clump((SOURCE/'kb_scrap_6.dff').read_bytes())))
 root=list(chunks(old))[0];parts=list(chunks(root[2]));out=[]
 for k,v,p in parts:
  if k==26:
   gp=list(chunks(p));assert struct.unpack_from('<I',gp[0][2])[0]==1
   p=b''.join(merge_geometry(encode(a,c,d),small) if a==15 else encode(a,c,d) for a,c,d in gp)
  out.append(encode(k,v,p))
 model=encode(16,root[1],b''.join(out))
 members['kb_scrap_6.dff']=model
 own=textures(members['avery.txd']);source=textures((SOURCE/'avery.txd').read_bytes())
 for name,native in source.items():
  k,v,p=list(chunks(native))[0];sub=[]
  for ck,cv,cp in chunks(p):
   if ck==1:cp=cp[:8]+('rncsm_'+name).encode().ljust(32,b'\0')+cp[40:]
   sub.append(encode(ck,cv,cp))
  own['rncsm_'+name]=encode(k,v,b''.join(sub))
 required=texture_names(model)-own.keys();generic=textures(original(BASE,'models/generic.txd'))
 assert required<=generic.keys(),required-generic.keys()
 own.update({n:generic[n] for n in required})
 members['avery.txd']=dictionary(own);b.save_members('beta',members)
 collision,counts=mesh_collision('kb_scrap_6',model)
 # Sculpture-only mode uses the original-map COL; BetaMap uses its composed COL.
 globalpath=next(k for k in b.rows if k.lower()=='data/maps/comnbtm/comnbtm.col')
 records=split_collision(b.load(globalpath));records[b'kb_scrap_6']=collision
 b.store(globalpath,b''.join(records.values()),b.rows[globalpath].get('base'))
 path=next(line.split(maxsplit=2)[2].replace('\\','/').lower() for line in b.load('data/gta3dmap.dat').decode('latin1').splitlines() if line.upper().startswith('COLFILE ') and line.lower().replace('\\','/').endswith('/comnbtm.col'))
 records=split_collision(b.load(path));records[b'kb_scrap_6']=collision
 retail=split_collision(original(BASE,'data/maps/comnbtm/comnbtm.col'))[b'kb_scrap_6']
 spans=[]
 for name,record in records.items():
  off=retail if name==b'kb_scrap_6' else record;feature=IDS['Sculpture'] if name==b'kb_scrap_6' else IDS['GTA3DMap']
  spans.append(struct.pack('<III',feature,len(record),len(off))+record+off)
 template=b'BFT1'+b''.join(spans)
 assert render_template(template,lambda f:True)==b''.join(records.values())
 b.store(path,b''.join(records.values()),'data/maps/comnbtm/comnbtm.col')
 b.store('features/templates/'+path+'.bin',template,'data/maps/comnbtm/comnbtm.col')
 b.finish();report=dict(package='Sculpture',model='kb_scrap_6',large_statue_preserved=True,static_atomic_count=1,small_statue=details,
   combined_sha256=digest(model),collision=counts,collision_sha256=digest(collision),collision_paths=[globalpath,path],sculpture_off_uses_retail_collision=True,
   source='Race n Chase / Open Beta Portland City kb_scrap_6 variant; small sculpture only')
 (BUNDLE/'liberty-statues.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
