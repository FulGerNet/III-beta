"""Build a regression fixture from the real packaged beta train glass."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from import_gta3d import geometries
from update_beta_packages import Bundle
out=Path(sys.argv[1]);geo=next(iter(geometries(Bundle().members('beta')['train.dff']).values()))
v,uv,tr,mi,materials=geo
ids=[i for i,(_,c) in enumerate(materials) if tuple(c)==(0,0,0,76)]
selected=tr[np.isin(mi,ids)];assert len(selected)==48
used=sorted(set(selected.ravel()));lookup={old:new for new,old in enumerate(used)}
text='static RwV3d fixtureVertices[]={\n'+',\n'.join('{'+','.join(format(float(x),'.9g')+'f' if '.' in format(float(x),'.9g') or 'e' in format(float(x),'.9g') else str(int(x))+'.0f' for x in v[i])+'}' for i in used)+'\n};\n'
text+='static Triangle fixtureTriangles[]={\n'+',\n'.join('{{'+','.join(str(lookup[int(i)]) for i in t)+'},0}' for t in selected)+'\n};\n'
out.write_text(text)
