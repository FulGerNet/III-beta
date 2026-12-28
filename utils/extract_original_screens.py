"""Extract unchanged GTA III loading/menu art as lossless editable PNGs."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from beta_bundle import game_file
from retarget_lcs_peds import chunks

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / 'gta3pcdata'
GAME = ROOT / 'artifacts/re3beta-win64-selettore'
OUT = ROOT.parent / 'Original_screens_for_editing'


def images(path):
    result = {}
    for kind, version, native in chunks(next(p for k, v, p in chunks(path.read_bytes()) if k == 22)):
        if kind != 21:
            continue
        raw = next(p for k, v, p in chunks(native) if k == 1)
        platform = struct.unpack_from('<I', raw)[0]
        name = raw[8:40].split(b'\0')[0].decode('ascii')
        raster, alpha, width, height, depth, levels, raster_type, compressed = struct.unpack_from('<IIHHBBBB', raw, 72)
        if platform != 8 or compressed:
            raise ValueError(f'Unsupported raster {path}:{name}')
        offset = 88
        if raster & 0x2000:
            # D3D8 palettes are RGBA, unlike its unpacked BGRA pixels.
            palette = np.frombuffer(raw, dtype=np.uint8, count=1024, offset=offset).reshape(256, 4)
            offset += 1024
            size = struct.unpack_from('<I', raw, offset)[0]
            assert size == width * height
            indices = np.frombuffer(raw, dtype=np.uint8, count=size, offset=offset + 4).reshape(height, width)
            pixels = palette[indices].copy()
        elif depth == 32:
            size = struct.unpack_from('<I', raw, offset)[0]
            assert size == width * height * 4
            pixels = np.frombuffer(raw, dtype=np.uint8, count=size, offset=offset + 4).reshape(height, width, 4)[:, :, [2, 1, 0, 3]].copy()
        else:
            raise ValueError(f'Unsupported pixel depth {path}:{name}: {depth}')
        if not alpha:
            pixels[:, :, 3] = 255
        result[name] = Image.fromarray(pixels)
    return result


def main():
    OUT.mkdir(exist_ok=True)
    records, replaced, previews = [], [], []

    def export(relative, category, names=None, descriptions=None):
        source = game_file(BASE, relative)
        overlay = game_file(GAME, relative)
        actual = overlay if overlay.exists() else source
        original_images = images(source)
        actual_images = images(actual) if actual != source else original_images
        for name, image in original_images.items():
            if names is not None and name.lower() not in names:
                continue
            same = name in actual_images and image.size == actual_images[name].size and image.tobytes() == actual_images[name].tobytes()
            if not same:
                replaced.append(dict(source=relative, texture=name, reason='Already replaced in the mod; excluded'))
                continue
            target = OUT / category / (name + '.png')
            target.parent.mkdir(exist_ok=True)
            image.save(target)
            # Check exported pixels, dimensions and alpha after PNG roundtrip.
            with Image.open(target) as saved:
                assert saved.size == image.size and saved.convert('RGBA').tobytes() == image.tobytes()
            record = dict(png=target.relative_to(OUT).as_posix(), original_txd=relative,
                          texture=name, width=image.width, height=image.height,
                          png_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                          unchanged_in_current_mod=True)
            if descriptions:
                record['usage'] = descriptions.get(name.lower(), '')
            records.append(record)
            previews.append((target.relative_to(OUT).as_posix(), image.copy()))
        # Retain exact source TXDs for eventual reintegration.
        original_target = OUT / 'Original_TXDs' / relative
        original_target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, original_target)

    txds = game_file(BASE, 'txd')
    files = sorted(txds.iterdir(), key=lambda p: (int(re.search(r'\d+', p.stem).group()) if re.search(r'\d+', p.stem) else 999, p.name))
    for path in files:
        name = path.stem.lower()
        if re.fullmatch(r'loadsc\d+', name):
            export('txd/' + path.name, '01_original_loading')
        elif re.fullmatch(r'splash[123]', name):
            export('txd/' + path.name, '02_island_transitions')
        elif name.startswith('mainsc'):
            export('txd/' + path.name, '03_menu_backgrounds')
        elif name == 'news':
            export('txd/' + path.name, '05_extra_screens')
    menu = {'connection24', 'findgame24', 'hostgame24', 'mainmenu24', 'playersetup24', 'singleplayer24', 'multiplayer24'}
    descriptions = {'mainmenu24': 'Main menu, pause, statistics',
                    'singleplayer24': 'New game, load, delete saves, quit',
                    'playersetup24': 'Options and legacy skin selection',
                    'findgame24': 'Keyboard/mouse controls, skin selection and multiplayer search',
                    'hostgame24': 'Host multiplayer game',
                    'connection24': 'Multiplayer connection', 'multiplayer24': 'Multiplayer menu'}
    export('models/menu.txd', '03_menu_backgrounds', menu, descriptions)
    panels = {'fe2_mainpanel_ul', 'fe2_mainpanel_ur', 'fe2_mainpanel_dl', 'fe2_mainpanel_dr', 'fe2_mainpanel_dr2'}
    export('models/frontend.txd', '04_menu_panels', panels)
    manifest = dict(images=records, excluded_already_replaced=replaced,
                    note='Native-resolution PNGs, without scaling or color changes.')
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    readme = """ORIGINAL IMAGES FOR EDITING

Edit PNGs in the numbered folders without changing filenames. Preserve original
size and transparency where possible. Extracted pixels keep their original
colors, orientation and proportions. Some square textures stretch to full screen.
Text and logos drawn separately by the game are not part of the backgrounds.
manifest.json maps each PNG to the source dictionary and texture.
Already modified loadsc4, 11, 14, 17, 18, 21 and 24 are excluded.
Previews are for navigation only. This export does not modify the game.
"""
    (OUT / 'README.txt').write_text(readme, encoding='utf-8')
    for category in sorted({p.split('/')[0] for p, _ in previews}):
        group = [(p, image) for p, image in previews if p.startswith(category + '/')]
        columns = 4 if len(group) > 5 else 3
        w, h = 240, 176
        sheet = Image.new('RGB', (columns * w, ((len(group) + columns - 1) // columns) * h), '#202020')
        draw = ImageDraw.Draw(sheet)
        for i, (name, image) in enumerate(group):
            thumb = ImageOps.contain(image.convert('RGB'), (w - 12, h - 28))
            x, y = (i % columns) * w, (i // columns) * h
            sheet.paste(thumb, (x + (w - thumb.width) // 2, y + 4))
            draw.text((x + 6, y + h - 20), Path(name).name, fill='white')
        sheet.save(OUT / ('ANTEPRIMA_' + category + '.jpg'), quality=92)
    print('EXTRACTED', len(records), 'PNGs;', len(replaced), 'already modified screens excluded')
    for category in sorted({r['png'].split('/')[0] for r in records}):
        print(category, sum(r['png'].startswith(category + '/') for r in records))
    print(OUT)


if __name__ == '__main__':
    main()
