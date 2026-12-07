"""Validate shipped v0.2.0 artwork, original fallback and embedded application icon."""
from pathlib import Path
import struct
import unittest
from PIL import Image, ImageOps

from beta_bundle import original
from extract_original_screens import images
from import_gta3d import textures

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / 'artifacts/re3beta-win64-selettore'
BASE = ROOT.parent / 'gta3pcdata'


class PresentationTests(unittest.TestCase):
    def test_loading_images_preserve_submitted_pixels(self):
        expected = Image.open(ROOT / 'res/beta-presentation/loadsc0eMainsc1e2.jpg').convert('RGBA')
        for name in ('loadsc0', 'mainsc1', 'mainsc2'):
            actual = images(GAME / ('txd/' + name + '.txd'))[name]
            self.assertEqual((actual.size, actual.tobytes()), (expected.size, expected.tobytes()))

    def test_menu_variants_preserve_other_textures(self):
        retail = textures(original(BASE, 'models/menu.txd'))
        background = Image.open(ROOT / 'res/beta-presentation/mainmenu24_beta.jpg').convert('RGBA')
        logo = Image.open(ROOT / 'gta3betalogo_real.png').convert('RGBA')
        logo = logo.crop(logo.getbbox())
        canvas = Image.new('RGBA', (2048, 1024))
        fitted = ImageOps.contain(logo, canvas.size, Image.Resampling.LANCZOS)
        canvas.paste(fitted, ((canvas.width-fitted.width)//2, (canvas.height-fitted.height)//2))
        for screens, hud in ((0, 1), (1, 0), (1, 1)):
            path = GAME / f'features/menu-{screens}{hud}/models/menu.txd'
            native = textures(path.read_bytes())
            decoded = images(path)
            for name in retail:
                if name == 'mainmenu24' and screens:
                    self.assertEqual(decoded[name].tobytes(), background.tobytes())
                    self.assertEqual(decoded[name].size, background.size)
                elif name in ('gta3logo256', 'gtalogo128') and hud:
                    actual = next(im for n, im in decoded.items() if n.lower() == name)
                    self.assertEqual((actual.size, actual.tobytes()), (canvas.size, canvas.tobytes()))
                else:
                    self.assertEqual(native[name], retail[name], name)
            # Multiplayer artwork must remain available to the map-selection page.
            self.assertEqual(native['multiplayer24'], retail['multiplayer24'])

    def test_new_icon_is_embedded_in_built_executable(self):
        icon = (ROOT / 'src/skel/win/gta3.ico').read_bytes()
        executable = (GAME / 're3.exe').read_bytes()
        reserved, kind, count = struct.unpack_from('<HHH', icon)
        self.assertEqual((reserved, kind), (0, 1))
        self.assertGreaterEqual(count, 7)
        for i in range(count):
            size, offset = struct.unpack_from('<II', icon, 6+i*16+8)
            self.assertIn(icon[offset:offset+size], executable)


if __name__ == '__main__':
    unittest.main()
