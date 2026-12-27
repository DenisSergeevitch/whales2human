"""Partial identification of frozen peer routing with selective unit relaxation."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import tempfile

import openpyxl

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def checked(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    return path


source = checked(Path(sys.argv[2]),'86637c7443d45f48cddf0371de33e59159581acd9f55f4b3955424c28e3637e2')
flags = checked(Path(sys.argv[3]),'1f454ba2b08f9fc647d5fcc8270ad72efa10991251fb0d9f3449c77858896fe9')
with tempfile.TemporaryDirectory() as tmp:
    script = Path(tmp)/source.name
    script.write_bytes(source.read_bytes())
    replay = runpy.run_path(str(script))
predictions = replay['predictions']
member = replay['membership']
unit = dict(enumerate('ADFJNRTUV',1))
cell = {}
with flags.open() as f:
    for r in csv.DictReader(f):
        cell[int(r['merge_FU']),date.fromisoformat(r['day']),r['unit']] = r


def key(r, workbook):
    d = (date(1899,12,30)+timedelta(days=int(r['Date'])) if workbook else
         datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date())
    return (d, int(r['nClicks']), round(float(r['Length' if workbook else 'Duration']),4),
            tuple(round(float(r[f'ICI{i}'] or 0),4) for i in range(1,10)))


s01 = checked(root/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
lookup = defaultdict(list)
with s01.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['Date'][-4:]<='2010':
            lookup[key(r,False)].append(r)
sheet = iter(openpyxl.load_workbook(replay['path'],read_only=True,data_only=True).active.values)
header = next(sheet)
data = sorted([dict(zip(header,v)) for v in sheet],key=lambda r:r['Date'])
freq = Counter(key(r,True) for r in data)
extra = {}
for i,((d,u,w,a),r) in enumerate(zip(predictions,data,strict=True)):
    k = key(r,True)
    assert (d,u,w)==(k[0],int(r['Unit']),str(r['WhaleID']))
    if w=='0':
        assert freq[k]==len(lookup[k])==1 and unit[u]==lookup[k][0]['Unit']
        s = lookup[k][0]['IDN']
        if len(s)==4 and s.isdigit() and int(s)>0:
            extra[i] = s
assert len(extra)==82
print('S01 fixed rows / overlap with enrolled identities / offered by any',
      len(extra),sum(s in member for s in extra.values()),sum(any(predictions[i][3]) for i in extra))


def pareto(points):
    best = float('inf')
    for x,y in sorted(points):
        if y<best:
            yield x,y
            best = y


def stress(merge,scope,scenario,fix,release):
    front = {(0,0)}
    low,high,issue = [0,0],[0,0],[0,0]
    direct = [0,0]
    direct_high = [0,0]
    freed = Counter()
    for i,(d,u,w,a) in enumerate(predictions):
        free = scenario=='free' or (w=='0' and (d,unit[u]) in release)
        if fix and i in extra:
            w = extra[i]
        if w in ('0','59871'):
            if free:
                freed[d]+=1
            truth = {'other'}|{x for x in a if x and (free or member[x]==u or
                               (merge and {unit[member[x]],unit[u]}=={'F','U'}))}
        else:
            truth = {w}
        states = {((a[0]==s)-(a[1]==s),(a[0]==s)-(a[2]==s)) for s in truth}
        if states!={(0,0)}:
            front = set(pareto({(p+x,q+y) for p,q in front for x,y in states}))
        for j,rival in enumerate(a[1:]):
            issue[j]+=bool(a[0])-bool(rival)
            low[j]+=min(v[j] for v in states)
            high[j]+=max(v[j] for v in states)
            if a[0]!=rival:
                direct_high[j]+=int(a[0] in truth)-int(truth=={rival})
            if a[0]!=rival and rival in truth:
                direct[j]-=1
            elif truth=={a[0]}:
                direct[j]+=int(a[0]!=rival)
    assert high==direct_high
    assert low==direct==[min(v[j] for v in front) for j in (0,1)]
    if not merge and not fix and scenario in ('free','unit'):
        assert (low,high)==({'free':([-138,-135],[41,143]),'unit':([22,54],[25,66])}[scenario])
    row = dict(merge_FU=merge,scope=scope,scenario=scenario,fix_S01=fix,
               freed=freed.total(),days=len(freed),both_lose=int(any(max(v)<0 for v in front)))
    for j,label in enumerate(('own','global')):
        for name,value in zip(('low','high','wrong_min','wrong_max'),
                              (low[j],high[j],issue[j]-high[j],issue[j]-low[j])):
            row[label+'_'+name] = value
    return row


out = []
for merge in (0,1):
    panel = {(d,u):v for (m,d,u),v in cell.items() if m==merge}
    assert Counter((d,unit[u]) for d,u,w,a in predictions if w=='0')=={
        k:int(v['unknown']) for k,v in panel.items()}
    release = {f:{k for k,v in panel.items() if v[f]=='1'}
               for f in ('mixed','other_in_photo','mixed_cluster')}
    release['none'] = {k for k,v in panel.items() if v['photos']=='none'}
    release['union'] = set.union(*release.values())
    for fix in (0,1):
        for scope in ('date','cell'):
            for scenario,selection in [('unit',set()),('free',set()),*release.items()]:
                days = {d for d,u in selection}
                allowed = selection if scope=='cell' else {k for k in panel if k[0] in days}
                out.append(stress(merge,scope,scenario,fix,allowed))
assert len(out)==56
with (here/'id-contextstress.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
