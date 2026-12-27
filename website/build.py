"""Generate the searchable catalogue from canonical records and release packages."""
import zipfile
import hashlib, json, os, re, runpy, shutil, subprocess
from pathlib import Path
from thumbs import thumbnail

out=Path(__file__).resolve().parent/'public'
os.chdir(out.parent.parent)
repo=runpy.run_path('repo')
records={}
files={}
def add(key,group,title,status,path,refs,paths):
    records[key]=dict(id=key,group=group,title=title,status=status,path=str(path),
                      refs=refs,files=sorted(str(p) for p in paths if p.is_file() and p in tracked))
    extra=path.parent/'display.json'
    if extra.exists():
        records[key].update(json.loads(extra.read_text()))

tracked={Path(p) for p in subprocess.check_output(['git','ls-files','-z']).decode().split('\0') if p}
for key,family,slug,p,meta,refs,body in repo['records']():
    path=p.relative_to(Path.cwd())
    group={'E':'Experiments','DES':'Designs'}.get(family,'Engineering')
    paths=path.parent.rglob('*') if family in ('E','DES') else [path]
    add(key,group,slug.replace('-',' ').capitalize(),meta.get('status',''),path,refs,paths)
for p in sorted(Path('project').glob('*/*.md')):
    add(p.stem,'Engineering',p.stem.replace('-',' ').capitalize(),'',p,[],[p])
for p in sorted(Path('owner-print-tests').glob('20*/test.md')):
    key=p.parent.name
    refs=json.loads((p.parent/'related.json').read_text()) if (p.parent/'related.json').exists() else []
    status=re.search(r'Status:\W*(\w+)',p.read_text(),re.I)
    add(key,'Print packs',key[11:].replace('-',' ').capitalize(),status[1].lower() if status else '',p,refs,p.parent.rglob('*'))
    for ref in refs:
        records[ref].setdefault('packs',[]).append(key)

out.mkdir(exist_ok=True)
assets=out/'media'
assets.mkdir(exist_ok=True)
used=set()
for r in records.values():
    assert r['path'] in r['files'],r['path']
    for key in r.get('related',[])+r['refs']:
        assert key in records,key
    for name in r['files']:
        p=Path(name)
        ext=p.suffix.lower()
        if ext not in ('.md','.png','.jpg','.svg','.stl','.3mf','.step','.pdf','.scad'):
            continue
        data=p.read_bytes()
        stem=hashlib.sha256(data).hexdigest()[:24]
        files[name]='media/'+stem+ext
        target=out/files[name]
        used.add(target)
        if not target.exists():
            target.write_bytes(data)
        if ext=='.stl':
            preview=target.with_suffix('.webp')
            thumbnail(data,preview)
            used.add(preview)
# Preserve pack paths and names inside a single download, including sibling instructions.
for r in records.values():
    if r['group'] != 'Print packs':
        continue
    target=assets/(r['id']+'.zip')
    used.add(target)
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for name in r['files']:
            z.write(name,Path(name).relative_to('owner-print-tests'))
    r['archive']='media/'+target.name
for p in assets.iterdir():
    if p not in used:
        p.unlink()
current,=[r['id'] for r in records.values() if r['group']=='Designs' and r['status']=='active']
catalogue=dict(current=current,records=records,files=files)
(out/'catalogue.json').write_text(json.dumps(catalogue,ensure_ascii=False))
print(len(records),'entries,',len(set(v for v in files.values() if v.endswith('.stl'))),'distinct meshes')
