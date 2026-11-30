#!/usr/bin/env python3
"""Prepare the optional School Bus from the local Beta Cars in Action mod."""

import argparse
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory


SECTOR_SIZE = 2048
DIR_ENTRY = Struct("<II24s")
COL_HEADER = Struct("<4sI")
COL_NAME_SIZE = 24
ARCHIVE_NAMES = {b"school.txd": b"re3school.txd", b"school.dff": b"bus.dff"}


def read_school_assets(models):
    directory = (models / "gta3.dir").read_bytes()
    if len(directory) % DIR_ENTRY.size:
        raise ValueError("Dimensione non valida per gta3.dir")

    assets = {}
    with (models / "gta3.img").open("rb") as archive:
        archive_size = archive.seek(0, 2)
        for sector, count, raw_name in DIR_ENTRY.iter_unpack(directory):
            name = raw_name.split(b"\0", 1)[0].lower()
            if name not in ARCHIVE_NAMES:
                continue
            if name in assets or count == 0 or (sector + count) * SECTOR_SIZE > archive_size:
                raise ValueError(f"Voce non valida in gta3.dir: {name.decode()}")
            archive.seek(sector * SECTOR_SIZE)
            assets[name] = archive.read(count * SECTOR_SIZE)
            if len(assets[name]) != count * SECTOR_SIZE:
                raise ValueError(f"Dati incompleti per {name.decode()}")

    if assets.keys() != ARCHIVE_NAMES.keys():
        raise ValueError("gta3.img deve contenere school.dff e school.txd")
    return assets


def read_school_collision(path):
    data = path.read_bytes()
    offset = 0
    collision = None
    while offset < len(data):
        if len(data) - offset < COL_HEADER.size:
            raise ValueError("Intestazione troncata in vehicles.col")
        magic, size = COL_HEADER.unpack_from(data, offset)
        start = offset + COL_HEADER.size
        end = start + size
        if magic != b"COLL" or size < COL_NAME_SIZE or end > len(data):
            raise ValueError("Record non valido in vehicles.col")
        name = data[start:start + COL_NAME_SIZE].split(b"\0", 1)[0].lower()
        if name == b"school":
            if collision is not None:
                raise ValueError("Collisione school duplicata in vehicles.col")
            collision = (
                data[offset:start]
                + b"bus".ljust(COL_NAME_SIZE, b"\0")
                + data[start + COL_NAME_SIZE:end]
            )
        offset = end

    if collision is None:
        raise ValueError("Collisione school assente in vehicles.col")
    return collision


def prepare(pack, output):
    target = output / "models" / "re3beta"
    if target.exists():
        raise FileExistsError(target)
    models = pack / "models"
    assets = read_school_assets(models)
    collision = read_school_collision(models / "Coll" / "vehicles.col")

    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as staging:
        ready = Path(staging) / "re3beta"
        ready.mkdir()
        with (ready / "school.img").open("wb") as archive:
            directory = bytearray()
            for source, name in ARCHIVE_NAMES.items():
                asset = assets[source]
                directory.extend(DIR_ENTRY.pack(
                    archive.tell() // SECTOR_SIZE, len(asset) // SECTOR_SIZE, name
                ))
                archive.write(asset)
        (ready / "school.dir").write_bytes(directory)
        (ready / "school.col").write_bytes(collision)
        ready.rename(target)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path, help="Cartella GTA3 Beta Cars and missions")
    parser.add_argument("output", type=Path, help="Cartella di re3beta o destinazione di staging")
    args = parser.parse_args()
    try:
        print(prepare(args.pack, args.output).resolve())
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
