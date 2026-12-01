#!/usr/bin/env python3
"""Add the supplied DFF-only vehicle pack without replacing bundled models."""
import argparse
import json
import struct
from pathlib import Path

from beta_bundle import digest

# Source filenames belong to the early vehicle set; destinations are engine slots.
SLOTS = {
    'ambulan': 'ambulan', 'armour': 'securica', 'armytruk': 'barracks',
    'astrovan': 'moonbeam', 'beamer': 'beamer', 'buggy': 'bfinject',
    'bus': 'bus', 'cabbie': 'cabbie', 'carrier': 'blista', 'chopper': 'chopper',
    'coach': 'coach', 'dodo': 'dodo', 'eldorado': 'esperant',
    'firetruk': 'firetruk', 'freight': 'linerun', 'garbage': 'trash',
    'humvee': 'patriot', 'icecream': 'mrwhoop', 'intrepid': 'kuruma',
    'limo': 'stretch', 'luton': 'luton', 'nova': 'peren', 'pickup': 'bobcat',
    'polboat': 'predator', 'police': 'police', 'reliant': 'manana',
    'riviera': 'idaho', 'subway': 'train', 'swatvan': 'enforcer',
    'tank': 'rhino', 'taxi': 'taxi', 'testeros': 'cheetah', 'transit': 'rumpo',
}


def chunks(data, start=0, end=None):
    end = len(data) if end is None else end
    while start < end:
        if start + 12 > end:
            raise ValueError('Truncated RenderWare header')
        kind, size, version = struct.unpack_from('<III', data, start)
        stop = start + 12 + size
        if stop > end:
            raise ValueError('Truncated RenderWare chunk')
        yield kind, start + 12, stop
        start = stop


def textures(data):
    names = set()
    def visit(start, end):
        for kind, a, z in chunks(data, start, end):
            if kind == 6:
                strings = [data[x:y].split(b'\0')[0].decode('ascii')
                           for k, x, y in chunks(data, a, z) if k == 2]
                if strings:
                    names.add(strings[0].lower())
            if kind in (16, 26, 8, 7, 20, 6, 3, 15, 14):
                visit(a, z)
    visit(0, len(data))
    return sorted(names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--bundle', type=Path, default=Path(__file__).resolve().parents[1] / 'beta-assets')
    args = parser.parse_args()
    if (args.bundle / 'vehicle-pack.json').exists():
        parser.error('This bundle already has a vehicle import report; preserve it and its texture audit.')
    path = args.bundle / 'manifest.json'
    manifest = json.loads(path.read_text(encoding='utf-8'))
    archive = next(a for a in manifest['archives'] if a['path'] == 'models/re3beta/beta')
    existing = {m['name'] for m in archive['members']}
    report = []
    pending = []
    for source in sorted(args.source.glob('*.dff')):
        target = SLOTS[source.stem.lower()] + '.dff'
        data = source.read_bytes()
        kind, a, z = next(chunks(data))
        if kind != 16 or z != len(data):
            raise ValueError(f'Invalid DFF: {source}')
        required = textures(data)
        keep = target in existing
        report.append({'source': source.name, 'target': target,
                       'status': 'preserved existing model' if keep else 'added',
                       'source_sha256': digest(data), 'referenced_texture_names': required})
        if not keep:
            relative = 'archive-members/beta/' + target
            asset = 'files/' + relative
            pending.append((asset, data))
            manifest['files'].append({'path': relative, 'sha256': digest(data),
                                      'size': len(data), 'asset': asset})
            archive['members'].append({'name': target, 'path': relative})
            existing.add(target)
    for asset, data in pending:
        destination = args.bundle / asset
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    (args.bundle / 'vehicle-pack.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'Added {len(pending)} models; preserved {len(report) - len(pending)} existing models.')


if __name__ == '__main__':
    main()
