"""Validate complete additive LCS packaging against installed story definitions."""
import json
from pathlib import Path
import struct
import unittest
from beta_bundle import digest

ROOT=Path(__file__).resolve().parents[1]
BUNDLE=ROOT/'beta-assets'
OUTPUT=ROOT/'artifacts/re3beta-win64-selettore'

class LcsPeds(unittest.TestCase):
 def test_all_variants_are_isolated_and_verified(self):
  report=json.loads((BUNDLE/'lcs-peds.json').read_text())
  manifest=json.loads((BUNDLE/'manifest.json').read_text())
  entries={e['path']:e for e in manifest['files']}
  models=report['models']
  self.assertEqual(report['author'],'ForeverL')
  self.assertEqual([m['id'] for m in models],list(range(5200,5328)))
  self.assertEqual(len({m['name'] for m in models}),128)
  for path in report['files']:
   entry=entries[path];data=(BUNDLE/entry['asset']).read_bytes()
   self.assertEqual(digest(data),entry['sha256'],path)
   self.assertEqual(len(data),entry['size'],path)
  for model in models:
   name='archive-members/lcspeds/'+model['name']+'.dff'
   self.assertEqual(entries[name]['sha256'],model['dff_sha256'])
  # Every normal IDE, including the original supplied city, must keep its IDs.
  for base in (ROOT.parent/'gta3pcdata',OUTPUT):
   for path in (base/'data').rglob('*.ide'):
    if path.name.lower()=='lcspeds.ide':continue
    for line in path.read_text(encoding='latin-1').splitlines():
     field=line.split(',')[0].strip()
     if field.isdecimal():self.assertFalse(5200<=int(field)<=5327,str(path))

 def test_archive_roundtrip_and_ped_definitions(self):
  if not (OUTPUT/'models/lcspeds/lcs.img').exists():self.skipTest('Installed package not present')
  report=json.loads((BUNDLE/'lcs-peds.json').read_text())
  rows=[line.split(', ') for line in (OUTPUT/'data/lcspeds.ide').read_text().splitlines() if ',' in line and not line.startswith('#')]
  self.assertEqual(len(rows),128)
  index={name.rstrip(b'\0').decode():(offset,size) for offset,size,name in struct.iter_unpack('<II24s',(OUTPUT/'models/lcspeds/lcs.dir').read_bytes())}
  self.assertEqual(len(index),256)
  with (OUTPUT/'models/lcspeds/lcs.img').open('rb') as image:
   for model,row in zip(report['models'],rows):
    self.assertEqual(int(row[0]),model['id'])
    self.assertEqual(row[1:3],[model['name']]*2)
    self.assertEqual(row[4],'STAT_SENSIBLE_GIRL' if model['female'] else 'STAT_SENSIBLE_GUY')
    for suffix in ('.dff','.txd'):
     name=model['name']+suffix;offset,size=index[name]
     expected=(BUNDLE/'files/archive-members/lcspeds'/name).read_bytes()
     image.seek(offset*2048);data=image.read(size*2048)
     self.assertEqual(data[:len(expected)],expected)
     self.assertFalse(any(data[len(expected):]))

 def test_all_skeletons_match_native_animation_traversal(self):
  from prepare_buskers import _read_npc
  expected=['swaist','supperlegr','slowerlegr','sfootr','supperlegl','slowerlegl','sfootl',
            'smid','storso','shead','supperarmr','slowerarmr','srhand','supperarml','slowerarml','slhand']
  for path in (BUNDLE/'files/archive-members/lcspeds').glob('*.dff'):
   frames=_read_npc(path)
   def traverse(i):
    return [frames[i]['name'].lower()]+sum((traverse(j) for j in reversed(range(len(frames))) if frames[j]['parent']==i),[])
   self.assertEqual(traverse(0)[1:],expected,path.name)
   self.assertNotEqual(frames[0]['name'].lower(),'swaist')
   self.assertEqual(len({f['name'].lower() for f in frames}),17)

 def test_conversion_preserves_world_geometry_and_uvs(self):
  import numpy as np
  from prepare_buskers import _read_npc
  source=ROOT.parent/'da aggiungere/lcs_peds_by_ForeverL'
  if not source.exists():self.skipTest('Original maintainer pack not present')
  report=json.loads((BUNDLE/'lcs-peds.json').read_text())
  for model in report['models']:
   original=source/model['source'];data=original.read_bytes()
   self.assertEqual(digest(data),model['source_dff_sha256'])
   before=_read_npc(data[:12+struct.unpack_from('<I',data,4)[0]])
   after=_read_npc(BUNDLE/'files/archive-members/lcspeds'/str(model['name']+'.dff'))
   byname={f['name'].lower():f for f in after[1:]}
   for frame in before[1:]:
    if 'geometry' not in frame:continue
    new=byname[frame['name'].lower()]
    oldgeo,newgeo=frame['geometry'],new['geometry']
    oldvertices=oldgeo['vertices']@frame['world'][:3,:3].T+frame['world'][:3,3]
    newvertices=newgeo['vertices']@new['world'][:3,:3].T+new['world'][:3,3]
    np.testing.assert_allclose(newvertices,oldvertices,atol=1e-5)
    np.testing.assert_array_equal(newgeo['uv'],oldgeo['uv'])
    self.assertEqual(newgeo['triangles'],oldgeo['triangles'])

if __name__=='__main__':unittest.main()
