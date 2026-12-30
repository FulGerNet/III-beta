"""Maintain independently switchable assets, mixed-data templates and menu labels.
Run from the workspace parent: python re3beta/utils/prepare_feature_options.py.
Original portions are stored as verified deltas, like the rest of the bundle.
"""
import difflib, gzip, json, re, struct, sys
from pathlib import Path
from beta_bundle import original, restore, delta, digest
from prepare_beta_assets import read_gxt, write_gxt, BETA_VEHICLE_NAMES, CUT_AUDIO_TEXT_KEYS
ROOT = Path(__file__).resolve().parents[1]
FEATURES = re.findall(r'X\((\w+), "(RBX\d+)", "([^"]+)"\)', (ROOT/'src/skel/win/BetaFeatures.h').read_text().split('enum Re3BetaFeature')[0])
IDS = {name:i for i,(name,_,_) in enumerate(FEATURES)}
PS2_MENU_LABELS = {
 'FEM_MP':'MULTIPLAYER',
 'RB_MPH':'Host game','RB_MPF':'Find game','RB_MPC':'Connection',
 'RB_MPP':'Player setup','RB_MPE':'Explore maps',
 'RB_MPN':'Preview only - networking is unavailable.',
 'RB_MPOF':'Unavailable','RB_MPD':'Deathmatch','RB_MPT':'Team deathmatch',
 'RB_MP02':'2','RB_MP04':'4','RB_MP08':'8','RB_MP16':'16',
 'RB_MPL':'LAN','RB_MPI':'Internet','RB_MPM':'Game type','RB_MPMA':'Map',
 'RB_MPMX':'Maximum players','RB_MPST':'Start game','RB_MPR':'Refresh list',
 'RB_MPJN':'Join game','RB_MPCT':'Connection type','RB_MPIP':'Direct connection',
 'RB_MPAP':'Appearance',
}

GROUPS = {
 'SchoolBus': 'school', 'PantoLuton': 'panto luton', 'BeamerHachura': 'beamer hachura',
 'PoliceEnforcer': 'police enforcer', 'Bobcat':'bobcat', 'Taxi':'taxi', 'Cheetah':'cheetah',
 'Infernus':'infernus', 'Faces':'eight eight2 eighth tony tonyh cat cath colrob betrob',
 'Buskers':'busker1 busker2 busker3 busker4', 'Sculpture':'kb_scrap_6 avery',
 'Darkel':'dyablo buggys novy xmags', 'PoliceTexture':'cop',
}
MODEL_FEATURE = {model:feature for feature,models in GROUPS.items() for model in models.split()}

def model_feature(name):
 return MODEL_FEATURE.get(name.lower(), 'VehiclePack')

def row_feature(row, fallback='Darkel'):
 tokens = re.findall(rb'[A-Za-z_][A-Za-z_0-9]*', row.lower())
 for token in tokens:
  if token.decode() in MODEL_FEATURE: return IDS[MODEL_FEATURE[token.decode()]]
 if any(t.decode() in VEHICLES for t in tokens): return IDS['VehiclePack']
 return IDS[fallback]

VEHICLES = set('ambulan securica barracks moonbeam bfinject bus cabbie blista chopper coach dodo esperant firetruk linerun trash patriot mrwhoop kuruma stretch peren predator manana idaho train rhino rumpo stinger sentinel mule banshee stallion'.split())

def template(before, after, binary=False):
 def records(data):
  if not binary:return data.splitlines(keepends=True)
  result=[];pos=0
  while pos<len(data):
   size=struct.unpack_from('<I',data,pos+4)[0]+8
   if data[pos:pos+4] not in (b'COLL',b'COL2',b'COL3') or size<32 or pos+size>len(data):raise ValueError('Invalid collision')
   result.append(data[pos:pos+size]);pos+=size
  return result
 def key(row):
  if binary:return row[8:30].split(b'\0')[0].lower()
  text=row.strip().lower()
  if not text or text.startswith((b'#',b';')):return text
  return re.split(rb'[,\s]+',text)[0]
 a,b=records(before),records(after);chunks=[]
 for op,i,j,k,l in difflib.SequenceMatcher(a=[key(x) for x in a],b=[key(x) for x in b],autojunk=False).get_opcodes():
  if op=='equal':
   for off,on in zip(a[i:j],b[k:l]):
    feature=row_feature(on[8:30] if binary else on)
    # GTA 3D pedestrians keep retail IDs and only change their TXD binding.
    if not binary and off != on:
     old,new=off.split(b','),on.split(b',')
     if len(old)>=4 and len(new)==len(old) and old[:2]==new[:2] and old[3:]==new[3:] and new[1].strip().lower()==new[2].strip().lower():
      feature=IDS['GTA3DPeds']
    chunks.append((feature,on,off))
  else:
   # Separate every inserted/deleted row: adjacent mods can share a diff span
   # (notably Darkel pedestrians and buskers) but must remain independent.
   for off in a[i:j]:
    chunks.append((row_feature(off[8:30] if binary else off),b'',off))
   for on in b[k:l]:
    chunks.append((row_feature(on[8:30] if binary else on),on,b''))
 return b'BFT1'+b''.join(struct.pack('<III',f,len(on),len(off))+on+off for f,on,off in chunks)

def render_template(data, enabled):
 assert data[:4]==b'BFT1';pos=4;result=bytearray()
 while pos<len(data):
  f,n,m=struct.unpack_from('<III',data,pos);pos+=12
  result.extend(data[pos:pos+n] if enabled(f) else data[pos+n:pos+n+m]);pos+=n+m
 assert pos==len(data)
 return bytes(result)

def prepare(base, output):
 bundle=ROOT/'beta-assets';manifest=json.loads((bundle/'manifest.json').read_text())
 def store(path,data,base_ref=None):
  row={'path':path,'sha256':digest(data),'size':len(data)}
  if base_ref:
   source=original(base,base_ref);asset='patches/'+path+'.json.gz'
   row.update(base=base_ref,base_sha256=digest(source),asset=asset)
   payload=gzip.compress(json.dumps({'operations':delta(source,data)}).encode(),mtime=0)
  else:asset='files/'+path;row['asset']=asset;payload=data
  target=bundle/asset;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(payload)
  manifest['files'][:]=[e for e in manifest['files'] if e['path'].lower()!=path.lower()];manifest['files'].append(row)
  target=output/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
 def read(row):
  data=b''.join((bundle/a).read_bytes() for a in row.get('assets',[row.get('asset')]))
  return restore(original(base,row['base']),json.loads(gzip.decompress(data))['operations']) if 'base' in row else data
 # File templates are ordinary manifest resources, so both installers support them.
 for path in ('data/default.ide','data/handling.cfg','data/carcols.dat','data/pedgrp.dat','models/Coll/vehicles.col'):
  row=next(e for e in manifest['files'] if e['path'].lower()==path.lower())
  before=original(base,path);after=read(row)
  if path.endswith('pedgrp.dat'):
   data=b'BFT1'+struct.pack('<III',IDS['Darkel'],len(after),len(before))+after+before
  else:data=template(before,after,path.endswith('.col'))
  assert render_template(data,lambda f:True)==after
  assert render_template(data,lambda f:False)==before
  store('features/templates/'+path+'.bin',data,path)
 labels={key:label for name,key,label in FEATURES if name!='Reserved09'}
 labels.update(PS2_MENU_LABELS)
 labels.update(RB_EXP='Beta experience',RB_EXT='Extra addons',RB_PASS='Passengers addon',RB_LCS='LCS Peds addon',RB_FP='First person settings',RB_RST='Restart Beta III to apply package changes.')
 # Preserve every language and all existing text when adding labels.
 for row in list(manifest['files']):
  path=row['path']
  if not path.lower().endswith('.gxt'):continue
  target=output/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(read(row))
  entries=read_gxt(target)
  for key,value in labels.items():entries[key.encode().ljust(8,b'\0')]=(value+'\0').encode('utf-16le')
  write_gxt(target.parent.parent,target.name,entries)
  store(path,target.read_bytes(),row.get('base'))
 # Generate independent name/subtitle variants, preserving engine translations.
 for row in list(manifest['files']):
  path=row['path']
  if not path.lower().startswith('text/') or not path.lower().endswith('.gxt'):continue
  enabled=read_gxt(output/path);classic=read_gxt(output/'classic'/path)
  for names in (False,True):
   for audio in (False,True):
    if names and audio:continue
    entries=dict(enabled)
    keys=[] if names else [key.encode().ljust(8,b'\0') for key in BETA_VEHICLE_NAMES]
    if not audio:keys.extend(CUT_AUDIO_TEXT_KEYS)
    for key in keys:
     if key in classic:entries[key]=classic[key]
    prefix='features/text-%d%d/'%(names,audio)
    out=output/prefix/path;out.parent.mkdir(parents=True,exist_ok=True)
    write_gxt(out.parent.parent,out.name,entries)
    store(prefix+path,out.read_bytes(),row.get('base'))
 source=ROOT.parent/'da aggiungere/ps2 animation/ped.ifp'
 if source.exists():store('anim/ped.ifp',source.read_bytes(),'anim/ped.ifp')
 (bundle/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 # Generate the archive routing table from the same authoritative classification.
 rows=[]
 archive=next(a for a in manifest['archives'] if a['path']=='models/re3beta/beta')
 for member in archive['members']:
  rows.append(' { "'+member['name']+'", BETA_'+('VehicleTextures' if member['name'].endswith('.txd') and model_feature(member['name'].rsplit('.',1)[0]) == 'VehiclePack' else model_feature(member['name'].rsplit('.',1)[0]))+' },')
 (ROOT/'src/skel/win/BetaArchiveFeatures.inc').write_text('// Generated by utils/prepare_feature_options.py.\n'+'\n'.join(rows)+'\n')
 print('Prepared',len(FEATURES),'features, data templates, all menu languages and PS2 animations')

if __name__=='__main__':
 prepare(ROOT.parent/'gta3pcdata',ROOT/'artifacts/re3beta-win64-selettore')
