#!/usr/bin/env python3
"""Normalize legacy vehicle lighting without changing mesh, UVs or textures."""
import json
import struct
from pathlib import Path

from beta_bundle import digest
from import_beta_vehicles import chunks


def rw_version(build):
    return (((build >> 14) & 0x3ff00) + 0x30000) | ((build >> 16) & 0x3f) if build > 0xffff else build << 8


def normalize(data, whole_body=False):
    result = bytearray(data)
    stats = {'glass_materials': 0, 'reflection_materials': 0, 'prelit_vertices': 0,
             'material_modulation_geometries': 0}

    def visit(start, end):
        for kind, a, z in chunks(data, start, end):
            if kind == 7:
                parts = list(chunks(data, a, z))
                _, s, e = parts[0]
                if e - s < 28:
                    continue
                red, green, blue, alpha = data[s + 4:s + 8]
                specular = struct.unpack_from('<f', data, s + 20)[0]
                texture = ''
                for typ, x, y in parts:
                    if typ == 6:
                        names = [data[i:j].split(b'\0')[0].decode('ascii').lower()
                                 for typ2, i, j in chunks(data, x, y) if typ2 == 2]
                        texture = names[0] if names else ''
                glass = (0 < alpha <= 180 and texture in ('', 'allcolor') and
                         (max(red, green, blue) - min(red, green, blue) <= 8 or
                          (red, green, blue) == (60, 68, 76)))
                # Transparent white allcolor materials are windows, not paint.
                if glass and min(red, green, blue) > 90:
                    result[s + 4:s + 7] = bytes((60, 68, 76))
                    stats['glass_materials'] += 1
                # These early exports give every material the maximum env-map
                # coefficient. Interiors, glass and paint need distinct values.
                if glass or whole_body:
                    paint = (red, green, blue) in ((60, 255, 0), (255, 0, 175))
                    value = 0.2 if glass else 0.25 if paint else 0.0 if texture else 0.12
                    if specular > value + 0.00001:
                        struct.pack_into('<f', result, s + 20, value)
                        stats['reflection_materials'] += 1
            if kind == 15:
                _, s, e = next(chunks(data, a, z))
                flags, uv, native, triangles, vertices, morphs = struct.unpack_from('<HBBIII', data, s)
                # Material colour must still apply after removing env maps.
                # re3 otherwise only enables this flag as a side effect of a
                # reflective material, leaving matte panels unexpectedly white.
                if whole_body and not flags & 0x40:
                    struct.pack_into('<H', result, s, flags | 0x40)
                    stats['material_modulation_geometries'] += 1
                if whole_body and flags & 8 and flags & 32 and not native and vertices:
                    build = struct.unpack_from('<I', data, s - 4)[0]
                    p = s + 16 + (12 if rw_version(build) < 0x34000 else 0)
                    if p + vertices * 4 > e:
                        raise ValueError('Truncated vehicle vertex colors')
                    colours = [data[i:i + 3] for i in range(p, p + vertices * 4, 4)]
                    first = colours[0]
                    # Constant gray prelighting is added on top of dynamic
                    # illumination in librw. Keep vertex alpha and every mesh byte.
                    if first[0] == first[1] == first[2] and first[0] > 0 and all(c == first for c in colours):
                        for i in range(p, p + vertices * 4, 4):
                            result[i:i + 3] = b'\0\0\0'
                        stats['prelit_vertices'] += vertices
            if kind in (16, 26, 8, 7, 20, 6, 3, 15, 14):
                visit(a, z)

    size = struct.unpack_from('<I', data, 4)[0] + 12
    visit(0, size)
    return bytes(result), stats


def main():
    bundle = Path(__file__).resolve().parents[1] / 'beta-assets'
    manifest_path = bundle / 'manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    entries = {entry['path']: entry for entry in manifest['files']}
    report_path = bundle / 'vehicle-pack.json'
    report = json.loads(report_path.read_text(encoding='utf-8'))
    audit = []
    for row in report:
        if row['status'] != 'added':
            continue
        entry = entries['archive-members/beta/' + row['target']]
        path = bundle / entry['asset']
        source = path.read_bytes()
        data, stats = normalize(source, whole_body=True)
        if data != source:
            path.write_bytes(data)
            entry['sha256'] = digest(data)
            entry['size'] = len(data)
            row['packaged_sha256'] = digest(data)
            row['material_corrections'] = stats
            audit.append(dict(model=row['target'], before_sha256=digest(source),
                              after_sha256=digest(data), **stats))
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    report_path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    if audit:
        (bundle / 'vehicle-material-fixes.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
