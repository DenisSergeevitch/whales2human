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
    with (here/f'id-sourcefrontier-{tag}.csv').open('w',newline='') as f:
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
check(frozen,'812abd0a2bf14d2e94641f19c1f3fb23bf214dc0a355c224b0b3f960c8148821')
with frozen.open() as f:
    history = list(csv.DictReader(f))

queries = []
distances = []
for r in history:
    if r['method']=='equal':
        continue
    t,d,n = r['tag'],r['date'],r['label']
    roster = defaultdict(list)
    for s in panel:
        v = tracks[s['tag']]
        name = s['idn']
        if s['date']<d and len(v)>=16 and (r['mode']=='full' or name in calendar[d]):
            roster[name].append(median(v))
    assert len(roster)==int(r['gallery'])
    q = median(tracks[t][:16])+Decimal(r['shift']) if r['shift'] else None
    diff = {k:abs(q-median(v)) for k,v in roster.items()} if q is not None else {}
    names_here = {k for k,v in diff.items() if v<=Decimal('.10')}
    assert len(names_here)==int(r['size']) and int(n in names_here)==int(r['hit'])
    assert len(names_here-{n})==int(r['false'])
    order = sorted((v,k) for k,v in diff.items())
    z = dict(day=d,tag=t,label=n,mode=r['mode'],batch=r['method'],valid=int(r['valid']),
             supported=int(r['supported']),gallery=len(roster),status=r['status'])
    for k,v in sorted(diff.items()):
        distances.append(dict(**z,target=k,distance=v,correct=int(k==n)))
    queries.append(dict(**z,diff=diff,lo=order[0][0] if order else None,
                        hi=order[1][0] if len(order)>1 else Decimal('Infinity'),
                        first=order[0][1] if order else ''))
write('distances',distances)

def outcomes(sub,radius):
    c = Counter()
    for r in sub:
        if not r['supported'] or not r['gallery']:
            continue
        selected = {i for i,v in r['diff'].items() if v<=radius}
        correct = r['label'] in selected
        c['retained']+=correct
        c['single']+=correct and len(selected)==1
        c['wrong']+=not correct and len(selected)==1
        c['false_lists']+=len(selected)>int(correct)
        c['absent']+=bool(selected) and r['status']!='return'
        c['empty']+=not selected
        c['ambiguous']+=len(selected)>1
    return c

stats,blocks = [],[]
for cutoff in [128,16]:
    for mode in ('full','photo'):
        for method in ('original','cap','repeat','joint'):
            pool = [r for r in queries if r['mode']==mode and r['valid']>=cutoff and
                    (r['batch']==method or (method=='joint' and r['batch']!='original'))]
            for day in ['']+sorted({r['day'] for r in pool}):
                sub = [r for r in pool if r['day']!=day]
                trials = [outcomes(sub,v) for v in sorted({v for r in sub for v in r['diff'].values()}|{Decimal('-1')})]
                z = dict(cutoff=cutoff,mode=mode,batch=method,drop_day=day,n=len(sub),
                       unsupported=sum(not r['supported'] for r in sub),
                       empty_gallery=sum(r['supported'] and not r['gallery'] for r in sub),
                       known=sum(r['supported'] and r['status']=='return' for r in sub))
                for constraint in ['wrong','absent','false_lists']:
                    clean = [c for c in trials if c[constraint]==0]
                    z[constraint+'_max'] = max(c['single'] for c in clean)
                    if constraint=='wrong':
                        z['max_retained'] = max(c['retained'] for c in clean)
                        z['min_false_at_max_retained'] = min(c['false_lists'] for c in clean if c['retained']==z['max_retained'])
                current = outcomes(sub,Decimal('.10'))
                for k in ('single','wrong','absent','false_lists','empty','ambiguous'):
                    z['fixed_'+k] = current[k]
                stats.append(z)
            if method=='joint':
                continue
            for r in pool:
                if r['label'] not in r['diff']:
                    continue
                true = r['diff'][r['label']]
                for rival in pool:
                    for k,v in rival['diff'].items():
                        if k==rival['label'] or v>true:
                            continue
                        blocks.append(dict(cutoff=cutoff,mode=mode,batch=method,query=r['tag'],
                            true_distance=true,rival=rival['tag'],rival_label=k,false_distance=v,
                            own_single_possible=int(true==r['lo'] and true<r['hi']),
                            blocks_single=int(rival['first']==k and rival['hi']>=r['hi'] and true<r['hi'])))
write('summary',stats)
write('blockers',blocks)

