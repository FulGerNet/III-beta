"""Compare the downloaded reference's declared map hashes with local Beta III.

Reads reference data only; never runs its scripts or downloads game assets.
Overlay dictionaries/collisions require record-level review before any import.
"""
import collections
import json
import re
from pathlib import Path
from update_beta_packages import Bundle, ROOT, BASE
from beta_bundle import original, digest

REFERENCE = ROOT.parent / 'references/race-n-chase'
MAP_GROUPS = {
 'Bedford Avenue E3', 'Bedford Avenue Trees', 'Beta Liberty City',
 'Torrington Police Headquarters', 'GTA 2000 Mask Statue',
 'Chinatown Brick Corner', 'Chinatown Green', 'Chinatown Terraces',
 'Portland Final', 'Mixed Lighting', 'E3 Elevated Railway',
 'E3 Silver Train', 'E3 Ammu Nation Frontage', 'Yellow Street Newspaper',
 'Canopy Shadows', 'Petrol Advertising', 'Campus Courtyard', 'Campus Ground',
 'Campus Materials', 'Campus Roofs', 'Campus South', 'Campus Tower Roof',
}

def main():
 b = Bundle()
 declared = json.loads((REFERENCE/'mods/open_beta/baseline/manifest.json').read_text())
 additions = json.loads((REFERENCE/'mods/open_beta/additions.json').read_text())
 declared.update(additions['assets'])
 members = {m['name'].lower(): b.rows[m['path']]['sha256']
            for a in b.manifest['archives'] if a['path']=='models/re3beta/gta3dmap'
            for m in a['members']}
 # Runtime DAT selects the effective placement files, including SP:RP overrides.
 effective = {}
 for line in b.load('data/gta3dmap.dat').decode('latin1').splitlines():
  if line.upper().startswith(('IPL ', 'IDE ')):
   path=line.split(None,1)[1].replace('\\','/')
   effective[Path(path).name.lower()] = path
 rows=[]
 for path,sha in sorted(declared.items()):
  parts=path.split('/')
  if len(parts)<5 or parts[:2]!=['modloader','GTA III Beta'] or parts[2] not in MAP_GROUPS:
   continue
  if '/files/' not in path: continue
  group=parts[2]
  if group in ('Beta Liberty City','Portland Final'): group+=' / '+parts[3]
  target=path.split('/files/',1)[1]
  name=Path(target).name.lower()
  if Path(name).suffix not in ('.dff','.txd','.ipl','.ide','.col','.dat'): continue
  row=dict(group=group,reference=path,declared_sha256=sha)
  if 'texture-overlays/' in path or 'collision-overlays/' in path:
   row['status']='overlay_requires_record_comparison'
  else:
   try:
    if name.endswith(('.dff','.txd')):
     local=members.get(name)
     if local: origin='beta_map_archive'
     else: local=digest(original(BASE,'img:'+name));origin='retail_fallback'
    elif target.lower().startswith('data/'):
     source=effective.get(name,target)
     key=next((k for k in b.rows if k.lower()==source.lower()),None)
     local=digest(b.load(key) if key else original(BASE,source));origin=key or 'retail:'+source
    else: raise ValueError('No unambiguous runtime destination')
    row.update(local_sha256=local,local_origin=origin,
               status='same_declared_bytes' if sha==local else 'different_declared_bytes')
   except (ValueError,FileNotFoundError,KeyError): row['status']='no_resolved_local_counterpart'
  rows.append(row)
 summary={}
 for row in rows:
  counts=summary.setdefault(row['group'],collections.Counter());counts[row['status']]+=1
 report=dict(reference='https://github.com/darkcenturies/race-n-chase',
             commit='3a48cb1dd2516fd1afcd9964699a3599576ed89c',
             scope='Declared reference hashes, not downloaded game assets or gameplay verification. Different bytes do not prove an absent feature. Overlay hashes are not whole-file equivalents.',
             summary=summary,files=rows)
 (ROOT/'docs/race-n-chase-map-audit.json').write_text(json.dumps(report,indent=2)+'\n')
 for group,counts in summary.items():print(group,dict(counts))

if __name__=='__main__':main()
