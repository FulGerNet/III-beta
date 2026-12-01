"""Verify face raster replacements and the first-mission player override."""
from pathlib import Path
import struct
import unittest

from PIL import Image
from beta_bundle import original
from prepare_beta_assets import replace_native_texture
from prepare_buskers import children

ROOT = Path(__file__).resolve().parents[2]


class BetaFaceTests(unittest.TestCase):
    def test_faces_and_other_textures(self):
        for source, texture, names in (
            ('betatonyface.png', b'tony128', ('tony.txd', 'tonyh.txd')),
            ('betaeightballface.jpg', b'eight128', ('eight.txd', 'eight2.txd', 'eighth.txd')),
        ):
            image = Image.open(ROOT / 're3beta/beta-assets/sources/betaeightandtony' / source).convert('RGBA')
            image = image.resize((128, 128), Image.Resampling.LANCZOS)
            for name in names:
                before = original(ROOT / 'gta3pcdata', 'img:' + name)
                after = replace_native_texture(ROOT / 'gta3pcdata', name, texture, image)
                old_parts = list(children(before[12:]))
                new_parts = list(children(after[12:]))
                self.assertEqual(len(old_parts), len(new_parts))
                changed = 0
                for (kind, old), (new_kind, new) in zip(old_parts, new_parts):
                    self.assertEqual(kind, new_kind)
                    if kind == 21 and old[20:52].split(b'\0')[0].lower() == texture:
                        changed += 1
                        native = next(v for k, v in children(new) if k == 1)
                        self.assertEqual(native[8:72], old[20:84])
                        self.assertEqual(struct.unpack_from('<HH', native, 80), (128, 128))
                        self.assertEqual(native[85], 8)
                        self.assertEqual(native[92:92+128*128*4], image.tobytes('raw', 'BGRA'))
                    else:
                        self.assertEqual(old, new)
                self.assertEqual(changed, 1)

    def test_prison_slot_uses_same_beta_model_and_dictionary(self):
        base = ROOT / 're3beta/artifacts/re3beta-win64-selettore/models/re3beta'
        data = (base / 'claudebeta.img').read_bytes()
        members = {}
        for sector, count, raw in struct.iter_unpack('<II24s', (base / 'claudebeta.dir').read_bytes()):
            members[raw.rstrip(b'\0').decode()] = data[sector*2048:(sector+count)*2048]
        for ext in ('dff', 'txd'):
            self.assertEqual(members['player.'+ext], members['playerp.'+ext])


if __name__ == '__main__':
    unittest.main()
