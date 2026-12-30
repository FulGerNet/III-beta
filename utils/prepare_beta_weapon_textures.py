"""Keep the found beta Uzi raster independent of vehicle wheel rasters."""
import json
from update_beta_packages import Bundle,ROOT,BASE,BUNDLE
from beta_bundle import original,digest
from import_gta3d import textures,dictionary

def prepare():
 b=Bundle();source=BUNDLE/'sources/rnc-selected/modloader/Alpha Colt and Uzi/texture-overlays/models/misc.txd'
 overlay=textures(source.read_bytes());assert set(overlay)=={'uzi_all'}
 bat=BUNDLE/'sources/last-release-fixes/gta3d-misc.txd'
 if bat.exists():overlay['bat_all']=textures(bat.read_bytes())['bat_all']
 retail=original(BASE,'models/misc.txd')
 baseline=BUNDLE/'sources/rnc-selected/before/vehicle-misc.txd'
 if not baseline.exists():baseline.parent.mkdir(parents=True,exist_ok=True);baseline.write_bytes(b.load('models/misc.txd'))
 vehicle=baseline.read_bytes();reports=[]
 for cars in (0,1):
  for weapons in (0,1):
   own=textures(vehicle if cars else retail)
   if weapons:own.update(overlay)
   data=dictionary(own) if weapons else vehicle if cars else retail
   path=f'features/misc-{cars}{weapons}/models/misc.txd'
   b.store(path,data,'models/misc.txd');reports.append(dict(path=path,vehicles=cars,weapons=weapons,sha256=digest(data)))
 b.store('models/misc.txd',b.load('features/misc-11/models/misc.txd'),'models/misc.txd');b.finish()
 (BUNDLE/'beta-weapon-textures.json').write_text(json.dumps(dict(package='WeaponTextures',source=source.relative_to(BUNDLE/'sources').as_posix(),rasters=sorted(overlay),
   scope='Uzi and local GTA3D bat rasters; the companion last-release recipe replaces only bat geometry. Weapon statistics unchanged.',variants=reports),indent=2)+'\n')
 print('Prepared independent vehicle/weapon misc dictionaries; beta rasters:',sorted(overlay))
if __name__=='__main__':prepare()
