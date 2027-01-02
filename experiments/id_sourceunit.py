"""Replay frozen #1441 IPI matching against strictly earlier sessions."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
base,distances = map(Path,sys.argv[1:3])
def write(tag,rows):
    with (here/f'id-sourceunit-{tag}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def check(path,h):
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError(path)
book = base/'independentset/photo.xlsx'
check(book,'10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f')
sheet = openpyxl.load_workbook(book,read_only=True,data_only=True)['Pix']
it = sheet.values
header = next(it)
calendar = defaultdict(set)
clusters = defaultdict(set)
for row in it:
    r = dict(zip(header,row))
    if str(r['IDN']).isdigit() and int(r['IDN']) and r['Class']!='M':
        d=date(r['Year'],r['Month'],r['Day']).isoformat()
        n=str(int(r['IDN']))
        calendar[d].add(n)
        k=str(r['Cluster']).strip()
        if k.isdigit() and int(k)>0:
            clusters[d,int(k)].add(n)
from decimal import Decimal

source = Path(sys.argv[3])
check(source,'fe711e12eefca3b232ce5afd952b56a7653aeffa2a69d11f668e6fa33fd93a4b')
check(distances,'3bb3931e3af8849d4e31767d6bd50b0d1089ae0e2456c74c2213318e5f2291e4')
with source.open() as f:
    rows = [r for r in csv.DictReader(f) if r['method']=='original']
with distances.open() as f:
    refs = defaultdict(dict)
    for r in csv.DictReader(f):
        if r['mode']=='full' and r['batch']=='original':
            refs[r['tag']][r['target']] = Decimal(r['distance'])
queries = [r for r in rows if r['mode']=='full']
dates = sorted({r['date'] for r in queries})
assert len(dates)==13 and len(queries)==19
previous = {d:max((v for v in calendar if v<d),default='') for d in dates}

tags = base/'S19A/retagged.csv'
check(tags,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
units={}
with tags.open() as f:
    for r in csv.DictReader(f):
        assert units.setdefault(r['Tag'],r['Unit'])==r['Unit']

def fu(u):
    return 'FU' if u in {'F','U'} else u

def score(z,n):
    return dict(size=len(z),covered=int(n in z),empty=int(not z),
                multi=int(len(z)>1),hit=int(len(z)==1 and n in z),
                wrong=int(len(z)==1 and n not in z),false=int(bool(z-{n})))

out=[]
for r in queries:
    tag,d = r['tag'],r['date']
    hist = set(refs[tag])
    past = [(s['label'],units[s['tag']]) for s in queries if s['date']<d]
    assert hist=={n for n,u in past}
    p=previous[d]
    roster=calendar[p]
    linked=set()
    for (day,k),names in clusters.items():
        if day<p and len(names)>1:
            for n in names&hist:
                if (names-{n}) & roster:
                    linked.add(n)
    gates=dict(full=hist,previous=hist&roster,linked=linked,extended=(hist&roster)|linked,
               unit={n for n,u in past if u==units[tag]},
               merged={n for n,u in past if fu(u)==fu(units[tag])})
    close={k for k,v in refs[tag].items() if v<=Decimal('.10')}
    for gate,z in gates.items():
        for phase,c in [('metadata',z),('ipi',z&close)]:
            out.append(dict(date=d,tag=tag,valid=r['valid'],status=r['status'],
                            previous=p,gate=gate,phase=phase,candidates='|'.join(sorted(c)),
                            **score(c,r['label'])))
write('sessions',out)
summary=[]
for cut in (128,16):
    for phase in ('metadata','ipi'):
        for gate in gates:
            panel=[r for r in out if int(r['valid'])>=cut and r['gate']==gate and r['phase']==phase]
            for omit in ['']+sorted({r['date'] for r in panel}):
                for status in ('all','return','first','lost'):
                    v=[r for r in panel if r['date']!=omit and (status=='all' or r['status']==status)]
                    summary.append(dict(cut=cut,phase=phase,gate=gate,omit=omit,status=status,
                                        n=len(v),**{k:sum(r[k] for r in v) for k in score(set(),'')}))
write('summary',summary)

# Cross-check with a separate pass over photograph history that never
# looks up a query ID or includes the prior roster day in the graph.
from itertools import combinations
graph = defaultdict(set)
events = sorted(clusters.items())
j=0
for d in dates:
    p=previous[d]
    while j<len(events) and events[j][0][0]<p:
        for i,k in combinations(events[j][1],2):
            graph[i].add(k)
            graph[k].add(i)
        j+=1
    expected=set().union(*(graph[k] for k in calendar[p]))
    for r in out:
        if r['date']==d and r['gate']=='linked' and r['phase']=='metadata':
            assert '|'.join(sorted(expected & refs[r['tag']].keys()))==r['candidates']
