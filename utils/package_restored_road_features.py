"""Update credit strings without dropping existing translations, then install the bundle."""
from pathlib import Path
import gzip, hashlib, json, shutil
from beta_bundle import original, restore, delta, digest, install_bundle
from prepare_beta_assets import read_gxt, write_gxt

def main():
 root=Path(__file__).resolve().parents[1]
 bundle=root/'beta-assets';base=root.parent/'gta3pcdata';output=root/'artifacts/re3beta-win64-selettore'
 manifest_path=bundle/'manifest.json';manifest=json.loads(manifest_path.read_text())
 labels={'RB_AIRC':'Destroyable Airtrain - Silent','RB_AIRV':'Airtrain beta reference - Vadim M.'}
 keys={k.encode().ljust(8,b'\0') for k in labels}
 updated=0
 for row in manifest['files']:
  if '/text/' not in '/'+row['path'].lower() or not row['path'].lower().endswith('.gxt'):continue
  asset=bundle/row['asset'];payload=asset.read_bytes()
  if 'base' in row:
   source=original(base,row['base']);assert digest(source)==row['base_sha256']
   data=restore(source,json.loads(gzip.decompress(payload))['operations'])
  else:data=payload
  target=output/row['path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
  before=read_gxt(target);after=dict(before)
  for key,value in labels.items():after[key.encode().ljust(8,b'\0')]=(value+'\0').encode('utf-16le')
  write_gxt(target.parent.parent,target.name,after)
  data=target.read_bytes();verified=read_gxt(target)
  assert all(verified[k]==v for k,v in before.items() if k not in keys)
  row['sha256']=digest(data);row['size']=len(data)
  if 'base' in row:
   patch=dict(row);patch['operations']=delta(source,data)
   assert restore(source,patch['operations'])==data
   asset.write_bytes(gzip.compress(json.dumps(patch).encode(),mtime=0))
  else:asset.write_bytes(data)
  updated+=1
 manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
 install_bundle(bundle,base,output)
 shutil.copytree(bundle/'credits/Destroyable Airtrain',output/'credits/Destroyable Airtrain',dirs_exist_ok=True)
 shutil.copyfile(root/'build/re3beta/src/Release/re3.exe',output/'re3.exe')
 shutil.copyfile(root/'CREDITS.md',output/'CREDITS.md')
 source=bundle/'sources/Destroyable Airtrain'
 report={'author':'Silent (CookiePLMonster)','acknowledgment':'Vadim M.',
  'source_url':'https://github.com/CookiePLMonster/Destroyable-Airtrain/blob/master/Airtrain/dllmain.cpp',
  'integration':'Native CPlane::TestRocketCollision, Beta On only; 15m Airtrain radius; existing Dodo behavior preserved.',
  'original_asi_loaded':False,
  'source_files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in source.iterdir() if p.is_file()}}
 (bundle/'destroyable-airtrain.json').write_text(json.dumps(report,indent=2)+'\n')
 print(f'Updated {updated} GXT files; installed executable, LCS archive and Silent credits.')
if __name__=='__main__':main()
