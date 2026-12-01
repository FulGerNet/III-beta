"""Maintainer import of recovered beta textures and the supplied radio pack."""
import argparse
import gzip
import json
import shutil
import struct
import subprocess
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from beta_bundle import original, restore, digest, delta, store_payload
from import_beta_vehicles import chunks, textures
from prepare_beta_assets import read_gxt, write_gxt, RE3BETA_TEXT


def chunk(kind, payload, version=0x0800ffff):
    return struct.pack('<III', kind, len(payload), version) + payload


def dictionary(data):
    end = struct.unpack_from('<I', data, 4)[0] + 12
    result = {}
    for kind, a, z in chunks(data, 12, end):
        if kind == 21:
            _, x, y = next(chunks(data, a, z))
            name = data[x + 8:x + 40].split(b'\0')[0].decode('ascii').lower()
            result[name] = data[a - 12:z]
    return result


def native(name, path):
    image = Image.open(path).convert('RGBA')
    if any(n <= 0 or n & (n - 1) for n in image.size):
        raise ValueError(f'Non-power-of-two source texture: {path}')
    levels = []
    mip = image
    while True:
        pixels = mip.tobytes('raw', 'BGRA')
        levels.append(struct.pack('<I', len(pixels)) + pixels)
        if mip.size == (1, 1):
            break
        mip = mip.resize((max(1, mip.width // 2), max(1, mip.height // 2)), Image.Resampling.LANCZOS)
    header = (struct.pack('<II', 8, 0x1106) + name.encode().ljust(32, b'\0') + bytes(32)
              + struct.pack('<IIHHBBBB', 0x8500, 1, image.width, image.height, 32, len(levels), 4, 0))
    return chunk(21, chunk(1, header + b''.join(levels)) + chunk(3, b''))


def append_textures(data, additions):
    end = struct.unpack_from('<I', data, 4)[0] + 12
    version = struct.unpack_from('<I', data, 8)[0]
    parts = []
    inserted = False
    for kind, a, z in chunks(data, 12, end):
        part = bytearray(data[a - 12:z])
        if kind == 1:
            count = struct.unpack_from('<H', part, 12)[0]
            struct.pack_into('<H', part, 12, count + len(additions))
        if kind == 3 and not inserted:
            parts.extend(additions.values())
            inserted = True
        parts.append(bytes(part))
    if not inserted:
        raise ValueError('Missing dictionary extension chunk')
    return chunk(22, b''.join(parts), version)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('recovered', type=Path)
    parser.add_argument('radios', type=Path)
    parser.add_argument('base', type=Path)
    args = parser.parse_args()
    bundle = Path(__file__).resolve().parents[1] / 'beta-assets'
    manifest = json.loads((bundle / 'manifest.json').read_text())
    entries = {e['path']: e for e in manifest['files']}

    def load(entry):
        payload = b''.join((bundle / a).read_bytes() for a in entry.get('assets', [entry.get('asset')]))
        data = restore(original(args.base, entry['base']), json.loads(gzip.decompress(payload))['operations']) if 'base' in entry else payload
        if digest(data) != entry['sha256']:
            raise ValueError(f'Invalid bundled resource: {entry["path"]}')
        return data

    def store(relative, data, reference=None):
        entry = dict(path=relative, sha256=digest(data), size=len(data))
        if reference:
            source = original(args.base, reference)
            asset = 'patches/' + relative + '.json.gz'
            entry.update(base=reference, base_sha256=digest(source))
            payload = gzip.compress(json.dumps({'operations': delta(source, data)}, separators=(',', ':')).encode(), mtime=0)
        else:
            asset, payload = 'files/' + relative, data
        entry.update(store_payload(bundle, asset, payload))
        old = entries.get(relative)
        if old:
            manifest['files'][manifest['files'].index(old)] = entry
        else:
            manifest['files'].append(entry)
        entries[relative] = entry

    report_path = bundle / 'vehicle-pack.json'
    report = json.loads(report_path.read_text())
    audit = []
    archive = next(a for a in manifest['archives'] if a['path'] == 'models/re3beta/beta')
    with TemporaryDirectory() as temporary:
        extracted = Path(temporary)
        subprocess.run(['tar', '-xf', str(args.recovered / 'GTA III Beta Car Textures.7z'), '-C', str(extracted)], check=True)
        images = {p.stem.lower(): p for p in extracted.glob('*.tga')}
        donor = dictionary((args.recovered / 'eldorado.txd').read_bytes())
        for row in report:
            if row['status'] != 'added':
                continue
            name = Path(row['target']).with_suffix('.txd').name
            relative = 'archive-members/beta/' + name
            entry = entries.get(relative)
            data = load(entry) if entry else original(args.base, 'img:' + name)
            present = dictionary(data)
            required = set(textures((bundle / 'files/archive-members/beta' / row['target']).read_bytes()))
            additions = {}
            for texture in sorted(required - present.keys()):
                if row['source'] == 'eldorado.dff' and texture in donor:
                    additions[texture] = donor[texture]
                elif texture in images:
                    additions[texture] = native(texture, images[texture])
            if additions:
                updated = append_textures(data, additions)
                parsed = dictionary(updated)
                assert all(parsed[n] == b for n, b in present.items())
                assert set(parsed) == set(present) | set(additions)
                store(relative, updated, 'img:' + name)
                if not any(m['name'] == name for m in archive['members']):
                    archive['members'].append(dict(name=name, path=relative))
                row['recovered_textures'] = dict.fromkeys(additions, 'Derrick Keno - beta texture reconstruction')
                row['unresolved_texture_names'] = sorted(required - parsed.keys())
                audit.append(dict(model=row['target'], dictionary=name, added=sorted(additions), unresolved=row['unresolved_texture_names']))

    radio_audit = []
    for name in ('HEAD.wav', 'LIPS.wav'):
        source = args.radios / 'AUDIO' / name
        with wave.open(str(source), 'rb') as audio:
            if audio.getsampwidth() != 2 or audio.getnchannels() != 2 or audio.getcomptype() != 'NONE':
                raise ValueError(f'Unsupported radio format: {name}')
            info = dict(channels=audio.getnchannels(), sample_rate=audio.getframerate(), frames=audio.getnframes())
        data = source.read_bytes()
        relative = 'audio/' + name.lower()
        store(relative, data)
        radio_audit.append(dict(path=relative, sha256=digest(data), size=len(data), **info))

    for relative, entry in list(entries.items()):
        if relative.lower().endswith('.gxt'):
            with TemporaryDirectory() as temporary:
                root = Path(temporary)
                path = root / 'source.gxt'
                path.write_bytes(load(entry))
                strings = read_gxt(path)
                strings.update({key.encode().ljust(8, b'\0'): (value + '\0').encode('utf-16-le') for key, value in RE3BETA_TEXT.items()})
                write_gxt(root, 'updated.gxt', strings)
                store(relative, (root / 'TEXT/updated.gxt').read_bytes(), entry.get('base'))

    notices = bundle / 'credits/GTA 3 Beta Radios (Lite)'
    notices.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.radios / 'Read Me.txt', notices / 'Read Me.txt')
    texture_notice = bundle / 'credits/Beta Vehicle Textures'
    texture_notice.mkdir(parents=True, exist_ok=True)
    (texture_notice / 'README.txt').write_text('Beta texture reconstructions by Derrick Keno (Derrick_Keno).\nTXD post: https://gtaforums.com/topic/709116-wipiii-gta-3-beta-cars/page/54/#comment-1070143836\nTGA post: https://gtaforums.com/topic/709116-wipiii-gta-3-beta-cars/page/55/#comment-1070146055\nOriginal game assets: Rockstar Games.\nOnly textures referenced by the added models are integrated. Existing replacements are preserved.\nThe pack excludes Police Boat and Tank textures.\n', encoding='utf-8')
    report_path.write_text(json.dumps(report, indent=2) + '\n')
    (bundle / 'recovered-vehicle-textures.json').write_text(json.dumps(audit, indent=2) + '\n')
    (bundle / 'beta-radios.json').write_text(json.dumps(radio_audit, indent=2) + '\n')
    (bundle / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(dict(textures=audit, radios=radio_audit), indent=2))


if __name__ == '__main__':
    main()
