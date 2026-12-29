"""Normalize early IDE flags and keep Portland underpass terrain visible."""
import json,re,struct
import numpy as np
from update_beta_packages import Bundle,ROOT,BASE
from beta_bundle import original,digest
from retarget_lcs_peds import chunks,encode

TERRAIN={'ind_land089a','ind_land089b','ind_land089c'}
def two_sided(data):
 def geometry(payload):
  parts=list(chunks(payload));k,version,raw0=parts[0];raw=bytearray(raw0)
  flags,nt,nv,nm=struct.unpack_from('<4I',raw)
  ver=(((version>>14)&0x3ff00)+0x30000|((version>>16)&0x3f)) if version&0xffff0000 else version<<8
  offset=(28 if ver<0x34000 else 16)+(nv*4 if flags&8 else 0)
  uv=(flags>>16)&255 or (2 if flags&128 else 1 if flags&4 else 0);offset+=nv*8*uv
  faces=np.frombuffer(raw,'<u2',nt*4,offset).reshape(-1,4).copy()
  both=np.concatenate((faces,faces[:,[1,0,2,3]]));indices=both[:,[1,0,3]]
  rebuilt=raw[:offset]+both.astype('<u2').tobytes()+raw[offset+nt*8:];struct.pack_into('<I',rebuilt,4,nt*2)
  groups=[]
  for material in sorted(set(both[:,2])):
   ids=indices[both[:,2]==material].reshape(-1).astype('<u4')
   groups.append(struct.pack('<II',len(ids),int(material))+ids.tobytes())
  binmesh=struct.pack('<III',0,len(groups),nt*6)+b''.join(groups)
  result=[]
  for kind,ver,p in parts:
   if kind==1:p=bytes(rebuilt)
   elif kind==3:p=b''.join(encode(q,qv,binmesh if q==0x50e else qp) for q,qv,qp in chunks(p))
   result.append(encode(kind,ver,p))
  return b''.join(result)
 def visit(blob):
  result=[]
  for kind,version,p in chunks(blob):
   if kind==15:p=geometry(p)
   elif kind in (16,26):p=visit(p)
   result.append(encode(kind,version,p))
  return b''.join(result)
 return visit(data)

def prepare():
 b=Bundle();audit=ROOT/'beta-assets/release030-map-fixes.json'
 report=json.loads(audit.read_text()) if audit.exists() else {'optional_flags':{}}
 report['underpass']=[]
 for path in list(b.rows):
  if not path.startswith('data/gta3dmap/') or not path.endswith('.ide'):continue
  source=b.load(path).decode('latin1');section=None;output=[];fixed=0
  for line in source.splitlines(keepends=True):
   text=line.strip();ending=line[len(line.rstrip('\r\n')):]
   if text in ('objs','tobj','path','2dfx','end'):section=text
   if section=='objs' and re.match(r'^\d+\s*,',text):
    values=[v.strip() for v in text.partition('#')[0].split(',')]
    count=int(values[3]);slot=4+count
    if len(values)<slot:
     # GTA3D's lamppost2 line lost its damage-LOD range as well as flags.
     # Recover only a verified matching prefix from the local retail IDE.
     candidates=[]
     for line0 in original(BASE,'data/maps/generic.ide').decode('latin1').splitlines():
      row=[v.strip() for v in line0.partition('#')[0].split(',')]
      if len(row)>slot and row[1].lower()==values[1].lower():candidates.append(row)
     assert len(candidates)==1 and candidates[0][:len(values)]==values,(path,values)
     values=candidates[0];fixed+=1
     report['recovered_distance']={'model':'lamppost2','values':values[4:],'source':'Local original data/maps/generic.ide; matching existing prefix'}
    if len(values)==slot:values.append('0');fixed+=1
    if values[1].lower() in TERRAIN:
     flags=int(values[slot]);values[slot]=str(flags&~0x200000)
     for i in range(4,slot):values[i]=str(max(300,float(values[i])))
     report['underpass'].append({'path':path,'model':values[1],'flags':int(values[slot]),'draw_distance':300,'collision':'Unchanged; explicit reverse-winding render faces (no EXTRA_MODEL_FLAGS dependency)'})
    if ', '.join(values)!=text:line=', '.join(values)+ending
   output.append(line)
  result=''.join(output).encode('latin1')
  if result!=source.encode('latin1'):b.store(path,result,b.rows[path].get('base'))
  if fixed:report['optional_flags'][path]=max(report['optional_flags'].get(path,0),fixed)
 members=b.members('gta3dmap');audit=report.setdefault('terrain_faces',{})
 for name in sorted(TERRAIN):
  data=members[name+'.dff'];before=digest(data)
  if name in audit and before==audit[name]['after']:continue
  if name in audit:assert before==audit[name]['before']
  result=two_sided(data);members[name+'.dff']=result
  audit[name]={'before':before,'after':digest(result),'source_bytes':len(data),'result_bytes':len(result),'method':'Reverse each existing visible face; preserve vertices, UV, materials and all collision data'}
 b.save_members('gta3dmap',members);b.finish();(ROOT/'beta-assets/release030-map-fixes.json').write_text(json.dumps(report,indent=2)+'\n')
 print('IDE flags repaired:',sum(report['optional_flags'].values()),'underpass terrain records:',len(report['underpass']))

if __name__=='__main__':prepare()
