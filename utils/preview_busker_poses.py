"""Render reconstructed poses from three angles; this is not an in-game render."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from prepare_buskers import _read_npc, _rw_matrix, normalize_busker_model


def preview(packs, pose, output):
    poses = {}
    for line in pose.read_text().splitlines():
        fields = line.split()
        if fields[0] == 'PERFORMER':
            performer = int(fields[1])
            poses[performer] = []
        elif fields[0] == 'FRAME':
            poses[performer].append(_rw_matrix(list(map(float, fields[4:]))))
    canvas = Image.new('RGB', (1400, 900), '#eeeeee')
    draw = ImageDraw.Draw(canvas)
    for performer in range(1, 5):
        source = (packs / 'musicians npcs' / f'busker{performer}(pc).dff').read_bytes()
        frames = _read_npc(normalize_busker_model(source, reorder=False))
        world, triangles = [], []
        for index, frame in enumerate(frames):
            local = poses[performer][index]
            matrix = world[frame['parent']] @ local if frame['parent'] >= 0 else local
            world.append(matrix)
            if 'geometry' in frame:
                geometry = frame['geometry']
                vertices = geometry['vertices'] @ matrix[:3, :3].T + matrix[:3, 3]
                triangles.extend((index, vertices[list(t)]) for t in geometry['triangles'])
        for view in range(3):
            dims, depth = ((0, 2), 1) if view == 0 else ((1, 2), 0)
            ox, oy = (performer - 1) * 350 + 175, view * 300 + 290
            for index, vertices in sorted(triangles, key=lambda item: item[1][:, depth].mean(), reverse=view == 2):
                points = [(ox + point[dims[0]] * 140, oy - (point[dims[1]] + 1.1) * 140) for point in vertices]
                color = '#db743b' if index == 15 else '#4687d5' if index == 16 else '#aeafa9'
                draw.polygon(points, fill=color, outline='#444444')
            draw.text(((performer - 1) * 350 + 20, view * 300 + 10),
                      f'{performer}: ' + ('front', 'side', 'opposite side')[view], fill='black')
    canvas.save(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packs', type=Path)
    parser.add_argument('pose', type=Path)
    parser.add_argument('output', type=Path)
    arguments = parser.parse_args()
    preview(arguments.packs, arguments.pose, arguments.output)
