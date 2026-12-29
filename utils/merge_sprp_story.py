"""Three-way SCM integration against the supplied retail reference.

Merge decoded instructions, relocate typed labels and reject unresolved conflicts.
Keep the complete original campaign as a save-compatible legacy resource.
"""
import base64, difflib, hashlib, json, struct
import xml.etree.ElementTree as ET
from pathlib import Path
from scm import header, validate, Instruction
from beta_bundle import original, digest
from update_beta_packages import Bundle, ROOT, BASE

def alignment(a,b,ka=None,kb=None):
 result={}
 for tag,x,y,z,w in difflib.SequenceMatcher(None,ka if ka is not None else [i.key() for i in a],kb if kb is not None else [i.key() for i in b],autojunk=False).get_opcodes():
  if tag=='equal':result.update((x+k,z+k) for k in range(y-x))
  elif tag=='replace':
   # Establish identity for an instruction whose operands were edited.
   for q,r,n in difflib.SequenceMatcher(None,[i.opcode for i in a[x:y]],[i.opcode for i in b[z:w]],autojunk=False).get_matching_blocks():
    result.update((x+q+k,z+r+k) for k in range(n))
 return result

def changes(a,b,source,base_keys,other_keys):
 return [(x,y,[(source,k,b[k]) for k in range(z,w)]) for tag,x,y,z,w in difflib.SequenceMatcher(None,base_keys,other_keys,autojunk=False).get_opcodes() if tag!='equal']

def merge_segment(a,b,c,segment,semantic):
 ab=alignment(a,b,semantic[0],semantic[1]);ac=alignment(a,c,semantic[0],semantic[2])
 edits=[(x,y,p,'ours') for x,y,p in changes(a,b,'ours',semantic[0],semantic[1])]+[(x,y,p,'sprp') for x,y,p in changes(a,c,'sprp',semantic[0],semantic[2])]
 edits.sort(key=lambda e:(e[0],e[1]));merged=[];cursor=0;resolutions=[]
 while edits:
  x,y,p,source=edits.pop(0)
  for k in range(cursor,x):merged.append(('ours',ab[k],b[ab[k]]))
  cluster=[(x,y,p,source)]
  while edits and (edits[0][0]<y or edits[0][0]==x):
   item=edits.pop(0);cluster.append(item);y=max(y,item[1])
  if len({e[3] for e in cluster})==1:
   assert len(cluster)==1
   merged.extend(p)
  else:
   def render(which):
    out=[];pos=x;mapping=ab if which=='ours' else ac;seq=b if which=='ours' else c
    for q,r,rows,origin in cluster:
     if origin!=which:continue
     out.extend((which,mapping[k],seq[mapping[k]]) for k in range(pos,q));out.extend(rows);pos=r
    out.extend((which,mapping[k],seq[mapping[k]]) for k in range(pos,y));return out
   left,right=render('ours'),render('sprp')
   # The supplied Take Your Bitch changes a vehicle already customized to
   # our Dyablo. Preserve that existing model in all four lifecycle ops.
   assert segment==20,(segment,x,y,'unreviewed conflict')
   assert len(left)==len(right)==y-x,(segment,x,y,'structural conflict')
   for k,(lo,ro) in enumerate(zip(left,right)):
    old=a[x+k];li,ri=lo[2],ro[2]
    assert old.opcode==li.opcode==ri.opcode
    args=[]
    for (kind,base),(_,ours),(_,theirs) in zip(old.args,li.args,ri.args):
     if kind=='l':value=theirs
     elif ours==base:value=theirs
     elif theirs==base or ours==theirs:value=ours
     else:
      assert (old.opcode&0x7fff) in (0x247,0x248,0xa5,0x249) and base==b'\x05\x81\0' and ours==b'\x05\x99\0' and theirs==b'\x05\x5e\0',(segment,x+k,'unreviewed operand conflict')
      value=ours;resolutions.append(dict(instruction=x+k,decision='Keep existing Dyablo model 153; preserve SP:RP staging'))
     args.append((kind,value))
    raw=struct.pack('<H',ri.opcode)+b''.join(v for _,v in args)
    merged.append(('sprp',ro[1],Instruction(ri.offset,ri.opcode,args,raw)))
  cursor=y
 for k in range(cursor,len(a)):merged.append(('ours',ab[k],b[ab[k]]))
 return merged,ab,ac,resolutions

def merge(retail,ours,theirs):
 parts=[validate(d) for d in (retail,ours,theirs)];headers=[header(d) for d in (retail,ours,theirs)]
 # Branches are compared by instruction identity, not their recompiled byte addresses.
 aligned=[[(None,None)]*len(parts[0]) for _ in range(3)]
 for n,a in enumerate(parts[0]):
  for source in (1,2):aligned[source][n]=alignment(a,parts[source][n])
 indexes=[{(n,i.offset):k for n,seq in enumerate(p) for k,i in enumerate(seq)} for p in parts]
 def keys(source,n):
  result=[]
  for ins in parts[source][n]:
   args=[]
   for kind,raw in ins.args:
    if kind=='l':
     value=struct.unpack_from('<i',raw,1)[0];ns=0 if value>=0 else n
     off=value if value>=0 else headers[source]['offsets'][n-1]-value
     if source==1:
      k=indexes[source][ns,off]
      inverse={v:q for q,v in aligned[source][ns].items()}
      if k in inverse:
       base_target=parts[0][ns][inverse[k]].offset
       identity=('address',ns,base_target)
      else:identity=('ours',ns,k)
     else:identity=('address',ns,off)
     args.append((kind,identity))
    else:args.append((kind,raw))
   result.append((ins.opcode,tuple(args)))
  return result
 assembled=[];maps=[];resolutions=[]
 for n,(a,b) in enumerate(zip(parts[0],parts[1])):
  merged,ab,ac,decisions=merge_segment(a,b,parts[2][n],n-1,[keys(source,n) for source in range(3)])
  assembled.append(merged);maps.append((ab,ac));resolutions.extend(decisions)
 # Preserve our appended mission programs verbatim, but relocate any globals' labels.
 for b in parts[1][len(parts[0]):]:assembled.append([('ours',k,i) for k,i in enumerate(b)])
 starts=[];position=headers[1]['code'];locations={};aliases={}
 for n,rows in enumerate(assembled):
  starts.append(position)
  for source,k,i in rows:
   locations[n,source,k]=position;position+=len(i.raw)
  if n<len(maps):
   ab,ac=maps[n]
   for base in range(len(parts[0][n])):
    candidates=[locations.get((n,'ours',ab.get(base))),locations.get((n,'sprp',ac.get(base)))]
    target=next((v for v in candidates if v is not None),None)
    if target is not None:
     aliases[n,'base',base]=target
     for origin,mapping in [('ours',ab),('sprp',ac)]:
      if base in mapping:aliases[n,origin,mapping[base]]=target
 aliases.update(locations)
 offsets={}
 for source,index in [('ours',1),('sprp',2)]:
  for n,seq in enumerate(parts[index]):
   for k,i in enumerate(seq):
    if (n,source,k) in aliases:offsets[n,source,i.offset]=aliases[n,source,k]
 out=bytearray(ours[:headers[1]['code']]);counts={}
 for n,rows in enumerate(assembled):
  for source,k,i in rows:
   raw=bytearray(struct.pack('<H',i.opcode))
   for kind,arg in i.args:
    if kind=='l':
     value=struct.unpack_from('<i',arg,1)[0];target_segment=0 if value>=0 else n
     old_origin=0 if value>=0 else headers[1 if source=='ours' else 2]['offsets'][n-1]
     old_target=value if value>=0 else old_origin-value
     key=(target_segment,source,old_target)
     # Donor edits are in-place on the retail layout. A retained original
     # branch must enter the replacement at the donor's physical address.
     if source=='ours' and target_segment<len(parts[0]):
      target_index=indexes[1][target_segment,old_target]
      reverse={v:q for q,v in aligned[1][target_segment].items()}
      if target_index in reverse:
       base_target=parts[0][target_segment][reverse[target_index]].offset
       bridge=(target_segment,'sprp',base_target)
       if bridge in offsets:key=bridge
     assert key in offsets,(n,i.offset,source,value,'branch target removed by merge')
     value=offsets[key] if value>=0 else -(offsets[key]-starts[n])
     arg=b'\x01'+struct.pack('<i',value)
    raw.extend(arg)
   out.extend(raw)
  counts[n-1]=sum(len(i.raw) for _,_,i in rows)
 main=starts[1];largest=max(counts[n] for n in range(len(assembled)-1))
 assert main<128*1024 and largest<32*1024
 h=headers[1];struct.pack_into('<II',out,h['objects']+8,main,largest)
 struct.pack_into('<'+'I'*(len(starts)-1),out,h['objects']+20,*starts[1:])
 # Debug symbols point at old positions; remove them from the new campaign.
 validate(bytes(out))
 return bytes(out),dict(sizes=counts,conflict_resolutions=resolutions,main_size=main,largest_mission=largest)

def prepare(b,source):
 root=source/'Beta files/Beta/GTA III Beta Story'
 legacy_path='data/re3beta-story-legacy.scm'
 ours=b.load(legacy_path) if legacy_path in b.rows else b.load('data/main.scm')
 assert digest(ours)=='9a6078e6a1c26ca8e4483c8bb8fc062cdd77580a5d205c416c92df847e6869a4'
 retail=original(BASE,'data/main.scm');theirs=bytearray((root/'Campus Story Heights/files/data/main.scm').read_bytes());patches=[]
 for name in ('Beta Paramedic','Marty Chonks Payphone'):
  path=next((root/name).rglob('story.xml'))
  for block in ET.parse(path).getroot():
   off=int(block.attrib['offset']);data=base64.b64decode(block.text,validate=True)
   assert digest(theirs[off:off+len(data)])==block.attrib['sha256']
   theirs[off:off+len(data)]=data;patches.append(dict(package=name,offset=off,size=len(data)))
 result,report=merge(retail,ours,bytes(theirs))
 b.store(legacy_path,ours,'data/main.scm');b.store('data/main.scm',result,'data/main.scm')
 report.update(sha256=digest(result),legacy_sha256=digest(ours),patches=patches,mission_count=len(header(result)['offsets']),save_policy='Existing saves keep legacy SCM; new games use merged SP:RP campaign')
 (ROOT/'beta-assets/sprp-story-merge.json').write_text(json.dumps(report,indent=2)+'\n')
 return report

if __name__=='__main__':
 b=Bundle();report=prepare(b,ROOT.parent/'pacchettosprp');b.finish();print(json.dumps(report,indent=2))
