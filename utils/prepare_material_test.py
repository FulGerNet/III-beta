"""Collect local generic-bound weapons and street furniture for native validation."""
from pathlib import Path
from update_beta_packages import Bundle,BASE,ROOT
from beta_bundle import original,DIR
from import_gta3d import textures,texture_names

def prepare():
 b=Bundle();out=ROOT/'build/material-fixtures';out.mkdir(exist_ok=True)
 atlas=textures(original(BASE,'models/generic.txd'))
 atlas.update(textures(b.load('models/re3beta/gta3dmapgen.txd')))
 atlas.update(textures(b.load('models/misc.txd')))

 (out/'weapons.dff').write_bytes(original(BASE,'models/generic/weapons.dff'))
 names=[]
 for path in (BASE/'data/maps').rglob('*.ide'):
  for line in path.read_text(errors='replace').splitlines():
   row=[v.strip() for v in line.split(',')]
   if len(row)>3 and row[2].lower()=='generic' and any(v in row[1].lower() for v in ('lamp','light','phone')):names.append(row[1].lower())
 assert names,'No original generic-bound street furniture found'
 members=b.members('gta3dmap')
 for name,txd in [('phonebooth1','dynphn'),('lamppost1','dynsigns'),('trafficlight1','dyntraffic')]:
  own=textures(members.get(txd+'.txd') or original(BASE,'img:'+txd+'.txd'))
  needs=texture_names(members.get(name+'.dff') or original(BASE,'img:'+name+'.dff'))-{''}
  assert needs<=own.keys()|atlas.keys(),(name,needs-own.keys()-atlas.keys())
  atlas.update(own);names.append(name)
 (out/'textures.txt').write_text('\n'.join(sorted(atlas))+'\n')
 for name in sorted(set(names)):
  if name+'.dff' in members:
   (out/(name+'.dff')).write_bytes(members[name+'.dff']);continue
  # Keep the archive sectors: some retail exporters place the final clump
  # extension beyond the enclosing header's declared byte count.
  for offset,count,raw in DIR.iter_unpack((BASE/'models/gta3.dir').read_bytes()):
   if raw.rstrip(b'\0').decode().lower()==name+'.dff':
    with (BASE/'models/gta3.img').open('rb') as image:image.seek(offset*2048);data=image.read(count*2048)
    (out/(name+'.dff')).write_bytes(data);break

 print(out,len(names),'street-furniture models plus weapons')

if __name__=='__main__':prepare()
