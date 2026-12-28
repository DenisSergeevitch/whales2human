"""Audit available sensor schemas without exporting records."""
from collections import Counter
import hashlib
from pathlib import Path
import subprocess
import sys
import pyreadr
from scipy.io import loadmat, whosmat


def pins(name):
    file = Path(__file__).resolve().parents[2] / name
    text = file.read_text() if file.exists() else subprocess.check_output(
        ['git','show','HEAD:'+name],cwd=Path(__file__).resolve().parents[2],text=True)
    return {Path(s[1]).name:s[0] for line in text.splitlines() if len(s:=line.split())==2}


def verify(file, hashes):
    with file.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==hashes[file.name]


def audit(table,clicks,folders):
    norway = pins('experiments/two-tags-one-whale/inputs.sha256')
    verify(table,norway)
    verify(clicks,norway)
    objects = pyreadr.list_objects(str(table))
    print(objects)
    frame = pyreadr.read_r(str(table),use_objects=['mtab'])['mtab']
    counts = Counter(frame.ind)
    tags = ['sw19_'+i for i in ('248a','248b','250a','250b')]
    rows = Counter()
    with clicks.open('rb') as f:
        assert next(f).split()==[b'"sss"',b'"tag"',b'"z"']
        for line in f:
            rows[line.split()[2].strip(b'"')] += 1
    for tag in tags:
        print(tag,counts[tag],rows[tag.encode()])
    hashes = pins('experiments/inputs.sha256')
    panel = set('106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b 091a 091b 097a 100a 100b 103a 115b 133a'.split())
    seen = set()
    copies = 0
    for folder in folders:
        for path in folder.glob('*prh10.mat'):
            tag = path.name[5:9]
            if tag not in panel:
                continue
            verify(path,hashes)
            copies += 1
            shape = {k:v for k,v,_ in whosmat(path)}
            n = shape['p'][0]
            assert all(shape[k]==(n,3) for k in ('A','M','Aw','Mw'))
            assert all(shape[k]==(n,1) for k in ('head','pitch','roll'))
            assert loadmat(path,variable_names=['fs'])['fs'].item()==10
            seen.add(tag)
    print('copies, unique, missing, repeated date codes',copies,len(seen),len(panel-seen),
          sum(n>1 for n in Counter(t[:3] for t in seen).values()))


if __name__ == '__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]),list(map(Path,sys.argv[3:])))
