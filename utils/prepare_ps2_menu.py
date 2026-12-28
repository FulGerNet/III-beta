"""Package the PS2-style frontend, replacement loading artwork and revised pedestrian texture."""
from pathlib import Path
import json
from PIL import Image
from update_beta_packages import Bundle,ROOT,INCOMING,BASE,BUNDLE
from import_gta3d import dictionary,textures,texture_names
from extract_original_screens import images
from prepare_beta_presentation import screen_dictionary

ARTS=('connection24','findgame24','hostgame24','mainmenu24','playersetup24','singleplayer24','multiplayer24')

def prepare():
 b=Bundle();donor=images(INCOMING/'menu.txd');native={n.lower():im for n,im in donor.items()}
 # Source page textures include PC bars and a matte. Isolate their illustrations
 # so the original frontend panels and our live tab bar remain authoritative.
 entries={}
 for i,name in enumerate(ARTS):
  art=native[name].crop((24,44,488,404)).convert('RGBA')
  pixels=[]
  for r,g,blue,a in art.get_flattened_data():
   # Dark illustration pixels become an independent transparent panel overlay.
   alpha=180 if max(r,g,blue)<42 else 0
   pixels.append((r,g,blue,alpha))
  art.putdata(pixels)
  entries.update(textures(screen_dictionary('ps2art'+str(i),art)))
 background=images(BASE/'txd/splash3.txd')['splash3']
 entries.update(textures(screen_dictionary('ps2bg',background)))
 # Compose once instead of rasterizing four separate quads. This eliminates
 # filtering cracks and keeps the original corner/strip pixels at the seams.
 frontend=images(BASE/'models/frontend.txd')
 panel=Image.new('RGBA',(512,512))
 for name,position in [('ul',(0,0)),('ur',(256,0)),('dl',(0,256)),('dr',(256,256))]:
  panel.paste(frontend['fe2_mainpanel_'+name],position)
 panel=panel.crop((24,42,488,488))
 entries.update(textures(screen_dictionary('ps2panel',panel)))
 b.store('models/re3beta/ps2menu.txd',dictionary(entries),'txd/splash3.txd')
 loading=Image.open(ROOT/'res/beta-presentation/betaloadingsc1.png').convert('RGBA')
 for name in ('loadsc0','mainsc1','mainsc2'):b.store('txd/'+name+'.txd',screen_dictionary(name,loading))
 peds=b.members('gta3dpeds');fat=(INCOMING/'fatfemale01.txd').read_bytes()
 assert texture_names(peds['fatfemale01.dff'])<=textures(fat).keys()
 peds['fatfemale01.txd']=fat;b.save_members('gta3dpeds',peds)
 b.finish()
 report=dict(background='retail txd/splash3.txd',panels='retail models/frontend.txd: fe2_mainpanel_*',source='menu.txd',logo_removed=True,panel_size=list(panel.size),illustrations=list(ARTS),loading='betaloadingsc1.png',fatfemale='fatfemale01.txd')
 (BUNDLE/'ps2-menu-integration.json').write_text(json.dumps(report,indent=2)+'\n')
 print(report)
if __name__=='__main__':prepare()
