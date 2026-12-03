#!/usr/bin/env python3
"""Import only the five restored maps and their archive dependencies from mp_modV2.3."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

ENTRY = struct.Struct('<II24s')
RENAMES = {'ceilingtiles_onfloor_1': 'mpceilfloor1', 'ceilingtiles_onfloor_2': 'mpceilfloor2',
           'ground_joistss2_flr2': 'mpjoists2flr2'}

def normalized(data):
    for old, new in RENAMES.items():
        data = data.replace(old.encode(), new.encode())
    return data

def normalized_binary(data):
    for old, new in RENAMES.items():
        data = data.replace(old.encode(), new.encode().ljust(len(old), b'\0'))
    return data

def section_rows(path, sections):
    section = ''
    for line in path.read_text(encoding='latin-1').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if ',' not in line:
            section = line.lower()
        elif section in sections:
            yield [part.strip() for part in line.split(',')]

def import_maps(source, bundle):
    manifest_path = bundle / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    old_files = {e['path'] for e in manifest['files'] if e['path'].startswith(('data/mpbeta/', 'archive-members/mpbeta/'))}
    records = {e['path']: e for e in manifest['files'] if e['path'] not in old_files}
    imported = []
    def store(name, data):
        target = bundle / 'files' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        records[name] = dict(path=name, size=len(data), sha256=hashlib.sha256(data).hexdigest(), asset='files/' + name)
        imported.append(name)
    maps = source / 'data/maps'
    definitions = {}
    for path in maps.rglob('*.ide'):
        for row in section_rows(path, {'objs', 'tobj'}):
            ident = int(row[0])
            assert ident not in definitions, (path, ident)
            row[1] = RENAMES.get(row[1], row[1])
            definitions[ident] = row
        data = normalized(path.read_bytes())
        # The pack contains COL-only invisible boundary planes, without DFFs.
        # Retail's loader explicitly marks objects with draw distance < 2 invisible.
        lines = data.decode('latin-1').splitlines()
        for i, line in enumerate(lines):
            parts = [p.strip() for p in line.split(',')]
            if len(parts) == 6 and parts[1].lower().startswith('plane') and parts[2] == 'CHANGEME':
                parts[4] = '1'
                lines[i] = ', '.join(parts)
        store('data/mpbeta/' + path.relative_to(maps).as_posix().lower(), ('\n'.join(lines) + '\n').encode('latin-1'))
    used = set()
    for n in range(1, 6):
        path = maps / f'multi{n}/multi{n}.ipl'
        for row in section_rows(path, {'inst'}):
            ident = int(row[0])
            assert definitions[ident][1].lower() == RENAMES.get(row[1], row[1]).lower(), (path, row)
            used.add(ident)
        store(f'data/mpbeta/multi{n}/multi{n}.ipl', normalized(path.read_bytes()))
    for path in maps.rglob('*.col'):
        store('data/mpbeta/' + path.relative_to(maps).as_posix().lower(), normalized_binary(path.read_bytes()))
    store('data/mpbeta/generic.col', (source / 'models/Coll/generic.col').read_bytes())
    store('data/mpbeta/gta3.zon', (source / 'data/gta3.zon').read_bytes())
    index = {name.rstrip(b'\0').decode('ascii').lower(): (offset, size)
             for offset, size, name in ENTRY.iter_unpack((source / 'models/gta3.dir').read_bytes())}
    # These two original DIR names were truncated to .d by its 24-byte limit.
    for old, new in RENAMES.items():
        index[new + '.dff'] = index[old + '.dff' if old + '.dff' in index else old + '.d']
    rendered = {i for i in used if not (definitions[i][1].lower().startswith('plane') and definitions[i][2] == 'CHANGEME')}
    needed = {definitions[i][1].lower() + '.dff' for i in rendered}
    needed |= {definitions[i][2].lower() + '.txd' for i in rendered}
    # generic.txd is the base game's global texture dictionary, loaded by DEFAULT.DAT.
    needed.discard('generic.txd')
    missing = needed - index.keys()
    if missing:
        raise ValueError(f'Missing map dependencies: {sorted(missing)}')
    members = []
    with (source / 'models/gta3.img').open('rb') as image:
        for name in sorted(needed):
            offset, size = index[name]
            image.seek(offset * 2048)
            data = image.read(size * 2048)
            assert len(data) == size * 2048
            data = normalized_binary(data)
            member_path = 'archive-members/mpbeta/' + name
            store(member_path, data)
            members.append(dict(name=name, path=member_path))
    archive_path = 'models/mpbeta/maps.img'
    manifest['archives'] = [a for a in manifest['archives'] if a['path'] != archive_path]
    manifest['archives'].append(dict(path=archive_path, members=members))
    for n in range(1, 6):
        dat = ['# Restored maps: Rockstar Games / PC conversion Zmey20009',
               'IDE DATA\\MPBETA\\GENERIC.IDE']
        for group in ['industne', 'temppart'] + [f'multi{i}' for i in range(1, 6)]:
            dat.append(f'IDE DATA\\MPBETA\\{group}\\{group}.IDE'.upper())
        dat.append('COLFILE 0 DATA\\MPBETA\\GENERIC.COL')
        for group in ['industne', 'temppart'] + [f'multi{i}' for i in range(1, 6)]:
            dat.append(f'COLFILE 0 DATA\\MPBETA\\{group}\\{group}.COL'.upper())
        dat += ['MAPZONE DATA\\MAP.ZON', 'IPL DATA\\MPBETA\\GTA3.ZON',
                f'IPL DATA\\MPBETA\\MULTI{n}\\MULTI{n}.IPL']
        store(f'data/mpbeta/multi{n}.dat', ('\n'.join(dat) + '\n').encode('ascii'))
    manifest['files'] = list(records.values())
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
    notices = bundle / 'credits/Multiplayer Maps'
    notices.mkdir(parents=True, exist_ok=True)
    for path in source.glob('*.txt'):
        (notices / path.name).write_bytes(path.read_bytes())
    report = dict(source='mp_modV2.3', version='2.3 (2015-11-26)',
                  original_assets='Rockstar Games', pc_conversion='Zmey20009',
                  source_url='https://gtaforums.com/topic/735138-multiplayer-maps/',
                  models_used=len(used), archive_members=len(members), files=imported,
                  excluded=['trainer', 'main.scm', 'keys.dat', 'TEXT', 'paths', 'Cullzone.dat'])
    (bundle / 'multiplayer-maps.json').write_text(json.dumps(report, indent=2) + '\n')
    for stale in old_files - set(imported):
        (bundle / 'files' / stale).unlink(missing_ok=True)
    print(f'Imported five maps, {len(used)} placed model types, {len(members)} archive dependencies.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('bundle', type=Path)
    args = parser.parse_args()
    import_maps(args.source, args.bundle)
