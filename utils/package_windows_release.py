"""Build a clean Windows ZIP with a native Windows asset bootstrapper."""
import hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VERSION='0.3.0'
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
 copy(ROOT/'beta-assets/sprp-integration.json',DEST/'docs/sprp-integration.json')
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
 metadata={'version':VERSION,'title':TITLE,'description':'docs/RELEASE-DESCRIPTION-v0.3.0.md','source_commit':commit,'platform':'Windows x64','renderer':'Direct3D 9','audio':'OpenAL',
  'exe_sha256':sha(DEST/'re3.exe'),'asset_manifest_sha256':sha(DEST/'beta-assets/manifest.json'),
  'installation':'Launch Beta III.cmd; Windows PowerShell 5.1 and .NET Framework; no Python required',
  'verification':'Automated build, native asset parsing, reconstruction and regression tests; maintainer gameplay testing remains pending.'}
 (DEST/'release-info.json').write_text(json.dumps(metadata,indent=2)+'\n')
 (DEST/'READ-ME-FIRST.txt').write_text('BETA III - WINDOWS x64\n\n1. Extract the entire ZIP into a writable folder outside classic GTA III.\n2. Run "Launch Beta III.cmd" and select your classic PC GTA III installation.\n3. Wait for asset verification and reconstruction. Do not close the installer.\n4. Start a new game for Darkel missions. Use the same launcher next time.\n\nWindows 10/11 x64, Windows PowerShell 5.1 and .NET Framework are required.\nAllow approximately 6 GB for extraction, installed data and temporary files.\nNo Python, CLEO or ASI loader is required. Original game files stay unchanged.\nUse a supported clean classic PC installation if data verification fails.\n\nF5 / Back+B: mod menu. F6 / Back+A: noclip. B / L3: gesture on foot.\nSettings > Beta III Options: Beta experience and Extra addons.\nBeta peds and Beta map are enabled by default. First person is an Extra addon,\ndisabled by default. Package changes require a process restart.\nThe game selects its initial language from the device; personal choices persist.\nDarkel and classic saves use separate directories.\n\nSee README.md, docs/beta-options.md and CREDITS.md for packages and attribution.\n',encoding='utf-8')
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
