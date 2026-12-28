"""Bind Luigi's beta head mesh to the original animated cutscene facial rig."""
import struct,json
import numpy as np
from update_beta_packages import Bundle,BASE,BUNDLE
from beta_bundle import original,digest
from retarget_lcs_peds import chunks,encode,skin_data
from import_gta3d import geometries

def geometry_vertices(raw):
 flags,nt,nv,nm=struct.unpack_from('<4I',raw);assert nm==1
 nuv=(flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0)
 morph=28+(nv*4 if flags&8 else 0)+nv*8*nuv+nt*8
 assert struct.unpack_from('<2I',raw,morph+16)==(1,1)
 return nv,morph,np.frombuffer(raw,'<f4',nv*3,morph+24).reshape(-1,3).copy()

def build_head(body,native):
 root=list(chunks(native))[0];parts=list(chunks(root[2]));nativegeo=next(p for k,v,p in chunks(next(p for k,v,p in parts if k==26)) if k==15)
 plugin,inverses,oldindices,oldweights,matrix_start,used=skin_data(nativegeo)
 _,_,points=geometry_vertices(next(p for k,v,p in chunks(nativegeo) if k==1))
 beta=list(chunks(list(chunks(body))[0][2]));geo_list=[(k,v,p) for k,v,p in chunks(next(p for k,v,p in beta if k==26)) if k==15]
 frames=list(chunks(next(p for k,v,p in beta if k==14)));names=[next(p for k,v,p in chunks(p) if k==0x253F2FE).split(b'\0')[0].lower() for k,v,p in frames[1:]]
 fi=names.index(b'shead');gi=next(struct.unpack_from('<2I',next(p for k,v,p in chunks(p) if k==1))[1] for k,v,p in beta if k==20 and struct.unpack_from('<I',next(p for k,v,p in chunks(p) if k==1))[0]==fi)
 _,version,geo=geo_list[gi];raw=bytearray(next(p for k,v,p in chunks(geo) if k==1));nv,morph,vertices=geometry_vertices(raw)
 # The native cutscene renderer adds +90 degrees about Y. Bake its inverse
 # into the rigid Shead mesh, so its placement remains exactly the same.
 rotation=np.array([[0,0,-1],[0,1,0],[1,0,0]],dtype=np.float32)
 vertices=vertices@rotation.T;raw[morph+24:morph+24+nv*12]=vertices.astype('<f4').tobytes()
 normals=np.frombuffer(raw,'<f4',nv*3,morph+24+nv*12).reshape(-1,3).copy()@rotation.T
 raw[morph+24+nv*12:morph+24+nv*24]=normals.astype('<f4').tobytes()
 centre=np.frombuffer(raw,'<f4',3,morph).copy()@rotation.T;raw[morph:morph+12]=centre.astype('<f4').tobytes()
 indices=np.zeros((nv,4),np.uint8);weights=np.zeros((nv,4),'<f4')
 distances=np.sum((vertices[:,None]-points[None])**2,axis=2)
 nearest=np.argsort(distances,axis=1)[:,:4]
 for i,neighbors in enumerate(nearest):
  spatial=1/np.maximum(distances[i,neighbors],1e-8);spatial/=spatial.sum();accum={}
  for n,s in zip(neighbors,spatial):
   for bone,w in zip(oldindices[n],oldweights[n]):accum[int(bone)]=accum.get(int(bone),0)+float(w*s)
  top=sorted(accum.items(),key=lambda x:-x[1])[:4];total=sum(w for _,w in top)
  for j,(bone,w) in enumerate(top):indices[i,j]=bone;weights[i,j]=w/total
 # Reuse the complete 19-bone facial hierarchy, bind matrices and animation IDs.
 skin=plugin[:4+used]+indices.tobytes()+weights.tobytes()+plugin[matrix_start:]
 geometry=[]
 for k,v,p in chunks(geo):
  if k==1:p=bytes(raw)
  elif k==3:p=b''.join(encode(ek,ev,ep) for ek,ev,ep in chunks(p) if ek!=0x116)+encode(0x116,version,skin)
  geometry.append(encode(k,v,p))
 replacement=encode(15,version,b''.join(geometry));rebuilt=[]
 for k,v,p in parts:
  if k==26:
   p=b''.join(encode(gk,gv,struct.pack('<I',1)) if gk==1 else replacement if gk==15 else encode(gk,gv,gp) for gk,gv,gp in chunks(p))
  rebuilt.append(encode(k,v,p))
 result=encode(root[0],root[1],b''.join(rebuilt))
 assert np.allclose(weights.sum(1),1) and np.count_nonzero(weights[:,1:])>0
 return result,dict(vertices=nv,bones=len(inverses),weighted_vertices=int(np.count_nonzero(weights[:,1:].sum(1))),max_projection_distance=float(np.sqrt(distances.min(1)).max()))

def main():
 b=Bundle();members=b.members('betaml');head,report=build_head(members['luigi.dff'],original(BASE,'img:luigih.dff'))
 members['luigih.dff']=head;members['luigih.txd']=members['luigi.txd']
 # Reconstruct original facial-rig portions from the user's retail files.
 b.rows['archive-members/betaml/luigih.dff']={'base':'img:luigih.dff'}
 b.rows['archive-members/betaml/luigih.txd']={'base':'img:kenji.txd'}
 b.save_members('betaml',members);b.finish()
 (BUNDLE/'luigi-facial-rig.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
