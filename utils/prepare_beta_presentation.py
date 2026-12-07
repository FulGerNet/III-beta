"""Package v0.2.0 artwork under the existing intro/loading and HUD switches."""
import base64
import gzip
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from PIL import Image
from beta_bundle import original, digest, restore
from prepare_beta_assets import prepare_logos, replace_txd_textures
from retarget_lcs_peds import chunks

ROOT = Path(__file__).resolve().parents[1]


def txd_patch(before, after):
    # Copy untouched native textures instead of redistributing retail content.
    ranges = {}
    offset = 12
    while offset < len(before):
        length = struct.unpack_from('<I', before, offset + 4)[0] + 12
        ranges[before[offset:offset + length]] = [offset, length]
        offset += length
    operations = [base64.b64encode(after[:12]).decode()]
    offset = 12
    while offset < len(after):
        length = struct.unpack_from('<I', after, offset + 4)[0] + 12
        part = after[offset:offset + length]
        operations.append(ranges.get(part, base64.b64encode(part).decode()))
        offset += length
    assert restore(before, operations) == after
    return gzip.compress(json.dumps(dict(operations=operations)).encode(), mtime=0)


def screen_dictionary(name, image):
    def chunk(kind, data):
        return struct.pack('<III', kind, len(data), 0x0C02FFFF) + data
    pixels = image.tobytes('raw', 'BGRA')
    native = (struct.pack('<II', 8, 0x1102) + name.encode().ljust(32, b'\0') + bytes(32)
              + struct.pack('<IIHHBBBBI', 0x500, 1, image.width, image.height, 32, 1, 4, 0, len(pixels)) + pixels)
    return chunk(22, chunk(1, struct.pack('<HH', 1, 0))
                 + chunk(21, chunk(1, native) + chunk(3, b'')) + chunk(3, b''))


def main():
    base = ROOT.parent / 'gta3pcdata'
    bundle = ROOT / 'beta-assets'
    path = bundle / 'manifest.json'
    manifest = json.loads(path.read_text())
    def store(relative, data, reference=None):
        row = dict(path=relative, sha256=digest(data), size=len(data))
        if reference:
            before = original(base, reference)
            row.update(asset='patches/' + relative + '.json.gz', base=reference, base_sha256=digest(before))
            payload = txd_patch(before, data)
        else:
            row['asset'] = 'files/' + relative
            payload = data
        target = bundle / row['asset']
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        manifest['files'][:] = [r for r in manifest['files'] if r['path'].lower() != relative.lower()]
        manifest['files'].append(row)
    image = Image.open(ROOT / 'res/beta-presentation/loadsc0eMainsc1e2.jpg').convert('RGBA')
    for name in ('loadsc0', 'mainsc1', 'mainsc2'):
        store('txd/' + name + '.txd', screen_dictionary(name, image))
    background = Image.open(ROOT / 'res/beta-presentation/mainmenu24_beta.jpg').convert('RGBA')
    retail = original(base, 'models/menu.txd')
    with TemporaryDirectory() as temporary:
        prepare_logos(base, Path(temporary))
        logos = (Path(temporary) / 'models/menu.txd').read_bytes()
    for screens, hud in ((0, 1), (1, 0), (1, 1)):
        data = logos if hud else retail
        if screens:
            data = replace_txd_textures(data, {b'mainmenu24': background})
        store(f'features/menu-{screens}{hud}/models/menu.txd', data, 'models/menu.txd')
        if screens and hud:
            store('models/menu.txd', data, 'models/menu.txd')
    manifest['files'].sort(key=lambda row: row['path'])
    path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print('Prepared loadsc0, mainsc1/2, mainmenu24 and 2048x1024 menu logos; existing switches only')


if __name__ == '__main__':
    main()
