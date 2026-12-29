"""Package the supplied dk01/dk03 sequences for native Darkel story jobs."""
from pathlib import Path
import json,struct,hashlib,wave
from beta_bundle import original,digest
from prepare_buskers import normalize_busker_model
from import_gta3d import texture_names,textures

def prepare(b,root,base,source,weapons):
 actor=normalize_busker_model(original(base,'img:darkel.dff'))
 dictionary=original(base,'img:darkel.txd')
 assert texture_names(actor)-{''}<=textures(dictionary).keys()
 weapons['darkel.dff']=actor;weapons['darkel.txd']=dictionary
 folder=source/'Beta files/Beta/GTA III Beta Story/Darkel Missions/files/anim/beta-darkel'
 result={}
 for name in ('dk01','dk03'):
  result[name]={}
  for ext in ('ifp','dat','lines','wav'):
   p=folder/(name+'.'+ext);data=p.read_bytes()
   if ext=='lines':data=data.decode('utf-8-sig').replace('\u2026','...').encode('ascii')
   if ext=='wav':
    with wave.open(str(p),'rb') as wav:
     assert wav.getsampwidth()==2 and wav.getnchannels() in (1,2)
     result[name]['audio_seconds']=wav.getnframes()/wav.getframerate()
   b.store('anim/beta-darkel/'+name+'.'+ext,data)
   result[name][ext]=digest(data)
 b.save_members('sprpdk',weapons)
 ide=b.load('data/re3beta-sprp.ide').decode()
 if '5403, darkel,' not in ide:ide+='peds\n5403, darkel, darkel, CIVMALE, STAT_STREET_GUY, man, 4\nend\n'
 b.store('data/re3beta-sprp.ide',ide.encode())
 (root/'beta-assets/darkel-story-integration.json').write_text(json.dumps(dict(scenes=result,actor=5403,props=[5400,5401,5402],campaign='Native supplemental jobs; existing SCM preserved',weapons='Existing inventory types only'),indent=2)+'\n')
 return result
