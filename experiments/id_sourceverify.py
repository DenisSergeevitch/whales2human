"""Replay frozen #1441 IPI matching against strictly earlier sessions."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
base,ledger = map(Path,sys.argv[1:])
def write(tag,rows):
    with (here/f'id-sourceverify-{tag}.csv').open('w',newline='') as f:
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
results = []
for r in panel:
    t,d,n = r['tag'],r['date'],r['idn']
    values = tracks[t]
    if values:
        assert r['name']==names[t]
    history = [s for s in panel if s['date']<d]
    prior = {s['idn'] for s in history}
    roster = defaultdict(list)
    for s in history:
        v = tracks[s['tag']]
        if len(v)>=16:
            roster[s['idn']].append(median(v))
    q = median(values[:16]) if len(values)>=16 else None
    status = 'first' if n not in prior else 'lost' if n not in roster else 'return'
    for mode in ('full','photo'):
        p = {i:v for i,v in roster.items() if mode=='full' or i in calendar.get(d,set())}
        suggestions = shortlist(q,p) if q is not None else set()
        results.append(dict(date=d,tag=t,label=n,mode=mode,status=status,valid=len(values),
          codas=len({line for line,j,rec in sources[t][:16]}) if q is not None else '',
          span=max(values[:16])-min(values[:16]) if q is not None else '',
          original=len(prior),gallery=len(p),present=int(n in p),size=len(suggestions),
          retained=int(n in suggestions),wrong_singleton=int(len(suggestions)==1 and n not in suggestions),
          masked=len(suggestions-{n}),expected=len(suggestions)/len(p) if n in p else 0))
write('sessions',results)
for cutoff in (128,16):
    for mode in ('full','photo'):
        for status in ('return','first','lost'):
            z = [r for r in results if r['valid']>=cutoff and r['mode']==mode and r['status']==status]
            print(cutoff,mode,status,len(z),len({r['label'] for r in z}),
                  'empty roster',sum(not r['gallery'] for r in z),'sizes',dict(Counter(r['size'] for r in z)),
                  'retained',sum(r['retained'] for r in z),'expected',round(sum(r['expected'] for r in z),4),
                  'false singleton',sum(r['wrong_singleton'] for r in z),
                  'masked sizes',dict(Counter(r['masked'] for r in z)))
