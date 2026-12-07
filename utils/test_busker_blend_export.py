"""Compare native exported geometry/animation with evaluated Blender samples."""
import json,sys
from pathlib import Path
import numpy as np
from prepare_buskers import _read_npc
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/busker-blend-export'
NATIVE_TRAVERSAL=['swaist','supperlegr','slowerlegr','sfootr','supperlegl','slowerlegl','sfootl','smid','storso','shead','supperarmr','slowerarmr','srhand','supperarml','slowerarml','slhand']
def transform(q,p):
    x,y,z,w=q;m=np.eye(4)
    m[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
    m[:3,3]=p;return m
def read_clips(path):
    lines=iter(path.read_text().splitlines());assert next(lines)=='RE3BUSKER_ANIMS 1 4 17 129 3.2'
    clips={}
    for i in range(1,5):
        assert next(lines)==f'PERFORMER {i}';tracks={}
        for t in range(17):
            kind,name=next(lines).split();assert kind=='TRACK' and name not in tracks
            data=[]
            for k in range(129):
                fields=next(lines).split();assert fields[0]=='KEY'
                values=np.array(list(map(float,fields[1:])))
                assert len(values)==7 and np.isfinite(values).all()
                assert abs(np.linalg.norm(values[:4])-1)<.00001
                data.append(transform(values[:4],values[4:]))
            np.testing.assert_allclose(data[0],data[-1],atol=2e-6)
            tracks[name]=data
        clips[i]=tracks
    assert next(lines,None) is None
    return clips

def main():
    reference=json.loads((OUT/'validation-reference.json').read_text());clips=read_clips(OUT/'re3buskers_anim.dat');report=[]
    for i in range(1,5):
        frames=_read_npc(OUT/f'busker{i}.dff')
        def walk(j):return [frames[j]['name'].lower()]+sum((walk(c) for c in reversed(range(17)) if frames[c]['parent']==j),[])
        assert walk(0)[1:]==NATIVE_TRAVERSAL
        assert len(frames)==17 and 'geometry' in frames[0]
        assert set(clips[i])=={f['name'] for f in frames[1:]}|{'re3busker_prop'}
        # _read_npc stores geometry by atomic frame; exactly one root atomic
        # and one per ordinary rigid body mesh are required.
        by_object={g['object']:g for g in reference[str(i)]['geometries']}
        max_error=0
        for sample in reference[str(i)]['expected']:
            k=sample['frame'];world=[np.eye(4)]
            for j,f in enumerate(frames[1:],1):world.append(world[f['parent']]@clips[i][f['name']][k])
            for obj,expected in sample['objects'].items():
                ref=by_object[obj]
                if ref['instrument']:frame=0;m=clips[i]['re3busker_prop'][k]
                else:
                    frame=next(j for j,f in enumerate(frames) if f['name']==obj.removesuffix('_geometry'));m=world[frame]
                vertices=frames[frame]['geometry']['vertices']
                actual=vertices@m[:3,:3].T+m[:3,3]
                expected=np.array(expected)[ref['source_ids']]
                np.testing.assert_allclose(actual,expected,atol=4e-6)
                max_error=max(max_error,float(np.max(np.abs(actual-expected))))
        report.append({'busker':i,'blender_native_max_error':max_error,'body_frames':16,'samples':7,'loop_closed':True})
        print('PASS Blender/native geometry',i,max_error)
    (OUT/'validation-report.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
