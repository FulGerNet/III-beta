"""Color the two bridge-intro wrecks without affecting drivable vehicles."""
import json,struct
import numpy as np
from PIL import Image
from prepare_last_release_fixes import *
from prepare_beta_presentation import screen_dictionary
from import_gta3d import decode,texture_names

BLUE=(30,55,96)
AQUA=(65,153,143)

def main():
 b=Bundle();m=b.members('gta3dmap')
 model=retained('bridgefukb-before.dff',m['bridgefukb.dff'])
 txd=retained('introbits-before.txd',m['introbits.txd']);own=textures(txd)
 image=np.array(decode(own['enforcerbody64']).convert('RGBA'));image[:,:,:3]=(image[:,:,:3].astype(np.uint16)*np.array(BLUE,dtype=np.uint16)//255).astype(np.uint8)
 blue='intro_police_blue';aqua='intro_car_aqua'
 own.update(textures(screen_dictionary(blue,Image.fromarray(image))))
 own.update(textures(screen_dictionary(aqua,Image.new('RGBA',(4,4),(*AQUA,255)))))
 root=list(chunks(model))[0];out=[];changes=[]
 for k,v,p in parts(model):
  if k==26:
   geos=[]
   for q,w,r in chunks(p):
    if q==15:
     sub=[]
     for a,c,e in chunks(r):
      if a==8:
       mats=[];index=-1
       for x,y,z in chunks(e):
        if x==7:
         index+=1;selected=blue if index==3 else aqua if index in (14,16) else None
         if selected:
          entries=list(chunks(z));mat=[]
          for mk,mv,mp in entries:
           if mk==1:
            raw=bytearray(mp);raw[4:8]=bytes((255,255,255,255));struct.pack_into('<I',raw,12,1);mp=bytes(raw)
           if mk!=6:mat.append(encode(mk,mv,mp))
          texture=encode(6,y,encode(1,y,struct.pack('<I',0x1102))+encode(2,y,(selected.encode()+bytes(4))[:((len(selected)+4)//4)*4])+encode(2,y,bytes(4))+encode(3,y,b''))
          # Texture precedes material extensions in RenderWare streams.
          z=b''.join(mat[:1])+texture+b''.join(mat[1:]);changes.append({'slot':index,'texture':selected})
        mats.append(encode(x,y,z))
       e=b''.join(mats)
      sub.append(encode(a,c,e))
     r=b''.join(sub)
    geos.append(encode(q,w,r))
   p=b''.join(geos)
  out.append(encode(k,v,p))
 result=encode(16,root[1],b''.join(out));assert len(changes)==3
 assert texture_names(result)<=own.keys()
 m['bridgefukb.dff']=result;m['introbits.txd']=dictionary(own);b.save_members('gta3dmap',m);b.finish()
 report={'package':'GTA3DMap','model':'bridgefukb','police_blue_rgb':BLUE,'car_aqua_rgb':AQUA,'materials':changes,'model_sha256':digest(result),'textures_sha256':digest(m['introbits.txd']),'preserved':'geometry, UVs, baked lighting, police white panels, decals, glass, wheels, collision, intro timing and all drivable vehicles'}
 (BUNDLE/'intro-wreck-colors.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
