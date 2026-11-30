"""Prepare original busker resources and reconstruct rigid NPC performance poses.

The normal GTA III NPC DFFs stay unchanged. UV correspondences with the supplied
SA tableau reconstruct scale-1 local joint rotations for the native ped system;
these are adapted poses, not recovered original animation clips. NumPy is used
for rigid Kabsch fits. The old tableau IMG/IDE/COL remains byte-compatible for
older packages, but the native NPC runtime needs only the pose data, original
NPC DFF/TXD resources and music. No SA map or barrier replacement is imported.
"""
from pathlib import Path
from struct import pack, unpack_from, iter_unpack
from math import sqrt
from shutil import copyfile

VERSION = 0x1803FFFF
FIRST_MODEL = 5496


def chunk(kind, data):
    return pack("<III", kind, len(data), VERSION) + data


def children(data):
    offset = 0
    while offset < len(data):
        kind, size, version = unpack_from("<III", data, offset)
        end = offset + 12 + size
        if end > len(data):
            raise ValueError("Risorsa buskers troncata")
        yield kind, data[offset + 12:end]
        offset = end


def _rw_matrix(values):
    """RenderWare right/up/at/pos vectors -> column-vector homogeneous matrix."""
    import numpy as np
    matrix = np.eye(4)
    matrix[:3, :3] = np.asarray(values[:9]).reshape(3, 3).T
    matrix[:3, 3] = values[9:12]
    return matrix


def _read_npc(path):
    import numpy as np
    parts = list(children(next(data for kind, data in children(path.read_bytes()) if kind == 16)))
    frame_parts = list(children(next(data for kind, data in parts if kind == 14)))
    raw = next(data for kind, data in frame_parts if kind == 1)
    count = unpack_from("<I", raw)[0]
    frames = []
    for index in range(count):
        values = unpack_from("<12fii", raw, 4 + index * 56)
        name = next(data for kind, data in children(frame_parts[index + 1][1]) if kind == 0x253F2FE)
        local = _rw_matrix(values)
        parent = values[12]
        world = frames[parent]["world"] @ local if parent >= 0 else local
        frames.append(dict(name=name.split(b"\0")[0].decode("ascii"), parent=parent,
                           local=local, world=world))
    geometries = []
    for kind, data in children(next(data for kind, data in parts if kind == 26)):
        if kind != 15:
            continue
        raw = next(payload for kind, payload in children(data) if kind == 1)
        flags, triangles, vertices, morphs = unpack_from("<4I", raw)
        # Supplied GTA III DFFs use RW 3.3 and its 12-byte surface properties.
        start = 28 + (vertices * 4 if flags & 8 else 0)
        uv = np.asarray(list(iter_unpack("<2f", raw[start:start + vertices * 8])))
        start += vertices * 8
        tris = [(b, a, c) for a, b, material, c in iter_unpack("<4H", raw[start:start + triangles * 8])]
        start += triangles * 8
        if morphs != 1 or unpack_from("<2I", raw, start + 16) != (1, 1):
            raise ValueError("Formato NPC busker inatteso")
        verts = np.asarray(list(iter_unpack("<3f", raw[start + 24:start + 24 + vertices * 12])))
        geometries.append(dict(vertices=verts, uv=uv, triangles=tris))
    for kind, data in parts:
        if kind != 20:
            continue
        frame, geometry, flags, unused = unpack_from("<4I", next(data for kind, data in children(data) if kind == 1))
        frames[frame]["geometry"] = geometries[geometry]
    if count != 17:
        raise ValueError("La posa busker richiede i 17 frame originali")
    return frames


def _uv_key(uv, triangle):
    return tuple(sorted(tuple(round(float(value), 4) for value in uv[index]) for index in triangle))


def _fit_rigid(source, target):
    import numpy as np
    a, b = source.mean(axis=0), target.mean(axis=0)
    u, singular, vt = np.linalg.svd((source - a).T @ (target - b))
    rotation = vt.T @ u.T
    if np.linalg.det(rotation) < 0:
        vt[-1] *= -1
        rotation = vt.T @ u.T
    return rotation, b - rotation @ a


def _fit_frame(geometry, target_vertices, target_uv, target_triangles, prior):
    """UV candidates + deterministic RANSAC; symmetric limbs use a spatial prior.

    No scale is fitted. This reconstructs a usable performance pose, not a
    recovered original animation. Local bone lengths are preserved afterwards.
    """
    import numpy as np
    from collections import defaultdict
    by_uv = defaultdict(list)
    for triangle in target_triangles:
        by_uv[_uv_key(target_uv, triangle)].append(triangle)
    pairs = set()
    for triangle in geometry["triangles"]:
        for match in by_uv.get(_uv_key(geometry["uv"], triangle), []):
            mapping = {tuple(round(float(value), 4) for value in target_uv[index]): index for index in match}
            if len(mapping) != 3:
                continue
            pairs.update((index, mapping[tuple(round(float(value), 4) for value in geometry["uv"][index])])
                         for index in triangle)
    if len(pairs) < 3:
        return None
    pairs = sorted(pairs)
    ids = np.asarray([a for a, b in pairs])
    source = geometry["vertices"][ids]
    target = target_vertices[[b for a, b in pairs]]
    rng = np.random.default_rng(0xB05)
    centroid = geometry["vertices"].mean(axis=0)
    expected = prior[:3, :3] @ centroid + prior[:3, 3]
    best = None
    selections = [np.arange(len(pairs))]
    selections += [rng.choice(len(pairs), 3, replace=False) for unused in range(320)]
    for selection in selections:
        if np.linalg.matrix_rank(source[selection] - source[selection].mean(axis=0), tol=1e-7) < 2:
            continue
        rotation, position = _fit_rigid(source[selection], target[selection])
        errors = np.linalg.norm(source @ rotation.T + position - target, axis=1)
        # A mirrored UV appears twice. At most one target may vote per source vertex.
        inliers = {}
        for index in np.argsort(errors):
            if errors[index] <= 0.055:
                inliers.setdefault(int(ids[index]), int(index))
        if len(inliers) < 3:
            continue
        chosen = np.asarray(list(inliers.values()))
        rms = float(np.sqrt(np.mean(errors[chosen] ** 2)))
        # The horizontal prior resolves UV-identical left/right body pieces.
        horizontal = abs(float((rotation @ centroid + position - expected)[0]))
        score = (len(inliers), -rms - 0.04 * horizontal)
        if best is None or score > best[0]:
            best = (score, chosen)
    if best is None:
        return None
    chosen = best[1]
    rotation, position = _fit_rigid(source[chosen], target[chosen])
    errors = np.linalg.norm(source[chosen] @ rotation.T + position - target[chosen], axis=1)
    matrix = np.eye(4)
    matrix[:3, :3], matrix[:3, 3] = rotation, position
    return matrix, dict(matches=len(chosen), candidates=len(pairs), rms=float(np.sqrt(np.mean(errors ** 2))))


def prepare_busker_poses(packs, output, vertices, uvs, triangles, owners):
    """Write engine-readable rigid poses while retaining the original NPC DFFs.

    File matrices are LOCAL, in RenderWare right/up/at/pos order, metres,
    scale 1. Root is identity. A normal CPed origin must be placed at the
    supplied pedOriginZ above the ground before these poses are played.
    """
    import json
    import numpy as np
    target_vertices = np.asarray(vertices)
    target_uv = np.asarray([unpack_from("<2f", value) for value in uvs])
    lines = ["RE3BUSKER_POSES 1"]
    report = {"format": 1, "source": "UV/Kabsch adaptation of supplied SA poses; no original clips", "performers": []}
    for performer in range(1, 5):
        frames = _read_npc(packs / "musicians npcs" / f"busker{performer}(pc).dff")
        target_triangles = [(a, b, c) for a, b, material, c in triangles if owners[material] == performer]
        used = sorted({index for triangle in target_triangles for index in triangle})
        target_bounds = target_vertices[used]
        origin = np.asarray(((target_bounds[:, 0].min() + target_bounds[:, 0].max()) * 0.5,
                             (target_bounds[:, 1].min() + target_bounds[:, 1].max()) * 0.5,
                             target_bounds[:, 2].min()))
        original_vertices = []
        for frame in frames:
            if "geometry" in frame:
                original_vertices.extend((np.c_[frame["geometry"]["vertices"], np.ones(len(frame["geometry"]["vertices"]))]
                                          @ frame["world"].T)[:, :3])
        ped_origin_z = -float(np.asarray(original_vertices)[:, 2].min())
        # Initial performer-space placement; the torso's unambiguous UV fit refines it.
        placement = np.eye(4)
        placement[:3, 3] = origin + (0, 0, ped_origin_z)
        fitted = {}
        quality = {}
        order = [6, 2] + [index for index in range(1, 17) if index not in (2, 6)]
        for index in order:
            frame = frames[index]
            if "geometry" not in frame:
                continue
            result = _fit_frame(frame["geometry"], target_vertices, target_uv, target_triangles,
                                placement @ frame["world"])
            if result is None:
                continue
            fitted[index], quality[index] = result
            if index == 6:
                placement = fitted[index] @ np.linalg.inv(frame["world"])
        # No geometry is attached to Swaist: derive it from its Smid child.
        if 2 in fitted:
            fitted[1] = fitted[2] @ np.linalg.inv(frames[2]["local"])
        elif 6 in fitted:
            fitted[1] = fitted[6] @ np.linalg.inv(frames[6]["world"]) @ frames[1]["world"]
        rotations = {0: np.eye(3)}
        pose_world = [np.eye(4)]
        pose_local = [np.eye(4)]
        for index in range(1, 17):
            frame = frames[index]
            parent = frame["parent"]
            desired = fitted.get(index)
            parent_rotation = rotations[parent]
            rotation = desired[:3, :3] if desired is not None else parent_rotation @ frame["local"][:3, :3]
            local = frame["local"].copy()
            local[:3, :3] = parent_rotation.T @ rotation
            if index == 1 and desired is not None:
                local[:3, 3] = desired[:3, 3] - origin - (0, 0, ped_origin_z)
            world = pose_world[parent] @ local
            rotations[index] = world[:3, :3]
            pose_local.append(local)
            pose_world.append(world)
        posed_vertices = []
        for index, frame in enumerate(frames):
            if "geometry" in frame:
                posed_vertices.extend((np.c_[frame["geometry"]["vertices"], np.ones(len(frame["geometry"]["vertices"]))]
                                       @ pose_world[index].T)[:, :3])
        # Keep the lowest part on the ground, regardless of sitting/standing pose.
        correction = -ped_origin_z - float(np.asarray(posed_vertices)[:, 2].min())
        pose_local[1][2, 3] += correction
        lines.append(f"PERFORMER {performer} 17 {ped_origin_z:.9f}")
        frame_report = []
        for index, frame in enumerate(frames):
            matrix = pose_local[index]
            values = list(matrix[:3, :3].T.reshape(-1)) + list(matrix[:3, 3])
            lines.append(f"FRAME {index} {frame['parent']} {frame['name']} " + " ".join(f"{float(value):.9f}" for value in values))
            frame_report.append(dict(index=index, name=frame["name"], parent=frame["parent"],
                                     fitted=index in fitted, **quality.get(index, {})))
        report["performers"].append(dict(id=performer, pedOriginZ=ped_origin_z,
                                         groundCorrection=correction, frames=frame_report))
    data = output / "data"
    data.mkdir(parents=True, exist_ok=True)
    (data / "re3buskers_pose.dat").write_text("\n".join(lines) + "\n", encoding="ascii")
    (data / "re3buskers_pose_quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="ascii")


def prepare_buskers(packs, output):
    source = packs / "GTA III BUSKERS MOD"
    folder = source / "Buskers (Modloader or gta3.img)"
    clump = list(children((folder / "imy_track_barrier.dff").read_bytes()))
    if len(clump) != 1 or clump[0][0] != 16:
        raise ValueError("Clump buskers non valido")
    parts = list(children(clump[0][1]))
    geometries = next(data for kind, data in parts if kind == 26)
    geometry = next(data for kind, data in children(geometries) if kind == 15)
    geo_parts = list(children(geometry))
    raw = next(data for kind, data in geo_parts if kind == 1)
    flags, ntri, nvert, morphs = unpack_from("<4I", raw)
    if flags != 0x1002E or morphs != 1:
        raise ValueError("Formato geometria buskers non supportato")
    colors = [raw[16 + i * 4:20 + i * 4] for i in range(nvert)]
    uv_start = 16 + nvert * 4
    uvs = [raw[uv_start + i * 8:uv_start + (i + 1) * 8] for i in range(nvert)]
    tri_start = uv_start + nvert * 8
    triangles = list(iter_unpack("<4H", raw[tri_start:tri_start + ntri * 8]))
    # The SA exporter left triangle material fields at zero; its authoritative
    # material assignments are in the RenderWare bin-mesh extension.
    extension = next(data for kind, data in geo_parts if kind == 3)
    binmesh = next(data for kind, data in children(extension) if kind == 0x50E)
    mesh_flags, mesh_count, index_count = unpack_from("<3I", binmesh)
    if mesh_flags != 0 or index_count != ntri * 3:
        raise ValueError("Bin-mesh buskers non supportata")
    triangles = []
    offset = 12
    for mesh in range(mesh_count):
        count, material = unpack_from("<2I", binmesh, offset)
        offset += 8
        if count % 3:
            raise ValueError("Indici buskers non triangolari")
        indices = unpack_from(f"<{count}I", binmesh, offset)
        offset += count * 4
        triangles.extend((indices[i + 1], indices[i], material, indices[i + 2])
                         for i in range(0, count, 3))
    morph_start = tri_start + ntri * 8
    if unpack_from("<2I", raw, morph_start + 16) != (1, 0):
        raise ValueError("Morph target buskers non supportato")
    vertices = list(iter_unpack("<3f", raw[morph_start + 24:]))
    if len(vertices) != nvert:
        raise ValueError("Vertici buskers incompleti")
    mat_list = next(data for kind, data in geo_parts if kind == 8)
    materials = [data for kind, data in children(mat_list) if kind == 7]
    owners = []
    for material in materials:
        texture = next(data for kind, data in children(material) if kind == 6)
        name = next(data for kind, data in children(texture) if kind == 2)
        name = name.split(b"\0")[0].decode("ascii").lower()
        if name not in {f"busker{i}" for i in range(1, 5)}:
            raise ValueError(f"Materiale buskers inatteso: {name}")
        owners.append(int(name[-1]))

    prepare_busker_poses(packs, output, vertices, uvs, triangles, owners)

    target = output / "models/re3beta"
    target.mkdir(parents=True, exist_ok=True)
    directory = bytearray()
    collisions = bytearray()
    ide = ["objs"]
    with (target / "buskers.img").open("wb") as archive:
        # The SA pack recompressed the original GTA III textures to DXT1.
        # Keep its poses/instruments, but restore the native NPC textures.
        native_textures = []
        for number in range(1, 5):
            txd = (packs / "musicians npcs" / f"BUSKER{number}.TXD").read_bytes()
            root = list(children(txd))
            if len(root) != 1 or root[0][0] != 22:
                raise ValueError(f"TXD busker{number} non valido")
            entries = [data for kind, data in children(root[0][1]) if kind == 21]
            if len(entries) != 1:
                raise ValueError(f"Numero texture busker{number} inatteso")
            # Retain the native texture's original RenderWare chunk version.
            native_textures.append(pack("<III", 21, len(entries[0]), 0x0C02FFFF) + entries[0])
        dictionary = chunk(22, chunk(1, pack("<HH", 4, 0)) + b"".join(native_textures) + chunk(3, b""))
        assets = {"re3buskers.txd": dictionary}
        for performer in range(1, 5):
            name = f"re3busker{performer}"
            selected = [tri for tri in triangles if owners[tri[2]] == performer]
            used = sorted({v for a, b, m, c in selected for v in (a, b, c)})
            remap = {old: new for new, old in enumerate(used)}
            mat_ids = sorted({tri[2] for tri in selected})
            mat_remap = {old: new for new, old in enumerate(mat_ids)}
            lo = [min(vertices[i][k] for i in used) for k in range(3)]
            hi = [max(vertices[i][k] for i in used) for k in range(3)]
            origin = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])
            verts = [tuple(vertices[i][k] - origin[k] for k in range(3)) for i in used]
            lo = [min(v[k] for v in verts) for k in range(3)]
            hi = [max(v[k] for v in verts) for k in range(3)]
            centre = [(lo[k] + hi[k]) / 2 for k in range(3)]
            radius = max(sqrt(sum((v[k] - centre[k]) ** 2 for k in range(3))) for v in verts) + 0.05
            tris = [(remap[a], remap[b], mat_remap[m], remap[c]) for a, b, m, c in selected]
            payload = pack("<4I", flags, len(tris), len(verts), 1)
            payload += b"".join(colors[i] for i in used) + b"".join(uvs[i] for i in used)
            payload += b"".join(pack("<4H", *t) for t in tris)
            payload += pack("<4f2I", *centre, radius, 1, 0)
            payload += b"".join(pack("<3f", *v) for v in verts)
            mat_payload = chunk(1, pack("<I", len(mat_ids)) + pack("<i", -1) * len(mat_ids))
            mat_payload += b"".join(chunk(7, materials[i]) for i in mat_ids)
            meshes = []
            for m in range(len(mat_ids)):
                indices = [v for a, b, material, c in tris if material == m for v in (b, a, c)]
                meshes.append(pack("<II", len(indices), m) + pack(f"<{len(indices)}I", *indices))
            binmesh = pack("<III", 0, len(meshes), len(tris) * 3) + b"".join(meshes)
            geometry = chunk(15, chunk(1, payload) + chunk(8, mat_payload)
                             + chunk(3, chunk(0x50E, binmesh)))
            matrix = pack("<12fii", 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, -1, 0)
            frames = chunk(14, chunk(1, pack("<I", 1) + matrix)
                           + chunk(3, chunk(0x253F2FE, name.encode())))
            atomic = chunk(20, chunk(1, pack("<4I", 0, 0, 5, 0)) + chunk(3, b""))
            assets[name + ".dff"] = chunk(16, chunk(1, pack("<3I", 1, 0, 0)) + frames
                                          + chunk(26, chunk(1, pack("<I", 1)) + geometry)
                                          + atomic + chunk(3, b""))
            # Independent collision, with a small body sphere and exact bounds.
            col = name.encode().ljust(24, b"\0") + pack("<10fI", radius, *centre, *lo, *hi, 1)
            col += pack("<4f4B", 0.28, 0, 0, min(0.65, hi[2] * 0.5), 4, 0, 0, 0)
            col += pack("<4I", 0, 0, 0, 0)
            collisions += b"COLL" + pack("<I", len(col)) + col
            ide.append(f"{FIRST_MODEL + performer - 1}, {name}, re3buskers, 1, 120, 0")
        for name, data in sorted(assets.items()):
            padded = data + bytes(-len(data) % 2048)
            directory.extend(pack("<II24s", archive.tell() // 2048, len(padded) // 2048, name.encode()))
            archive.write(padded)
    (target / "buskers.dir").write_bytes(directory)
    (target / "buskers.col").write_bytes(collisions)
    (output / "data").mkdir(parents=True, exist_ok=True)
    (output / "data/re3buskers.ide").write_text("\n".join(ide + ["end", ""]), encoding="ascii")
    audio = output / "audio/re3beta"
    audio.mkdir(parents=True, exist_ok=True)
    copyfile(source / "Buskers song/buskers.mp3", audio / "buskers.mp3")
