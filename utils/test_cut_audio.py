"""Verify selective dialogue restoration and exact, unconverted WAV copies."""
from pathlib import Path
from tempfile import TemporaryDirectory
import struct
import unittest

from prepare_beta_assets import (CUT_AUDIO_FILES, CUT_AUDIO_TEXT_KEYS,
                                 prepare_cut_audio, read_gxt, write_gxt)


class CutAudioTests(unittest.TestCase):
    def test_copy_streams_and_select_only_restored_dialogue(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            packs, output = root / "packs", root / "output"
            source = packs / "cut audio to restore/GTA3"
            (source / "Audio").mkdir(parents=True)
            # A small stereo PCM WAV with a different payload per stream.
            expected = {}
            for index, name in enumerate(CUT_AUDIO_FILES):
                pcm = bytes([index, 0, index, 0]) * 8
                data = (b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt "
                        + struct.pack("<IHHIIHH", 16, 1, 2, 33000, 132000, 4, 16)
                        + b"data" + struct.pack("<I", len(pcm)) + pcm)
                (source / "Audio" / name).write_bytes(data)
                expected[name] = data
            restored = "Restored Catalina line\0".encode("utf-16-le")
            write_gxt(source, "american.gxt", {
                CUT_AUDIO_TEXT_KEYS[0]: restored,
                b"MENU\0\0\0\0": "Unrelated old menu\0".encode("utf-16-le"),
            })
            self.assertEqual(prepare_cut_audio(packs, output), {CUT_AUDIO_TEXT_KEYS[0]: restored})
            for name, data in expected.items():
                self.assertEqual((output / "audio" / name).read_bytes(), data)

    def test_supplied_gxt_changes_only_catalina_line(self):
        workspace = Path(__file__).resolve().parents[2]
        source = workspace / "re3beta/beta-assets/sources/cut audio to restore/GTA3/TEXT/american.gxt"
        base = workspace / "gta3pcdata/TEXT/american.gxt"
        if not source.exists() or not base.exists():
            self.skipTest("Maintainer source packages unavailable")
        original, restored = read_gxt(base), read_gxt(source)
        changed = {key for key, value in restored.items() if original.get(key) != value}
        self.assertEqual(changed, set(CUT_AUDIO_TEXT_KEYS))
        self.assertIn("overused puta", restored[CUT_AUDIO_TEXT_KEYS[0]].decode("utf-16-le"))


if __name__ == "__main__":
    unittest.main()
