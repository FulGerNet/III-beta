"""Strict GTA III PC SCM instruction reader; no execution or heuristic scanning.

Argument widths follow CRunningScript and Script.h (type 6 is fixed /16).
Command arities are attributed to Sanny Builder Library in scm-opcodes.json.
"""
import json, struct
from pathlib import Path
from dataclasses import dataclass

COMMANDS=json.loads(Path(__file__).with_name('scm-opcodes.json').read_text())['commands']

@dataclass
class Instruction:
 offset:int
 opcode:int
 args:list
 raw:bytes
 def key(self):
  return self.opcode,tuple((kind,b'' if kind=='l' else raw) for kind,raw in self.args)

def header(data):
 variables=struct.unpack_from('<I',data,3)[0]
 objects=struct.unpack_from('<I',data,variables+3)[0]
 code=struct.unpack_from('<I',data,objects+3)[0]
 main,largest,count=struct.unpack_from('<IIH',data,objects+8)
 offsets=list(struct.unpack_from('<'+str(count)+'I',data,objects+20))
 assert 8<=variables<objects<code<=main==offsets[0]
 assert offsets==sorted(set(offsets)) and offsets[-1]<len(data)
 trailer=data.find(b'VAR\0',offsets[-1])
 if trailer!=-1:assert data[trailer-2:trailer]==b'\x51\0'
 return dict(variables=variables,objects=objects,code=code,main=main,largest=largest,offsets=offsets,end=trailer if trailer!=-1 else len(data))

def decode(data,start=0,end=None):
 end=len(data) if end is None else end;ip=start;out=[]
 while ip<end:
  offset=ip;opcode=struct.unpack_from('<H',data,ip)[0];ip+=2
  command=COMMANDS.get(f'{opcode&0x7fff:04X}')
  if command is None:raise ValueError(f'Unknown opcode {opcode:04x} at {offset}')
  args=[]
  for kind in command[1]:
   while True:
    begin=ip
    if kind=='s':ip+=8
    else:
     tag=data[ip];ip+=1
     if kind=='v' and tag==0:args.append(('a',data[begin:ip]));break
     if tag not in (1,2,3,4,5,6):raise ValueError(f'Invalid argument {tag} in {command[0]} at {ip-1}')
     ip+={1:4,2:2,3:2,4:1,5:2,6:2}[tag]
    args.append(('a' if kind=='v' else kind,data[begin:ip]))
    if kind!='v':break
  if ip>end:raise ValueError(f'Instruction crosses boundary at {offset}')
  out.append(Instruction(offset,opcode,args,data[offset:ip]))
 return out

def segments(data):
 h=header(data);ends=h['offsets']+[h['end']]
 return [decode(data,h['code'],h['main'])]+[decode(data,a,b) for a,b in zip(ends,ends[1:])]

def validate(data):
 h=header(data);parts=segments(data);main={i.offset for i in parts[0]}
 for n,instructions in enumerate(parts):
  origin=0 if n==0 else h['offsets'][n-1]
  local={i.offset-origin for i in instructions}
  for i in instructions:
   for kind,raw in i.args:
    if kind=='l':
     assert raw[0]==1,(i.offset,'label encoding')
     target=struct.unpack_from('<i',raw,1)[0]
     assert (target in main if target>=0 else -target in local),(n,i.offset,target,'invalid branch')
    elif kind=='a' and raw[0]==2:
     variable=struct.unpack_from('<H',raw,1)[0]
     assert 8<=variable and variable+4<=h['variables'],(n,i.offset,variable,'invalid global')
 return parts
