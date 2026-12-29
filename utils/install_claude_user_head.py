"""Install the submitted head while retaining the existing native body and rig."""
import json,struct
from pathlib import Path
from PIL import Image
from update_beta_packages import Bundle,ROOT
from retarget_lcs_peds import chunks,encode
from import_gta3d import textures,dictionary,texture_names
from prepare_beta_presentation import screen_dictionary
from beta_bundle import digest

SOURCE=ROOT.parent/'claudebeta/Claude_Beta_Final.blend'
if not SOURCE.exists():SOURCE=ROOT/'beta-assets/sources/claude-final-user/Claude_Beta_Final.blend'
PNG=SOURCE.with_suffix('.png')
EXPORT=ROOT/'build/claude-final-user-export'

def parts(data):return list(chunks(next(p for k,v,p in chunks(data) if k==16)))
def head_index(data):
 p=parts(data)
 frames=list(chunks(next(p for k,v,p in p if k==14)))
 names=[next(p for k,v,p in chunks(ext) if k==0x253f2fe).split(b'\0')[0].decode().lower() for k,v,ext in frames[1:]]
 for k,v,p in p:
  if k==20:
   fi,gi=struct.unpack_from('<II',next(p for k,v,p in chunks(p) if k==1))
   if names[fi]=='shead':return gi
 raise ValueError('Head atomic missing')
def geometry_list(data):return [p for k,v,p in chunks(next(p for k,v,p in parts(data) if k==26)) if k==15]
def replace_head(old,geometry):
 root=list(chunks(old));idx=head_index(old);rebuilt=[]
 for k,v,p in parts(old):
  if k==26:
   result=[];i=0
   for gk,gv,gp in chunks(p):
    if gk==15:
     if i==idx:gp=geometry
     i+=1
    result.append(encode(gk,gv,gp))
   p=b''.join(result)
  rebuilt.append(encode(k,v,p))
 data=encode(16,root[0][1],b''.join(rebuilt))
 assert [i for i,(a,b) in enumerate(zip(geometry_list(old),geometry_list(data))) if a!=b]==[idx]
 assert len(geometry_list(old))==len(geometry_list(data))==16
 assert [(k,v,p) for k,v,p in parts(old) if k!=26]==[(k,v,p) for k,v,p in parts(data) if k!=26]
 return data

def main():
 receipt=EXPORT/'conversion-report.json'
 if (not receipt.exists() or json.loads(receipt.read_text())['source_sha256']!=digest(SOURCE.read_bytes()) or
     json.loads(receipt.read_text()).get('exporter_sha256')!=digest((ROOT/'utils/prepare_claude_beta_blender.py').read_bytes())):
  import shutil,subprocess,os,re
  executable=shutil.which('blender')
  if not executable:
   choices=sorted(Path(os.environ.get('ProgramFiles','C:/Program Files')).glob('Blender Foundation/*/blender.exe'),key=lambda p:tuple(map(int,re.findall(r'\d+',p.parent.name))),reverse=True)
   if choices:executable=str(choices[0])
  if not executable:raise ValueError('Blender is required to export the submitted head')
  subprocess.run([executable,'--background',str(SOURCE),'--disable-autoexec','--python',str(ROOT/'utils/prepare_claude_beta_blender.py'),'--','--output',str(EXPORT)],check=True)
 b=Bundle();members=b.members('claudebeta');export=(EXPORT/'player.dff').read_bytes()
 report=json.loads((EXPORT/'conversion-report.json').read_text())
 assert report['source_sha256']==digest(SOURCE.read_bytes())
 geometry=geometry_list(export)[head_index(export)]
 # The image assigned to the head inside Blender is authoritative. An external
 # PNG can lag behind texture-paint edits saved only in the blend's packed image.
 required=texture_names(encode(15,0x0800ffff,geometry))
 assert required=={'claude_beta_final'},required
 native=textures((EXPORT/'player.txd').read_bytes())['claude_beta_final']
 # Blender's head uses MIRROR for UVs outside 0..1. Retain that sampler mode.
 rebuilt=[]
 k,v,body=list(chunks(native))[0]
 for ck,cv,p in chunks(body):
  if ck==1:p=p[:4]+struct.pack('<I',0x2202)+p[8:]
  rebuilt.append(encode(ck,cv,p))
 native=encode(k,v,b''.join(rebuilt))
 old=(ROOT/'beta-assets/sources/claude-final-user/before');old.mkdir(parents=True,exist_ok=True)
 for n in ('player.dff','playerp.dff','player.txd','playerp.txd'):
  if not (old/n).exists():(old/n).write_bytes(members[n])
 before={n:digest((old/n).read_bytes()) for n in ('player.dff','playerp.dff','player.txd','playerp.txd')}
 for n in ('player.dff','playerp.dff'):members[n]=replace_head((old/n).read_bytes(),geometry)
 for n in ('player.txd','playerp.txd'):
  t=textures((old/n).read_bytes());t['claude_beta_final']=native
  # Retain all original rasters: the native body remains byte-identical.
  members[n]=dictionary(t)
 assert texture_names(members['player.dff'])<=textures(members['player.txd']).keys()
 b.save_members('claudebeta',members);b.finish()
 target=ROOT/'beta-assets/sources/claude-final-user';target.mkdir(parents=True,exist_ok=True)
 import shutil
 if SOURCE.resolve()!=(target/SOURCE.name).resolve():shutil.copyfile(SOURCE,target/SOURCE.name)
 if PNG.exists() and PNG.resolve()!=(target/PNG.name).resolve():shutil.copyfile(PNG,target/PNG.name)
 from import_gta3d import decode
 decode(native).save(target/'head-from-blend.png')
 result=dict(source=SOURCE.name,source_sha256=digest(SOURCE.read_bytes()),texture_origin='assigned image inside Claude_Beta_Final.blend',texture_sha256=digest(native),texture_bgra_sha256=report['texture_bgra_sha256']['Claude_Beta_Final'],
             changed_geometry='Shead',unchanged_body_geometries=15,skeleton_and_atomics_unchanged=True,head_sampler='mirror U/V',
             previous_members=before,members={n:digest(v) for n,v in members.items()})
 (ROOT/'beta-assets/claude-head-v030.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
