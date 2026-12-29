"""Complete the SP:RP loading set and use the supplied textless E3 startup art."""
import json,shutil
from pathlib import Path
from update_beta_packages import Bundle,ROOT,BUNDLE
from import_gta3d import trim
from extract_original_screens import images
from prepare_beta_presentation import screen_dictionary
from beta_bundle import digest

def prepare():
 b=Bundle();source=ROOT.parent/'pacchettosprp/Beta files/Beta/GTA III Beta Story/Blue Loading Screens/files/txd'
 gray=ROOT.parent/'da aggiungere/The Beta Collection/HUD and UI/E3/loading screens/greyscale/without text/mainsc1.txd'
 retained=BUNDLE/'sources/loading-final';retained.mkdir(parents=True,exist_ok=True)
 if gray.exists():shutil.copyfile(gray,retained/'mainsc1.txd')
 else:gray=retained/'mainsc1.txd'
 image=images(gray)['mainsc1'];image.save(ROOT/'res/beta-presentation/betaloadingsc1.png')
 report=dict(package='Intro',startup_source='The Beta Collection/HUD and UI/E3/loading screens/greyscale/without text/mainsc1.txd',startup_sha256=digest(gray.read_bytes()),screens={})
 for name in ('loadsc0','mainsc1','mainsc2'):
  b.store('txd/'+name+'.txd',screen_dictionary(name,image))
  report['screens'][name]=dict(source='E3 greyscale without text / mainsc1.txd')
 for index in range(1,26):
  donor=index if index!=24 else 25
  p=source/f'loadsc{donor}.txd';local=retained/p.name
  if p.exists():shutil.copyfile(p,local)
  else:p=local
  data=trim(p.read_bytes())
  if index!=donor:data=screen_dictionary('loadsc'+str(index),images(p)['loadsc'+str(donor)])
  b.store(f'txd/loadsc{index}.txd',data)
  report['screens']['loadsc'+str(index)]=dict(source=p.name,sha256=digest(data),alias=index!=donor)
 for island,donor in ((1,1),(2,13),(3,25)):
  p=retained/f'loadsc{donor}.txd';name='splash'+str(island)
  b.store('txd/'+name+'.txd',screen_dictionary(name,images(p)['loadsc'+str(donor)]))
  report['screens'][name]=dict(source=p.name,purpose='island transition')
 b.finish();(BUNDLE/'loading-final.json').write_text(json.dumps(report,indent=2)+'\n')
 print('Prepared 25 SP:RP load screens, 3 island splashes and textless E3 startup/menu art; missing source loadsc24 aliases source loadsc25.')
if __name__=='__main__':prepare()
