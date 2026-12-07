"""Use retail hidden packages while retaining the other GTA 3D pickups."""
import gzip
import json
from pathlib import Path
import re

from beta_bundle import original, digest

ROOT = Path(__file__).resolve().parents[1]


def classic_package_ide(data):
    data, count = re.subn(rb'(?mi)^(\s*1321\s*,\s*package1\s*,)\s*[^,]+',
                          rb'\1 classicpkg', data)
    if count != 1:
        raise ValueError('Expected exactly one hidden-package model definition')
    return data


def classic_package_assets(assets, base):
    # Let the original GTA3.IMG supply package1.dff. Its private texture
    # dictionary prevents the donor's drugs/icons textures from changing it.
    assets.pop('package1.dff', None)
    assets['classicpkg.txd'] = original(base, 'img:drugs.txd')


def main():
    bundle = ROOT / 'beta-assets'
    manifest_path = bundle / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    base = ROOT.parent / 'gta3pcdata'
    model_path = 'archive-members/gta3dmap/package1.dff'
    texture_path = 'archive-members/gta3dmap/classicpkg.txd'
    ide_path = 'data/gta3dmap/maps/generic/dynamic.ide'
    manifest['files'][:] = [r for r in manifest['files'] if r['path'] not in (model_path, texture_path)]
    archive = next(a for a in manifest['archives'] if a['path'] == 'models/re3beta/gta3dmap')
    archive['members'][:] = [m for m in archive['members'] if m['name'] not in ('package1.dff', 'classicpkg.txd')]
    archive['members'].append(dict(name='classicpkg.txd', path=texture_path))
    archive['members'].sort(key=lambda m: m['name'])
    texture = original(base, 'img:drugs.txd')
    patch_path = 'patches/' + texture_path + '.json.gz'
    patch = bundle / patch_path
    patch.parent.mkdir(parents=True, exist_ok=True)
    patch.write_bytes(gzip.compress(json.dumps(dict(operations=[[0, len(texture)]])).encode(), mtime=0))
    manifest['files'].append(dict(path=texture_path, base='img:drugs.txd',
                                  base_sha256=digest(texture), sha256=digest(texture),
                                  size=len(texture), asset=patch_path))
    row = next(r for r in manifest['files'] if r['path'] == ide_path)
    ide = classic_package_ide((bundle / row['asset']).read_bytes())
    (bundle / row['asset']).write_bytes(ide)
    row.update(sha256=digest(ide), size=len(ide))
    manifest['files'].sort(key=lambda r: r['path'])
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print('GTA 3D: retail package1 model, private retail drugs texture; other pickups preserved')


if __name__ == '__main__':
    main()
