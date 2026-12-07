"""Blender background exporter: native 17-frame peds plus independent root atomic.

Usage: blender -b --python utils/export_busker_blends.py
Outputs are staged under build/busker-blend-export for validation before install.
"""
import bpy,struct,json,hashlib,sys,argparse
from pathlib import Path
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1]
BLENDS=ROOT/'beta-assets/sources/busker-animation-blends'
OUT=ROOT/'build/busker-blend-export'
if '--' in sys.argv:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blends-root',type=Path,default=BLENDS)
    parser.add_argument('--output',type=Path,default=OUT)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:]);BLENDS=args.blends_root;OUT=args.output
sys.path.insert(0,str(ROOT/'utils'))
from prepare_buskers import _read_npc,normalize_busker_model
OUT.mkdir(parents=True,exist_ok=True)
VERSION=0x0800ffff
def chunk(k,p):return struct.pack('<III',k,len(p),VERSION)+p
def string(s):
    raw=s.encode('ascii')+b'\0';return chunk(2,raw+bytes(-len(raw)%4))
def values(m):return [m[r][c] for c in range(3) for r in range(3)]+list(m.translation)
def material(name):
    tex=chunk(6,chunk(1,struct.pack('<I',0x1102))+string(name)+string('')+chunk(3,b''))
    return chunk(7,chunk(1,struct.pack('<I4BII3f',0,255,255,255,255,1,1,1.,0.,1.))+tex+chunk(3,b''))
lines=['RE3BUSKER_ANIMS 1 4 17 129 3.2'];reports=[];validation={}
for i in range(1,5):
    source=BLENDS/f'busker{i}/busker{i}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source))
    rig=bpy.data.objects[f'Busker{i}_RIG'];scene=bpy.context.scene
    original=(BLENDS/f'busker{i}/busker{i}.dff').read_bytes()
    original=original[:12+struct.unpack_from('<I',original,4)[0]]
    frames=_read_npc(normalize_busker_model(original))
    restworld=[Matrix(f['world'].tolist()) for f in frames]
    by_name={f['name']:n for n,f in enumerate(frames)}
    control=next(b.name for b in rig.data.bones if b.name.startswith('CTRL_'))
    prop_name=control[5:];prop=bpy.data.objects[prop_name]
    control_rest=rig.data.bones[control].matrix_local.copy()
    lines.append(f'PERFORMER {i}')
    keys=[[] for _ in range(17)];expected=[]
    for k in range(129):
        scene.frame_set(k+1);bpy.context.view_layer.update()
        world=[rig.pose.bones[f['name']].matrix.copy() for f in frames]
        matrices=[]
        for j in range(1,17):matrices.append(world[frames[j]['parent']].inverted()@world[j])
        matrices.append(rig.pose.bones[control].matrix@control_rest.inverted())
        for track,m in enumerate(matrices):
            q=m.to_quaternion().normalized()
            if keys[track] and q.dot(keys[track][-1][0])<0:q.negate()
            keys[track].append((q,m.translation.copy()))
        if k in (0,8,16,32,64,96,128):
            deps=bpy.context.evaluated_depsgraph_get()
            expected.append({'frame':k,'objects':{o.name:[list(v.co) for v in o.evaluated_get(deps).data.vertices] for o in bpy.data.objects if o.type=='MESH'}})
    for track in range(17):
        name=frames[track+1]['name'] if track<16 else 're3busker_prop'
        lines.append('TRACK '+name)
        for q,p in keys[track]:lines.append('KEY '+' '.join(f'{v:.9g}' for v in (q.x,q.y,q.z,q.w,*p)))
        assert keys[track][0][0].rotation_difference(keys[track][-1][0]).angle<.0001
        assert (keys[track][0][1]-keys[track][-1][1]).length<.0001
    # Export bind geometry using the original ped node mapping. The instrument
    # stays on the clump root in the file; runtime reparents only its atomic to
    # a new frame AFTER AnimBlend initialization, keeping 16 pedestrian nodes.
    rig.data.pose_position='REST';bpy.context.view_layer.update()
    geometries=[];atomics=[];geometry_report=[];geo_reference=[]
    deps=bpy.context.evaluated_depsgraph_get()
    for obj in sorted((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:o.name):
        is_prop=obj==prop
        name=obj.name.removesuffix('_geometry')
        frame=0 if is_prop else by_name[name]
        ev=obj.evaluated_get(deps);mesh=ev.to_mesh(preserve_all_data_layers=True,depsgraph=deps)
        mesh.transform(restworld[frame].inverted()@obj.matrix_world);mesh.update();mesh.calc_loop_triangles()
        verts=[];normals=[];uvs=[];triangles=[];lookup={}
        assert len(mesh.materials)==1
        for tri in mesh.loop_triangles:
            indices=[]
            for li in tri.loops:
                loop=mesh.loops[li];p=tuple(mesh.vertices[loop.vertex_index].co)
                normal=tuple(mesh.polygons[tri.polygon_index].normal);uv=tuple(mesh.uv_layers.active.data[li].uv)
                key=p+normal+uv
                if key not in lookup:
                    lookup[key]=len(verts);verts.append(p);normals.append(normal);uvs.append((uv[0],1-uv[1]))
                indices.append(lookup[key])
            triangles.append(indices)
        assert verts and len(verts)<65536
        center=sum((Vector(p) for p in verts),Vector())/len(verts);radius=max((Vector(p)-center).length for p in verts)
        raw=struct.pack('<4I3f',0x10036,len(triangles),len(verts),1,1.,1.,1.)
        raw+=b''.join(struct.pack('<2f',*uv) for uv in uvs)
        raw+=b''.join(struct.pack('<4H',t[1],t[0],0,t[2]) for t in triangles)
        raw+=struct.pack('<4f2I',*center,radius,1,1)
        raw+=b''.join(struct.pack('<3f',*p) for p in verts)+b''.join(struct.pack('<3f',*n) for n in normals)
        mats=chunk(8,chunk(1,struct.pack('<Ii',1,-1))+material(f'busker{i}'))
        flat=[v for t in triangles for v in t]
        binmesh=struct.pack('<5I',0,1,len(flat),len(flat),0)+struct.pack(f'<{len(flat)}I',*flat)
        geometries.append(chunk(15,chunk(1,raw)+mats+chunk(3,chunk(0x50e,binmesh))))
        atomics.append(chunk(20,chunk(1,struct.pack('<4I',frame,len(geometries)-1,5,0))+chunk(3,b'')))
        geometry_report.append({'object':obj.name,'frame':frame,'vertices':len(verts),'triangles':len(triangles),'instrument':is_prop})
        # Reference exported vertices to the source evaluated vertex, including
        # split corner normals/UVs. Reconstructed runtime geometry is compared
        # with Blender at seven timestamps by the validation script.
        inverse=restworld[frame]
        original_positions=[Vector(v.co) for v in obj.evaluated_get(deps).data.vertices]
        source_ids=[]
        for p in verts:
            bind=inverse@Vector(p)
            nearest=min(range(len(original_positions)),key=lambda n:(original_positions[n]-bind).length_squared)
            assert (original_positions[nearest]-bind).length<.00001
            source_ids.append(nearest)
        geo_reference.append({'object':obj.name,'source_ids':source_ids,'instrument':is_prop})
        ev.to_mesh_clear()
    framebytes=struct.pack('<I',17)+b''.join(struct.pack('<12fii',*values(Matrix(f['local'].tolist())),f['parent'],0) for f in frames)
    dff=chunk(16,chunk(1,struct.pack('<I',len(atomics)))+chunk(14,chunk(1,framebytes)+b''.join(chunk(3,chunk(0x253f2fe,f['name'].encode())) for f in frames))+chunk(26,chunk(1,struct.pack('<I',len(geometries)))+b''.join(geometries))+b''.join(atomics)+chunk(3,b''))
    target=OUT/f'busker{i}.dff';target.write_bytes(dff)
    validation[i]={'expected':expected,'geometries':geo_reference}
    reports.append({'busker':i,'blend':str(source),'blend_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'dff_sha256':hashlib.sha256(dff).hexdigest(),'geometry':geometry_report,'frames':129,'duration':3.2})
(OUT/'re3buskers_anim.dat').write_text('\n'.join(lines)+'\n',encoding='ascii')
(OUT/'export-report.json').write_text(json.dumps(reports,indent=2))
(OUT/'validation-reference.json').write_text(json.dumps(validation))
print('FOUR_NATIVE_BUSKERS_EXPORTED',flush=True)
