"""Selected reference details, preserving existing city and vehicle geometry."""
import json
import numpy as np
from update_beta_packages import Bundle,BASE,BUNDLE
from beta_bundle import original,digest
from import_gta3d import textures,dictionary,trim,geometries
from geometry_materials import canonical_model
from prepare_last_release_fixes import retained

SOURCE=BUNDLE/'sources/rnc-selected/modloader'

def main():
 b=Bundle();m=b.members('gta3dmap');report={'package_map':'GTA3DMap','package_vehicles':'VehiclePack','source':'Race-n-Chase Open Beta R8 selected visual assets','map':{},'vehicles':{}}
 for name in ['trees.txd','trees2.txd']:
  old=m.get(name) or original(BASE,'img:'+name);retained('rnc-details-before/'+name,old)
  own=textures(old);incoming=textures((SOURCE/'City & Roads/Early Tree Textures'/name).read_bytes());own.update(incoming)
  m[name]=dictionary(own);report['map'][name]={'rasters':sorted(incoming),'sha256':digest(m[name]),'mode':'named raster overlay; extra existing rasters retained'}
 name='treesuni1.dff';old=retained('rnc-details-before/'+name,m.get(name) or original(BASE,'img:'+name));new=trim((SOURCE/'Canopy Shadows'/name).read_bytes())
 a=geometries(canonical_model(trim(old)));c=geometries(canonical_model(new));assert a.keys()==c.keys()
 for key in a:
  for x,y in zip(a[key][:4],c[key][:4]):np.testing.assert_array_equal(x,y)
 m[name]=new;report['map'][name]={'sha256':digest(new),'mode':'campus tree canopy shading; identical vertices, UV, faces and materials; collision/placements unchanged'}
 b.save_members('gta3dmap',m)
 b.finish()
 report['not_selected']={'Campus Tower Roof':'current District mesh already has the same vertices, faces, UVs and bounds; preserve existing city selection','E3 Silver Train':'existing chosen early train and night glass retained','Liberty City Plates':'reference triangle/corner guards do not select compatible plate faces on the current vehicle models; preserve existing UVs','Yakuza Stinger Trim':'reference targets a stock Yakuza model, not the current selected Stinger; no compatible improvement established','broad Portland/campus replacements':'preserve terrain, terminal, casino, temple and mission compatibility','native plugins':'no ASI/plugin runtime imported'}
 (BUNDLE/'rnc-final-details.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
