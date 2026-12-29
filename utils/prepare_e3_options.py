"""Import the unmodified E3 HUD and normalize preferences in visible menu order."""
import configparser
import json
import re
from pathlib import Path
from beta_bundle import digest
ROOT = Path(__file__).resolve().parents[1]
PACKAGES = re.findall(r'X\((\w+),', (ROOT/'src/skel/win/BetaFeatures.h').read_text().split('#define RE3_BETA_PACKAGES(X)')[1])

def organize(path, defaults=None):
    old=configparser.ConfigParser();old.optionxform=str
    old.read(path,encoding='utf-8-sig')
    names={'PS2Hud':'E3Hud','GTA3DPeds':'BetaPeds','GTA3DMap':'BetaMap'}
    def get(section,key,fallback):
        canonical='ExtraAddons' if key in ('LCSPedsAddon','Passengers','TrafficEnhanced','PedestriansEnhanced','FirstPerson','TrainWindowLights') else 'Beta' if key=='Enabled' else 'BetaExperience'
        name=names.get(key,key)
        value=defaults.get(canonical,name,fallback=fallback) if defaults else fallback
        # Oldest sections, previous layout, then current names; personal values win.
        for sec,k in [(section,key),('ExtraAddons',key) if key in ('GTA3DPeds','GTA3DMap') else ('BetaExperience',key),(canonical,name)]:
            value=old.get(sec,k,fallback=value)
        return value
    lines=['; Settings follow Beta III Options > Beta experience > Extra addons.', '; Each switch controls a complete package. See docs/beta-options.md.', '[Beta]', 'Enabled='+get('Beta','Enabled','1'), '', '[BetaExperience]']
    for section,key,value in [('Player','Skin','Default'),('Beta','GraphicStyle','Modern'),('Beta','OnScreenLogo','1')]+[('BetaPackages',n,'1') for n in PACKAGES]:
        lines.append(names.get(key,key)+'='+get(section,key,value))
    lines+=['','[ExtraAddons]']
    for section,key,value in [('Beta','LCSPedsAddon','0'),('ExtraAddons','Passengers','0'),('Beta','TrafficEnhanced','0'),('Beta','PedestriansEnhanced','0'),('BetaPackages','FirstPerson','0'),('ExtraAddons','TrainWindowLights','0')]:
        lines.append(key+'='+get(section,key,value))
    if old.has_section('Game'):
        lines+=['','[Game]']+[k+'='+v for k,v in old.items('Game')]
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')

def main():
    bundle=ROOT/'beta-assets'; package=ROOT/'artifacts/re3beta-win64-selettore'
    data=(ROOT.parent/'da aggiungere/The Beta Collection/HUD and UI/E3/HUD.TXD').read_bytes()
    relative='models/re3beta/HUD.TXD';asset='files/'+relative
    (bundle/asset).write_bytes(data);(package/relative).write_bytes(data)
    manifest=json.loads((bundle/'manifest.json').read_text())
    manifest['files'][:]=[r for r in manifest['files'] if r['path'].lower()!=relative.lower()]
    manifest['files'].append(dict(path=relative,asset=asset,size=len(data),sha256=digest(data)))
    (bundle/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    preset=ROOT/'gamefiles/beta-defaults.ini';organize(preset)
    preset.write_text(preset.read_text().replace('FirstPerson=1','FirstPerson=0'))
    defaults=configparser.ConfigParser();defaults.optionxform=str;defaults.read(preset)
    organize(package/'re3betamod.ini',defaults)
    (package/'beta-defaults.ini').write_bytes(preset.read_bytes())
    print('E3 HUD copied byte-for-byte; preset and personal INI ordered without changing selections.')
if __name__=='__main__':main()
