"""Read ZIP metadata and selected non-audio map/art entries using HTTP ranges.

Never downloads the complete release or audio/movie entries. The entry allowlist
is explicit; ZIP CRC checks remain enabled. Assets are retained for rebuilding.
"""
import io,json,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
META=ROOT.parent/'references/release-metadata.json'
OUT=ROOT/'beta-assets/sources/rnc-selected'

class RemoteZip(io.RawIOBase):
 def __init__(self,url,size):self.url=url;self.size=size;self.pos=0
 def seekable(self):return True
 def readable(self):return True
 def tell(self):return self.pos
 def seek(self,offset,whence=0):
  self.pos=offset if whence==0 else self.pos+offset if whence==1 else self.size+offset
  if self.pos<0:raise ValueError('Negative seek')
  return self.pos
 def read(self,n=-1):
  n=self.size-self.pos if n<0 else min(n,self.size-self.pos)
  if n<=0:return b''
  start=self.pos;end=start+n-1
  request=urllib.request.Request(self.url,headers={'Range':f'bytes={start}-{end}','Accept-Encoding':'identity'})
  with urllib.request.urlopen(request,timeout=60) as response:
   if response.status!=206 or response.headers.get('Content-Range')!=f'bytes {start}-{end}/{self.size}':
    raise ValueError('Server did not honor exact range')
   data=response.read(n+1)
  if len(data)!=n:raise ValueError('Range length mismatch')
  self.pos+=n;return data

def open_remote():
 meta=json.loads(META.read_text())
 return zipfile.ZipFile(RemoteZip(meta['url'],meta['size']))

def reconstruct_railway():
 import gzip,xml.etree.ElementTree as ET,hashlib
 from beta_bundle import game_file
 tree=ET.fromstring(gzip.decompress((OUT/'engine/recipes.gz').read_bytes()))
 recipe=next(n for n in tree.findall('file') if n.get('install','').endswith('/E3 Elevated Railway/railway.txd'))
 # The pooled literals contain visual edits and audio headers/index metadata.
 # Music payloads are separate FLAC entries; no FLAC/sample entry is read here.
 for node in tree.findall('file'):
  if node.findall('flac'):
   assert sum(int(x.get('size')) for x in node.findall('literal'))<=105
 end=max(int(n.get('start'))+int(n.get('size')) for n in recipe.findall('literal'))
 with open_remote() as archive:
  with archive.open('engine/import.bin') as stream:pool=stream.read(end)
 data=bytearray()
 for node in recipe:
  start,size=int(node.get('start')),int(node.get('size'))
  if node.tag=='literal':part=pool[start:start+size]
  elif node.tag=='copy':
   with game_file(ROOT.parent/'gta3pcdata',node.get('source')).open('rb') as stream:stream.seek(start);part=stream.read(size)
  else:raise ValueError('Unexpected railway recipe instruction')
  assert len(part)==size;data.extend(part)
 assert hashlib.sha256(data).hexdigest()==recipe.get('sha')
 target=OUT/'derived/railway.txd';target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
 print('Verified reconstructed railway dictionary:',len(data),'bytes')

if __name__=='__main__':
 import sys
 if '--railway' in sys.argv:
  reconstruct_railway();raise SystemExit(0)
 with open_remote() as archive:
  if '--list' in sys.argv:
   rows=[dict(name=i.filename,size=i.file_size,compressed=i.compress_size,offset=i.header_offset) for i in archive.infolist()]
   (ROOT.parent/'references/release-zip-index.json').write_text(json.dumps(rows,indent=2))
   print('Indexed',len(rows),'entries; no payload files downloaded')
  else:
   selected=json.loads((ROOT.parent/'references/rnc-selection.json').read_text())
   for name in selected:
    p=Path(name)
    if p.is_absolute() or '..' in p.parts or p.suffix.lower() not in {'.dff','.txd','.ipl','.ide','.col','.dat','.xml','.txt','.gz'}:
     raise ValueError('Unapproved asset path '+name)
    if any(v in name.lower() for v in ('/audio/','/movies/','/radio','/music/')):raise ValueError('Non-visual entry')
    target=OUT/p
    if not target.exists():
     data=archive.read(name);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    print(name,flush=True)
