"""Maintain the Portland-only GTA 3D overlay and the requested character assets."""
from pathlib import Path
import json, gzip, re, shutil
from PIL import Image
from beta_bundle import original, digest, delta, restore, game_file
from import_gta3d import archive, textures, dictionary, texture_names
from prepare_beta_assets import write_models, replace_txd_textures, read_gxt, write_gxt
from prepare_buskers import normalize_busker_model

ROOT=Path(__file__).resolve().parents[1]


def integrate():
    base=ROOT.parent/'gta3pcdata';bundle=ROOT/'beta-assets';output=ROOT/'artifacts/re3beta-win64-selettore'
    source=bundle/'sources/GTA3D-selected';incoming=ROOT.parent/'da aggiungere'
    manifest=json.loads((bundle/'manifest.json').read_text())
    def read(row):
        payload=b''.join((bundle/a).read_bytes() for a in row.get('assets',[row.get('asset')]))
        return restore(original(base,row['base']),json.loads(gzip.decompress(payload))['operations']) if 'base' in row else payload
    def store(path,data,reference=None):
        row=dict(path=path,size=len(data),sha256=digest(data))
        if reference:
            old=original(base,reference);row.update(base=reference,base_sha256=digest(old),asset='patches/'+path+'.json.gz')
            payload=gzip.compress(json.dumps(dict(operations=delta(old,data))).encode(),mtime=0)
        else:row['asset']='files/'+path;payload=data
        dest=bundle/row['asset'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(payload)
        dest=output/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        manifest['files'][:]=[e for e in manifest['files'] if e['path'].lower()!=path.lower()];manifest['files'].append(row)

    # Keep the exported blend, native assets and new face together for rebuilds.
    exported=ROOT/'build/new-claude-beta';claude_source=bundle/'sources/claudebetatofix/fixed'
    if exported.exists():
        for name in ('player.dff','player.txd','ClaudeBeta_fixed.blend','conversion-report.json'):
            shutil.copyfile(exported/name,claude_source/name)
    claude={'player.dff':(claude_source/'player.dff').read_bytes(),'player.txd':(claude_source/'player.txd').read_bytes(),
            'playerp.dff':(claude_source/'player.dff').read_bytes(),'playerp.txd':(claude_source/'player.txd').read_bytes()}
    write_models(output,'claudebeta',claude)
    for suffix in ('dir','img'):store('models/re3beta/claudebeta.'+suffix,(output/('models/re3beta/claudebeta.'+suffix)).read_bytes())

    retained=bundle/'sources/BetaMariaandLuigi_by_rebeldavid2010'
    if (incoming/retained.name).exists():shutil.copytree(incoming/retained.name,retained,dirs_exist_ok=True)
    actors={}
    for name,dff,txd in [('luigi','Luigi/luigiBETA.dff','Luigi/luigiBETA.txd'),('maria','Maria/early-beta/maria.dff','Maria/early-beta/maria.txd')]:
        actors[name+'.dff']=normalize_busker_model((retained/dff).read_bytes())
        actors[name+'.txd']=(retained/txd).read_bytes()
        entries=textures(actors[name+'.txd'])
        missing=texture_names(actors[name+'.dff'])-entries.keys()
        if missing:
            candidates=textures(original(base,'img:kenji.txd'))
            assert missing<=candidates.keys(),(name,missing)
            entries.update({key:candidates[key] for key in missing})
            actors[name+'.txd']=dictionary(entries)
    write_models(output,'betaml',actors)
    # Luigi references an unchanged retail Kenji texture. Keep it as a verified
    # delta rather than copying the original texture into a standalone IMG.
    manifest['files'][:]=[e for e in manifest['files'] if e['path'] not in ('models/re3beta/betaml.dir','models/re3beta/betaml.img')]
    actor_members=[]
    for name,data in sorted(actors.items()):
        path='archive-members/betaml/'+name
        store(path,data,'img:kenji.txd' if name=='luigi.txd' else None)
        actor_members.append(dict(name=name,path=path))
    manifest['archives'][:]=[a for a in manifest['archives'] if a['path']!='models/re3beta/betaml']
    manifest['archives'].append(dict(path='models/re3beta/betaml',members=actor_members))
    store('credits/Beta Maria and Luigi/README.txt',b'Beta Maria and Luigi\nAuthor: rebeldavid2010\nAttribution supplied by the source folder BetaMariaandLuigi_by_rebeldavid2010.\nIntegrated as one independently switchable package. Maria uses the supplied early-beta/maria variant; mariaALT.txd is retained as an unused source alternative.\n')

    icon=bundle/'sources/ps2-radar-save.png'
    if (incoming/'radar_save.png').exists():shutil.copyfile(incoming/'radar_save.png',icon)
    hud_path='models/re3beta/HUD.TXD';row=next(e for e in manifest['files'] if e['path'].lower()==hud_path.lower())
    hud=replace_txd_textures(read(row),{b'radar_save':Image.open(icon).convert('RGBA')})
    store(hud_path,hud)

    # Keep the original other-island definitions and placements. The donor's
    # common texture dictionaries may still provide beta textures globally.
    original_overlay=source/'portland-only-overlay.dat'
    if not original_overlay.exists():original_overlay.write_text((output/'data/gta3dmap.dat').read_text())
    old_dat=original_overlay.read_text()
    donor=(source/'data/gta3.dat').read_text(encoding='latin1')
    retail=(base/'data/gta3.dat').read_text()
    other=lambda line:any(x in line.lower() for x in ('comntop','comnbtm','comse','comsw','comroad','landne','landsw','subroads'))
    lines=['# GTA 3D Portland plus original Staunton and Shoreside.','CDIMAGE MODELS\\RE3BETA\\GTA3DMAP.IMG','TEXDICTION MODELS\\RE3BETA\\GTA3DMAPGEN.TXD']
    # Retail generic definitions supply objects absent from the early map.
    lines.append('IDE DATA\\MAPS\\generic.IDE')
    donor_ide=[l for l in old_dat.splitlines() if l.startswith('IDE ')]
    lines.extend(donor_ide)
    lines.extend(l.strip() for l in retail.splitlines() if l.startswith('IDE ') and other(l))
    # Collision for Portland comes from the donor; other islands and shared
    # props retain their retail collision records.
    lines.append('COLFILE 0 MODELS\\COLL\\GENERIC.COL')
    lines.extend(l for l in old_dat.splitlines() if l.startswith('COLFILE 1 '))
    lines.extend(l.strip() for l in retail.splitlines() if l.startswith(('COLFILE 2 ','COLFILE 3 ')))
    lines.extend(['MAPZONE DATA\\MAP.ZON','IPL DATA\\GTA3.ZON'])
    lines.extend(l.strip() for l in retail.splitlines() if l.startswith('IPL ') and other(l))
    lines.extend(l for l in old_dat.splitlines() if l.startswith('IPL ') and '/maps/' in l.replace('\\','/').lower() and not any(x in l.lower() for x in ('cull.ipl','overview.ipl','props.ipl')))
    # Rebuild global placement files by island instead of dropping the other
    # two islands' props and low-detail silhouettes.
    def partition_ipl(data,portland):
        result=[];section=''
        for line in data.decode('latin1').splitlines():
            row=line.partition('#')[0].strip()
            if row in ('inst','end','cull','zone','pick','path'):section=row;continue
            if section!='inst' or not row:continue
            fields=[x.strip() for x in row.split(',')]
            if len(fields)!=12:continue
            name=fields[1].lower();x=float(fields[2])
            is_portland=name=='islandlodind' or (not name.startswith('islandlod') and x>=700)
            if is_portland==portland:result.append(line)
        return result
    for name in ('overview','props'):
        before=original(base,'data/maps/'+name+'.ipl')
        donor_path=source/'data/maps'/f'{name}.ipl'
        rows=partition_ipl(before,False)+partition_ipl(game_file(source,'data/maps/'+name+'.ipl').read_bytes(),True)
        path=f'data/gta3dmap/maps/{name}.ipl';store(path,('inst\n'+'\n'.join(rows)+'\nend\n').encode('latin1'))
        lines.append('IPL '+path.replace('/','\\'))
    store('data/gta3dmap.dat',('\n'.join(lines)+'\n').encode('latin1'))

    # Use original full-world water and train/flight routes. Remove only the
    # previously installed map-exclusive overlays, never the game's data.
    removed=[e for e in manifest['files'] if e['path'].lower().startswith('data/paths/') or e['path'].lower()=='data/waterpro.dat']
    for row in removed:
        path=output/row['path']
        if path.is_file():path.unlink()
    manifest['files'][:]=[e for e in manifest['files'] if e not in removed]
    # The donor radar only covers Portland. Keep the existing full-world radar.
    map_archive=next(a for a in manifest['archives'] if a['path']=='models/re3beta/gta3dmap')
    assets={m['name']:read(next(e for e in manifest['files'] if e['path']==m['path'])) for m in map_archive['members']}
    other_models={'islandlodcomind.dff','islandlodsubcom.dff'}
    for line in retail.splitlines():
        if line.startswith('IDE ') and other(line):
            path=game_file(base,line.split()[-1].replace('\\','/'));section=''
            for row in path.read_text(encoding='latin1').splitlines():
                row=row.partition('#')[0].strip()
                if row in ('objs','tobj','end','path','2dfx'):section=row
                elif section in ('objs','tobj') and re.match(r'^\d+\s*,',row):other_models.add(row.split(',')[1].strip().lower()+'.dff')
    for name in list(assets):
        if name in other_models or re.fullmatch(r'radar\d+\.txd',name):del assets[name]
    map_archive['members'][:]=[m for m in map_archive['members'] if m['name'] in assets]
    write_models(output,'gta3dmap',assets)

    labels={'RBX39':'Beta Maria and Luigi','RB_MLC':'rebeldavid2010 - Beta Maria and Luigi; BetaCarsInActionWIP'}
    for row in list(manifest['files']):
        if not row['path'].lower().endswith('.gxt'):continue
        target=output/row['path'];target.write_bytes(read(row));entries=read_gxt(target)
        for key,value in labels.items():entries[key.encode().ljust(8,b'\0')]=(value+'\0').encode('utf-16le')
        write_gxt(target.parent.parent,target.name,entries)
        store(row['path'],target.read_bytes(),row.get('base'))
    (bundle/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Updated Claude Beta, Beta Maria/Luigi, PS2 save icon and three-island map.')


if __name__=='__main__':integrate()
