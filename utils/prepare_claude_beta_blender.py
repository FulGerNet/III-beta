"""Blender background exporter for the definitive ClaudeBeta_fixed.blend.
Exports evaluated meshes/materials without saving or modifying the source blend.
"""
import bpy, struct, json, hashlib, sys, argparse
from pathlib import Path
from mathutils import Matrix, Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'re3beta/beta-assets/sources/claudebetatofix/fixed'
if '--' in sys.argv:
 parser=argparse.ArgumentParser()
 parser.add_argument('--output',type=Path,required=True)
 OUT=parser.parse_args(sys.argv[sys.argv.index('--')+1:]).output
OUT.mkdir(parents=True,exist_ok=True)
VERSION=0x0800ffff

def chunk(k,v):return struct.pack('<III',k,len(v),VERSION)+v

def string(v):
 raw=v.encode('ascii')+b'\0';return chunk(2,raw+bytes(-len(raw)%4))

def values(m):return [m[r][c] for c in range(3) for r in range(3)]+list(m.translation)
frames=json.loads((Path(__file__).parent/'claude_beta_skeleton.json').read_text())['frames']
for f in frames:
 f['local']=Matrix(f['local']);f['world']=frames[f['parent']]['world']@f['local'] if f['parent']>=0 else f['local']
# Export the rest shape even if the user left a pose selected in Blender.
for o in bpy.data.objects:
 if o.type=='ARMATURE':o.data.pose_position='REST'
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
textures={};newgeo=[];atomics=[];report=[]

def material(m):
 if not m or not m.node_tree:raise ValueError('Missing node material')
 nodes=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
 if len(nodes)!=1:raise ValueError('Expected one image in material '+m.name)
 img=nodes[0].image
 if not img.size[0] or not len(img.pixels):raise ValueError('Missing image '+img.name)
 # Keep the familiar native texture names, and use the new face image name.
 name=img.name.split('/')[-2] if '/' in img.name else Path(img.name).stem
 if len(name.encode('ascii'))>31:raise ValueError('Texture name too long: '+name)
 textures[name]=img
 address={'MIRROR':0x2202,'EXTEND':0x3302,'CLIP':0x3302}.get(nodes[0].extension,0x1102)
 tex=chunk(6,chunk(1,struct.pack('<I',address))+string(name)+string('')+chunk(3,b''))
 return chunk(7,chunk(1,struct.pack('<I4BII3f',0,255,255,255,255,1,1,1.,0.,1.))+tex+chunk(3,b''))

for fi,f in enumerate(frames):
 if f['parent']<0:continue
 o=bpy.data.objects.get(f['name'])
 if not o or o.type!='MESH':raise ValueError('Missing mesh '+f['name'])
 ev=o.evaluated_get(deps);mesh=ev.to_mesh()
 mesh.transform(f['world'].inverted()@ev.matrix_world)
 mesh.calc_loop_triangles()
 if not mesh.uv_layers.active:raise ValueError('Missing UV '+o.name)
 verts=[];normals=[];uvs=[];tri=[];lookup={}
 for t in mesh.loop_triangles:
  indices=[]
  for li in t.loops:
   loop=mesh.loops[li];pos=tuple(mesh.vertices[loop.vertex_index].co);normal=tuple(mesh.corner_normals[li].vector);uv=tuple(mesh.uv_layers.active.data[li].uv)
   key=pos+normal+uv
   if key not in lookup:lookup[key]=len(verts);verts.append(pos);normals.append(normal);uvs.append((uv[0],1-uv[1]))
   indices.append(lookup[key])
  tri.append((indices,t.material_index))
 if not verts or len(verts)>65535:raise ValueError('Invalid vertex count '+o.name)
 mats=[material(m) for m in mesh.materials]
 assert all(0<=m<len(mats) for _,m in tri)
 center=sum((Vector(p) for p in verts),Vector())/len(verts);radius=max((Vector(p)-center).length for p in verts)
 raw=struct.pack('<4I3f',0x10036,len(tri),len(verts),1,1.,1.,1.)
 raw+=b''.join(struct.pack('<2f',*uv) for uv in uvs)
 raw+=b''.join(struct.pack('<4H',i[1],i[0],mat,i[2]) for i,mat in tri)
 raw+=struct.pack('<4f2I',*center,radius,1,1)+b''.join(struct.pack('<3f',*p) for p in verts)+b''.join(struct.pack('<3f',*n) for n in normals)
 matlist=chunk(8,chunk(1,struct.pack('<I',len(mats))+struct.pack('<%di'%len(mats),*([-1]*len(mats))))+b''.join(mats))
 groups={}
 for indices,mat in tri:groups.setdefault(mat,[]).extend(indices)
 bm=struct.pack('<3I',0,len(groups),len(tri)*3)+b''.join(struct.pack('<2I',len(indices),mat)+struct.pack('<%dI'%len(indices),*indices) for mat,indices in sorted(groups.items()))
 newgeo.append(chunk(15,chunk(1,raw)+matlist+chunk(3,chunk(0x50e,bm))))
 atomics.append(chunk(20,chunk(1,struct.pack('<4I',fi,len(newgeo)-1,5,0))+chunk(3,b'')))
 report.append(dict(frame=f['name'],vertices=len(verts),triangles=len(tri)))
 ev.to_mesh_clear()
framebytes=struct.pack('<I',len(frames))+b''.join(struct.pack('<12fii',*values(f['local']),f['parent'],0) for f in frames)
dff=chunk(16,chunk(1,struct.pack('<I',len(atomics)))+chunk(14,chunk(1,framebytes)+b''.join(chunk(3,chunk(0x253f2fe,f['name'].encode())) for f in frames))+chunk(26,chunk(1,struct.pack('<I',len(newgeo)))+b''.join(newgeo))+b''.join(atomics)+chunk(3,b''))
# D3D8 RGBA8888 native textures and a GTA III compatible dictionary header.
texchunks=[];pixel_hashes={}
for name,img in textures.items():
 width,height=img.size[:];pixels=list(img.pixels[:]);data=bytearray(width*height*4)
 # Blender pixels have bottom-left origin; native raster rows start at the top.
 for y in range(height):
  for x in range(width):
   src=((height-1-y)*width+x)*4;dst=(y*width+x)*4
   r,g,b,a=(max(0,min(255,round(pixels[src+i]*255))) for i in range(4))
   data[dst:dst+4]=bytes((b,g,r,a))
 pixel_hashes[name]=hashlib.sha256(data).hexdigest()
 header=struct.pack('<II',8,0x1102)+name.encode().ljust(32,b'\0')+bytes(32)+struct.pack('<IIHHBBBBI',0x500,int(any(data[i]<255 for i in range(3,len(data),4))),width,height,32,1,4,0,len(data))
 texchunks.append(chunk(21,chunk(1,header+data)+chunk(3,b'')))
txd=chunk(22,chunk(1,struct.pack('<I',len(texchunks)))+b''.join(texchunks)+chunk(3,b''))
(OUT/'player.dff').write_bytes(dff);(OUT/'player.txd').write_bytes(txd)
source=Path(bpy.data.filepath)
(OUT/'conversion-report.json').write_text(json.dumps(dict(source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),exporter_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),texture_bgra_sha256=pixel_hashes,texture_origin='assigned Blender image pixels, including packed edits',frames=[dict(name=f['name'],parent=f['parent'],local=[list(r) for r in f['local']]) for f in frames],geometry=report,textures=list(textures)),indent=2))
print('CLAUDE_FINAL_EXPORT_OK',len(frames),len(newgeo),len(dff),len(txd),list(textures))
