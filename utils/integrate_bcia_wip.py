"""Import only missing retail replacements from BetaCarsInActionWIP.

Existing beta meshes and texture rasters are immutable. Shared handling rows
(Sentinel/Beamer and Stallion/Panto) remain unchanged. No donor IDs are imported.
"""
import gzip
import json
import re
import shutil
import struct
from pathlib import Path
from tempfile import TemporaryDirectory

from beta_bundle import original, restore, digest, delta, store_payload
from import_gta3d import archive, dictionary, texture_names, trim
from integrate_recovered_assets import dictionary as rasters, append_textures
from fix_beta_vehicle_materials import normalize
from prepare_beta_assets import collision_records, read_gxt, write_gxt, RE3BETA_TEXT
from prepare_feature_options import IDS, render_template, model_feature

ROOT = Path(__file__).resolve().parents[1]
MAPPING = {'boxsta': 'stinger', 'beamer': 'sentinel', 'luton': 'mule',
           'viper': 'banshee', 'stallion': 'stallion'}


def integrate(source, base):
    bundle = ROOT / 'beta-assets'
    manifest = json.loads((bundle / 'manifest.json').read_text())
    entries = {e['path']: e for e in manifest['files']}
    changed = set()
    pending = {}

    def load(path):
        if path in pending:
            return pending[path]
        entry = entries[path]
        payload = b''.join((bundle / a).read_bytes() for a in entry.get('assets', [entry.get('asset')]))
        data = restore(original(base, entry['base']), json.loads(gzip.decompress(payload))['operations']) if 'base' in entry else payload
        assert digest(data) == entry['sha256'], path
        return data

    def store(path, data, reference=None):
        row = dict(path=path, sha256=digest(data), size=len(data))
        if reference:
            before = original(base, reference)
            row.update(base=reference, base_sha256=digest(before))
            payload = gzip.compress(json.dumps({'operations': delta(before, data)}, separators=(',', ':')).encode(), mtime=0)
            asset = 'patches/' + path + '.json.gz'
        else:
            payload, asset = data, 'files/' + path
        row['asset'] = asset
        pending[path] = data
        manifest['files'][:] = [e for e in manifest['files'] if e['path'] != path]
        manifest['files'].append(row)
        entries[path] = row
        changed.add(path)

    previous_report = bundle / 'bcia-integration.json'
    previous = json.loads(previous_report.read_text()) if previous_report.exists() else None
    beta = next(a for a in manifest['archives'] if a['path'] == 'models/re3beta/beta')
    protected = {m['name']: entries[m['path']]['sha256'] for m in beta['members'] if m['name'].endswith('.dff') and m['name'] not in {n + '.dff' for n in MAPPING.values()}}
    retained = bundle / 'sources/BetaCarsInActionWIP'
    if source.resolve() != retained.resolve():
        shutil.copytree(source, retained, dirs_exist_ok=True)
    donor = archive(retained / 'bcia_veh')
    inventory = {name: digest(data) for name, data in donor.items()}
    bonus = retained / 'BONUS/PreReleaseStyledStallion'
    donor['stallion.dff'] = (bonus / 'stallion.dff').read_bytes()
    donor['stallion.txd'] = (bonus / 'stallion.TXD').read_bytes()
    shared = {}
    for name in sorted(donor):
        if name.endswith('.txd'):
            for key, value in rasters(donor[name]).items():
                shared.setdefault(key, (name, value))
    added, support = [], []

    def member(name, data):
        path = 'archive-members/beta/' + name
        store(path, data, 'img:' + name if name.endswith('.txd') else None)
        if not any(m['name'] == name for m in beta['members']):
            beta['members'].append(dict(name=name, path=path))

    for source_name, target in MAPPING.items():
        if not previous:
            assert not any(m['name'] == target + '.dff' for m in beta['members']), target
        raw = donor[source_name + '.dff']
        model, lighting = normalize(raw, whole_body=True)
        required = texture_names(model) - {''}
        own = rasters(donor[source_name + '.txd'])
        retail = rasters(original(base, 'img:' + target + '.txd'))
        selected = {n: own.get(n, shared[n][1] if n in shared else retail.get(n)) for n in sorted(required)}
        assert all(selected.values()), (target, [n for n, value in selected.items() if not value])
        member(target + '.dff', model)
        member(target + '.txd', dictionary(selected))
        added.append(dict(source=source_name, target=target, source_sha256=digest(raw), sha256=digest(model), textures=sorted(selected), lighting=lighting))

    # Append missing rasters only; never change any existing vehicle raster.
    vehicle_names = {line.split(b',')[1].strip().decode() for line in load('data/default.ide').splitlines() if len(line.split(b',')) >= 6 and line.split(b',')[3].strip() in (b'car', b'boat', b'plane', b'heli', b'train')}
    for m in list(beta['members']):
        if not m['name'].endswith('.dff') or m['name'][:-4] in MAPPING.values() or m['name'][:-4] not in vehicle_names:
            continue
        model = trim(load(m['path']))
        name = m['name'][:-4] + '.txd'
        path = 'archive-members/beta/' + name
        try:
            old = load(path) if path in entries else original(base, 'img:' + name)
            present = rasters(old)
        except (FileNotFoundError, KeyError, ValueError):
            continue
        missing = texture_names(model) - present.keys() - {''}
        additions = {n: shared[n][1] for n in sorted(missing) if n in shared}
        if additions:
            updated = append_textures(old, additions)
            assert all(rasters(updated)[n] == value for n, value in present.items())
            member(name, updated)
            support.append(dict(model=m['name'], textures={n: shared[n][0] for n in additions}, preserved_rasters={n: digest(value) for n, value in present.items()}))

    donor_col = collision_records(retained / 'bcia_veh.col')
    collisions = {}
    for src, dst in MAPPING.items():
        if src.encode() in donor_col:
            raw = bytearray(donor_col[src.encode()])
            raw[8:32] = dst.encode().ljust(24, b'\0')
            collisions[dst] = bytes(raw)
    # Audit support data for protected vehicles without replacing their variants.
    aliases = {'ambul':'ambulan', 'armotrk':'securica', 'armytruk':'barracks', 'astrovan':'moonbeam', 'buggynu':'bfinject', 'cabbienu':'cabbie', 'carrier':'blista', 'coach1':'coach', 'copcar':'police', 'eldorado':'esperant', 'firetrk':'firetruk', 'freight':'linerun', 'garbage':'trash', 'humvee':'patriot', 'icecream':'mrwhoop', 'intrepid':'kuruma', 'lambo1':'infernus', 'lambo2':'infernus', 'limo':'stretch', 'nova':'peren', 'pickup':'bobcat', 'polboat':'predator', 'reliant':'manana', 'riviera':'idaho', 'scbus':'school', 'swatvan':'enforcer', 'taxinu':'taxi', 'testeros':'cheetah', 'idaho':'idaho'}
    candidates = []
    for src, dst in aliases.items():
        if src + '.dff' not in donor or dst + '.dff' not in protected:
            continue
        existing, _ = normalize(trim(load('archive-members/beta/' + dst + '.dff')), whole_body=True)
        incoming, _ = normalize(donor[src + '.dff'], whole_body=True)
        col_name = 'armotruk' if src == 'armotrk' else src
        candidates.append(dict(source=src, target=dst, same_normalized_model=digest(existing)==digest(incoming), donor_collision=col_name.encode() in donor_col, decision='Preserve existing tested model/handling/collision; append missing textures only'))
    handling = {}
    for line in (retained / 'bcia_handling.cfg').read_bytes().splitlines(keepends=True):
        fields = line.split()
        if fields and fields[0] in (b'BOXSTA', b'VIPER', b'LUTON'):
            assert len(fields) == 32, (fields[0], len(fields))
            target = MAPPING[fields[0].decode().lower()].upper()
            handling[target.lower()] = target.encode() + b' ' + b' '.join(fields[1:]) + b'\r\n'

    def update_template(path, replacements, key):
        template_path = 'features/templates/' + path + '.bin'
        data = load(template_path)
        pos, parts, found = 4, [], set()
        while pos < len(data):
            feature, n, m = struct.unpack_from('<III', data, pos)
            pos += 12
            on, off = data[pos:pos+n], data[pos+n:pos+n+m]
            pos += n + m
            name = key(on)
            if name in replacements:
                assert on == off or feature in (IDS['VehiclePack'], IDS['Darkel']), (path, name, feature)
                on, feature = replacements[name], IDS['VehiclePack']
                found.add(name)
            parts.append(struct.pack('<III', feature, len(on), len(off)) + on + off)
        assert found == replacements.keys(), (path, found, replacements.keys())
        updated = b'BFT1' + b''.join(parts)
        assert render_template(updated, lambda f: False) == original(base, path), path
        store(path, render_template(updated, lambda f: True), path)
        store(template_path, updated, path)

    update_template('models/Coll/vehicles.col', collisions, lambda row: row[8:30].split(b'\0')[0].decode().lower())
    update_template('data/handling.cfg', handling, lambda row: row.split()[0].decode().lower() if row.split() else '')
    # Only the two new replacements need the donor's generic wheel model.
    ide = {}
    for line in load('data/default.ide').splitlines(keepends=True):
        fields = line.split(b',')
        if len(fields) == 12 and fields[1].strip() in (b'sentinel', b'mule'):
            fields[10] = b' 160'
            ide[fields[1].strip().decode()] = b','.join(fields)
    update_template('data/default.ide', ide, lambda row: row.split(b',')[1].strip().decode() if len(row.split(b',')) == 12 else '')

    # Both author names occur once in the in-game list, in every language variant.
    with TemporaryDirectory() as temporary:
        tmp = Path(temporary)
        for path, row in list(entries.items()):
            if not path.lower().endswith('.gxt'):
                continue
            (tmp / 'input.gxt').write_bytes(load(path))
            strings = read_gxt(tmp / 'input.gxt')
            for key in ('RB_MLC', 'RB_BCIA'):
                strings[key.encode().ljust(8, b'\0')] = (RE3BETA_TEXT[key] + '\0').encode('utf-16le')
            write_gxt(tmp, 'output.gxt', strings)
            store(path, (tmp / 'TEXT/output.gxt').read_bytes(), row.get('base'))

    for name, checksum in protected.items():
        assert entries['archive-members/beta/' + name]['sha256'] == checksum, name
    store('credits/BetaCarsInActionWIP/README.txt', (
        'BetaCarsInActionWIP\nAuthors: adv_enture1995 and rebeldavid2010\n'
        'Five missing retail replacements integrated into the existing Beta vehicles package.\n'
        'Default PreReleaseStyledStallion bonus selected; alternate variants retained locally only.\n'
        'Existing beta meshes and texture rasters preserved. Missing Predator and Rhino textures recovered.\n'
        'Matching donor collision records used for four new replacements. No external audio loader included.\n'
        'See CREDITS.md and docs/vehicle-pack.md for the complete attribution and integration notes.\n').encode())
    if previous:
        support = previous['support_textures'] + support
        changed.update(previous['files'])
    report = dict(pack='BetaCarsInActionWIP', authors=['adv_enture1995', 'rebeldavid2010'], added=added,
                  source_archive_inventory=inventory,
                  protected_models=protected, support_textures=support,
                  collisions=sorted(collisions), handling=sorted(handling), existing_vehicle_candidates=candidates,
                  shared_handling_preserved=['SENTINEL (Beamer)', 'STALLION (Panto)'],
                  excluded=['Existing beta replacements', 'Brigham and tanker: no matching unmodified retail slot',
                            'Alternate Stallion variants', 'External carsound loader configuration', 'Global colour palette'],
                  files=sorted(changed))
    for path, data in pending.items():
        row = entries[path]
        if 'base' in row:
            payload = gzip.compress(json.dumps({'operations': delta(original(base, row['base']), data)}, separators=(',', ':')).encode(), mtime=0)
        else:
            payload = data
        row.update(store_payload(bundle, row.pop('asset'), payload))
    (bundle / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    previous_report.write_text(json.dumps(report, indent=2) + '\n')
    rows = []
    for m in beta['members']:
        feature = model_feature(m['name'].rsplit('.', 1)[0])
        if m['name'].endswith('.txd') and feature == 'VehiclePack':
            feature = 'VehicleTextures'
        rows.append(' { "' + m['name'] + '", BETA_' + feature + ' },')
    (ROOT / 'src/skel/win/BetaArchiveFeatures.inc').write_text('// Generated by utils/prepare_feature_options.py.\n' + '\n'.join(rows) + '\n')
    print(json.dumps(dict(added=added, support_textures=support, collisions=sorted(collisions), handling=sorted(handling)), indent=2))


if __name__ == '__main__':
    integrate(ROOT.parent / 'da aggiungere/BetaCarsInActionWIP', ROOT.parent / 'gta3pcdata')
