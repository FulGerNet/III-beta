"""Restore the east Callahan terminal and adjoining terrain from local retail GTA III.

Uses the user's own gta3.img and map collision files. Retains the beta map's
placements and all models outside this small approach/underpass area.
"""
import json,struct
from update_beta_packages import Bundle,ROOT,BASE
from beta_bundle import original,digest,DIR,game_file
from prepare_beta_assets import collision_records
from import_gta3d import textures,dictionary,repair_legacy_clump

MODELS=('bridge_endbit01','ind_land110','ind_brgrd1way','ind_land139','ind_land098')
def retail_model(name):
 # Some original RW3.1 files store their final clump extension outside the
 # advertised root size. Read the complete source sector and retain it.
 for sector,count,raw in DIR.iter_unpack(game_file(BASE,'models/gta3.dir').read_bytes()):
  if raw.rstrip(b'\0').lower()==name.encode():
   with game_file(BASE,'models/gta3.img').open('rb') as stream:
    stream.seek(sector*2048);data=stream.read(count*2048)
   return repair_legacy_clump(data)
 raise ValueError('Missing retail asset: '+name)

def split_collision(data):
 out={};offset=0
 while offset<len(data):
  magic,size=struct.unpack_from('<4sI',data,offset);assert magic==b'COLL'
  end=offset+8+size;assert end<=len(data)
  name=data[offset+8:offset+32].split(b'\0')[0].lower();out[name]=data[offset:end];offset=end
 return out

def main():
 b=Bundle();members=b.members('gta3dmap');report=dict(source='User-provided classic GTA III data',models={},collisions={},placements_unchanged=True)
 # Restore the beta shoreline tile: the retail tile leaves a gap at its
 # seam with the beta terrain next to Callahan.
 release=ROOT/'artifacts/releases/Beta-III-v0.2.0-windows-x64/beta-assets/files'
 members['ind_land104.dff']=(release/'archive-members/gta3dmap/ind_land104.dff').read_bytes()
 for name in MODELS:
  data=retail_model(name+'.dff');members[name+'.dff']=data
  report['models'][name]=dict(source='img:'+name+'.dff',sha256=digest(data),legacy_container_size_repaired=(data!=original(BASE,'img:'+name+'.dff')))
 # Remove the earlier speculative reverse-face edits outside the terminal.
 for name in ('tunnel_section','tunnelentrance'):
  members[name+'.dff']=original(BASE,'img:'+name+'.dff')
 # The retail end wall uses newall10 instead of the beta wallbrown material.
 txd=textures(members['inddbridge.txd']);source=textures(original(BASE,'img:inddbridge.txd'))
 txd['newall10']=source['newall10'];members['inddbridge.txd']=dictionary(txd)
 for txd_name in ('indtunlrail','indsupasave'):
  current=textures(members[txd_name+'.txd']);donor=textures(original(BASE,'img:'+txd_name+'.txd'))
  from import_gta3d import texture_names
  needed=set().union(*(texture_names(members[n+'.dff']) for n in ('ind_land139','ind_land098')))-{''}
  current.update({n:d for n,d in donor.items() if n in needed});members[txd_name+'.txd']=dictionary(current)
 b.save_members('gta3dmap',members)
 for district in ('indroads','industsw','industse'):
  path='data/gta3dmap/maps/'+district+'/'+district+'.col'
  current=split_collision(b.load(path));donor=collision_records(BASE/('data/maps/'+district+'/'+district+'.col'))
  if district=='industsw':
   old=split_collision((release/'data/gta3dmap/maps/industsw/industsw.col').read_bytes());current[b'ind_land104']=old[b'ind_land104']
  changes={name.encode():donor[name.encode()] for name in MODELS if name.encode() in donor}
  for name,data in changes.items():
   assert name in current;current[name]=data;report['collisions'][name.decode()]=dict(source='data/maps/'+district+'/'+district+'.col',sha256=digest(data))
  reference=b.rows[path].get('base');b.store(path,b''.join(current.values()),reference)
 b.finish();(ROOT/'beta-assets/portland-surfaces.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
