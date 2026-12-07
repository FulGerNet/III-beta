#!/usr/bin/env python3
"""Assemble the main re3beta build's overlay from the supplied local mods."""

import argparse
import json
from io import BytesIO
from pathlib import Path
import re
from shutil import copyfile, copytree
from struct import Struct
import struct
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps

from prepare_school_bus import COL_HEADER, COL_NAME_SIZE, DIR_ENTRY, SECTOR_SIZE
from prepare_buskers import normalize_busker_model, prepare_buskers


RW_HEADER = Struct("<III")
GXT_HEADER = Struct("<4sI")
GXT_KEY = Struct("<I8s")
MISSION_MODELS = (
    "police", "enforcer", "hachura", "school", "luton", "beamer", "panto",
    "buggys", "dyablo", "novy", "xmags",
)
INFERNUS = (
    "INFERNUS 1600.0 2.0 4.4 1.1 0.0 0.0 -0.3 70 1.2 0.86 0.42 "
    "5 240.0 25.0 R P 11.0 0.52 0 30.0 2.2 0.1 0.30 0.9 95000 "
    "0.25 -0.14 0.5 8181 0 1"
)
RE3BETA_TEXT = {
    "RBX38": "Red 3D arrows",
    "RBX39": "Beta Maria and Luigi",
    "RB_MLC": "rebeldavid2010 - Beta Maria and Luigi; BetaCarsInActionWIP",
    "RB_BCIA": "adv_enture1995 - BetaCarsInActionWIP",
    "RB_SAVE": "All saved games",
    "FED_SHU": "Show HUD",
    "FEM_MP": "Multiplayer",
    "RB_MPO": "Beta maps - single player exploration",
    "RB_MP1": "Red Light",
    "RB_MP2": "Chinatown",
    "RB_MP3": "The Tower",
    "RB_MP4": "The Sewer",
    "RB_MP5": "Industrial Park",
    "RB_C21": "Multiplayer Maps v2.3 - Zmey20009",
    "RB_C22": "Original multiplayer maps - Rockstar Games",
    "RB_OPT": "Beta III Options",
    "RB_GFX": "Graphic style",
    "RB_MOD": "Modern (RE3)",
    "RB_CLS": "Classic (PS2)",
    "RB_RMS": "Remaster (Custom)",
    "RB_LCS": "LCS Peds addon",
    "RB_TRFE": "Traffic enhanced",
    "RB_PEDX": "Pedestrians enhanced",
    "RB_LCSC": "LCS Peds addon - ForeverL",
    "RB_AIRC": "Destroyable Airtrain - Silent",
    "RB_AIRV": "Airtrain beta reference - Vadim M.",
    "RB_LOGO": "On screen logo",
    "R3_OPT": "re3 Options",
    "R3_GFX": "Rendering options",
    "RB_ON": "Beta III",
    "RB_RST": "Restart Beta III to apply On / Off.",
    "RB_TRA": "Traffic density",
    "RB_SKIN": "Player skin",
    "RB_INFO": "Info and credits",
    "RB_DEF": "Claude Final",
    "RB_ALP": "Claude Alpha",
    "RB_BET": "Claude Beta (Default)",
    "RB_SEL": "Selected",
    "RB_NA": "Unavailable",
    "RB_APL": "If a game is already running, restart Beta III to apply.",
    "RB_ERR": "Could not save re3betamod.ini.",
    "RB_C00": "GTA 3 - Beta Cars in Action - Maru89",
    "RB_C01": "School Bus - X2X123",
    "RB_C02": "Panto and Luton - qwerty213",
    "RB_C03": "Beamer and Hachura - Surya386",
    "RB_C04": "Beta Police and Enforcer - GTA Beta Version Mod Team",
    "RB_C05": "PS2 Mod (HUD and icons) - Daser",
    "RB_C06": "Beta Bobcat - Nikey Laykov",
    "RB_C07": "Beta Taxi - v5 voltage, SanAndreasFan1992, Nikey Laykov",
    "RB_C08": "Beta Cheetah - Author unverified",
    "RB_C09": "Beta Infernus - Author unverified",
    "RB_C10": "Face of Liberty sculpture - B_Smiles",
    "RB_C11": "Street Musicians from Beta Version - Rockstar Games, Voider Dev",
    "RB_C12": "Beta Timecycle - Rockstar Games, Filipcreate",
    "RB_C13": "Beta Intro - Jordan15",
    "RB_C14": "Promotion Loading Screens - Author unverified",
    "RB_C15": "Claude Alpha - Author unverified",
    "RB_C16": "Cleo Cheat Menu - Birds",
    "RB_C17": "GTA III BUSKERS MOD for SA (poses and music) - Author unverified",
    "RB_C18": "GTA 3 Audio Restoration - VillageIdiot",
    "RB_C19": "GTA 3 Beta Radios (Lite) - Pedro Alvarez / Pedro1601",
    "RB_C20": "Beta vehicle textures - Derrick Keno",
    "RB_V00": "Vehicles.dff Files - beta vehicle pack",
    "RB_V01": "darthvader20011 - texture editing",
    "RB_V02": "Jeansowaty - texture editing, model provider",
    "RB_V03": "Aztecas_5 - modelling",
    "RB_V04": "CasualSergiu - texturing",
    "RB_V05": "ToyGT_one - for video",
    "RB_V06": "GeneralSteve93 - Hum Vee handling edit",
    "RB_V07": "TheN00ster - texturing",
    "RB_V08": "Son Of Big Boss - modelling",
    "RB_FP": "First person settings",
    "RB_FPON": "First person",
    "RB_FOV": "Field of view",
    "RB_FPB": "Head bob",
    "RB_FPC0": "The First Person View for III - GeniusZ",
    "RB_FPC1": "kenking - GTA III research; Shagg_E - animations",
    "RB_FPC2": "ilufir - logo; DK and others - Plugin SDK",
    "RB_PASC": "III Passengers - Fire_Head",
    "RB_THX": "Special thanks to",
    "RB_T01": "Everyone who believes in this project and helps make it real.",
    "RB_T02": "re3beta was created with help from ChatGPT.",
}

# Keep feature names in the same stable registry as the native menu.
for _name, _key, _label in re.findall(r'X\((\w+), "(RBX\d+)", "([^"]+)"\)', (Path(__file__).resolve().parents[1] / "src/skel/win/BetaFeatures.h").read_text()):
    RE3BETA_TEXT[_key] = _label
RE3BETA_TEXT.update(RB_EXP="Beta experience", RB_EXT="Extra addons", RB_PASS="Passengers addon", RB_RST="Restart Beta III to apply package changes.")

# GXT vehicle display keys: retain model IDs, handling and script references.
BETA_VEHICLE_NAMES = {
    "MANANA": "Ariant", "SECURI": "Armored Truck", "BARRCKS": "Army Truck",
    "MOONBM": "Aster", "SENTINL": "Beamer", "RCBANDT": "Bug",
    "BFINJC": "Buggy", "POLICAR": "Cop Car", "DIABLCR": "Diablo Car",
    "INFERNS": "Dyablo", "ESPERAN": "Esparanto", "FIRETRK": "Fire Truck",
    "REEFER": "Fishing Boat", "TRASHM": "Garbage Truck", "IDAHO": "Hachura",
    "PATRIOT": "Hum Vee", "WHOOPEE": "Ice Creamer", "MULE": "Luton",
    "PEREN": "Maurice", "AMBULAN": "Midicar", "RHINO": "PHUQ-2",
    "PREDATR": "Police Boat", "CHEETAH": "Rocket", "BANSHEE": "Rumbler",
    "LINERUN": "Semi Cab", "KURUMA": "Sentinal", "STINGER": "Shark",
    "BLISTA": "Space", "SPEEDER": "Speed boat", "TRAIN": "Subway Train",
    "ENFORCR": "SWAT Van", "BOBCAT": "U-Jerk Truck",
}


def read_models(models):
    wanted = {f"{name}.{ext}" for name in MISSION_MODELS for ext in ("dff", "txd")}
    assets = {}
    with (models / "gta3.img").open("rb") as archive:
        for sector, count, raw_name in DIR_ENTRY.iter_unpack((models / "gta3.dir").read_bytes()):
            name = raw_name.rstrip(b"\0").decode("ascii").lower()
            if name in wanted:
                archive.seek(sector * SECTOR_SIZE)
                assets[name] = archive.read(count * SECTOR_SIZE)
    if missing := wanted - assets.keys():
        raise ValueError(f"Modelli mancanti nel pacchetto Darkel: {sorted(missing)}")
    return assets


def write_models(output, stem, models):
    directory = bytearray()
    with (output / f"models/re3beta/{stem}.img").open("wb") as archive:
        for name, data in sorted(models.items()):
            kind, size, _ = RW_HEADER.unpack_from(data)
            if kind != (16 if name.endswith(".dff") else 22) or size + RW_HEADER.size > len(data):
                raise ValueError(f"Risorsa RenderWare non valida: {name}")
            padded = data + bytes(-len(data) % SECTOR_SIZE)
            directory.extend(DIR_ENTRY.pack(
                archive.tell() // SECTOR_SIZE, len(padded) // SECTOR_SIZE, name.encode("ascii")
            ))
            archive.write(padded)
    write(output, f"models/re3beta/{stem}.dir", directory)


def collision_records(path):
    data = path.read_bytes()
    records = {}
    offset = 0
    while offset < len(data):
        magic, size = COL_HEADER.unpack_from(data, offset)
        start = offset + COL_HEADER.size
        end = start + size
        name = data[start:start + COL_NAME_SIZE].split(b"\0")[0].lower()
        if magic != b"COLL" or size < COL_NAME_SIZE or end > len(data) or name in records:
            raise ValueError(f"Collisione non valida in {path}: {name!r}")
        records[name] = data[offset:end]
        offset = end
    return records


def patch_rows(path, replacements):
    changed = set()
    lines = path.read_text(encoding="latin-1").splitlines()
    for i, line in enumerate(lines):
        parts = re.split(r"[,\s]+", line.strip(), maxsplit=1)
        if parts[0] in replacements:
            lines[i] = replacements[parts[0]]
            changed.add(parts[0])
    if changed != replacements.keys():
        raise ValueError(f"Righe mancanti in {path}: {replacements.keys() - changed}")
    return ("\n".join(lines) + "\n").encode("latin-1")


def patch_peds(output, base, darkel):
    ide = (darkel / "data/default.ide").read_text(encoding="latin-1")
    original = (base / "data/default.ide").read_text(encoding="latin-1")
    buskers = []
    for number in range(1, 5):
        entry = re.search(rf"^#\d+, busker{number},[^\n]+", original, re.MULTILINE)
        if entry is None:
            raise ValueError(f"Definizione busker{number} mancante nel default.ide originale")
        buskers.append(f"{84 + number}," + entry.group().split(",", 1)[1])
    prefix, peds = ide.split("\npeds\n", 1)
    rows, suffix = peds.split("\nend", 1)
    write(output, "data/default.ide", f"{prefix}\npeds\n{rows}\n" + "\n".join(buskers) + "\nend" + suffix)

    # Keep every original entry and its weighting. Darkel's extra NPCs are
    # appended, never substituted; buskers have their own ambient script.
    original_groups = {}
    for line in (base / "data/pedgrp.dat").read_text(encoding="latin-1").splitlines():
        row, _, comment = line.partition("#")
        if row.strip():
            original_groups[comment.strip()] = re.findall(r"[^,\s]+", row)
    lines = (darkel / "data/pedgrp.dat").read_text(encoding="latin-1").splitlines()
    for i, line in enumerate(lines):
        row, _, comment = line.partition("#")
        if row.strip():
            names = original_groups[comment.strip()].copy()
            for name in re.findall(r"[^,\s]+", row):
                if name not in names:
                    names.append(name)
            if not 8 <= len(names) <= 16:
                raise ValueError(f"Gruppo pedoni non valido: {comment}")
            lines[i] = ", ".join(names) + " # " + comment.strip()
    write(output, "data/pedgrp.dat", "\n".join(lines) + "\n")


def read_gxt(path):
    with path.open("rb") as file:
        tag, size = GXT_HEADER.unpack(file.read(GXT_HEADER.size))
        keys = file.read(size)
        data_tag, data_size = GXT_HEADER.unpack(file.read(GXT_HEADER.size))
        pool = file.read(data_size)
    if tag != b"TKEY" or data_tag != b"TDAT" or len(pool) != data_size:
        raise ValueError(f"GXT non valido: {path}")
    strings = {}
    for offset, key in GXT_KEY.iter_unpack(keys):
        end = offset
        while pool[end:end + 2] != b"\0\0":
            end += 2
            if end >= len(pool):
                raise ValueError(f"Testo GXT troncato: {path}")
        strings[key] = pool[offset:end + 2]
    return strings


def write_gxt(output, name, strings):
    keys = BytesIO()
    pool = BytesIO()
    for key, value in sorted(strings.items()):
        keys.write(GXT_KEY.pack(pool.tell(), key))
        pool.write(value)
    data = (GXT_HEADER.pack(b"TKEY", keys.tell()) + keys.getvalue()
            + GXT_HEADER.pack(b"TDAT", pool.tell()) + pool.getvalue())
    if len(data) > 0x80000:
        raise ValueError(f"GXT troppo grande per il loader: {name}")
    write(output, f"TEXT/{name}", data)


def write(output, name, data):
    path = output / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        data = data.encode("latin-1")
    path.write_bytes(data)


def replace_txd_textures(data, images):
    """Replace named D3D8 textures while retaining the rest of the dictionary."""
    def chunk(kind, payload, version):
        return RW_HEADER.pack(kind, len(payload), version) + payload

    kind, size, version = RW_HEADER.unpack_from(data)
    if kind != 22 or size != len(data) - RW_HEADER.size:
        raise ValueError("Dizionario TXD non valido")
    parts = []
    changed = set()
    offset = RW_HEADER.size
    while offset < len(data):
        kind, size, child_version = RW_HEADER.unpack_from(data, offset)
        end = offset + RW_HEADER.size + size
        part = data[offset:end]
        if kind == 21:
            name = data[offset + 32:offset + 64].split(b"\0")[0].lower()
            if name in images:
                image = images[name]
                pixels = image.tobytes("raw", "BGRA")
                names = data[offset + 32:offset + 96]
                header = (struct.pack("<II", 8, 0x1102) + names
                          + struct.pack("<IIHHBBBBI", 0x500, 1, image.width,
                                        image.height, 32, 1, 4, 0, len(pixels)))
                part = chunk(21, chunk(1, header + pixels, child_version)
                             + chunk(3, b"", child_version), child_version)
                changed.add(name)
        parts.append(part)
        offset = end
    if missing := images.keys() - changed:
        raise ValueError(f"Texture mancanti nel TXD: {sorted(missing)}")
    return chunk(22, b"".join(parts), version)


def prepare_logos(base, output):
    """Replace both standalone GTA menu logos, retaining all other textures."""
    logo_path = Path(__file__).resolve().parents[1] / "gta3betalogo_real.png"
    with Image.open(logo_path) as source:
        logo = source.convert("RGBA")
    logo = logo.crop(logo.getbbox())
    canvas = Image.new("RGBA", (2048, 1024))
    fitted = ImageOps.contain(logo, canvas.size, Image.Resampling.LANCZOS)
    canvas.paste(fitted, ((canvas.width - fitted.width) // 2,
                        (canvas.height - fitted.height) // 2))
    data = (base / "models/menu.txd").read_bytes()
    write(output, "models/menu.txd",
          replace_txd_textures(data, {b"gta3logo256": canvas, b"gtalogo128": canvas}))


def prepare_on_screen_logo(output):
    """Package the supplied RGBA PNG as a dedicated HUD overlay texture."""
    logo_path = Path(__file__).resolve().parents[1] / "betaIII.png"
    with Image.open(logo_path) as source:
        logo = source.convert("RGBA")
    # Pad the texture to power-of-two dimensions without rescaling the artwork.
    image = Image.new("RGBA", (256, 64))
    image.paste(logo, ((image.width - logo.width) // 2, (image.height - logo.height) // 2))
    pixels = image.tobytes("raw", "BGRA")
    version = 0x0C02FFFF
    def chunk(kind, payload):
        return RW_HEADER.pack(kind, len(payload), version) + payload
    native = (struct.pack("<II", 8, 0x1102) + b"gta3betalogo".ljust(32, b"\0") + bytes(32)
              + struct.pack("<IIHHBBBBI", 0x500, 1, image.width, image.height, 32, 1, 4, 0, len(pixels))
              + pixels)
    dictionary = chunk(22, chunk(1, struct.pack("<HH", 1, 0)) + chunk(21, chunk(1, native) + chunk(3, b"")) + chunk(3, b""))
    write(output, "models/re3beta/logo.txd", dictionary)
    # The overlay switch also works when the separate Beta content switch is Off.
    write(output, "classic/models/re3beta/logo.txd", dictionary)


def prepare_cop_texture(packs, base):
    """Retain the original TXD and texture identity; replace only copnu."""
    image = Image.open(packs / "beta policeman texture/Beta-GTAIII-Characters-COP2Texture.webp").convert("RGBA")
    return replace_native_texture(base, "cop.txd", b"copnu", image)


def replace_native_texture(base, archive_name, texture_name, image):
    """Replace one native raster, preserving every other texture and its identity."""
    directory = (base / "models/gta3.dir").read_bytes()
    sector, count, _ = next(row for row in DIR_ENTRY.iter_unpack(directory)
                            if row[2].rstrip(b"\0").lower() == archive_name.encode("ascii"))
    with (base / "models/gta3.img").open("rb") as archive:
        archive.seek(sector * SECTOR_SIZE)
        data = archive.read(count * SECTOR_SIZE)
    def chunk(kind, payload, version):
        return RW_HEADER.pack(kind, len(payload), version) + payload
    _, size, version = RW_HEADER.unpack_from(data)
    parts, changed, offset = [], False, 12
    while offset < size + 12:
        kind, length, child_version = RW_HEADER.unpack_from(data, offset)
        end = offset + 12 + length
        part = data[offset:end]
        if kind == 21 and data[offset + 32:offset + 64].split(b"\0")[0].lower() == texture_name:
            # D3D8 native raster, full mip chain, original texture/mask names.
            levels, mip = [], image
            while True:
                pixels = mip.tobytes("raw", "BGRA")
                levels.append(struct.pack("<I", len(pixels)) + pixels)
                if mip.size == (1, 1): break
                mip = mip.resize((max(1, mip.width // 2), max(1, mip.height // 2)), Image.Resampling.LANCZOS)
            header = (struct.pack("<II", 8, 0x1106) + data[offset + 32:offset + 96]
                      + struct.pack("<IIHHBBBB", 0x8500, 1, image.width, image.height, 32, len(levels), 4, 0))
            part = chunk(21, chunk(1, header + b"".join(levels), child_version)
                         + chunk(3, b"", child_version), child_version)
            changed = True
        parts.append(part)
        offset = end
    if not changed: raise ValueError(f"Texture {texture_name!r} assente in {archive_name}")
    return chunk(22, b"".join(parts), version)


CUT_AUDIO_FILES = ("a3_ss.wav", "c1_tex.wav", "class.wav", "police.wav")
CUT_AUDIO_TEXT_KEYS = (b"CAT2_D\0\0",)


def prepare_cut_audio(packs, output):
    """Keep the supplied PCM streams intact; merge only the restored subtitle.

    The mod's american.gxt predates our menus and Darkel text. It is not a
    replacement text database, and its English line must not overwrite other
    languages. Its only dialogue edit is Catalina's CAT2_D line.
    """
    source = packs / "cut audio to restore/GTA3"
    audio = output / "audio"
    audio.mkdir(parents=True, exist_ok=True)
    for name in CUT_AUDIO_FILES:
        path = source / "Audio" / name
        with path.open("rb") as stream:
            header = stream.read(36)
        if (len(header) != 36 or header[:4] != b"RIFF" or header[8:16] != b"WAVEfmt "
                or struct.unpack_from("<HH", header, 20) != (1, 2)
                or struct.unpack_from("<H", header, 34)[0] != 16):
            raise ValueError(f"Audio restoration: WAV PCM stereo 16-bit non valido: {path}")
        copyfile(path, audio / name)
    text = read_gxt(source / "TEXT/american.gxt")
    return {key: text[key] for key in CUT_AUDIO_TEXT_KEYS}


def prepare_beta_radios(output):
    """Retain the integrated radio assets after the maintainer sources are removed."""
    from beta_bundle import digest
    bundle = Path(__file__).resolve().parents[1] / "beta-assets"
    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        if entry["path"] in ("audio/head.wav", "audio/lips.wav"):
            data = b"".join((bundle / asset).read_bytes() for asset in entry.get("assets", [entry.get("asset")]))
            if digest(data) != entry["sha256"] or len(data) != entry["size"]:
                raise ValueError(f"Invalid bundled beta radio: {entry['path']}")
            write(output, entry["path"], data)


def prepare(packs, base, output):
    # Reuse the integrated HUD and native FirstPersonIII assets from the bundle.
    bundled = Path(__file__).resolve().parents[1] / "beta-assets/files"
    for relative in ("anim/fps.ifp", "fp_weapons.dat", "models/re3beta/HUD.TXD"):
        write(output, relative, (bundled / relative).read_bytes())
    cut_audio_text = prepare_cut_audio(packs, output)
    prepare_beta_radios(output)
    prepare_logos(base, output)
    prepare_on_screen_logo(output)
    prepare_buskers(packs, output)
    darkel = packs / "GTA3 Beta Cars and missions"

    for movie in (packs / "beta intro/movies").glob("*.mpg"):
        write(output, f"movies/{movie.name}", movie.read_bytes())
    for screen in (packs / "beta loading screens/Promotion Loading Screens GTA 3").glob("*.TXD"):
        write(output, f"txd/{screen.name}", screen.read_bytes())
    write(output, "data/TIMECYC.DAT", (packs / "timecycle beta/TIMECYC.DAT").read_bytes())

    models = read_models(darkel / "models")
    files = {
        "bobcat.dff": "beta bobcat car/bobcat.dff",
        "cheetah.dff": "beta cetaah car/cheetah.DFF",
        "cheetah.txd": "beta cetaah car/Cheetah.TXD",
        "infernus.dff": "beta infernus car/infernus.dff",
        "infernus.txd": "beta infernus car/INFERNUS.TXD",
        "taxi.dff": "beta police car and beta taxi/Beta Taxi/taxi.DFF",
        "taxi.txd": "beta police car and beta taxi/Beta Taxi/taxi.txd",
        "kb_scrap_6.dff": "face of liberty statue sculpture/kb_scrap_6.dff",
        "avery.txd": "face of liberty statue sculpture/avery.txd",
    }
    for number in range(1, 5):
        files[f"busker{number}.dff"] = f"musicians npcs/busker{number}(pc).dff"
        files[f"busker{number}.txd"] = f"musicians npcs/BUSKER{number}.TXD"
    models.update({name: (packs / path).read_bytes() for name, path in files.items()})
    for number in range(1, 5):
        name = f"busker{number}.dff"
        models[name] = normalize_busker_model(models[name])
    # Keep the authored Blender performances when regenerating maintainer packs.
    performances = packs / "busker-animation-blends" / "exported"
    if performances.is_dir():
        for number in range(1, 5):
            name = f"busker{number}.dff"
            models[name] = (performances / name).read_bytes()
        (output / "data/re3buskers_anim.dat").write_bytes((performances / "re3buskers_anim.dat").read_bytes())
    bug = packs / "beta maggiolino/BUG"
    models["bug.dff"] = (bug / "Modloader/Vehicle models/idaho.dff").read_bytes()
    models["bug.txd"] = (bug / "Modloader/Vehicle models/idaho.txd").read_bytes()
    models["cop.txd"] = prepare_cop_texture(packs, base)
    for source, texture, dictionaries in (
        ("betatonyface.png", b"tony128", ("tony.txd", "tonyh.txd")),
        ("betaeightballface.jpg", b"eight128", ("eight.txd", "eight2.txd", "eighth.txd")),
    ):
        # Both supplied images use the original face UV layout. Keep a native
        # power-of-two raster and generate all mip levels for distant rendering.
        image = Image.open(packs / "betaeightandtony" / source).convert("RGBA")
        image = image.resize((128, 128), Image.Resampling.LANCZOS)
        for name in dictionaries:
            models[name] = replace_native_texture(base, name, texture, image)
    # Keep the DFF-only additions available when maintainers regenerate assets.
    bundle = Path(__file__).resolve().parents[1] / "beta-assets"
    vehicle_report = bundle / "vehicle-pack.json"
    if vehicle_report.exists():
        import gzip
        from beta_bundle import original, restore, digest
        entries = {entry["path"]: entry for entry in json.loads(
            (bundle / "manifest.json").read_text(encoding="utf-8"))["files"]}
        for entry in json.loads(vehicle_report.read_text(encoding="utf-8")):
            if entry["status"] == "added":
                name = entry["target"]
                if name in models:
                    raise ValueError(f"Vehicle pack would replace an existing model: {name}")
                models[name] = (bundle / "files/archive-members/beta" / name).read_bytes()
                # Restore dictionaries extended with exact-name textures from
                # existing mod assets; retain the user's original base textures.
                txd = str(Path(name).with_suffix(".txd"))
                texture = entries.get("archive-members/beta/" + txd)
                if texture:
                    source = original(base, texture["base"])
                    if digest(source) != texture["base_sha256"]:
                        raise ValueError(f"Unexpected original vehicle dictionary: {txd}")
                    patch = json.loads(gzip.decompress((bundle / texture["asset"]).read_bytes()))
                    data = restore(source, patch["operations"])
                    if digest(data) != texture["sha256"]:
                        raise ValueError(f"Invalid vehicle texture patch: {txd}")
                    models[txd] = data
    write_models(output, "beta", models)
    alpha = packs / "alphaclaude"
    write_models(output, "alpha", {
        "player.dff": (alpha / "player.DFF").read_bytes(),
        "player.txd": (alpha / "PLAYER.TXD").read_bytes(),
    })

    claude_beta = packs / "claudebetatofix/fixed"
    write_models(output, "claudebeta", {
        "player.dff": (claude_beta / "player.dff").read_bytes(),
        "player.txd": (claude_beta / "player.txd").read_bytes(),
        "playerp.dff": (claude_beta / "player.dff").read_bytes(),
        "playerp.txd": (claude_beta / "player.txd").read_bytes(),
    })

    vehicles = collision_records(darkel / "models/Coll/vehicles.col")
    vehicles.pop(b"policeoriginal")
    vehicles.pop(b"enforceroriginal")
    vehicles.update(collision_records(packs / "beta infernus car/infernus.col"))
    bug_col = bytearray(collision_records(bug / "COL - EDIT/idaho.col")[b"idaho"])
    bug_col[8:30] = b"bug".ljust(22, b"\0")
    vehicles[b"bug"] = bytes(bug_col)
    write(output, "models/Coll/vehicles.col", b"".join(vehicles.values()))

    city_collision = "data/maps/comnbtm/comNbtm.col"
    city = collision_records(base / city_collision)
    city.update(collision_records(packs / "face of liberty statue sculpture/kb_scrap_6.col"))
    write(output, city_collision, b"".join(city.values()))

    patch_peds(output, base, darkel)
    ide = (output / "data/default.ide").read_text(encoding="latin-1")
    if re.search(r"^155\s*,", ide, re.MULTILINE): raise ValueError("Slot Bug 155 occupato")
    ide = ide.replace("\ncars\n", "\ncars\n155, bug, bug, car, BUG, BUG, poorfamily, 10, 7, 0, 163, 0.64\n")
    write(output, "data/default.ide", ide)
    handling = patch_rows(darkel / "data/handling.cfg", {"INFERNUS": INFERNUS}).decode("latin-1")
    bug_handling = (bug / "bug handling.txt").read_text().strip().replace("IDAHO", "BUG", 1)
    write(output, "data/handling.cfg", handling.replace(";the end", bug_handling + "\n;the end"))
    colours = {
        "cheetah": "cheetah, 1,0, 49,0, 67,0, 53,0, 3,0, 6,0, 71,0, 74,0",
        "infernus": "infernus, 3,3, 6,6, 57,57, 1,1, 60,60, 74,74, 70,70, 26,26",
        "taxi": "taxi, 6,75, 6,73, 6,76, 6,6",
    }
    carcols = patch_rows(darkel / "data/carcols.dat", colours).decode("latin-1")
    bug_colours = next(line for line in (bug / "Data/carcols.dat").read_text().splitlines() if line.startswith("idaho,"))
    carcols = carcols.replace("\ncar\n", "\ncar\n" + bug_colours.replace("idaho,", "bug,", 1) + "\n")
    write(output, "data/carcols.dat", carcols)
    write(output, "data/main.scm", (darkel / "data/main.scm").read_bytes())
    write(output, "data/RE3BETA-DARKEL", "Beta Cars in Action\n")

    mod_text = read_gxt(darkel / "TEXT/american.gxt")
    original_text = read_gxt(base / "TEXT/american.gxt")
    new_text = {key: value for key, value in mod_text.items() if key not in original_text}
    new_text[b"BUG\0\0\0\0\0"] = "Bug\0".encode("utf-16-le")
    changed_text = {key: value for key, value in mod_text.items() if original_text.get(key) != value}
    changed_text[b"BUG\0\0\0\0\0"] = "Bug\0".encode("utf-16-le")
    bundled_text = Path(__file__).resolve().parents[1] / "gamefiles/TEXT"
    for path in bundled_text.glob("*.gxt"):
        strings = read_gxt(path)
        menu_text = {key.encode("ascii").ljust(8, b"\0"): value.encode("utf-16-le") + b"\0\0"
                     for key, value in RE3BETA_TEXT.items()}
        classic = dict(strings)
        classic.update(menu_text)
        write_gxt(output / "classic", path.name, classic)
        strings.update(changed_text if path.stem in ("american", "english") else new_text)
        if path.stem in ("american", "english"):
            strings.update(cut_audio_text)
        strings.update({
            key.encode("ascii").ljust(8, b"\0"): value.encode("utf-16-le") + b"\0\0"
            for key, value in RE3BETA_TEXT.items()
        })
        strings.update({key.encode("ascii").ljust(8, b"\0"): (value + "\0").encode("utf-16-le")
                        for key, value in BETA_VEHICLE_NAMES.items()})
        write_gxt(output, path.name, strings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packs", type=Path)
    parser.add_argument("base", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        with TemporaryDirectory() as temp:
            staging = Path(temp)
            prepare(args.packs, args.base, staging)
            copytree(staging, args.output, dirs_exist_ok=True)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
