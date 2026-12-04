from pathlib import Path
import json,struct,unittest
import numpy as np
from beta_bundle import original,restore,digest
from retarget_lcs_peds import chunks
from remove_newport_bridges import bridge_mask,remove_collision
ROOT=Path(__file__).resolve().parents[1]
def geometries(data):
 parts=list(chunks(next(p for k,v,p in chunks(data) if k==16)))
 result=[]
 for k,v,p in chunks(next(p for k,v,p in parts if k==26)):
  if k!=15:continue
  raw=next(p for k,v,p in chunks(p) if k==1);flags,nt,nv,nm=struct.unpack_from('<4I',raw)
  uv=(flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0)
  start=28+(nv*4 if flags&8 else 0)+nv*8*uv
  rows=np.frombuffer(raw,dtype='<u2',count=nt*4,offset=start).reshape(-1,4)
  vertices=np.frombuffer(raw,dtype='<f4',count=nv*3,offset=start+nt*8+24).reshape(-1,3)
  result.append((raw,start,rows,vertices))
 return result
class NewportBridges(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  if not (ROOT.parent/'gta3pcdata/models/gta3.img').exists() or not (ROOT/'artifacts/re3beta-win64-selettore/models/newportbeta/towers.img').exists():
   raise unittest.SkipTest('Original game and installed package required')
 def test_only_three_bridge_surfaces_are_removed(self):
  base=ROOT.parent/'gta3pcdata';bundle=ROOT/'beta-assets'
  report=json.loads((bundle/'newport-bridges.json').read_text())
  archive=ROOT/'artifacts/re3beta-win64-selettore/models/newportbeta/towers.img'
  data=archive.read_bytes();data=data[:12+struct.unpack_from('<I',data,4)[0]]
  before=geometries(original(base,'img:block4_scraperl0.dff'));after=geometries(data)
  removed=0
  for (raw,start,rows,vertices),(newraw,newstart,newrows,newvertices) in zip(before,after):
   mask=bridge_mask(vertices[rows[:,[1,0,3]]]);removed+=int(mask.sum())
   np.testing.assert_array_equal(newrows,rows[~mask]);np.testing.assert_array_equal(vertices,newvertices)
   self.assertEqual(raw[8:start],newraw[8:newstart])
   self.assertEqual(raw[start+len(rows)*8:],newraw[newstart+len(newrows)*8:])
   self.assertFalse(bridge_mask(newvertices[newrows[:,[1,0,3]]]).any())
  self.assertEqual(removed,48);self.assertEqual(report['removed_render_triangles'],[16,16,16])
  # The distant retail mesh already has an open gap; no LOD replacement is needed.
  for raw,start,rows,vertices in geometries(original(base,'img:lodck4_scraperl0.dff')):
   self.assertFalse(bridge_mask(vertices[rows[:,[1,0,3]]]).any())
 def test_collision_chunks_remain_valid(self):
  base=ROOT.parent/'gta3pcdata';path='data/maps/comnbtm/comnbtm.col'
  expected,counts=remove_collision(original(base,path))
  def records(data):
   pos=0;result={}
   while pos<len(data):
    magic,size=struct.unpack_from('<4sI',data,pos);self.assertEqual(magic,b'COLL')
    record=data[pos+8:pos+8+size];self.assertEqual(len(record),size)
    name=record[:22].split(b'\0')[0].decode().lower();result[name]=record;pos+=8+size
   self.assertEqual(pos,len(data));return result
  before=records(expected)
  after=records((ROOT/'artifacts/re3beta-win64-selettore'/path).read_bytes())
  self.assertEqual(set(before),set(after))
  # Other Beta restorations also modify this COL; retain those records.
  self.assertEqual(before['block4_scraperl0'],after['block4_scraperl0'])
  self.assertEqual(counts,dict(triangles=0,boxes=0)) # retail bridges are decorative
if __name__=='__main__':unittest.main()
