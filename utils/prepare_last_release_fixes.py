"""Reproducible, narrowly scoped bat, school grille and bank-intro repairs."""
import json,struct
import numpy as np
from update_beta_packages import Bundle,ROOT,BASE,BUNDLE
from beta_bundle import original,digest
from import_gta3d import textures,dictionary,trim,repair_legacy_clump,geometries
from retarget_lcs_peds import chunks,encode
from install_claude_user_head import parts,geometry_list
from geometry_materials import canonical_model,layout
from complete_liberty_statues import merge_geometry

SOURCE=ROOT.parent/'da aggiungere/Grand_Theft_Auto_3D_-_Back_to_the_Streets_Build/gta3d_3-1-2019/models'
RETAIN=BUNDLE/'sources/last-release-fixes'

def retained(name,data):
 path=RETAIN/name;path.parent.mkdir(parents=True,exist_ok=True)
 if not path.exists():path.write_bytes(data)
 return path.read_bytes()

def geometry_index(data,name):
 p=parts(data);fl=list(chunks(next(p for k,v,p in p if k==14)))
 names=[next(p for k,v,p in chunks(ext) if k==0x253f2fe).split(b'\0')[0].decode().lower() for k,v,ext in fl[1:]]
 for k,v,p in p:
  if k==20:
   fi,gi=struct.unpack_from('<II',next(p for k,v,p in chunks(p) if k==1))
   if names[fi]==name:return gi
 raise ValueError(name)

def replace_geometry(data,index,payload):
 root=list(chunks(data))[0];out=[]
 for k,v,p in parts(data):
  if k==26:
   i=-1;sub=[]
   for a,c,e in chunks(p):
    if a==15:i+=1
    sub.append(encode(a,c,payload if a==15 and i==index else e))
   p=b''.join(sub)
  out.append(encode(k,v,p))
 return encode(16,root[1],b''.join(out))

def select_weapon(data,bone,raster,target_flags):
 data=canonical_model(trim(data));idx=geometry_index(data,bone)
 p=geometry_list(data)[idx]
 # Geometry chunks in this clump share the same version.
 gl=next(p for k,v,p in parts(data) if k==26)
 ver=[v for k,v,p in chunks(gl) if k==15][idx]
 entries,raw,flags,nt,nv,head,offset=layout(p,ver)
 geo=geometries(data)[bone];mat=next(i for i,m in enumerate(geo[4]) if m[0]==raster)
 tri=np.frombuffer(raw,'<u2',nt*4,offset).reshape(-1,4).copy();tri=tri[tri[:,2]==mat]
 assert len(tri)>0
 tri[:,2]=0
 used=np.unique(tri[:,[0,1,3]]);remap=np.full(nv,-1);remap[used]=np.arange(len(used))
 for c in (0,1,3):tri[:,c]=remap[tri[:,c]]
 widths=([4] if flags&8 else [])+[8]*((flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0))
 assert (flags&~2)==(target_flags&~2)
 header=bytearray(raw[:head]);struct.pack_into('<III',header,0,target_flags,len(tri),len(used))
 out=bytes(header);pos=head
 for width in widths:
  out+=b''.join(raw[pos+int(i)*width:pos+(int(i)+1)*width] for i in used);pos+=nv*width
 morph=offset+nt*8;hasv,hasn=struct.unpack_from('<II',raw,morph+16);assert hasv
 pts=geo[0][used];center=(pts.min(0)+pts.max(0))/2;radius=np.linalg.norm(pts-center,axis=1).max()
 out+=tri.astype('<u2').tobytes()+struct.pack('<4fII',*center,radius,hasv,hasn)
 pos=morph+24
 for _ in range(1+bool(hasn)):
  out+=b''.join(raw[pos+int(i)*12:pos+(int(i)+1)*12] for i in used);pos+=nv*12
 ids=tri[:,[1,0,3]].astype('<u4').tobytes()
 bm=struct.pack('<IIIII',0,1,len(tri)*3,len(tri)*3,0)+ids
 result=[]
 for k,v,p in entries:
  if k==1:p=out
  if k==8:
   material=list(chunks(p));items=[(a,c,e) for a,c,e in material if a==7]
   assert struct.unpack_from('<I',material[0][2])[0]==len(items)
   a,c,e=items[mat];p=encode(1,material[0][1],struct.pack('<Ii',1,-1))+encode(a,c,e)
  if k==3:p=b''.join(encode(a,c,e) for a,c,e in chunks(p) if a!=0x50e)+encode(0x50e,ver,bm)
  result.append(encode(k,v,p))
 return encode(15,ver,b''.join(result)),len(tri)

def attach(model,donor,raster):
 model=canonical_model(trim(model));i=geometry_index(model,'srhand');payload=geometry_list(model)[i]
 version=[v for k,v,p in chunks(next(p for k,v,p in parts(model) if k==26)) if k==15][i]
 flags=struct.unpack_from('<I',next(p for k,v,p in chunks(payload) if k==1))[0]
 weapon,count=select_weapon(donor,'srhand',raster,flags)
 merged=merge_geometry(encode(15,version,payload),weapon)
 return replace_geometry(model,i,list(chunks(merged))[0][2]),count

def main():
 b=Bundle();report={}
 # Preserve every retail weapon except the explicitly selected bat geometry.
 donor=retained('gta3d-weapons.dff',repair_legacy_clump((SOURCE/'Generic/weapons.dff').read_bytes()))
 base=original(BASE,'models/generic/weapons.dff');i=geometry_index(base,'bat_l0');j=geometry_index(donor,'bat_l0')
 bat=replace_geometry(base,i,geometry_list(donor)[j]);b.store('models/generic/weapons.dff',bat,'models/generic/weapons.dff')
 raster=textures(retained('gta3d-misc.txd',(SOURCE/'misc.txd').read_bytes()))['bat_all']
 for cars in (0,1):
  path=f'features/misc-{cars}1/models/misc.txd';own=textures(b.load(path));own['bat_all']=raster;b.store(path,dictionary(own),'models/misc.txd')
 b.store('models/misc.txd',b.load('features/misc-11/models/misc.txd'),'models/misc.txd')
 report['bat']={'package':'WeaponTextures','model_sha256':digest(bat),'raster':'bat_all','other_weapon_geometries':'retail unchanged'}
 # Grille UVs formerly sampled the whole carbits atlas, including its headlamp.
 m=b.members('beta');school=canonical_model(trim(retained('school-before.dff',m['school.dff'])))
 i=geometry_index(school,'chassis_hi');payload=geometry_list(school)[i]
 ver=[v for k,v,p in chunks(next(p for k,v,p in parts(school) if k==26)) if k==15][i]
 entries,raw,flags,nt,nv,head,offset=layout(payload,ver);raw=bytearray(raw)
 g=geometries(school)['chassis_hi'];mat=next(i for i,x in enumerate(g[4]) if x[0]=='carbits64a')
 faces=g[2][g[3]==mat];assert len(faces)==2
 used=np.unique(faces);assert len(used)==4 and (g[0][used,1]>4.7).all()
 uvpos=head+(nv*4 if flags&8 else 0)
 for vertex in used:
  u,v=struct.unpack_from('<2f',raw,uvpos+int(vertex)*8)
  assert 0.99<=u<=2.01
  struct.pack_into('<2f',raw,uvpos+int(vertex)*8,0.02+(u-1)*0.46,v)
 school=replace_geometry(school,i,b''.join(encode(k,v,bytes(raw) if k==1 else p) for k,v,p in entries));m['school.dff']=school
 report['school']={'package':'SchoolBus','grille_triangles':2,'uv_vertices':4,'model_sha256':digest(school),'positions_collision_lights':'unchanged'}
 # Separate archive aliases keep guns out of gameplay and other Claude scenes.
 claude=b.members('claudebeta');armed,count=attach(claude['playerp.dff'],original(BASE,'img:playerx.dff'),'shot_all')
 claude['betplay.dff']=armed;own=textures(claude['playerp.txd']);own['shot_all']=textures(original(BASE,'models/misc.txd'))['shot_all'];claude['betplay.txd']=dictionary(own)
 armed2,count2=attach(retained('colrob-before.dff',m['colrob.dff']),original(BASE,'img:colrob.dff'),'colt_all')
 m['betrob.dff']=armed2;own=textures(m['colrob.txd']);own['colt_all']=textures(original(BASE,'models/misc.txd'))['colt_all'];m['betrob.txd']=dictionary(own)
 b.save_members('claudebeta',claude);b.save_members('beta',m)
 report['intro']={'claude_alias':'betplay','claude_weapon_triangles':count,'robber_alias':'betrob','robber_weapon_triangles':count2,'donors':'local original PLAYERX/colrob right-hand weapon faces only','gameplay_models':'unchanged'}
 b.finish();(BUNDLE/'last-release-fixes.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
