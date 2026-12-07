"""Download licensed solo recordings and build the four packaged busker loops."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import urllib.request

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TRACKS = (
    ('flute', 'CarlosCarty', 463716, 'Quena Bamboo Flute Latin Loop 05 100bpm A', 'CC-BY-4.0'),
    ('charango', 'luis_audp', 196012, 'charanguito.mp3', 'CC0-1.0'),
    ('bongos', 'MarleneAyni', 89608, 'bongoes.wav', 'CC0-1.0'),
    ('sax', 'MonahanMusic', 689297, 'Sax Clip.wav', 'CC-BY-4.0'),
)


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(request, timeout=30).read()


def prepare(ffmpeg, download=False):
    source = ROOT / 'beta-assets/sources/busker-solo-audio'
    output = ROOT / 'beta-assets/files/audio/re3beta'
    source.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    records = []
    for instrument, author, sound_id, title, license_id in TRACKS:
        page = f'https://freesound.org/people/{author}/sounds/{sound_id}/'
        html_path = source / f'{instrument}.html'
        original = source / f'{instrument}-source.mp3'
        if download:
            html_path.write_bytes(fetch(page))
        html = html_path.read_text(encoding='utf-8')
        license_url = ('https://creativecommons.org/licenses/by/4.0/' if license_id == 'CC-BY-4.0'
                       else 'http://creativecommons.org/publicdomain/zero/1.0/')
        if license_url.replace('http:', '').rstrip('/') not in html:
            raise ValueError(f'License not confirmed for {page}')
        media = re.search(r'https://cdn\.freesound\.org/previews/[^"\s<>]+-hq\.mp3', html).group()
        if download:
            original.write_bytes(fetch(media))
        pcm = subprocess.check_output([ffmpeg, '-v', 'error', '-i', str(original),
                                       '-f', 'f32le', '-ac', '1', '-ar', '44100', '-'])
        samples = np.frombuffer(pcm, dtype='<f4').copy()
        # Remove only leading/trailing near-silence, preserving phrasing inside.
        window = 441
        blocks = len(samples) // window
        levels = np.sqrt(np.mean(samples[:blocks * window].reshape(-1, window) ** 2, axis=1))
        active = np.flatnonzero(levels > max(float(levels.max()) * 0.012, 0.0001))
        start = max(0, (int(active[0]) - 2) * window)
        end = min(len(samples), (int(active[-1]) + 3) * window)
        samples = samples[start:end]
        # Circular crossfade removes the discontinuity at the repeating seam.
        overlap = min(1764, len(samples) // 20)
        fade = np.linspace(0, 1, overlap, dtype=np.float32)
        seam = samples[-overlap:] * (1 - fade) + samples[:overlap] * fade
        samples = np.concatenate((samples[overlap:-overlap], seam))
        rms = float(np.sqrt(np.mean(samples ** 2)))
        gain = min(10 ** (-21 / 20) / max(rms, 1e-8),
                   10 ** (-2 / 20) / max(float(np.max(np.abs(samples))), 1e-8), 2.0)
        samples *= gain
        target = output / f'busker_{instrument}.mp3'
        subprocess.run([ffmpeg, '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', '44100',
                        '-i', '-', '-codec:a', 'libmp3lame', '-b:a', '192k', '-write_xing', '1',
                        '-metadata', f'title={title}', '-metadata', f'artist={author}',
                        '-metadata', f'copyright={license_id}; {page}', str(target)],
                       input=samples.astype('<f4').tobytes(), check=True)
        record = dict(instrument=instrument, author=author, title=title, page=page,
                      license=license_id, license_url=license_url, download=media,
                      source_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),
                      output_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                      trim_start_seconds=start / 44100, trim_end_seconds=end / 44100,
                      crossfade_seconds=overlap / 44100, duration_seconds=len(samples) / 44100,
                      rms_db=20 * np.log10(max(float(np.sqrt(np.mean(samples ** 2))), 1e-8)),
                      peak_db=20 * np.log10(max(float(np.max(np.abs(samples))), 1e-8)))
        records.append(record)
        print(instrument, round(record['duration_seconds'], 3), 'seconds', record['license'])
    credits = ['BUSKER SOLO RECORDINGS', '',
               'Four independent instrumental recordings. Downloaded from the public HQ MP3 previews.',
               'Adaptations: mono conversion, edge silence trimming, 40 ms circular crossfade, level matching, MP3 encoding.',
               'The flute is an Andean quena Latin loop; the small guitar is a charango.', '']
    for record in records:
        credits += [f"{record['instrument']}: {record['title']} by {record['author']}",
                    record['page'], record['license'] + ' — ' + record['license_url'], '']
    credit_path = ROOT / 'beta-assets/files/credits/Busker solo audio'
    credit_path.mkdir(parents=True, exist_ok=True)
    (credit_path / 'README.txt').write_text('\n'.join(credits), encoding='utf-8')
    (credit_path / 'provenance.json').write_text(json.dumps(records, indent=2) + '\n', encoding='utf-8')
    manifest_path = ROOT / 'beta-assets/manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    additions = [f'audio/re3beta/busker_{track[0]}.mp3' for track in TRACKS]
    additions += ['credits/Busker solo audio/README.txt', 'credits/Busker solo audio/provenance.json']
    manifest['files'] = [row for row in manifest['files']
                         if row['path'] not in additions + ['audio/re3beta/buskers.mp3']]
    for relative in additions:
        data = (ROOT / 'beta-assets/files' / relative).read_bytes()
        manifest['files'].append(dict(path=relative, sha256=hashlib.sha256(data).hexdigest(),
                                      size=len(data), asset='files/' + relative))
    manifest['files'].sort(key=lambda row: row['path'])
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ffmpeg', required=True)
    parser.add_argument('--download', action='store_true')
    args = parser.parse_args()
    prepare(args.ffmpeg, args.download)
