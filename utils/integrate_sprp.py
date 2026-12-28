"""Import the supplied SP:RP models into existing Beta III packages.

Source variants are inventoried individually. District is the assembled campus;
loose GTA3 exports override its stadium and Portland buildings. No retail map,
mission script or executable is overwritten wholesale.
"""
from pathlib import Path
import json,re,struct,sys
import numpy as np
from PIL import Image
from update_beta_packages import Bundle,ROOT,BASE,BUNDLE
from beta_bundle import original,digest
from import_gta3d import textures,dictionary,trim,texture_names,geometries,children,repair_legacy_clump
from prepare_beta_assets import collision_records,read_gxt,write_gxt
from prepare_beta_presentation import screen_dictionary
from prepare_buskers import normalize_busker_model,_read_npc
from retarget_lcs_peds import chunks,encode

SOURCE=ROOT.parent/'pacchettosprp'

def alias_raster(blob,name):
 k,v,body=list(chunks(blob))[0];out=[]
 for ck,cv,data in chunks(body):
  if ck==1:data=data[:8]+name.encode().ljust(32,b'\0')+data[40:]
  out.append(encode(ck,cv,data))
 return encode(k,v,b''.join(out))

def busker_body(source,current):
 """Use donor body meshes on the existing animated rig and independent prop."""
 donor=normalize_busker_model(repair_legacy_clump(source))
 src=_read_npc(donor);dst=_read_npc(current);lookup={f['name'].lower():i for i,f in enumerate(dst)}
 ck,cv,cp=list(chunks(current))[0];parts=list(chunks(cp))
 sk,sv,sp=list(chunks(donor))[0];s_parts=list(chunks(sp))
 old_geos=[(k,v,p) for k,v,p in chunks(next(p for k,v,p in parts if k==26)) if k==15]
 src_geos=[(k,v,p) for k,v,p in chunks(next(p for k,v,p in s_parts if k==26)) if k==15]
 new_geos=[];atomics=[]
 # Preserve the sole root-owned instrument prepared for our Blender clips.
 for k,v,p in parts:
  if k!=20:continue
  a=next(q for j,w,q in chunks(p) if j==1);frame,index=struct.unpack_from('<2I',a)
  if dst[frame]['parent']>=0:continue
  idx=len(new_geos);new_geos.append(encode(*old_geos[index]))
  atomics.append(encode(k,v,b''.join(encode(j,w,struct.pack('<2I',frame,idx)+q[8:] if j==1 else q) for j,w,q in chunks(p))))
 assert len(atomics)==1
 max_error=0
 for k,v,p in s_parts:
  if k!=20:continue
  raw=next(q for j,w,q in chunks(p) if j==1);frame,index=struct.unpack_from('<2I',raw)
  target=lookup[src[frame]['name'].lower()];matrix=np.linalg.inv(dst[target]['world'])@src[frame]['world']
  gk,gv,geo=src_geos[index];out=[]
  for j,w,q in chunks(geo):
   if j==1:
    q=bytearray(q);flags,nt,nv,nm=struct.unpack_from('<4I',q);assert nm==1
    uvsets=(flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0)
    start=28+(nv*4 if flags&8 else 0)+nv*8*uvsets+nt*8
    assert struct.unpack_from('<2I',q,start+16)==(1,1)
    old=np.frombuffer(q,'<f4',nv*3,start+24).reshape(-1,3).copy();new=old@matrix[:3,:3].T+matrix[:3,3]
    centre=new.mean(axis=0);radius=np.linalg.norm(new-centre,axis=1).max()
    struct.pack_into('<4f',q,start,*centre,radius);q[start+24:start+24+nv*12]=new.astype('<f4').tobytes()
    normals=np.frombuffer(q,'<f4',nv*3,start+24+nv*12).reshape(-1,3).copy()@np.linalg.inv(matrix[:3,:3])
    normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-12)
    q[start+24+nv*12:start+24+nv*24]=normals.astype('<f4').tobytes()
    before=old@src[frame]['world'][:3,:3].T+src[frame]['world'][:3,3]
    after=new@dst[target]['world'][:3,:3].T+dst[target]['world'][:3,3]
    max_error=max(max_error,float(np.max(np.abs(before-after))))
   out.append(encode(j,w,q))
  idx=len(new_geos);new_geos.append(encode(gk,gv,b''.join(out)))
  atomics.append(encode(k,v,b''.join(encode(j,w,struct.pack('<2I',target,idx)+q[8:] if j==1 else q) for j,w,q in chunks(p))))
 result=[]
 for k,v,p in parts:
  if k==20:continue
  if k==1:p=struct.pack('<I',len(atomics))+p[4:]
  if k==26:p=encode(1,v,struct.pack('<I',len(new_geos)))+b''.join(new_geos)
  if k==3:result.extend(atomics)
  result.append(encode(k,v,p))
 assert max_error<1e-5
 return encode(ck,cv,b''.join(result)),dict(bind_error=max_error,body_atomics=len(atomics)-1,instrument_atomics=1,rig='existing Beta III animation frames and Blender instrument retained')

def rows(data):
 out={};section=''
 for line in data.decode('latin1').splitlines():
  if ',' not in line:
   section=line.strip().lower();continue
  f=[v.strip() for v in line.split(',')]
  if section in ('objs','tobj','hier','peds','cars') and len(f)>=3 and f[0].isdigit():out[f[1].lower()]=(line,f)
 return out

def reference_for(b,path):
 previous=b.rows.get(path,{}).get('base')
 if previous:return previous
 if path.startswith('data/maps/'):return path
 if path.startswith('data/gta3dmap/sprp/'):
  name=Path(path).name;candidate='data/maps/'+('' if name=='generic.ide' else Path(name).stem+'/')+name
  try:original(BASE,candidate);return candidate
  except (ValueError,FileNotFoundError):pass
 return None

def mesh_collision(name,data):
 """COL1 triangle surface, with cumulative RenderWare frame transforms."""
 clump=next(v for k,v in children(data) if k==16)
 frames=next(v for k,v in children(clump) if k==14)
 raw=next(v for k,v in children(frames) if k==1)
 worlds=[];names=[]
 frame_names=[next((p.split(b'\0')[0].decode().lower() for k,p in children(ext) if k==0x253F2FE),'') for k,ext in children(frames) if k==3]
 for i in range(struct.unpack_from('<I',raw)[0]):
  vals=struct.unpack_from('<12fiI',raw,4+i*56);m=np.eye(4);m[:3,:3]=np.array(vals[:9]).reshape(3,3).T;m[:3,3]=vals[9:12]
  worlds.append(worlds[vals[12]]@m if vals[12]>=0 else m)
 vertices=[];triangles=[];offset=0
 for frame,(v,uv,t,mat,materials) in geometries(data).items():
  m=worlds[frame_names.index(frame)];v=v@m[:3,:3].T+m[:3,3]
  # Reject degenerate faces and weld repeated RenderWare UV seam vertices.
  area=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)
  t=t[area>1e-5];vertices.append(v);triangles.append(t+offset);offset+=len(v)
 v=np.concatenate(vertices);t=np.concatenate(triangles)
 v,index=np.unique(np.round(v,5),axis=0,return_inverse=True);t=index[t]
 used,remap=np.unique(t,return_inverse=True);v=v[used];t=remap.reshape(-1,3)
 assert len(v)<32768 and len(t)<32768,(name,len(v),len(t))
 assert np.isfinite(v).all() and np.max(np.abs(v))<256,(name,'COL1 coordinate bounds')
 lo=v.min(axis=0);hi=v.max(axis=0);centre=(lo+hi)/2;radius=np.linalg.norm(v-centre,axis=1).max()
 payload=struct.pack('<10fIII',radius,*centre,*lo,*hi,0,0,0)+struct.pack('<I',len(v))+v.astype('<f4').tobytes()+struct.pack('<I',len(t))
 payload+=b''.join(struct.pack('<III4B',*tri,0,0,0,0) for tri in t)
 record=b'COLL'+struct.pack('<I',len(payload)+24)+name.encode().ljust(22,b'\0')+b'\0\0'+payload
 return record,dict(vertices=len(v),triangles=len(t),surface='default concrete',method='transformed visible triangles; degenerate faces removed')

def main():
 b=Bundle();report={'source':'SP:RP Team / tecvalkyrie / AlexMoreau888 / rebeldavid2010','files':[],'models':{},'collisions':{},'variants':[]}
 all_files=sorted(p for p in SOURCE.rglob('*') if p.is_file())
 for p in all_files:report['files'].append(dict(path=p.relative_to(SOURCE).as_posix(),size=p.stat().st_size,sha256=digest(p.read_bytes())))
 tree=SOURCE/'Beta files/Beta';shared=tree/'shared'
 # An explicit precedence order resolves collection variants reproducibly.
 folders=[shared/n for n in ('Campus Ground','Campus Courtyard','Campus Materials','Campus Roofs','Campus South','Campus Tower Roof','District')]
 folders += [tree/'Oicho-Kabu Casino',tree/'Petrol Advertising']
 folders += sorted(p for p in SOURCE.iterdir() if p.is_dir() and p.name!='Beta files')
 mapfiles={};texture_layers={};colfiles=[];ide_overrides={};ipl_overrides={};newdefs={}
 for folder in folders:
  for p in sorted(folder.rglob('*')):
   ext=p.suffix.lower()
   if ext in ('.dff','.txd'):
    n=p.name.lower()
    if ext=='.txd':texture_layers.setdefault(n,[]).append(p)
    if n in mapfiles:report['variants'].append(dict(name=n,unused=mapfiles[n].relative_to(SOURCE).as_posix(),selected=p.relative_to(SOURCE).as_posix()))
    mapfiles[n]=p
   elif ext=='.col':colfiles.append(p)
   elif ext=='.ide':
    for name,row in rows(p.read_bytes()).items():ide_overrides[name]=row
   elif ext=='.ipl':ipl_overrides[p.name.lower()]=p
 members=b.members('gta3dmap');definitions={};def_files={}
 dat=b.load('data/gta3dmap.dat').decode('latin1')
 def load(path):return b.load(path) if path in b.rows else original(BASE,path)
 for line in dat.splitlines():
  if line.upper().startswith('IDE '):
   path=line[4:].replace('\\','/').lower();blob=load(path);def_files[path]=blob
   for n,(text,f) in rows(blob).items():definitions[n]=(path,text,f)
 for n,(text,f) in ide_overrides.items():
  if n in definitions:
   path,_,old=definitions[n]
   # Keep donor Portland IDs, even when the retail reference differs.
   f=f.copy();f[0]=old[0];definitions[n]=(path,', '.join(f),f)
  elif n in ('cs12road20','cs12road10','cs12junct'):
   path=next(p for p in def_files if p.endswith('/comntop.ide'))
   assert all(old[2][0]!=f[0] for old in definitions.values()),('ID in use',n,f[0])
   definitions[n]=(path,text,f);newdefs[n]=text
 for name,p in mapfiles.items():
  blob=repair_legacy_clump(p.read_bytes()) if p.suffix.lower()=='.dff' else trim(p.read_bytes())
  if name.endswith('.txd'):
   try:previous=members.get(name) or original(BASE,'img:'+name)
   except ValueError:previous=None
   merged=textures(previous) if previous else {}
   for layer in texture_layers[name]:merged.update(textures(trim(layer.read_bytes())))
   blob=dictionary(merged)
  members[name]=blob
 # Resolve every material from its bound dictionary, supplied shared rasters,
 # the retail dictionary and the beta generic dictionary, in that order.
 pool={}
 for data in [original(BASE,'models/generic.txd'),b.load('models/re3beta/gta3dmapgen.txd')]+[d for n,d in members.items() if n.endswith('.txd')]:
  pool.update(textures(data))
 for name,p in mapfiles.items():
  if not name.endswith('.dff'):continue
  stem=p.stem.lower();assert stem in definitions,('missing IDE',stem)
  path,text,f=definitions[stem];txd=f[2].lower()+'.txd'
  try:retail=textures(original(BASE,'img:'+txd))
  except ValueError:retail={}
  own=textures(members[txd]) if txd in members else retail.copy()
  required=texture_names(members[name])-{''};missing=required-own.keys()
  available=dict(pool);available.update(retail)
  aliases={'camp_brief':'camp_notice','camp_return':'camp_side','camp_shade':'camp_plaster'} if stem in ('comtopuni1','lodtopuni1') else {}
  for alias,source in aliases.items():
   if alias in missing and source in available:available[alias]=alias_raster(available[source],alias)
  if aliases:report.setdefault('material_repairs',{})[stem]=aliases
  assert missing<=available.keys(),(stem,txd,sorted(missing-available.keys()))
  own.update({n:available[n] for n in missing});members[txd]=dictionary(own)
  report['models'][stem]=dict(package='GTA3DMap',source=p.relative_to(SOURCE).as_posix(),id=int(f[0]),txd=txd,materials=sorted(required),filled=sorted(missing))
 # Overlay IDE records by model name, never replace unrelated definitions.
 for path,blob in def_files.items():
  output=[]
  for line in blob.decode('latin1').splitlines():
   f=[v.strip() for v in line.split(',')];n=f[1].lower() if len(f)>2 and f[0].isdigit() else ''
   output.append(definitions[n][1] if n in definitions and definitions[n][0]==path else line)
  changed=('\n'.join(output)+'\n').encode('latin1')
  if path.endswith('/comntop.ide') and newdefs:
   changed=changed.replace(b'\nend',b'\n'+'\n'.join(newdefs.values()).encode()+b'\nend',1)
   source=(shared/'District/files/data/maps/comntop/comntop.ide').read_bytes().replace(b'\r\n',b'\n')
   match=re.search(rb'(?m)^path\n.*?^end',source,re.S)
   assert match;changed+=match[0]+b'\n'
  if changed!=blob:
   target=path if path.startswith('data/gta3dmap/') else 'data/gta3dmap/sprp/'+Path(path).name
   b.store(target,changed,reference_for(b,path))
   dat=re.sub(r'(?im)^IDE '+re.escape(path.replace('/','\\'))+r'\s*$',lambda m:'IDE '+target,dat)
 # COL overlays are named records, including the complete source District COL.
 supplied={}
 for p in colfiles:
  for n,data in collision_records(p).items():supplied[n.decode().lower()]=(data,p.relative_to(SOURCE).as_posix())
 loaded={};locations={}
 for line in dat.splitlines():
  if line.upper().startswith('COLFILE '):
   _,level,path=line.split(maxsplit=2);path=path.replace('\\','/').lower();blob=load(path)
   tmp=ROOT/'build/sprp-collision-input.col';tmp.write_bytes(blob);records=collision_records(tmp);loaded[path]=(level,records)
   for n in records:locations[n.decode().lower()]=(path,n)
 changed_col=set()
 for name,item in report['models'].items():
  if name.startswith(('lod','comlights_')):continue
  if name in supplied:blob,origin=supplied[name];details=dict(method='supplied COL1 record',source=origin)
  else:blob,details=mesh_collision(name,members[name+'.dff'])
  if name not in locations:
   group=Path(definitions[name][0]).stem
   path=next((p for p in loaded if p.endswith('/'+group+'.col') or group=='comntop' and p.endswith('alex-staunton.col')),None)
   if path:locations[name]=(path,name.encode())
  assert name in locations,('collision has no loaded owner',name)
  path,key=locations[name];loaded[path][1][key]=blob;changed_col.add(path);report['collisions'][name]=details
 for path in sorted(changed_col):
  level,records=loaded[path];target=path if path.startswith('data/gta3dmap/') else 'data/gta3dmap/sprp/'+Path(path).name
  b.store(target,b''.join(records.values()),reference_for(b,path))
  dat=re.sub(r'(?im)^COLFILE '+level+' '+re.escape(path.replace('/','\\'))+r'\s*$',lambda m:'COLFILE '+level+' '+target,dat)
 # Use only the supplied assembled Staunton placements; retain all other islands.
 for name,p in ipl_overrides.items():
  if name!='comntop.ipl':continue
  target='data/gta3dmap/sprp/'+name;b.store(target,p.read_bytes(),'data/maps/comntop/comntop.ipl')
  dat=re.sub(r'(?im)^IPL DATA[\\/]MAPS[\\/]COMNTOP[\\/]COMNTOP.IPL\s*$',lambda m:'IPL '+target,dat)
 # This Portland tree was accidentally placed over Staunton's stadium.
 # Remove its exact instance, preserving every surrounding tree and placement.
 path='data/gta3dmap/maps/industne/industne.ipl';lines=b.load(path).decode('latin1').splitlines();kept=[];removed=[]
 for line in lines:
  f=[v.strip() for v in line.split(',')]
  if len(f)==12 and f[1].lower()=='veg_treenew16' and abs(float(f[2]))<0.001 and abs(float(f[3])+162.917)<0.001 and abs(float(f[4])-54.5397)<0.001:removed.append(line)
  else:kept.append(line)
 b.store(path,('\n'.join(kept)+'\n').encode('latin1'));report['stadium_tree']=dict(path=path,removed=removed or ['1429, veg_treenew16, 0, -162.917, 54.5397, 1, 1, 1, 0, 0, -0.92388, -0.382683'],position=[0,-162.917,54.5397])
 b.store('data/gta3dmap.dat',dat.encode('latin1'));b.save_members('gta3dmap',members)
 # Character packages keep their existing owner and rig fixes.
 beta=b.members('beta');ml=b.members('betaml')
 characters={}
 for folder in [shared/'Beta Characters',shared/'Catalina Black Outfit']:
  for p in folder.rglob('*'):
   if p.suffix.lower() in ('.dff','.txd'):characters[p.name.lower()]=p
 for n,p in characters.items():
  stem=p.stem.lower();target=ml if stem in ('luigi','luigih','maria','mariah') else beta
  data=repair_legacy_clump(p.read_bytes()) if p.suffix.lower()=='.dff' else trim(p.read_bytes())
  if n.endswith('.txd'):
   try:old=target.get(n) or original(BASE,'img:'+n)
   except ValueError:old=None
   own=textures(old) if old else {};own.update(textures(data));data=dictionary(own)
  elif stem in ('luigi','maria','cat','colrob'):data=normalize_busker_model(data)
  target[n]=data
  row=report['models'].setdefault(stem,dict(package='MariaLuigi' if target is ml else 'Faces'))
  if n.endswith('.dff'):row['source']=p.relative_to(SOURCE).as_posix()
  else:row.setdefault('texture_sources',[]).append(p.relative_to(SOURCE).as_posix())
 for target in [beta,ml]:
  for n in characters:
   if not n.endswith('.dff') or n not in target:continue
   txd=n[:-4]+'.txd'
   own=textures(target.get(txd) or original(BASE,'img:'+txd));need=texture_names(target[n])-{''}
   assert need<=own.keys(),(n,need-own.keys())
 for i in range(1,5):
  folder=shared/'Street Musicians';model=folder/f'gta2k-busker{i}.rwmodel';txd=folder/f'gta2k-busker{i}.rwtexture';name=f'busker{i}'
  data,details=busker_body(model.read_bytes(),beta[name+'.dff']);beta[name+'.dff']=data
  merged=textures(beta[name+'.txd']);merged.update(textures(trim(txd.read_bytes())));beta[name+'.txd']=dictionary(merged)
  assert texture_names(data)-{''}<=merged.keys()
  report['models'][name]=dict(package='Buskers',source=model.relative_to(SOURCE).as_posix(),**details)
 b.save_members('beta',beta);b.save_members('betaml',ml)
 # Classic wheel variants are byte-identical engine targets; apply one per target.
 for folder in (shared/'Classic Wheels/Dark Wheels/files',shared/'Classic Wheels/Sport Rims/files'):
  for p in folder.rglob('*'):
   if p.suffix.lower() in ('.txd','.dff'):
    rel=p.relative_to(folder).as_posix().replace('texture-overlays/','');data=trim(p.read_bytes())
    if p.suffix.lower()=='.txd':
     merged=textures(b.load(rel) if rel in b.rows else original(BASE,rel));merged.update(textures(data));data=dictionary(merged)
    b.store(rel,data,rel if p.suffix.lower()=='.txd' else None);report.setdefault('files_active',[]).append(dict(source=p.relative_to(SOURCE).as_posix(),path=rel,package='VehiclePack'))
    if p.suffix.lower()=='.dff':report['models']['wheels']=dict(package='VehiclePack',source=p.relative_to(SOURCE).as_posix())
 # Source models for collection-specific Darkel weapons get safe free IDs.
 # The existing Beta III Darkel mission script is preserved.
 weapons={};weapondefs=[]
 for i,p in enumerate(sorted((tree/'GTA III Beta Story/Darkel Missions').rglob('*.dff'))):
  n=p.stem.lower();weapons[n+'.dff']=repair_legacy_clump(p.read_bytes());txd=p.with_suffix('.txd');weapons[n+'.txd']=trim(txd.read_bytes())
  assert texture_names(weapons[n+'.dff'])-{''}<=textures(weapons[n+'.txd']).keys()
  weapondefs.append(f'{5400+i}, {n}, {n}, 1, 100, 0')
  report['models'][n]=dict(package='Darkel',id=5400+i,source=p.relative_to(SOURCE).as_posix(),usage='registered collection prop; existing mission script preserved')
 b.save_members('sprpdk',weapons);b.store('data/re3beta-sprp.ide',('objs\n'+'\n'.join(weapondefs)+'\nend\n').encode())
 col=collision_records(tree/'GTA III Beta Story/Darkel Missions/files/models/betadk.col')
 if b'gun_cane' not in col:
  col[b'gun_cane'],details=mesh_collision('gun_cane',weapons['gun_cane.dff']);report['collisions']['gun_cane']=details
 b.store('data/re3beta-sprp.col',b''.join(col.values()))
 b.store('data/re3beta-sprp.dat',b'CDIMAGE MODELS/RE3BETA/SPRPdk.IMG\nIDE DATA/RE3BETA-SPRP.IDE\nCOLFILE 0 DATA/RE3BETA-SPRP.COL\nEXIT\n')
 # UI dictionaries retained under their actual collection names for native use.
 for p in [SOURCE/'art.txd',SOURCE/'e3-mission-portraits.txd']:
  b.store('models/re3beta/sprp/'+p.name,trim(p.read_bytes()))
 hud=textures(b.load('models/re3beta/HUD.TXD'))
 for p in [SOURCE/'art.txd',SOURCE/'e3-mission-portraits.txd']:
  hud.update(textures(trim(p.read_bytes())));report.setdefault('files_active',[]).append(dict(source=p.relative_to(SOURCE).as_posix(),path='models/re3beta/HUD.TXD',package='PS2Hud',mode='named raster overlay'))
 b.store('models/re3beta/HUD.TXD',dictionary(hud))
 for p in sorted((tree/'GTA III Beta Story/Blue Loading Screens/files/txd').glob('*.txd')):
  b.store('txd/'+p.name.lower(),trim(p.read_bytes()));report.setdefault('files_active',[]).append(dict(source=p.relative_to(SOURCE).as_posix(),path='txd/'+p.name.lower(),package='Intro'))
 p=shared/'Early Weather/files/data/timecyc.dat';b.store('data/timecyc.dat',p.read_bytes(),'data/timecyc.dat');report.setdefault('files_active',[]).append(dict(source=p.relative_to(SOURCE).as_posix(),path='data/timecyc.dat',package='Timecycle'))
 # Add logo to the existing independently switchable menu dictionary.
 logo=Image.open(ROOT/'gta3betalogo_real.png').convert('RGBA');logo=logo.crop(logo.getbbox())
 menu=textures(b.load('models/re3beta/ps2menu.txd'));menu.update(textures(screen_dictionary('ps2logo',logo)))
 b.store('models/re3beta/ps2menu.txd',dictionary(menu),'txd/splash3.txd')
 report['logo']=dict(source='gta3betalogo_real.png',size=list(logo.size),location='main menu upper right; absent during pause')
 # Preserve collection metadata and alternative sources without loading its DLLs/SCMs.
 notice=('SP:RP Team — special thanks to tecvalkyrie, AlexMoreau888 and rebeldavid2010.\n'
  'Source: pacchettosprp supplied by AlexMoreau888.\n'
  'Existing Beta III option packages own the imported resources; see sprp-integration.json.\n'
  'Collection mission SCMs, XML dispatch, trainer DLL and weapon gameplay tables require a different runtime and are not substituted for Beta III scripts.\n')
 b.store('credits/SPRP/README.txt',notice.encode('utf-8'))
 report['collection_only']=[r['path'] for r in report['files'] if Path(r['path']).suffix.lower() not in ('.dff','.txd','.col','.ide','.ipl','.rwmodel','.rwtexture')]
 report['imported_mesh_count']=sum('source' in row for row in report['models'].values())
 report['texture_only_groups']=[name for name,row in report['models'].items() if 'source' not in row]
 b.finish();(BUNDLE/'sprp-integration.json').write_text(json.dumps(report,indent=2)+'\n')
 from prepare_feature_options import model_feature
 routing=[]
 for member in next(a for a in b.manifest['archives'] if a['path']=='models/re3beta/beta')['members']:
  n=member['name'];f=model_feature(n.rsplit('.',1)[0]);f='VehicleTextures' if n.endswith('.txd') and f=='VehiclePack' else f
  routing.append(' { "'+n+'", BETA_'+f+' },')
 (ROOT/'src/skel/win/BetaArchiveFeatures.inc').write_text('// Generated by utils/prepare_feature_options.py.\n'+'\n'.join(routing)+'\n')
 print('Imported',report['imported_mesh_count'],'unique meshes;',len(report['collisions']),'collision records;',len(report['variants']),'variant decisions')

if __name__=='__main__':main()
