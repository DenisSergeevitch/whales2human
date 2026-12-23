"""Replay frozen #1441 IPI matching against strictly earlier sessions."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
base,ledger = map(Path,sys.argv[1:3])
def write(tag,rows):
    with (here/f'id-sourcebalance-{tag}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def check(path,h):
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError(path)
check(ledger,'0fc30b4a84691db3a32da20c1462c7affb83ef487e707706e47fffb4b18de094')
with ledger.open() as f:
    sessions = list(csv.DictReader(f))
book = base/'independentset/photo.xlsx'
check(book,'10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f')
sheet = openpyxl.load_workbook(book,read_only=True,data_only=True)['Pix']
it = sheet.values
header = next(it)
calendar,alt = defaultdict(set),defaultdict(set)
for row in it:
    r = dict(zip(header,row))
    if str(r['IDN']).isdigit() and int(r['IDN']) and r['Class']!='M':
        calendar[date(r['Year'],r['Month'],r['Day']).isoformat()].add(str(int(r['IDN'])))
        alt[r['DateTime'].date().isoformat()].add(str(int(r['IDN'])))
from statistics import median
from decimal import Decimal
sys.path.insert(0,str(here))
from shortlist import select
from id_candidates import deployments
def shortlist(q,p):
    return {k for k,v in p.items() if abs(q-median(v))<=Decimal('0.10')}
old = list(deployments(base))
assert len(old)==12 and sum(n in p for t,n,q,p,r in old)==6
assert sum(n in shortlist(q[0],p) for t,n,q,p,r in old)==6
assert sum(len(shortlist(q[0],p))==1 and n not in p for t,n,q,p,r in old)==1
names,tracks,sources,info = select(base)
print('focal',info['focal'],'excluded',dict(info['excluded']),'ipi',dict(info['retained']))
panel = sorted([r for r in sessions if int(r['catalogue'])>0],key=lambda r:r['date'])
assert len(panel)==20
frozen = Path(sys.argv[3])
check(frozen,'9f48c8501ca6cf0130eac12a477a89b24e5d2f37f7537e433a7db3d79c55e830')
with frozen.open() as f:
    ref = {(r['tag'],r['mode']):r for r in csv.DictReader(f)}
with (base/'S19A/retagged.csv').open() as f:
    events = dict(enumerate(csv.DictReader(f),2))

def batches(t):
    byline = defaultdict(list)
    for (line,j,rec),v in zip(sources[t],tracks[t]):
        byline[line].append(v)
    previous = Decimal('-Infinity')
    current = []
    skipped = 0
    for line,values in byline.items():
        event = events[line]
        onset = Decimal(event['TsTo'])
        if onset<=previous:
            skipped+=1
            continue
        previous = onset+Decimal(event['Duration'])
        current.extend((line,v) for v in values[:min(4,16-len(current))])
        if len(current)==16:
            yield current,skipped
            current = []
            skipped = 0

def methods(t):
    original = [(line,v) for (line,j,rec),v in zip(sources[t][:16],tracks[t][:16])]
    curves = defaultdict(list)
    for line,v in original:
        curves[line].append(v)
    yield 'original',original,median(v for l,v in original),0
    yield 'equal',original,median(median(v) for v in curves.values()),0
    it = batches(t)
    seen = set()
    for name in ('cap','repeat'):
        batch,skipped = next(it,([],None))
        assert not seen.intersection(l for l,v in batch)
        seen.update(l for l,v in batch)
        yield name,batch,median(v for l,v in batch) if batch else None,skipped

results = []
for r in panel:
    t,d,n = r['tag'],r['date'],r['idn']
    if len(tracks[t])<16:
        continue
    roster = defaultdict(list)
    for s in panel:
        v = tracks[s['tag']]
        if s['date']<d and len(v)>=16:
            roster[s['idn']].append(median(v))
    for mode in ('full','photo'):
        p = {i:v for i,v in roster.items() if mode=='full' or i in calendar.get(d,set())}
        prior = ref[t,mode]
        assert len(p)==int(prior['gallery'])
        for method,batch,q,skipped in methods(t):
            counts = Counter(l for l,v in batch)
            suggestions = shortlist(q,p) if q is not None else set()
            if method=='original':
                orig = suggestions
                initial = q
                assert len(orig)==int(prior['size']) and int(n in orig)==int(prior['retained'])
            results.append(dict(date=d,tag=t,label=n,mode=mode,method=method,status=prior['status'],
              valid=len(tracks[t]),supported=int(q is not None),codas=len(counts),max_clicks=max(counts.values(),default=0),
              skipped=skipped,shift=q-initial if q is not None else '',lines='|'.join(map(str,counts)),gallery=len(p),size=len(suggestions),
              hit=int(n in suggestions),false=len(suggestions-{n}),singleton=int(len(suggestions)==1 and n not in suggestions),
              changed=int(orig!=suggestions),empty_now=int(bool(orig) and not suggestions),
              added=len(suggestions-orig),lost=len(orig-suggestions)))
write('sessions',results)
stats = []
for cutoff in [128,16]:
    for mode in ['full','photo']:
        for method in ['original','equal','cap','repeat']:
            for status in ['all','return','first','lost']:
                a = [r for r in results if r['valid']>=cutoff and r['mode']==mode and r['method']==method
                    and (status=='all' or r['status']==status)]
                matched = [r for r in a if r['supported']]
                comparison = [r for r in results if r['method']=='original' and r['mode']==mode
                              and r['tag'] in {v['tag'] for v in matched}]
                z = dict(cutoff=cutoff,mode=mode,method=method,status=status,n=len(a),supported=len(matched))
                for prefix,part in [('orig_',comparison),('',matched)]:
                    z[prefix+'empty'] = sum(not r['size'] for r in part)
                    z[prefix+'false_lists'] = sum(bool(r['false']) for r in part)
                    for k in ('hit','false','singleton','changed','empty_now','added','lost'):
                        z[prefix+k] = sum(r[k] for r in part)
                stats.append(z)
write('summary',stats)

