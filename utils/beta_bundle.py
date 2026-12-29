#!/usr/bin/env python3
"""Bundle integrated mods; reconstruct mixed files using the user's GTA III data."""

import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import struct
from tempfile import TemporaryDirectory

DIR = struct.Struct('<II24s')
SECTOR = 2048
ASSET_PART_SIZE = 48 * 1024 * 1024


def store_payload(destination, asset, payload):
    """Keep every Git blob below GitHub's file limit without changing audio."""
    if len(payload) <= ASSET_PART_SIZE:
        path = destination / asset
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        return {'asset': asset}
    assets = []
    for offset in range(0, len(payload), ASSET_PART_SIZE):
        name = f'{asset}.part{len(assets):03d}'
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload[offset:offset + ASSET_PART_SIZE])
        assets.append(name)
    return {'assets': assets}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def game_file(base, relative):
    # Game installations and mod packages use inconsistent capitalization.
    current = base
    for part in Path(relative).parts:
        current = next((p for p in current.iterdir() if p.name.lower() == part.lower()), current / part) if current.is_dir() else current / part
    return current


def original(base, reference):
    if reference.startswith('img:'):
        name = reference[4:].encode('ascii')
        for sector, count, raw in DIR.iter_unpack(game_file(base, 'models/gta3.dir').read_bytes()):
            if raw.rstrip(b'\0').lower() == name:
                with game_file(base, 'models/gta3.img').open('rb') as stream:
                    stream.seek(sector * SECTOR)
                    data = stream.read(count * SECTOR)
                # Remove archive padding for stable comparison and reconstruction.
                size = struct.unpack_from('<I', data, 4)[0] + 12
                return data[:size]
        raise ValueError(f'Missing original model: {name!r}')
    return game_file(base, reference).read_bytes()


def delta(source, target):
    """Copy unchanged byte ranges; include only changed bytes as literals."""
    anchors = {}
    for offset in range(0, max(0, len(source) - 31), 16):
        key = source[offset:offset + 32]
        candidates = anchors.setdefault(key, [])
        if len(candidates) < 8:
            candidates.append(offset)
    operations, pending = [], bytearray()

    def flush():
        if pending:
            operations.append(base64.b64encode(pending).decode('ascii'))
            pending.clear()

    cursor = 0
    while cursor < len(target):
        best_offset, best_length = 0, 0
        for offset in anchors.get(target[cursor:cursor + 32], ()):
            length = 32
            limit = min(len(source) - offset, len(target) - cursor)
            while length + 1024 <= limit and source[offset + length:offset + length + 1024] == target[cursor + length:cursor + length + 1024]:
                length += 1024
            while length < limit and source[offset + length] == target[cursor + length]:
                length += 1
            if length > best_length:
                best_offset, best_length = offset, length
        if best_length:
            flush()
            operations.append([best_offset, best_length])
            cursor += best_length
        else:
            pending.append(target[cursor])
            cursor += 1
    flush()
    return operations


def restore(source, operations):
    return b''.join(source[op[0]:op[0] + op[1]] if isinstance(op, list)
                    else base64.b64decode(op, validate=True) for op in operations)


def export_bundle(packs, base, destination):
    from prepare_beta_assets import prepare

    if destination.exists():
        raise ValueError('La destinazione del bundle deve essere nuova.')
    destination.mkdir(parents=True)
    manifest = {'version': 2, 'files': [], 'archives': []}

    def store(relative, data, reference=None):
        entry = {'path': relative, 'sha256': digest(data), 'size': len(data)}
        source = original(base, reference) if reference else None
        if source is not None:
            entry['base'] = reference
            entry['base_sha256'] = digest(source)
            entry['operations'] = delta(source, data)
            if restore(source, entry['operations']) != data:
                raise ValueError(f'Patch non valida: {relative}')
            payload = gzip.compress(json.dumps(entry).encode('utf-8'), mtime=0)
            asset = 'patches/' + relative + '.json.gz'
        else:
            asset, payload = 'files/' + relative, data
        entry = {k: v for k, v in entry.items() if k != 'operations'}
        entry.update(store_payload(destination, asset, payload))
        manifest['files'].append(entry)

    with TemporaryDirectory() as temporary:
        overlay = Path(temporary)
        prepare(packs, base, overlay)
        # Store archive members individually, never the full original gta3.img.
        directory = overlay / 'models/re3beta/beta.dir'
        with directory.with_suffix('.img').open('rb') as stream:
            members = []
            for sector, count, raw in DIR.iter_unpack(directory.read_bytes()):
                name = raw.rstrip(b'\0').decode('ascii')
                stream.seek(sector * SECTOR)
                data = stream.read(count * SECTOR)
                relative = 'archive-members/beta/' + name
                # A modified original TXD retains other Rockstar textures.
                original_textures = {'cop.txd', 'tony.txd', 'tonyh.txd',
                                     'eight.txd', 'eight2.txd', 'eighth.txd'}
                vehicle_report = Path(__file__).resolve().parents[1] / 'beta-assets/vehicle-pack.json'
                if vehicle_report.exists():
                    original_textures.update(
                        str(Path(row['target']).with_suffix('.txd'))
                        for row in json.loads(vehicle_report.read_text(encoding='utf-8'))
                        if row['status'] == 'added')
                store(relative, data, 'img:' + name if name in original_textures else None)
                members.append({'name': name, 'path': relative})
            manifest['archives'].append({'path': 'models/re3beta/beta', 'members': members})
        for path in sorted(overlay.rglob('*')):
            if not path.is_file():
                continue
            relative = path.relative_to(overlay).as_posix()
            if relative in ('models/re3beta/beta.dir', 'models/re3beta/beta.img'):
                continue
            base_relative = relative.removeprefix('classic/')
            # Restored streams are standalone mod files. Avoid a huge byte-range
            # delta against a radio track (and dependence on its regional edition).
            reference = (base_relative if not relative.lower().startswith('audio/')
                         and game_file(base, base_relative).is_file() else None)
            store(relative, path.read_bytes(), reference)

    (destination / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    # Preserve the supplied authors' notices without copying unused mod assets.
    for path in packs.rglob('*'):
        if 'beta maggiolino' in path.relative_to(packs).parts:
            continue
        if path.is_file() and any(word in path.name.lower().replace('.', '') for word in ('readme', 'license', 'credit')):
            target = destination / 'credits' / path.relative_to(packs)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
    bundled = Path(__file__).resolve().parents[1] / 'beta-assets'
    for name in ('FirstPersonIII', 'IIIPassengers', 'GTA 3 Beta Radios (Lite)', 'Beta Vehicle Textures'):
        source = bundled / 'credits' / name
        if source.exists():
            shutil.copytree(source, destination / 'credits' / name, dirs_exist_ok=True)
    inventory = bundled / 'credits/extra-mods-source-files.json'
    if inventory.exists():
        shutil.copyfile(inventory, destination / 'credits' / inventory.name)
    for name in ('recovered-vehicle-textures.json', 'beta-radios.json'):
        source = bundled / name
        if source.exists():
            shutil.copyfile(source, destination / name)
    report = bundled / 'vehicle-pack.json'
    if report.exists():
        shutil.copyfile(report, destination / report.name)
        material_report = bundled / 'vehicle-material-fixes.json'
        if material_report.exists():
            shutil.copyfile(material_report, destination / material_report.name)
        notice = bundled / 'credits/Vehicles.dff Files/README.txt'
        target = destination / 'credits/Vehicles.dff Files/README.txt'
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(notice, target)
    map_report = bundled / 'multiplayer-maps.json'
    if map_report.exists():
        previous = json.loads((bundled / 'manifest.json').read_text(encoding='utf-8'))
        map_files = set(json.loads(map_report.read_text())['files'])
        for entry in previous['files']:
            if entry['path'] not in map_files:
                continue
            for asset in entry.get('assets', [entry.get('asset')]):
                target = destination / asset
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(bundled / asset, target)
            manifest['files'].append(entry)
        manifest['archives'].extend(a for a in previous['archives'] if a['path'].startswith('models/mpbeta/'))
        shutil.copyfile(map_report, destination / map_report.name)
        shutil.copytree(bundled / 'credits/Multiplayer Maps', destination / 'credits/Multiplayer Maps', dirs_exist_ok=True)
        (destination / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    lcs_report = bundled / 'lcs-peds.json'
    if lcs_report.exists():
        previous = json.loads((bundled / 'manifest.json').read_text(encoding='utf-8'))
        lcs_files = set(json.loads(lcs_report.read_text())['files'])
        for entry in previous['files']:
            if entry['path'] not in lcs_files:
                continue
            for asset in entry.get('assets', [entry.get('asset')]):
                target = destination / asset
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(bundled / asset, target)
            manifest['files'].append(entry)
        manifest['archives'].extend(a for a in previous['archives'] if a['path'] == 'models/lcspeds/lcs')
        shutil.copyfile(lcs_report, destination / lcs_report.name)
        shutil.copytree(bundled / 'credits/LCS Peds', destination / 'credits/LCS Peds', dirs_exist_ok=True)
        (destination / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    newport_report = bundled / 'newport-bridges.json'
    if newport_report.exists():
        previous = json.loads((bundled / 'manifest.json').read_text(encoding='utf-8'))
        report = json.loads(newport_report.read_text())
        paths = {p.lower() for p in report['files']}
        manifest['files'] = [e for e in manifest['files'] if e['path'].lower() not in paths]
        for entry in previous['files']:
            if entry['path'].lower() not in paths:
                continue
            for asset in entry.get('assets', [entry.get('asset')]):
                target = destination / asset
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(bundled / asset, target)
            manifest['files'].append(entry)
        manifest['archives'].append(report['archive'])
        shutil.copyfile(newport_report, destination / newport_report.name)
        (destination / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    previous = json.loads((bundled / 'manifest.json').read_text(encoding='utf-8'))
    has_gta3d = any(e['path'] == 'data/gta3dmap.dat' for e in previous['files'])
    for entry in previous['files']:
        gta3d = has_gta3d and (entry['path'].lower().startswith((
            'data/gta3dmap', 'data/paths/', 'models/re3beta/gta3d',
            'archive-members/gta3dmap/', 'credits/gta3d', 'models/re3beta/alpha.'))
            or entry['path'].lower() in ('data/default.ide', 'data/waterpro.dat'))
        imported_character = entry['path'].lower().startswith(('archive-members/betaml/','credits/beta maria and luigi/'))
        busker_audio = entry['path'].lower().startswith(('audio/re3beta/busker_', 'credits/busker solo audio/'))
        presentation = entry['path'].lower() in ('models/menu.txd', 'txd/loadsc0.txd', 'txd/mainsc1.txd', 'txd/mainsc2.txd')
        if not (entry['path'].startswith('features/') or entry['path'].lower() == 'anim/ped.ifp' or gta3d or imported_character or busker_audio or presentation):
            continue
        manifest['files'] = [e for e in manifest['files'] if e['path'].lower() != entry['path'].lower()]
        for asset in entry.get('assets', [entry.get('asset')]):
            target = destination / asset
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(bundled / asset, target)
        manifest['files'].append(entry)
    for archive in previous['archives']:
        if archive['path'] in ('models/re3beta/gta3dmap','models/re3beta/betaml'):
            manifest['archives'] = [a for a in manifest['archives'] if a['path'] != archive['path']]
            manifest['archives'].append(archive)
    # Keep the selective vehicle integration after all earlier import stages.
    bcia_report = bundled / 'bcia-integration.json'
    if bcia_report.exists():
        report = json.loads(bcia_report.read_text())
        paths = set(report['files'])
        manifest['files'] = [e for e in manifest['files'] if e['path'] not in paths]
        for entry in previous['files']:
            if entry['path'] not in paths:
                continue
            for asset in entry.get('assets', [entry.get('asset')]):
                target = destination / asset
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.resolve() != (bundled / asset).resolve():
                    shutil.copyfile(bundled / asset, target)
            manifest['files'].append(entry)
        current = next(a for a in manifest['archives'] if a['path'] == 'models/re3beta/beta')
        for member in next(a for a in previous['archives'] if a['path'] == current['path'])['members']:
            if member['path'] in paths and not any(m['name'] == member['name'] for m in current['members']):
                current['members'].append(member)
        if bcia_report.resolve() != (destination / bcia_report.name).resolve():
            shutil.copyfile(bcia_report, destination / bcia_report.name)
    (destination / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    return manifest


def install_bundle(bundle, base, output):
    manifest = json.loads((bundle / 'manifest.json').read_text(encoding='utf-8'))
    if manifest['version'] not in (1, 2):
        raise ValueError('Versione bundle non supportata')
    if output.resolve() == base.resolve() or base.resolve() in output.resolve().parents:
        raise ValueError('La destinazione deve essere esterna ai dati originali GTA III.')
    # Validate and reconstruct everything before changing the package.
    with TemporaryDirectory() as temporary:
        staging = Path(temporary)
        for entry in manifest['files']:
            assets = entry['assets'] if 'assets' in entry else [entry['asset']]
            payload = b''.join((bundle / asset).read_bytes() for asset in assets)
            exact_source = True
            if 'base' in entry:
                try:
                    source = original(base, entry['base'])
                except (FileNotFoundError, ValueError):
                    source = b''
                exact_source = digest(source) == entry['base_sha256']
                patch = json.loads(gzip.decompress(payload))
                data = restore(source, patch['operations'])
            else:
                data = payload
            if digest(data) != entry['sha256'] or len(data) != entry['size']:
                if not exact_source:
                    raise ValueError(f"Original data differs in required bytes: {entry['base']}. Select complete, unmodified classic GTA III or re3 data. No files were installed.")
                raise ValueError(f"Corrupt resource: {entry['path']}")
            target = staging / entry['path']
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        for archive in manifest['archives']:
            target = staging / archive['path']
            target.parent.mkdir(parents=True, exist_ok=True)
            index = bytearray()
            with target.with_suffix('.img').open('wb') as stream:
                for member in archive['members']:
                    data = (staging / member['path']).read_bytes()
                    data += bytes(-len(data) % SECTOR)
                    index.extend(DIR.pack(stream.tell() // SECTOR, len(data) // SECTOR, member['name'].encode('ascii')))
                    stream.write(data)
            target.with_suffix('.dir').write_bytes(index)
        for path in staging.rglob('*'):
            if path.is_file() and 'archive-members' not in path.relative_to(staging).parts:
                target = output / path.relative_to(staging)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
    print(f"III Beta: {len(manifest['files'])} resources verified and installed in {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    export = commands.add_parser('export', help='Maintainer: create bundle from local mod sources')
    export.add_argument('packs', type=Path)
    export.add_argument('base', type=Path)
    export.add_argument('destination', type=Path)
    install = commands.add_parser('install', help='Install bundled mods using your own GTA III data')
    install.add_argument('base', type=Path)
    install.add_argument('output', type=Path)
    install.add_argument('--bundle', type=Path, default=Path(__file__).resolve().parents[1] / 'beta-assets')
    args = parser.parse_args()
    try:
        if args.command == 'export':
            export_bundle(args.packs, args.base, args.destination)
        else:
            install_bundle(args.bundle, args.base, args.output)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
