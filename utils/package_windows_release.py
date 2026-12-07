"""Build a clean Windows ZIP with a native Windows asset bootstrapper."""
import hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VERSION='0.2.0'
TITLE='Beta III v0.2.0 — Vehicle Expansion & Stability Update'
NAME=f'Beta-III-v{VERSION}-windows-x64'
DEST=ROOT/'artifacts/releases'/NAME
def copy(source,target):
 target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 if DEST.exists():raise SystemExit(f'Release destination already exists: {DEST}')
 DEST.mkdir(parents=True)
 shutil.copytree(ROOT/'gamefiles',DEST,dirs_exist_ok=True)
 copy(ROOT/'build/re3beta/src/Release/re3.exe',DEST/'re3.exe')
 for source in ('vendor/openal-soft/dist/Win64/OpenAL32.dll','vendor/mpg123/dist/Win64/libmpg123-0.dll'):
  copy(ROOT/source,DEST/Path(source).name)
 for name in ('README.md','README.re3beta.md','CREDITS.md'):
  copy(ROOT/name,DEST/name)
 for name in ('beta3hdlogo.png','betaIII.png','gta3betalogo_real.png'):
  if (ROOT/name).exists():copy(ROOT/name,DEST/name)
 shutil.copytree(ROOT/'docs',DEST/'docs',ignore=shutil.ignore_patterns('*.yml','*.yaml'))
 shutil.copytree(ROOT/'beta-assets/credits',DEST/'credits',dirs_exist_ok=True)
 for source in ('vendor/openal-soft/COPYING','vendor/librw/LICENSE','vendor/ogg/COPYING','vendor/opus/COPYING','vendor/opusfile/COPYING'):
  copy(ROOT/source,DEST/'licenses'/(Path(source).parent.name+'-'+Path(source).name+'.txt'))
 manifest=json.loads((ROOT/'beta-assets/manifest.json').read_text())
 copy(ROOT/'beta-assets/manifest.json',DEST/'beta-assets/manifest.json')
 copy(ROOT/'beta-assets/bcia-integration.json',DEST/'docs/bcia-integration.json')
 for row in manifest['files']:
  for asset in row.get('assets',[row.get('asset')]):copy(ROOT/'beta-assets'/asset,DEST/'beta-assets'/asset)
 for path in (ROOT/'utils/windows-release').iterdir():
  if path.name=='LGPL-2.1.txt':copy(path,DEST/'licenses/mpg123-LGPL-2.1.txt')
  else:copy(path,DEST/path.name if path.suffix=='.cmd' else DEST/'setup'/path.name)
 (DEST/'licenses/dependencies.txt').write_text('''OpenAL Soft: OpenAL32.dll, LGPL; see openal-soft-COPYING.txt.
Source and project: https://openal-soft.org/ and https://github.com/kcat/openal-soft
libmpg123: libmpg123-0.dll; LGPL 2.1; see mpg123-LGPL-2.1.txt.
The bundled SDK header identifies mpg123 1.26.3, copyright 1995-2015 mpg123 project.
Project and source releases: https://www.mpg123.de/download.shtml
These libraries are separate DLLs and may be replaced by compatible x64 builds.
librw, libogg, libopus and opusfile retain their included license notices.
Engine source and bundled asset notices: https://github.com/FulGerNet/III-beta
''',encoding='utf-8')
 commit=subprocess.check_output(['git','-c','safe.directory='+ROOT.as_posix(),'-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
 metadata={'version':VERSION,'title':TITLE,'description':'docs/RELEASE-DESCRIPTION-v0.2.0.md','source_commit':commit,'platform':'Windows x64','renderer':'Direct3D 9','audio':'OpenAL',
  'exe_sha256':sha(DEST/'re3.exe'),'asset_manifest_sha256':sha(DEST/'beta-assets/manifest.json'),
  'installation':'Avvia Beta III.cmd; Windows PowerShell 5.1 and .NET Framework; no Python required',
  'verification':'Automated build, asset reconstruction and regression tests; maintainer-approved gameplay testing for the refreshed vehicle and stability update.'}
 (DEST/'release-info.json').write_text(json.dumps(metadata,indent=2)+'\n')
 (DEST/'LEGGIMI-PRIMA.txt').write_text('''BETA III v0.2.0 - WINDOWS x64

1. Estrai TUTTO lo ZIP in una cartella scrivibile, separata da GTA III.
   Non avviare il gioco direttamente dentro lo ZIP.
2. Apri "Avvia Beta III.cmd". Al primo avvio seleziona la cartella principale
   della tua copia originale di GTA III classico per PC (non Definitive Edition).
3. Attendi la verifica e la preparazione degli asset. Occorrono alcuni minuti
   e circa 6 GB liberi per estrazione, dati installati e file temporanei.
   Non chiudere la finestra durante l'installazione.
4. Il gioco si avvia. Per le missioni Darkel inizia una NUOVA PARTITA.
   Gli avvii successivi usano lo stesso collegamento, senza reinstallare.

Il pacchetto contiene Windows x64, Direct3D 9, OpenAL e mpg123.
Serve Windows 10/11 con Windows PowerShell 5.1 e .NET Framework.
Non servono Python, CLEO o un ASI loader. I dati originali non vengono modificati.
Se la verifica segnala file incompatibili, usa una copia classica PC pulita
con i file richiesti dalla versione supportata; non ignorare gli errori.

F5 / Back+B: mod menu. F6 / Back+A: noclip. B / L3: gesto a piedi.
Settings > Beta III Options: Beta On/Off, skin e grafica.
LCS peds e traffico/pedoni enhanced sono opzionali, Off di default.
Il massimo ricercato segue la progressione della storia.
Salvataggi Beta e classici sono separati; non caricare salvataggi Darkel in Off.

GTA 3D Map e Peds sono attivi di default, con interruttori indipendenti.
Nuovi artwork di caricamento nell'opzione intro/schermate beta, logo HD
e icona eseguibile. Selezione mappe sullo sfondo multiplayer24.
Buskers solisti con animazioni Blender e quattro tracce libere per strumento.
Claude Beta: testa aggiornata e sguardo indietro Caps Lock/R3 ripristinato.
Gesto B/L3 solo manuale quando attivo; HUD arancione e munizioni rifinite.
Torri senza ponti e pacchetti nascosti classici anche con GTA 3D Map.
Salvataggi: selezione fra profili, indicatore C e gestione delle gru corretta.
Aggiornamento veicoli e stabilita: test in gioco approvati dal maintainer.
Cinque nuovi veicoli beta; fix ponte GTA 3D, strumenti buskers e ingresso Rhino.
Sfondo main menu originale ripristinato.
Crediti completi: CREDITS.md e cartella credits. Dettagli: README.md e docs.

ENGLISH QUICK START
Extract the entire ZIP into a writable folder outside classic GTA III.
Run "Avvia Beta III.cmd", select your own classic PC game folder, and wait.
The installer verifies and reconstructs mixed assets locally; no Python needed.
Use the same launcher next time. Start a new game for Darkel missions.
Windows 10/11 x64, Windows PowerShell 5.1 and .NET Framework are required.
Experimental release v0.2.0; see CREDITS.md, README.md and docs for details.
''',encoding='utf-8')
 sums=''.join(f'{sha(p)}  {p.relative_to(DEST).as_posix()}\n' for p in sorted(DEST.rglob('*')) if p.is_file())
 (DEST/'SHA256SUMS.txt').write_text(sums,encoding='utf-8')
 print('Staged clean release:',DEST)
def archive():
 target=DEST.parent/(NAME+'.zip')
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
  for path in sorted(DEST.rglob('*')):
   if path.is_file():z.write(path,NAME+'/'+path.relative_to(DEST).as_posix())
 with zipfile.ZipFile(target) as z:
  bad=z.testzip()
  if bad:raise ValueError('Corrupt archive: '+bad)
 (target.with_suffix('.zip.sha256')).write_text(sha(target)+'  '+target.name+'\n')
 print('Verified ZIP:',target,'bytes:',target.stat().st_size)
if __name__=='__main__':
 import sys
 if '--archive' in sys.argv:archive()
 else:main()
