#!/usr/bin/env python3
"""Import ForeverL's complete supplied pack as independent GTA III pedestrian models."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from prepare_buskers import normalize_busker_model
from retarget_lcs_peds import retarget

def normalize_lcs_ped(data):
    """Use re3's native animation node order; the pack duplicates Swaist on its root."""
    end=12+struct.unpack_from('<I',data,4)[0]
    if end>len(data) or any(data[end:]):raise ValueError('Invalid clump length/padding')
    data=data[:end]
    def chunks(blob):
        pos=0
        while pos<len(blob):
            kind,size,version=struct.unpack_from('<III',blob,pos)
            end=pos+12+size
            if end>len(blob):raise ValueError('Truncated pedestrian chunk')
            yield kind,version,blob[pos+12:end]
            pos=end
    def encode(kind,version,payload):
        return struct.pack('<III',kind,len(payload),version)+payload
    roots=list(chunks(data))
    if len(roots)!=1 or roots[0][0]!=16:raise ValueError('Expected a pedestrian clump')
    parts=[]
    for kind,version,payload in chunks(roots[0][2]):
        if kind==14:
            frames=list(chunks(payload))
            # The root is not an animated bone. Giving it a distinct name also
            # prevents name-based animation lookup from choosing the wrong waist.
            rootkind,rootversion,rootext=frames[1]
            rootext=b''.join(encode(k,v,b'lcsroot' if k==0x253f2fe else p) for k,v,p in chunks(rootext))
            frames[1]=(rootkind,rootversion,rootext)
            payload=b''.join(encode(*f) for f in frames)
        parts.append(encode(kind,version,payload))
    return normalize_busker_model(encode(16,roots[0][1],b''.join(parts)))

def import_pack(source, bundle):
    manifest_path = bundle / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    records = {e['path']: e for e in manifest['files']}
    files, members, models = [], [], []
    def store(name, data):
        target = bundle / 'files' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        records[name] = dict(path=name, size=len(data), sha256=hashlib.sha256(data).hexdigest(), asset='files/' + name)
        files.append(name)
    definitions = ['# LCS peds by ForeverL; additive IDs, no replacements', 'peds']
    for i, dff in enumerate(sorted(source.rglob('*.dff'))):
        txd = dff.with_suffix('.txd')
        if not txd.is_file():
            raise ValueError(f'Missing texture dictionary: {txd}')
        source_data = dff.read_bytes()
        data = retarget(normalize_lcs_ped(source_data))
        # Native GTA III pedestrians need the standard animated body hierarchy.
        joints = [b'Swaist', b'Smid', b'Storso', b'Shead', b'Supperarml', b'Slowerarml', b'Slhand',
                  b'Supperarmr', b'Slowerarmr', b'Srhand', b'Supperlegl', b'Slowerlegl', b'Sfootl',
                  b'Supperlegr', b'Slowerlegr', b'Sfootr']
        if any(j.lower() not in data.lower() for j in joints):
            raise ValueError(f'Unsupported pedestrian skeleton: {dff}')
        name = f'lcs_{i:03d}'
        female = dff.parent.name == 'females' or dff.stem.lower() in {'campwom', 'kas_01', 'mar_01'}
        definitions.append(f'{5200+i}, {name}, {name}, {"CIVFEMALE" if female else "CIVMALE"}, STAT_SENSIBLE_{"GIRL" if female else "GUY"}, {"woman" if female else "man"}, 7f')
        for path in (dff, txd):
            member = name + path.suffix.lower()
            target = 'archive-members/lcspeds/' + member
            store(target, data if path.suffix.lower()=='.dff' else path.read_bytes())
            members.append(dict(name=member, path=target))
        models.append(dict(id=5200+i, name=name, source=dff.relative_to(source).as_posix(), female=female,
                           source_dff_sha256=hashlib.sha256(source_data).hexdigest(),
                           dff_sha256=hashlib.sha256(data).hexdigest(), native_animation_order=True))
    assert len(models) == 128, 'Update the engine COUNT when changing the supplied pack'
    definitions.append('end')
    store('data/lcspeds.ide', ('\n'.join(definitions)+'\n').encode())
    manifest['files'] = list(records.values())
    manifest['archives'] = [a for a in manifest['archives'] if a['path'] != 'models/lcspeds/lcs']
    manifest['archives'].append(dict(path='models/lcspeds/lcs', members=members))
    manifest_path.write_text(json.dumps(manifest, indent=2)+'\n')
    (bundle/'lcs-peds.json').write_text(json.dumps(dict(author='ForeverL', pack='lcs_peds_by_ForeverL', retarget_version=3, files=files, models=models), indent=2)+'\n')
    credit=bundle/'credits/LCS Peds/README.txt'
    credit.parent.mkdir(parents=True,exist_ok=True)
    credit.write_text('LCS Peds addon: lcs_peds_by_ForeverL\nPack author: ForeverL\nOriginal characters: Rockstar Games.\nAll 128 supplied variants use independent names and IDs 5200-5327; no existing pedestrian is replaced.\n')
    print(f'Imported {len(models)} pedestrians, IDs 5200-5327, {len(members)} archive members. Author: ForeverL.')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--bundle',type=Path,default=Path(__file__).resolve().parents[1]/'beta-assets')
    args=parser.parse_args()
    import_pack(args.source,args.bundle)
