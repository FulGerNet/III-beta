"""Merge the seven approved map groups into the existing BetaMap package.

Retain shared dictionaries, named collisions and existing SP:RP resources.
Only approved placement files change; IDs resolve by current model name.
"""
import json,re
from pathlib import Path
from update_beta_packages import Bundle,ROOT,BASE,BUNDLE
from beta_bundle import original,digest
from import_gta3d import textures,dictionary,texture_names,repair_legacy_clump,trim
from integrate_sprp import rows,mesh_collision
from fix_portland_surfaces import split_collision
from remove_newport_bridges import remove_mesh,remove_collision

SOURCE=BUNDLE/'sources/rnc-selected/modloader/City & Roads'
GROUPS=('Bedford Avenue E3','Bedford Point Roads','Torrington Police Headquarters',
        'Shoreside Scenery and Airport','Staunton Waterfront and Buildings','Early Subway Artwork','E3 Elevated Railway')

def main():
 b=Bundle();members=b.members('gta3dmap');dat=b.load('data/gta3dmap.dat').decode('latin1')
 baseline=BUNDLE/'sources/rnc-selected/before';baseline.mkdir(parents=True,exist_ok=True)
 def old_member(name):
  p=baseline/name
  if p.exists():return p.read_bytes()
  data=members.get(name)
  if data is None:data=original(BASE,'img:'+name)
  p.write_bytes(data);return data
 def load(path):
  key=next((k for k in b.rows if k.casefold()==path.casefold()),None)
  return b.load(key) if key else original(BASE,path)
 definitions={};idepaths={};collisions={};colowners={};levelpaths={}
 for line in dat.splitlines():
  if line.upper().startswith('IDE '):
   path=line[4:].replace('\\','/');blob=load(path);idepaths[path]=blob
   for n,(text,f) in rows(blob).items():definitions[n]=(path,text,f)
  elif line.upper().startswith('COLFILE '):
   _,level,path=line.split(maxsplit=2);path=path.replace('\\','/')
   collisions[path]=split_collision(load(path));levelpaths[path]=level
   for n in collisions[path]:colowners[n.decode().lower()]=path
 metadata=json.loads((BUNDLE/'sources/rnc-selected/release-metadata.json').read_text())
 report=dict(source_release=metadata['tag'],source_release_url='https://github.com/darkcenturies/race-n-chase/releases/tag/'+metadata['tag'],
             source='darkcenturies/race-n-chase Open Beta',package='BetaMap',groups=list(GROUPS),models={},textures={},placements={},collisions={})
 protected={n:digest(members[n]) for n in ('ind_land098.dff','ind_land104.dff','ind_land110.dff','ind_land139.dff','bridge_endbit01.dff','comtopuni1.dff','casino.dff','casino_garden.dff') if n in members}
 # Merge full dictionaries and named overlays without losing neighboring rasters.
 donors={};overlays={}
 for group in GROUPS:
  for p in (SOURCE/group).rglob('*.txd'):
   target=overlays if 'texture-overlays' in p.parts else donors
   target.setdefault(p.name.lower(),{}).update(textures(trim(p.read_bytes())))
 donors.setdefault('railway.txd',{}).update(textures((BUNDLE/'sources/rnc-selected/derived/railway.txd').read_bytes()))
 for name,incoming in {**donors,**overlays}.items():
  current=textures(old_member(name));current.update(incoming);members[name]=dictionary(current)
  report['textures'][name]=dict(replaced_rasters=sorted(incoming),sha256=digest(members[name]),mode='named overlay; other rasters retained')
 pool={}
 for data in list(donors.values())+list(overlays.values()):pool.update(data)
 generic=textures(b.load('models/re3beta/gta3dmapgen.txd'))
 generic.update(textures(original(BASE,'models/generic.txd')))
 changed=[]
 for group in GROUPS:
  for p in sorted((SOURCE/group).glob('*.dff')):
   name=p.stem.lower();assert name in definitions,('Undefined model',name)
   data=repair_legacy_clump(p.read_bytes())
   if name=='block4_scraperl0':
    data,counts=remove_mesh(data);report['newport_compatibility']=dict(removed_bridge_triangles=counts,legacy_archive_suppressed_when_map_active=True)
   old_member(name+'.dff');members[name+'.dff']=data
   txd=definitions[name][2][2].lower()+'.txd'
   if txd=='generic.txd':raise ValueError('New model needs a private generic binding: '+name)
   own=textures(members.get(txd) or old_member(txd))
   needed=texture_names(data)-{''};missing=needed-own.keys()
   available=dict(generic)
   try:available.update(textures(original(BASE,'img:'+txd)))
   except ValueError:pass
   available.update(pool)
   assert missing<=available.keys(),(name,txd,sorted(missing-available.keys()))
   own.update({n:available[n] for n in missing});members[txd]=dictionary(own)
   report['models'][name]=dict(source=p.relative_to(SOURCE).as_posix(),id=int(definitions[name][2][0]),txd=txd,
                               sha256=digest(data),required_textures=sorted(needed),filled=sorted(missing))
   changed.append(name)
 # Apply supplied collision records individually to their current owner.
 dirty=set();supplied=set()
 for group in GROUPS:
  for p in (SOURCE/group).rglob('*.col'):
   records=split_collision(p.read_bytes())
   for raw,blob in records.items():
    n=raw.decode().lower();assert n in colowners,('No collision owner',n)
    if n=='block4_scraperl0':blob,removed=remove_collision(blob);report['newport_compatibility']['removed_collision']=removed
    path=colowners[n];collisions[path][raw]=blob;dirty.add(path);supplied.add(n)
    report['collisions'][n]=dict(source=p.relative_to(SOURCE).as_posix(),method='named supplied record')
 for name in changed:
  if name in supplied or name.startswith(('lod','comlights')):continue
  assert name in colowners,('Missing model collision',name)
  data,details=mesh_collision(name,members[name+'.dff']);path=colowners[name]
  collisions[path][name.encode()]=data;dirty.add(path);report['collisions'][name]=details
 def replace_dat(command,path,target):
  nonlocal dat
  normalized=path.replace('\\','/').lower()
  result=[];found=False
  for line in dat.splitlines():
   parts=line.split(maxsplit=2 if command=='COLFILE' else 1)
   if parts and parts[0].upper()==command and parts[-1].replace('\\','/').lower()==normalized:
    line=command+' '+(parts[1]+' ' if command=='COLFILE' else '')+target;found=True
   result.append(line)
  assert found,(command,path);dat='\n'.join(result)+'\n'
 for path in dirty:
  target=path if path.lower().startswith('data/gta3dmap/') else 'data/gta3dmap/rnc/'+Path(path).name.lower()
  ref=b.rows.get(path,{}).get('base')
  if not path.lower().startswith('data/gta3dmap/'):ref=path
  b.store(target,b''.join(collisions[path].values()),ref);replace_dat('COLFILE',path,target)
 # Five approved district IPLs were retail before this integration. Preserve all
 # unrelated existing DAT placements and bind donor instances by current names.
 for group in GROUPS:
  for p in (SOURCE/group).rglob('*.ipl'):
   if p.name.lower()=='cull.ipl':continue # Alternate-city culling is already suspended natively.
   name=p.name.lower();current=next(line.split(None,1)[1] for line in dat.splitlines() if line.upper().startswith('IPL ') and Path(line.split(None,1)[1].replace('\\','/')).name.lower()==name)
   output=[];section='';remaps=[];count=0
   for line in p.read_text(encoding='latin1').splitlines():
    if ',' not in line:section=line.strip().lower()
    fields=[v.strip() for v in line.split(',')]
    if section=='inst' and len(fields)>=12:
     n=fields[1].lower();assert n in definitions,('Undefined placement',name,n)
     ident=definitions[n][2][0]
     if fields[0]!=ident:remaps.append(dict(model=n,old_id=fields[0],new_id=ident))
     fields[0]=ident;line=', '.join(fields);count+=1
    output.append(line)
   target='data/gta3dmap/rnc/'+name
   b.store(target,('\n'.join(output)+'\n').encode('latin1'),'data/maps/'+p.stem.lower()+'/'+name)
   replace_dat('IPL',current,target)
   report['placements'][name]=dict(source=p.relative_to(SOURCE).as_posix(),path=target,instances=count,id_remaps=remaps)
 assert all(digest(members[n])==sha for n,sha in protected.items())
 report['preserved_models']=protected
 b.store('data/gta3dmap.dat',dat.encode('latin1'));b.save_members('gta3dmap',members)
 notice=('Race n Chase / Open Beta selected map integration\nSource: https://github.com/darkcenturies/race-n-chase\n'+
         'Approved groups: '+', '.join(GROUPS)+'\nBased on Open Beta, GTA 3 E3 2001 Edition, GTA3D, SP:RP and their credited contributors.\n'+
         'See the upstream CREDITS.md and THIRD-PARTY-NOTICES.md included here for attribution.\n')
 b.store('credits/Race-n-Chase/README.txt',notice.encode())
 for name in ('CREDITS.md','THIRD-PARTY-NOTICES.md'):
  p=ROOT.parent/'references/race-n-chase'/name
  if p.exists():b.store('credits/Race-n-Chase/'+name,p.read_bytes())
 b.finish();(BUNDLE/'rnc-map-integration.json').write_text(json.dumps(report,indent=2)+'\n')
 print('Integrated',len(report['models']),'models,',len(report['textures']),'dictionaries,',len(report['placements']),'placements,',len(report['collisions']),'collision records')
if __name__=='__main__':main()
