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
OUT = ROOT.parent / 'Schermate_originali_da_modificare'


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
                replaced.append(dict(source=relative, texture=name, reason='Gia sostituita nella mod; esclusa'))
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
        original_target = OUT / 'TXD_originali' / relative
        original_target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, original_target)

    txds = game_file(BASE, 'txd')
    files = sorted(txds.iterdir(), key=lambda p: (int(re.search(r'\d+', p.stem).group()) if re.search(r'\d+', p.stem) else 999, p.name))
    for path in files:
        name = path.stem.lower()
        if re.fullmatch(r'loadsc\d+', name):
            export('txd/' + path.name, '01_caricamento_originali')
        elif re.fullmatch(r'splash[123]', name):
            export('txd/' + path.name, '02_passaggio_isole')
        elif name.startswith('mainsc'):
            export('txd/' + path.name, '03_background_menu')
        elif name == 'news':
            export('txd/' + path.name, '05_schermate_extra')
    menu = {'connection24', 'findgame24', 'hostgame24', 'mainmenu24', 'playersetup24', 'singleplayer24', 'multiplayer24'}
    descriptions = {'mainmenu24': 'Menu principale, pausa, statistiche',
                    'singleplayer24': 'Nuova partita, caricamento, eliminazione salvataggi, uscita',
                    'playersetup24': 'Opzioni e vecchia selezione skin',
                    'findgame24': 'Controlli tastiera/mouse, selezione skin e ricerca multiplayer',
                    'hostgame24': 'Creazione partita multiplayer',
                    'connection24': 'Connessione multiplayer', 'multiplayer24': 'Menu multiplayer'}
    export('models/menu.txd', '03_background_menu', menu, descriptions)
    panels = {'fe2_mainpanel_ul', 'fe2_mainpanel_ur', 'fe2_mainpanel_dl', 'fe2_mainpanel_dr', 'fe2_mainpanel_dr2'}
    export('models/frontend.txd', '04_pannelli_menu', panels)
    manifest = dict(images=records, excluded_already_replaced=replaced,
                    note='PNG alla risoluzione nativa, senza ingrandimenti o modifiche ai colori.')
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    readme = '''IMMAGINI ORIGINALI DA MODIFICARE

01_caricamento_originali: schermate loadsc ancora originali nella mod attuale.
02_passaggio_isole: splash1 Portland, splash2 Staunton, splash3 Shoreside.
03_background_menu: i sette sfondi dei menu, piu mainsc1/mainsc2 originali.
04_pannelli_menu: parti grafiche del pannello frontend, con trasparenza.
05_schermate_extra: immagine NEWS originale.
TXD_originali: dizionari originali di riferimento per la futura reintegrazione.

Modifica i PNG mantenendo nome e cartella. Mantieni preferibilmente dimensioni
e trasparenza originali; eventuali aumenti di risoluzione si possono reintegrare.
Le immagini sono estratte senza alterare colori, orientamento o proporzioni.
Alcune texture quadrate sono stirate dal gioco a tutto schermo.
Le scritte e il logo disegnati separatamente dal gioco non fanno parte degli sfondi.
manifest.json associa ogni PNG al TXD e alla texture da sostituire.

Escluse perche gia modificate: loadsc4, 11, 14, 17, 18, 21, 24.
Le anteprime servono solo per orientarsi: modifica i PNG nelle cartelle numerate.
Il gioco non e stato modificato da questa estrazione.
'''
    (OUT / 'LEGGIMI.txt').write_text(readme, encoding='utf-8')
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
