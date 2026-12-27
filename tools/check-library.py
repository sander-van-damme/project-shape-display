"""Check source links and release media without reissuing historical evidence."""
from pathlib import Path
import ast, re, subprocess, zipfile, collections
from urllib.parse import unquote
import sys
files=subprocess.check_output(['git','ls-files','-z']).decode().split('\0')[:-1]
links=0
for name in files:
    path=Path(name)
    if path.suffix=='.py':
        ast.parse(path.read_bytes(),filename=name)
    if path.suffix=='.3mf':
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None,name
    if path.suffix==".md":
        text=re.sub(r'`[^`\n]*`','',path.read_text())
        for target in re.findall(r'\[[^\]\n]+\]\(([^)#\n]+)',text):
            if ':' not in target:
                assert (path.parent / unquote(target)).exists(), (path,target)
                links+=1
print('Local link targets:',links)
if len(sys.argv)>1:
    def assets(rev):
        entries=subprocess.check_output(['git','ls-tree','-r',rev]).decode().splitlines()
        return collections.Counter((p.split()[2],Path(p).suffix) for p in entries
            if p.endswith(('.stl','.step','.3mf','.png','.jpg','.svg','.pdf')))
    baseline=assets(sys.argv[1])
    assert baseline==assets('HEAD'),'Manufacturing or illustration files differ'
    print('Identical assets:',sum(baseline.values()))
