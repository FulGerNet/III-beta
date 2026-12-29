"""Native animation associations copy node arrays by hierarchy traversal index."""
import json
from pathlib import Path
from struct import unpack_from
import unittest
from prepare_buskers import children

class ClaudeSkeletonTests(unittest.TestCase):
    def test_packaged_skeleton_matches_native_animation_order(self):
        root = Path(__file__).resolve().parents[1]
        from update_beta_packages import Bundle
        data = Bundle().members('claudebeta')['player.dff']
        length = unpack_from('<I', data, 4)[0] + 12
        clump = next(v for k, v in children(data[:length]) if k == 16)
        parts = list(children(clump))
        frames = list(children(next(v for k, v in parts if k == 14)))
        raw = frames[0][1]
        names, parents = [], []
        for i, (_, ext) in enumerate(frames[1:]):
            names.append(next(v for k, v in children(ext) if k == 0x253F2FE).rstrip(b'\0').decode())
            parents.append(unpack_from('<i', raw, 4+i*56+48)[0])
        def traverse(i):
            # librw FrameList_::streamRead prepends children by default.
            return [names[i]] + sum((traverse(j) for j in reversed(range(len(names))) if parents[j] == i), [])
        expected = ['Swaist','Supperlegr','Slowerlegr','Sfootr','Supperlegl',
                    'Slowerlegl','Sfootl','Smid','Storso','Shead','Supperarmr',
                    'Slowerarmr','SRhand','Supperarml','Slowerarml','SLhand']
        self.assertEqual(traverse(0)[1:], expected)
        self.assertEqual(names[parents[names.index('Shead')]], 'Storso')
        self.assertEqual(parents.count(-1), 1)
        # Geometry attachments must follow the remapped frame indices too.
        attachments = []
        for kind, atomic in parts:
            if kind == 20:
                fi, gi, _, _ = unpack_from('<4I', next(v for k, v in children(atomic) if k == 1))
                attachments.append(names[fi])
        self.assertEqual(attachments.count('Shead'), 1)
        self.assertEqual(len(attachments), 16)

if __name__ == '__main__':
    unittest.main()
