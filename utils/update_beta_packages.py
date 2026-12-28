"""Update existing vehicle, Beta peds and Beta map packages from local source packs."""
import gzip,json,re,struct
from pathlib import Path
import numpy as np
from beta_bundle import original,restore,digest,delta,store_payload
from import_gta3d import archive,textures,dictionary,texture_names,geometries,trim
from prepare_buskers import normalize_busker_model
from prepare_beta_assets import collision_records
from prepare_feature_options import IDS,render_template,model_feature
from fix_beta_vehicle_materials import normalize
from retarget_lcs_peds import chunks,encode,skin_data
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT.parent/'gta3pcdata';BUNDLE=ROOT/'beta-assets';INCOMING=ROOT.parent/'da aggiungere'

class Bundle:
 def __init__(self):
  self.manifest=json.loads((BUNDLE/'manifest.json').read_text());self.rows={r['path']:r for r in self.manifest['files']}
 def load(self,path):
  path=next((key for key in self.rows if key.casefold()==path.casefold()),path)
  r=self.rows[path];data=b''.join((BUNDLE/a).read_bytes() for a in r.get('assets',[r.get('asset')]))
  return restore(original(BASE,r['base']),json.loads(gzip.decompress(data))['operations']) if 'base'in r else data
 def store(self,path,data,reference=None):
  matches=[key for key in self.rows if key.casefold()==path.casefold()]
  if matches:
   path=matches[0]
   for key in matches:del self.rows[key]
  row=dict(path=path,size=len(data),sha256=digest(data));asset=('patches/'+path+'.json.gz') if reference else 'files/'+path
  if reference:
   before=original(BASE,reference);row.update(base=reference,base_sha256=digest(before));payload=gzip.compress(json.dumps(dict(operations=delta(before,data))).encode(),mtime=0)
  else:payload=data
  row.update(store_payload(BUNDLE,asset,payload));self.rows[path]=row
 def members(self,stem):
  a=next((a for a in self.manifest['archives'] if a['path']=='models/re3beta/'+stem),None)
  if a:return {m['name']:self.load(m['path']) for m in a['members']}
  return archive(ROOT/('artifacts/re3beta-win64-selettore/models/re3beta/'+stem))
 def save_members(self,stem,members):
  result=[]
  for name,data in sorted(members.items()):
   path='archive-members/'+stem+'/'+name
   # Preserve original reconstruction dependencies where present.
   ref=self.rows.get(path,{}).get('base')
   self.store(path,data,ref);result.append(dict(name=name,path=path))
  path='models/re3beta/'+stem
  self.manifest['archives'][:]=[a for a in self.manifest['archives'] if a['path']!=path]
  self.manifest['archives'].append(dict(path=path,members=result))
  for suffix in ('.dir','.img'):self.rows.pop(path+suffix,None)
 def template(self,path,replacements,key,feature):
  name='features/templates/'+path+'.bin';blob=self.load(name);pos=4;out=[b'BFT1'];found=set()
  while pos<len(blob):
   f,n,m=struct.unpack_from('<III',blob,pos);pos+=12;on,off=blob[pos:pos+n],blob[pos+n:pos+n+m];pos+=n+m
   k=key(on)
   if k in replacements:on=replacements[k];f=feature;found.add(k)
   out.append(struct.pack('<III',f,len(on),len(off))+on+off)
  assert found==set(replacements),(path,set(replacements)-found)
  data=b''.join(out);assert render_template(data,lambda f:False)==original(BASE,path)
  self.store(name,data,path);self.store(path,render_template(data,lambda f:True),path)
 def finish(self):
  self.manifest['files']=sorted(self.rows.values(),key=lambda r:r['path']);(BUNDLE/'manifest.json').write_text(json.dumps(self.manifest,indent=2)+'\n')

CARS={'ambul':'ambulan','armotrk':'securica','armytruk':'barracks','astrovan':'moonbeam','buggynu':'bfinject','cabbienu':'cabbie','carrier':'blista','coach1':'coach','eldorado':'esperant','firetrk':'firetruk','freight':'linerun','garbage':'trash','humvee':'patriot','icecream':'mrwhoop','intrepid':'kuruma','limo':'stretch','nova':'peren','pickup':'bobcat','polboat':'predator','reliant':'manana','riviera':'idaho','taxinu':'taxi','testeros':'cheetah','boxsta':'stinger','viper':'banshee','beamer':'sentinel','luton':'mule','lambo1':'infernus'}

def cars(b):
 source=INCOMING/'BetaCarsInActionWIP/BetaCarsInActionWIP';donor=archive(source/'bcia_veh');bonus=source/'BONUS/PreReleaseStyledStallion'
 donor['stallion.dff']=(bonus/'stallion.dff').read_bytes();donor['stallion.txd']=(bonus/'stallion.TXD').read_bytes()
 shared={}
 for name,data in donor.items():
  if name.endswith('.txd'):
   for key,value in textures(data).items():shared.setdefault(key,value)
 mappings=dict(CARS,stallion='stallion');members=b.members('beta');protected={n:digest(d) for n,d in members.items() if model_feature(n.rsplit('.',1)[0]) in ('Darkel','SchoolBus','PantoLuton','BeamerHachura','PoliceEnforcer')}
 rows={};collisions={};col=collision_records(source/'bcia_veh.col');report=[]
 ide={}
 for line in (source/'bcia_veh.ide').read_bytes().splitlines():
  f=[v.strip() for v in line.split(b',')]
  if len(f)==12:ide[f[1].decode()]=f
 current=b.load('data/default.ide').splitlines(keepends=True)
 for src,dst in mappings.items():
  model,lighting=normalize(donor[src+'.dff'],whole_body=True);needed=texture_names(model)-{''}
  own=textures(donor[src+'.txd']);fallback=textures(original(BASE,'img:'+dst+'.txd'))
  # Repair two dangling donor material names with matching body/atlas rasters.
  for alias,target in ({'ambulanbody64b':'blistabodyb64'} if src=='carrier' else {'limo8bit128':'stretch8bit128'} if src=='limo' else {}).items():
   raster=own.get(target,fallback.get(target));assert raster
   native=list(chunks(raster))[0];parts=[]
   for k,v,payload in chunks(native[2]):
    if k==1:payload=payload[:8]+alias.encode().ljust(32,b'\0')+payload[40:]
    parts.append(encode(k,v,payload))
   own[alias]=encode(native[0],native[1],b''.join(parts))
  missing=needed-own.keys();own.update({n:shared[n] if n in shared else fallback[n] for n in missing if n in shared or n in fallback})
  assert needed<=own.keys(),(src,needed-own.keys())
  members[dst+'.dff']=model;members[dst+'.txd']=dictionary(own)
  for line in current:
   f=[v.strip() for v in line.split(b',')]
   if len(f)==12 and f[1].decode()==dst:
    # Match the source wheels and component flags, keeping retail IDs and handling bindings.
    incoming=ide.get(src,ide.get('stall2') if src=='stallion' else None)
    if incoming:f[9:12]=incoming[9:12];rows[dst]=b', '.join(f)+b'\r\n'
  cname='armotruk' if src=='armotrk' else src
  if cname.encode() in col:
   data=bytearray(col[cname.encode()]);data[8:32]=dst.encode().ljust(24,b'\0');collisions[dst]=bytes(data)
  report.append(dict(source=src,target=dst,textures=sorted(own),model_sha256=digest(model),source_sha256=digest(donor[src+'.dff'])))
 assert all(digest(members[n])==v for n,v in protected.items())
 b.save_members('beta',members)
 b.template('data/default.ide',rows,lambda r:r.split(b',')[1].strip().decode() if len(r.split(b','))==12 else '',IDS['VehiclePack'])
 b.template('models/Coll/vehicles.col',collisions,lambda r:r[8:30].split(b'\0')[0].decode().lower(),IDS['VehiclePack'])
 # Preserve mission-compatible handling IDs; replace only independent retail rows.
 previous=json.loads((BUNDLE/'next-beta-integration.json').read_text()) if (BUNDLE/'next-beta-integration.json').exists() else {}
 protected_handling=previous.get('vehicles',{}).get('protected_handling',{})
 handling={key.lower():value.encode('latin1') for key,value in protected_handling.items()}
 source_rows={l.split()[0].decode():l.split() for l in (source/'bcia_handling.cfg').read_bytes().splitlines() if l.strip() and not l.startswith(b';')}
 existing={l.split()[0].decode():l.split() for l in b.load('data/handling.cfg').splitlines() if l.strip() and not l.startswith(b';')}
 for src,dst in mappings.items():
  donor_id=ide.get(src,[None]*5)[4]
  key=donor_id.decode() if donor_id else src.upper()
  # SENTINEL and STALLION handling is shared by Darkel variants.
  if key in source_rows and dst.upper() in existing and dst.upper() not in protected_handling and dst not in ('sentinel','stallion','idaho','infernus','kuruma'):
   f=source_rows[key];assert len(f)==32,(key,len(f));handling[dst]=dst.upper().encode()+b' '+b' '.join(f[1:])+b'\r\n'
 b.template('data/handling.cfg',handling,lambda r:r.split()[0].decode().lower() if r.split() else '',IDS['VehiclePack'])
 return dict(updated=report,protected=protected,protected_handling=protected_handling,unselected_variants=['lambo2 (alternate Infernus)','idaho (alternate Idaho)','brigham and tanker (no existing replacement slot)'])

def peds(b):
 members=b.members('gta3dpeds');source=INCOMING/'The Beta Collection/Pedestrians/BETA/models/gta3img';models={p.stem.lower():p.read_bytes() for p in source.glob('*') if p.suffix.lower()=='.dff'};txds={p.stem.lower():p.read_bytes() for p in source.glob('*') if p.suffix.lower()=='.txd'}
 if (INCOMING/'fatfemale01.txd').exists():txds['fatfemale01']=(INCOMING/'fatfemale01.txd').read_bytes()
 girls=INCOMING/"david's alpha styled shit/david's alpha styled shit"
 for name in ('prostitute','prostitute2'):models[name]=(girls/(name+'.dff')).read_bytes();txds[name]=(girls/(name+'.txd')).read_bytes()
 # Texture-only early variants retain their matching original mesh, rather than a GTA 3D mesh with different UVs.
 for name in txds:
  model=normalize_busker_model(trim(models[name])) if name in models else normalize_busker_model(original(BASE,'img:'+name+'.dff'))
  entries=textures(txds[name]);needed=texture_names(model)-{''};originals=textures(original(BASE,'img:'+name+'.txd'))
  entries.update({n:originals[n] for n in needed-entries.keys() if n in originals});assert needed<=entries.keys(),(name,needed-entries.keys())
  members[name+'.dff']=model;members[name+'.txd']=dictionary(entries)
 b.save_members('gta3dpeds',members)
 return dict(early_beta=sorted(txds.keys()-{'prostitute','prostitute2'}),rebeldavid_girls=['prostitute','prostitute2'],excluded=['PreRelease (late beta)','Characters (story actors)'])

def maps(b):
 source=INCOMING/'betamapbyAlexMoreau888';members=b.members('gta3dmap');files=[p for p in source.rglob('*') if p.suffix.lower() in ('.dff','.txd')]
 # Merge texture dictionaries: shared neighboring models retain their required original rasters.
 for p in files:
  name=p.name.lower();data=trim(p.read_bytes())
  if p.suffix.lower()=='.txd':
   previous=members.get(name)
   if not previous:
    try:previous=original(BASE,'img:'+name)
    except ValueError:previous=None
   merged=textures(previous) if previous else {};merged.update(textures(data));data=dictionary(merged)
  members[name]=data
 # One Duncans material references a tire raster supplied in another map dictionary.
 shared={}
 for name,data in members.items():
  if name.endswith('.txd'):
   for key,value in textures(data).items():shared.setdefault(key,value)
 for model,txd in [('clnm_stadium','comstadium'),('com_hospital','comhospital'),('com_land_128','comhospital'),('redlightbuild08a','indredlitblk1b'),('ind_mainten2','maindragn')]:
  required=texture_names(members[model+'.dff'])-{''};own=textures(members[txd+'.txd']);missing=required-own.keys()
  assert missing<=shared.keys(),(model,missing-shared.keys())
  own.update({n:shared[n] for n in missing});members[txd+'.txd']=dictionary(own)
 # Replace the matching collision in the already-loaded Staunton collision file.
 data=b.load('data/gta3dmap.dat');retail=original(BASE,'data/maps/comntop/comntop.col');replacement=collision_records(source/'Beta Stadium/Clnm_stadium.col');assert len(replacement)==1
 from tempfile import TemporaryDirectory
 with TemporaryDirectory() as tmp:
  p=Path(tmp)/'old.col';p.write_bytes(retail);records=collision_records(p)
  assert set(replacement)<=records.keys();records.update(replacement);b.store('data/gta3dmap/alex-staunton.col',b''.join(records.values()),'data/maps/comntop/comntop.col')
 old=b'COLFILE 2 DATA\\MAPS\\COMNTOP\\COMNTOP.COL'
 assert old in data.upper() or b'ALEX-STAUNTON.COL' in data.upper();data=re.sub(rb'(?im)^COLFILE 2 DATA\\MAPS\\COMNTOP\\COMNTOP.COL\r?$',b'COLFILE 2 DATA/GTA3DMAP/ALEX-STAUNTON.COL',data)
 b.store('data/gta3dmap.dat',data);b.save_members('gta3dmap',members)
 return dict(author='AlexMoreau888',models=sorted(p.name.lower() for p in files if p.suffix.lower()=='.dff'),collision='Clnm_stadium',placements='Existing corresponding IDE/IPL transforms retained on Portland and Staunton')

def main():
 b=Bundle();report=dict(vehicles=cars(b),peds=peds(b),map=maps(b));b.store('credits/Next beta packages/README.txt',b'Updated vehicles: BetaCarsInActionWIP by adv_enture1995 and rebeldavid2010.\nEarly beta pedestrians: The Beta Collection (original source attribution retained; individual authors unverified).\nAlpha-styled prostitute and prostitute2: rebeldavid2010.\nBeta Stadium, Ammu-Nation, Carson Hospital and Duncans: AlexMoreau888.\n');b.finish();(BUNDLE/'next-beta-integration.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:len(v.get('updated',v.get('early_beta',v.get('models',[])))) for k,v in report.items()}))
if __name__=='__main__':main()
