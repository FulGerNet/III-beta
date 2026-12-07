"""Install the validated busker export and executable without rebuilding other assets."""
import hashlib,json,os,shutil,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
STAGE=ROOT/'build/busker-blend-export'
BUNDLE=ROOT/'beta-assets'
GAME=ROOT/'artifacts/re3beta-win64-selettore'
BACKUP=ROOT/'build/busker-blend-install-backup'
DIR=struct.Struct('<II24s')
def sha(data):return hashlib.sha256(data).hexdigest()
def preserve(path,category,relative):
    dest=BACKUP/category/relative
    if path.exists() and not dest.exists():dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
def replace(data,target):
    target.parent.mkdir(parents=True,exist_ok=True)
    pending=target.with_name(target.name+'.busker-update')
    pending.write_bytes(data);os.replace(pending,target)

def main():
    checks=json.loads((STAGE/'validation-report.json').read_text())
    assert len(checks)==4 and all(c['blender_native_max_error']<4e-6 for c in checks)
    exports=json.loads((STAGE/'export-report.json').read_text())
    for row in exports:
        assert sha((STAGE/f"busker{row['busker']}.dff").read_bytes())==row['dff_sha256']
        assert sha(Path(row['blend']).read_bytes())==row['blend_sha256'],'Blend changed after export'
    exe=ROOT/'build/re3beta/src/Release/re3.exe'
    assert exe.stat().st_mtime>(ROOT/'src/extras/BetaBuskers.cpp').stat().st_mtime
    manifest_path=BUNDLE/'manifest.json';manifest=json.loads(manifest_path.read_text())
    replacements={f'busker{i}.dff':(STAGE/f'busker{i}.dff').read_bytes() for i in range(1,5)}
    stem=GAME/'models/re3beta/beta'
    directory=stem.with_suffix('.dir').read_bytes();image=stem.with_suffix('.img').read_bytes()
    newdir=bytearray();newimg=bytearray();unchanged=0;found=set()
    for offset in range(0,len(directory),DIR.size):
        sector,count,raw=DIR.unpack_from(directory,offset);name=raw.split(b'\0')[0].decode('ascii')
        before=image[sector*2048:(sector+count)*2048]
        data=replacements.get(name,before);data+=bytes(-len(data)%2048)
        if name in replacements:found.add(name)
        else:assert data==before;unchanged+=1
        newdir.extend(DIR.pack(len(newimg)//2048,len(data)//2048,raw));newimg.extend(data)
    assert found==set(replacements)
    installed={f'archive-members/beta/{n}':d for n,d in replacements.items()}
    installed['data/re3buskers_anim.dat']=(STAGE/'re3buskers_anim.dat').read_bytes()
    # Validate/stage every payload before replacing any installed file.
    for relative,data in installed.items():
        row=next((r for r in manifest['files'] if r['path']==relative),None)
        if row is None:
            row={'path':relative,'asset':'files/'+relative};manifest['files'].append(row)
        assert 'base' not in row and row.get('asset')=='files/'+relative
        row['size']=len(data);row['sha256']=sha(data)
    preserve(manifest_path,'bundle','manifest.json')
    for relative in installed:
        preserve(BUNDLE/'files'/relative,'bundle',Path('files')/relative)
        preserve(GAME/relative,'game',relative)
    for relative in ('models/re3beta/beta.img','models/re3beta/beta.dir','re3.exe'):
        preserve(GAME/relative,'game',relative)
    for relative,data in installed.items():
        replace(data,BUNDLE/'files'/relative);replace(data,GAME/relative)
    replace(json.dumps(manifest,indent=2).encode()+b'\n',manifest_path)
    replace(bytes(newimg),stem.with_suffix('.img'));replace(bytes(newdir),stem.with_suffix('.dir'))
    replace(exe.read_bytes(),GAME/'re3.exe')
    for relative,data in installed.items():assert (GAME/relative).read_bytes()==data
    assert sha((GAME/'re3.exe').read_bytes())==sha(exe.read_bytes())
    result={'installed_game':str(GAME),'backup':str(BACKUP),'unchanged_archive_members':unchanged,
            'replaced_models':sorted(found),'exe_sha256':sha(exe.read_bytes()),'animation_sha256':sha(installed['data/re3buskers_anim.dat']),
            'validation':checks,'sources':exports}
    (STAGE/'installation-report.json').write_text(json.dumps(result,indent=2))
    shutil.copy2(STAGE/'installation-report.json',BUNDLE/'busker-blender-performances.json')
    print('INSTALLED_FOUR_BUSKER_ANIMATIONS',str(GAME),'unchanged members:',unchanged)
if __name__=='__main__':main()
