"""Import GTA 3D Public Build 1 map, pedestrians and Alpha outfit only.

Run from the workspace parent. Retained sources allow rebuilding after the
incoming folder is emptied. Executables, plugins and mission scripts are not used.
"""
from pathlib import Path
import argparse
import gzip
import json
import re
import shutil
import struct
import numpy as np
from PIL import Image

from beta_bundle import original, digest, delta, restore, game_file
from prepare_beta_assets import read_gxt, write_gxt, write_models, replace_txd_textures
from prepare_buskers import children, normalize_busker_model

ROOT = Path(__file__).resolve().parents[1]
VERSION = 0x1803FFFF


def chunk(kind, payload, version=VERSION):
    return struct.pack('<III', kind, len(payload), version) + payload


def trim(data):
    return data[:struct.unpack_from('<I', data, 4)[0] + 12]


def repair_legacy_clump(data):
    """Early GTA 3D exporters undercount the clump, omitting trailing chunks.

    Read children from the full sector payload using the atomic count, then
    correct only the enclosing size. In particular retain the final extension:
    librw requires it and the donor's original executable ignored this size.
    """
    kind, length, version = struct.unpack_from('<III', data)
    if kind != 16 or version > 0x310:
        return trim(data)
    atomics = struct.unpack_from('<I', data, 24)[0]
    pos, seen = 12, 0
    while seen < atomics:
        k, size, _ = struct.unpack_from('<III', data, pos)
        assert k in (1, 14, 26, 20), (k, pos)
        seen += k == 20
        pos += 12 + size
        assert pos <= len(data)
    # The clump extension follows its last atomic outside the faulty length.
    k, size, _ = struct.unpack_from('<III', data, pos)
    assert k == 3 and pos + 12 + size <= len(data)
    pos += 12 + size
    return chunk(kind, data[12:pos], version)


def archive(stem):
    result = {}
    with stem.with_suffix('.img').open('rb') as stream:
        for offset, size, name in struct.iter_unpack('<II24s', stem.with_suffix('.dir').read_bytes()):
            if not size:
                continue
            stream.seek(offset * 2048)
            data = stream.read(size * 2048)
            # Some donor archives omit padding after their final member.
            assert len(data) >= 12 and struct.unpack_from('<I', data, 4)[0] + 12 <= len(data)
            name = name.split(b'\0')[0].decode().lower()
            result[name] = repair_legacy_clump(data) if name.endswith('.dff') else trim(data)
    return result


def textures(data):
    result = {}
    for kind, native in children(next(v for k, v in children(data) if k == 22)):
        if kind == 21:
            raw = next(v for k, v in children(native) if k == 1)
            result[raw[8:40].split(b'\0')[0].decode().lower()] = chunk(21, native)
    return result


def dictionary(entries):
    return chunk(22, chunk(1, struct.pack('<HH', len(entries), 0)) + b''.join(entries.values()) + chunk(3, b''))


def texture_names(data):
    names = set()

    def visit(blob):
        for kind, payload in children(blob):
            if kind == 6:
                name = next(v for k, v in children(payload) if k == 2).split(b'\0')[0].decode().lower()
                names.add(name)
            elif kind in (16, 26, 15, 8, 7):
                visit(payload)
    visit(data)
    return names


def decode(native):
    raw = next(v for k, v in children(next(v for k, v in children(native) if k == 21)) if k == 1)
    fmt, alpha, width, height, depth, mips, typ, compression = struct.unpack_from('<IIHHBBBB', raw, 72)
    assert compression == 0
    if depth == 8:
        palette_size = 128 if fmt & 0x4000 else 1024
        palette = list(struct.iter_unpack('4B', raw[88:88 + palette_size]))
        pixels = np.frombuffer(raw, np.uint8, width * height, 92 + palette_size)
        rgba = np.array([(r, g, b, a if alpha else 255) for b, g, r, a in palette], np.uint8)
        return Image.fromarray(rgba[pixels].reshape(height, width, 4))
    if depth == 32:
        return Image.frombytes('RGBA', (width, height), raw[92:92 + width * height * 4], 'raw', 'BGRA')
    raise ValueError(f'Unsupported texture format: {fmt:x}/{depth}')


def geometries(data):
    parts = list(children(next(v for k, v in children(data) if k == 16)))
    frames = list(children(next(v for k, v in parts if k == 14)))
    names = [next(v for k, v in children(ext) if k == 0x253F2FE).split(b'\0')[0].decode().lower() for _, ext in frames[1:]]
    geos = [v for k, v in children(next(v for k, v in parts if k == 26)) if k == 15]
    result = {}
    for kind, atomic in parts:
        if kind != 20:
            continue
        frame, index, _, _ = struct.unpack_from('<4I', next(v for k, v in children(atomic) if k == 1))
        geo = geos[index]
        raw = next(v for k, v in children(geo) if k == 1)
        flags, nt, nv, nm = struct.unpack_from('<4I', raw)
        nuv = (flags >> 16) & 255 or (2 if flags & 128 else 1 if flags & 4 else 0)
        packed_version = struct.unpack_from('<I', geo, 8)[0]
        version = (((packed_version >> 14) & 0x3FF00) + 0x30000 | ((packed_version >> 16) & 0x3F)) if packed_version & 0xFFFF0000 else packed_version << 8
        start = (28 if version < 0x34000 else 16) + (nv * 4 if flags & 8 else 0)
        uvs = np.frombuffer(raw, '<f4', nv * 2, start).reshape(-1, 2).copy() if nuv else np.zeros((nv, 2))
        start += nv * 8 * nuv
        rows = np.frombuffer(raw, '<u2', nt * 4, start).reshape(-1, 4)
        vertices = np.frombuffer(raw, '<f4', nv * 3, start + nt * 8 + 24).reshape(-1, 3).copy()
        materials = []
        for k, mat in children(next(v for k, v in children(geo) if k == 8)):
            if k != 7:
                continue
            color = next(v for k, v in children(mat) if k == 1)[4:8]
            texture = next((v for k, v in children(mat) if k == 6), None)
            name = next(v for k, v in children(texture) if k == 2).split(b'\0')[0].decode().lower() if texture else None
            materials.append((name, np.array(list(color), np.float64)))
        result[names[frame]] = (vertices, uvs, rows[:, [1, 0, 3]], rows[:, 2], materials)
    return result


def nearest_sample(points, geo, images):
    """Project onto donor triangles in the same bone's local coordinates."""
    vertices, uv, triangles, material_ids, materials = geo
    best = np.full(len(points), np.inf)
    colors = np.zeros((len(points), 4), np.uint8)
    for tri, material_id in zip(triangles, material_ids):
        a, b, c = vertices[tri]
        ab, ac = b - a, c - a
        normal = np.cross(ab, ac)
        norm2 = np.dot(normal, normal)
        if norm2 < 1e-14:
            continue
        projected = points - np.outer((points - a) @ normal / norm2, normal)
        d00, d01, d11 = ab @ ab, ab @ ac, ac @ ac
        denom = d00 * d11 - d01 * d01
        q = projected - a
        v = (d11 * (q @ ab) - d01 * (q @ ac)) / denom
        w = (d00 * (q @ ac) - d01 * (q @ ab)) / denom
        bary = np.column_stack((1 - v - w, v, w))
        candidates = [bary]
        # Outside the triangle, the closest point lies on one of its edges.
        for i, j in [(0, 1), (1, 2), (2, 0)]:
            edge = vertices[tri[j]] - vertices[tri[i]]
            t = np.clip((points - vertices[tri[i]]) @ edge / max(edge @ edge, 1e-14), 0, 1)
            weights = np.zeros_like(bary)
            weights[:, i], weights[:, j] = 1 - t, t
            candidates.append(weights)
        distance = np.full(len(points), np.inf)
        weights = np.zeros_like(bary)
        for ci, candidate in enumerate(candidates):
            pos = candidate @ vertices[tri]
            d = np.sum((pos - points) ** 2, axis=1)
            if ci == 0:
                d[np.min(candidate, axis=1) < -1e-7] = np.inf
            mask = d < distance
            distance[mask], weights[mask] = d[mask], candidate[mask]
        mask = distance < best
        if not mask.any():
            continue
        texture, tint = materials[material_id]
        sampled = np.tile(tint, (int(mask.sum()), 1))
        if texture:
            image = images[texture]
            coord = weights[mask] @ uv[tri]
            x = np.clip((np.mod(coord[:, 0], 1) * image.shape[1]).astype(int), 0, image.shape[1] - 1)
            y = np.clip((np.mod(coord[:, 1], 1) * image.shape[0]).astype(int), 0, image.shape[0] - 1)
            sampled = image[y, x] * (tint / 255)
        best[mask], colors[mask] = distance[mask], np.clip(sampled, 0, 255).astype(np.uint8)
    return colors


def alpha_outfit(alpha, donor, shared):
    """Bake donor clothing onto existing Alpha UVs; leave mesh/face/hands intact."""
    target = geometries(alpha['player.dff'])
    source = geometries(donor['player.dff'])
    images = {name: np.array(decode(data)) for name, data in shared.items()}
    old = textures(alpha['player.txd'])
    canvases = {name: np.array(decode(old[name]).resize((256, 256))) for name in ('blackjacket', 'blucombats')}
    counts = {name: 0 for name in canvases}
    for bone, geo in target.items():
        if bone in ('shead', 'slhand', 'srhand'):
            continue
        verts, uv, tris, mids, mats = geo
        for tri, mid in zip(tris, mids):
            texture = mats[mid][0]
            if texture not in canvases:
                continue
            coords = uv[tri] * 255
            lo, hi = np.maximum(np.floor(coords.min(0)).astype(int), 0), np.minimum(np.ceil(coords.max(0)).astype(int), 255)
            if np.any(hi < lo):
                continue
            xs, ys = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
            pix = np.column_stack((xs.ravel(), ys.ravel()))
            a, b, c = coords
            matrix = np.column_stack((b - a, c - a))
            if abs(np.linalg.det(matrix)) < 1e-8:
                continue
            vw = (pix - a) @ np.linalg.inv(matrix).T
            weights = np.column_stack((1 - vw.sum(1), vw))
            mask = np.min(weights, axis=1) >= -0.02
            if not mask.any():
                continue
            pix, weights = pix[mask], weights[mask]
            colors = nearest_sample(weights @ verts[tri], source[bone], images)
            canvases[texture][pix[:, 1], pix[:, 0]] = colors
            counts[texture] += len(pix)
    assert all(v > 1000 for v in counts.values()), counts
    # Hands share the pants atlas. Restore their UV islands after baking.
    original_atlas = np.array(decode(old['blucombats']).resize((256, 256)))
    for bone in ('slhand', 'srhand'):
        _, uvs, triangles, _, _ = target[bone]
        for tri in triangles:
            coords = uvs[tri] * 255
            lo, hi = np.maximum(np.floor(coords.min(0)).astype(int), 0), np.minimum(np.ceil(coords.max(0)).astype(int), 255)
            if np.any(hi < lo):
                continue
            xs, ys = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
            pix = np.column_stack((xs.ravel(), ys.ravel()))
            a, b, c = coords
            matrix = np.column_stack((b-a, c-a))
            if abs(np.linalg.det(matrix)) < 1e-8:
                continue
            vw = (pix-a) @ np.linalg.inv(matrix).T
            mask = (vw.min(1) >= -0.02) & (vw.sum(1) <= 1.02)
            pix = pix[mask]
            canvases['blucombats'][pix[:, 1], pix[:, 0]] = original_atlas[pix[:, 1], pix[:, 0]]
    # Native helper matches case-sensitive names; preserve dictionary entry names.
    replacements = {b'blackjacket': Image.fromarray(canvases['blackjacket']), b'blucombats': Image.fromarray(canvases['blucombats'])}
    data = replace_txd_textures(alpha['player.txd'], replacements)
    new = textures(data)
    for name in ('face-test', 'pupil2', 'player128_8bit'):
        assert old[name] == new[name]
    return data, counts


def import_pack(incoming):
    retained = ROOT / 'beta-assets/sources/GTA3D-selected'
    if incoming:
        retained.mkdir(parents=True, exist_ok=True)
        for item in ('data/maps', 'data/paths', 'data/waterpro.dat', 'data/gta3.dat', 'data/default.ide', 'data/map.zon', 'data/gta3.zon', 'models/peds.txd', 'models/generic.txd', 'models/Coll/generic.col'):
            source = game_file(incoming, item)
            if not source.exists():
                continue
            dest = retained / item
            dest.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                shutil.copytree(source, dest, dirs_exist_ok=True)
            else:
                shutil.copyfile(source, dest)
        for path in (incoming / 'models/cdimages').iterdir():
            if path.stem.lower() == 'vehicles':
                continue
            dest = retained / 'models/cdimages' / path.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest)
        shutil.copyfile(incoming.parent / 'ReadMe.txt', retained / 'ReadMe.txt')
    assert retained.exists(), 'GTA3D sources missing'
    base = ROOT.parent / 'gta3pcdata'
    bundle = ROOT / 'beta-assets'
    output = ROOT / 'artifacts/re3beta-win64-selettore'
    manifest = json.loads((bundle / 'manifest.json').read_text())

    def read(row):
        payload = b''.join((bundle / a).read_bytes() for a in row.get('assets', [row.get('asset')]))
        return restore(original(base, row['base']), json.loads(gzip.decompress(payload))['operations']) if 'base' in row else payload

    def store(path, data, reference=None):
        row = dict(path=path, sha256=digest(data), size=len(data))
        if reference:
            before = original(base, reference)
            row.update(base=reference, base_sha256=digest(before), asset='patches/' + path + '.json.gz')
            payload = gzip.compress(json.dumps(dict(operations=delta(before, data))).encode(), mtime=0)
        else:
            row['asset'], payload = 'files/' + path, data
        dest = bundle / row['asset']
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(payload)
        manifest['files'][:] = [r for r in manifest['files'] if r['path'].lower() != path.lower()]
        manifest['files'].append(row)
        dest = output / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)

    pools = {p.stem.lower(): archive(p.with_suffix('')) for p in (retained / 'models/cdimages').glob('*.dir')}
    common = textures((retained / 'models/peds.txd').read_bytes())
    common.update(textures((retained / 'models/generic.txd').read_bytes()))
    peds = pools['peds']
    # Existing retail IDs and behavior stay intact; only DFF/TXD pairs change.
    definitions = original(base, 'data/default.ide').decode('latin1').replace('\r\n', '\n').split('\npeds\n', 1)[1].split('\nend', 1)[0]
    names = [line.split(',')[1].strip().lower() for line in definitions.splitlines() if re.match(r'^\s*\d+\s*,', line) and 1 <= int(line.split(',')[0]) <= 82 and not line.split(',')[1].strip().lower().startswith('special')]
    ped_assets, installed, missing = {}, [], []
    for name in names:
        model = peds.get(name + '.dff')
        if not model:
            missing.append(name)
            continue
        available = dict(common)
        if name + '.txd' in peds:
            available.update(textures(peds[name + '.txd']))
        needed = texture_names(model)
        assert not needed - available.keys(), (name, needed - available.keys())
        ped_assets[name + '.dff'] = normalize_busker_model(model)
        ped_assets[name + '.txd'] = dictionary({key: available[key] for key in sorted(needed)})
        installed.append(name)
    # Every replacement uses its own dictionary, including former shared/generic peds.
    ped_ide = original(base, 'data/default.ide')
    for name in installed:
        pattern = rb'(?m)^(\s*\d+\s*,\s*' + name.encode() + rb'\s*,)\s*[^,]+'
        ped_ide, count = re.subn(pattern, lambda m: m[1] + b' ' + name.encode(), ped_ide, flags=re.I)
        assert count == 1
    # Compose with existing feature template so Darkel/buskers keep their switches.
    template_row = next(r for r in manifest['files'] if r['path'] == 'features/templates/data/default.ide.bin')
    template = read(template_row)
    pos, chunks = 4, [b'BFT1']
    def replace_ped_dicts(data):
        for name in installed:
            pattern = rb'(?m)^(\s*\d+\s*,\s*' + name.encode() + rb'\s*,)\s*[^,]+'
            data = re.sub(pattern, lambda m: m[1] + b' ' + name.encode(), data, flags=re.I)
        return data
    # Add nested choices by expanding each existing chunk into line-level spans.
    # Existing choices remain at their original feature; dictionary edits have ID 37.
    while pos < len(template):
        f, n, m = struct.unpack_from('<III', template, pos)
        pos += 12
        on, off = template[pos:pos+n], template[pos+n:pos+n+m]
        pos += n + m
        if f == 37:
            chunks.append(struct.pack('<III', f, n, m) + on + off)
        elif on == off:
            changed = replace_ped_dicts(on)
            if changed != on:
                chunks.append(struct.pack('<III', 37, len(changed), len(on)) + changed + on)
            else:
                chunks.append(struct.pack('<III', f, n, m) + on + off)
        else:
            # Existing changed rows concern added beta NPCs/vehicles, not retail peds.
            assert replace_ped_dicts(on) == on and replace_ped_dicts(off) == off
            chunks.append(struct.pack('<III', f, n, m) + on + off)
    store('features/templates/data/default.ide.bin', b''.join(chunks), 'data/default.ide')
    default_row = next(r for r in manifest['files'] if r['path'].lower() == 'data/default.ide')
    store('data/default.ide', replace_ped_dicts(read(default_row)), 'data/default.ide')
    write_models(output, 'gta3dpeds', ped_assets)
    for suffix in ('img', 'dir'):
        store('models/re3beta/gta3dpeds.' + suffix, (output / ('models/re3beta/gta3dpeds.' + suffix)).read_bytes())

    # The donor map is Portland-only. Consolidate its many CDIMAGEs into one.
    dat = (retained / 'data/gta3.dat').read_text(encoding='latin1')
    map_assets = {}
    for stem, members in pools.items():
        if stem not in ('peds', 'heads', 'txd'):
            map_assets.update(members)
    map_assets.update(pools['txd'])
    map_assets = {name: data for name, data in map_assets.items() if name.endswith(('.dff', '.txd'))}
    # Radar is part of Map, never Peds. Its archive already contains TXDs.
    map_assets.update(pools.get('radar', {}))
    # Donor models sometimes refer to a texture moved to another dictionary.
    # Resolve exact names locally, preserving the rest of each dictionary.
    available_textures = dict(common)
    for members in pools.values():
        for name, data in members.items():
            if name.endswith('.txd'):
                available_textures.update(textures(data))
    map_generic = textures((retained / 'models/generic.txd').read_bytes())
    map_generic.update({k: v for k, v in textures(original(base, 'models/generic.txd')).items() if k not in map_generic})
    unresolved = []
    for line in dat.splitlines():
        if not line.strip().upper().startswith('IDE DATA\\MAPS\\'):
            continue
        path = game_file(retained, line.split()[-1].replace('\\', '/'))
        section = None
        for row in path.read_text(encoding='latin1').splitlines():
            row = row.partition('#')[0].strip()
            if row in ('objs', 'tobj', 'path', '2dfx', 'end'):
                section = row
            elif section in ('objs', 'tobj') and re.match(r'^\d+\s*,', row):
                parts = [s.strip().lower() for s in row.split(',')]
                try:
                    needed = texture_names(map_assets[parts[1] + '.dff'])
                except ValueError:
                    # Legacy 3.0 chunks are read directly by librw, not this parser.
                    continue
                name = parts[2] + '.txd'
                entries = map_generic if parts[2] == 'generic' else textures(map_assets[name])
                missing_textures = needed - entries.keys() - map_generic.keys()
                if missing_textures:
                    candidates = dict(available_textures)
                    try:
                        candidates.update(textures(original(base, 'img:' + name)))
                    except ValueError:
                        pass
                    for key in missing_textures:
                        if key in candidates:
                            entries[key] = candidates[key]
                        else:
                            unresolved.append((parts[1], key))
                    if parts[2] != 'generic':
                        map_assets[name] = dictionary(entries)
    lines = ['# GTA 3D Public Build 1 map, independent of GTA 3D Peds.', 'CDIMAGE MODELS\\RE3BETA\\GTA3DMAP.IMG']
    for line in dat.splitlines():
        text = line.strip()
        if not text or text.startswith('#'):
            continue
        command = text.split()[0].upper()
        if command in ('CDIMAGE', 'MODELFILE', 'HIERFILE', 'TEXDICTION', 'SPLASH'):
            continue
        if command == 'IDE' and text.upper().endswith('DATA\\DEFAULT.IDE'):
            continue
        if command == 'COLFILE' and 'MODELS\\COLL\\' in text.upper() and not text.upper().endswith('GENERIC.COL'):
            continue
        relative = text.split()[-1].replace('\\', '/')
        source = game_file(retained, relative)
        if not source.exists():
            source = game_file(base, relative)
        assert source.is_file(), text
        destination = 'data/gta3dmap/' + relative.removeprefix('DATA/').removeprefix('data/').lower()
        data = source.read_bytes()
        if destination == 'data/gta3dmap/maps/generic/dynamic.ide':
            from restore_classic_gta3d_packages import classic_package_ide
            data = classic_package_ide(data)
        store(destination, data)
        lines.append(text[:text.rfind(text.split()[-1])] + destination.replace('/', '\\'))
    # Shared map textures are scoped to this DAT and cannot affect Peds-only mode.
    lines.insert(1, 'TEXDICTION MODELS\\RE3BETA\\GTA3DMAPGEN.TXD')
    store('models/re3beta/gta3dmapgen.txd', dictionary(map_generic))
    store('data/gta3dmap.dat', ('\n'.join(lines) + '\n').encode('latin1'))
    # Shorelines and train routes accompany the donor geography.
    for path in [retained / 'data/waterpro.dat', *sorted((retained / 'data/paths').glob('*.dat'))]:
        if path.is_file():
            store(path.relative_to(retained).as_posix(), path.read_bytes())
    # Store map members separately to keep repository blobs small.
    from restore_classic_gta3d_packages import classic_package_assets
    classic_package_assets(map_assets, base)
    map_members = []
    for name, data in sorted(map_assets.items()):
        path = 'archive-members/gta3dmap/' + name
        store(path, data, 'img:drugs.txd' if name == 'classicpkg.txd' else None)
        map_members.append(dict(name=name, path=path))
    manifest['archives'][:] = [a for a in manifest['archives'] if a['path'] != 'models/re3beta/gta3dmap']
    manifest['archives'].append(dict(path='models/re3beta/gta3dmap', members=map_members))
    write_models(output, 'gta3dmap', map_assets)

    alpha = archive(bundle / 'files/models/re3beta/alpha')
    pristine = retained / 'alpha-original.txd'
    if not pristine.exists():
        pristine.write_bytes(alpha['player.txd'])
    alpha['player.txd'] = pristine.read_bytes()
    alpha_data, counts = alpha_outfit(alpha, peds, common)
    alpha['player.txd'] = alpha_data
    write_models(output, 'alpha', alpha)
    for suffix in ('img', 'dir'):
        store('models/re3beta/alpha.' + suffix, (output / ('models/re3beta/alpha.' + suffix)).read_bytes())
    # Keep the historical Alpha preparation path in sync with the new texture.
    (ROOT / 'beta-assets/sources/alphaclaude/PLAYER.TXD').write_bytes(alpha_data)
    labels = {
        'RBX36': 'GTA 3D Map', 'RBX37': 'GTA 3D Peds',
        'RB_3DC0': 'GTA 3D Public Build 1 - Mr. Jago and team',
        'RB_3DC1': 'The Hero/aap - code, map design, tools and hosting',
        'RB_3DC2': 'Kalvin - character/HUD textures; SpooferJahk - textures',
        'RB_3DC3': 'Sergiu, Son Of Big Boss, Fire_Head, HM128',
        'RB_3DC4': 'Jinx, Derrick Keno, Dwaine013, guard3, Gamerjman19',
        'RB_3DC5': '//XP//, R4gN0r0K - full credits in GTA3D ReadMe',
    }
    for row in list(manifest['files']):
        if not row['path'].lower().endswith('.gxt'):
            continue
        target = output / row['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(read(row))
        entries = read_gxt(target)
        for key, value in labels.items():
            entries[key.encode().ljust(8, b'\0')] = (value + '\0').encode('utf-16le')
        write_gxt(target.parent.parent, target.name, entries)
        store(row['path'], target.read_bytes(), row.get('base'))
    store('credits/GTA3D-ReadMe.txt', (retained / 'ReadMe.txt').read_bytes())
    report = dict(pedestrians=installed, missing_pedestrians=missing, map_members=len(map_members), unresolved_donor_map_textures=unresolved, alpha_baked_pixels=counts, alpha_model_sha256=digest(alpha['player.dff']))
    store('credits/GTA3D-integration.json', (json.dumps(report, indent=2) + '\n').encode())
    (bundle / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('incoming', nargs='?', type=Path)
    import_pack(parser.parse_args().incoming)
