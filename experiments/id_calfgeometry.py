"""Historical enrollment and candidate geometry for pooled and named calls."""
from collections import Counter, defaultdict
from datetime import datetime, date, timedelta
from hashlib import sha256
from math import dist
from pathlib import Path
from statistics import mean
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_verification import load

root=Path(sys.argv[1])
source = root/'S01/DominicaCodas.csv'
groups = load(source)
book = root/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(book.read_bytes()).hexdigest()=='832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'


def key(day,r,length):
    fields = [length]+[f'ICI{i}' for i in range(1,10)]
    return (day,int(r['nClicks']),*(round(float(r[x]),4) for x in fields))


index = defaultdict(list)
copies = Counter()
with source.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if not 2005<=int(r['Date'][-4:])<=2010:
            continue
        d = datetime.strptime(r['Date'],'%d/%m/%Y').date()
        k = key(d,r,'Duration')
        index[k].append(r)
        copies[d,k[3:2+k[1]]] += 1
wb = openpyxl.load_workbook(book,read_only=True,data_only=True)
sheet = iter(wb.active.values)
header = next(sheet)
links = set()
queries = []
for values in sheet:
    r = dict(zip(header,values))
    if r['WhaleID']!='6070/6068':
        continue
    day = date(1899,12,30)+timedelta(days=int(r['Date']))
    match = key(day,r,'Length')
    row, = index[match]
    assert match not in links and row['IDN'] in ('0','6070/6068')
    links.add(match)
    _,n,duration,*v = match
    gaps = v[:n-1]
    unit,kind = row['Unit'],row['CodaType']
    valid = (len(unit)==1 and unit.isalpha() and kind and 'NOISE' not in kind
             and 3<=n<=10 and min(gaps)>0 and duration>0 and copies[day,tuple(gaps)]==1)
    x = (*[a/sum(gaps) for a in gaps],duration) if valid else None
    queries.append(((day,unit,kind,n),'linked' if row['IDN']=='0' else 'visible',x))
wb.close()
assert Counter(p for k,p,x in queries)=={'linked':146,'visible':14}
cells = {k for k,p,x in queries}


def center(v):
    return tuple(map(mean,zip(*v)))

from functools import lru_cache

daily = defaultdict(dict)
for (key_data,d,w),batch in groups.items():
    daily[key_data][d,w] = (len(batch),center(batch)[:-1])
    if d.year>2005:
        queries.extend(((d,*key_data),w,x) for x in batch)
assert len(queries)==1354


@lru_cache(None)
def history(cell):
    day,*key_data = cell
    return {(d,w):a for (d,w),a in daily[tuple(key_data)].items() if d<day}


@lru_cache(None)
def gallery(cell,minimum,omit):
    vectors = defaultdict(list)
    counts = Counter()
    for (d,w),(n,x) in history(cell).items():
        if d!=omit:
            vectors[w].append(x)
            counts[w]+=n
    templates = {w:center(v) for w,v in vectors.items() if len(v)>=minimum}
    assert not {'6070','6068'}.intersection(templates)
    radii = {w:min((dist(a,b)/2 for u,b in templates.items() if u!=w),default=0)
             for w,a in templates.items()}
    roster = ' '.join(f'{w}={len(vectors[w])}/{counts[w]}' for w in sorted(templates))
    return templates,radii,roster


def score(cell,x,minimum,omit):
    templates,radii,roster = gallery(cell,minimum,omit)
    details = dict(size=len(templates),roster=roster,nearest='',distance='',radius='',
                   ratio='',name='',reason='invalid')
    if not x:
        return details
    if len(templates)<2:
        return dict(details,reason='support')
    (distance,w),(second,_),*_ = sorted((dist(x[:-1],v),w) for w,v in templates.items())
    radius = radii[w]
    reason = 'tie' if distance==second else 'distance' if distance>=radius else 'issue'
    return dict(details,nearest=w,distance=distance,radius=radius,
                ratio=distance/radius if radius else 'inf',
                name=w if reason=='issue' else '',reason=reason)


def write(label,rows):
    with (here/f'id-calfgeometry-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


results = defaultdict(Counter)
details = []
for i,(cell,w,x) in enumerate(queries):
    day,unit,kind,n = cell
    panels = ['all_named'] if w.isdigit() else ['pooled']
    if w.isdigit() and cell in cells:
        panels.append('matched')
    days = sorted({d for d,u in history(cell)})
    original = score(cell,x,1,None)['name']
    for minimum in (1,2):
        baseline = score(cell,x,minimum,None)
        name = baseline['name']
        variants = [score(cell,x,minimum,d) for d in days]
        stable = bool(name) and all(v['name']==name for v in variants)
        metrics = dict(queries=1,invalid=baseline['reason']=='invalid',
                       unsupported=baseline['reason']=='support',
                       rejected=baseline['reason'] in ('distance','tie'),
                       correct=name==w,wrong=bool(name) and name!=w,
                       original_kept=bool(name) and name==original,
                       lost_support=bool(original) and baseline['reason']=='support',
                       lost_distance=bool(original) and baseline['reason'] in ('distance','tie'),
                       switched=bool(original and name) and original!=name,
                       new=bool(name) and not original,
                       stable_correct=stable and name==w,stable_wrong=stable and name!=w,
                       any_support_loss=bool(name) and any(v['reason']=='support' for v in variants),
                       any_radius_loss=bool(name) and any(v['reason'] in ('distance','tie') for v in variants),
                       any_switch=bool(name) and any(v['name'] and v['name']!=name for v in variants),
                       any_new=not name and any(v['name'] for v in variants))
        for panel in panels:
            for t in (kind,'all'):
                results[panel,t,minimum].update(metrics)
        if cell in cells and (kind=='6i' or original or name or score(cell,x,2,None)['name']):
            for d,r in zip(['']+days,[baseline]+variants):
                details.append(dict(query=i+1,day=day,kind=kind,truth=w,minimum=minimum,omit=d,**r))

write('details',details)
write('summary',[dict(panel=p,kind=k,minimum=m,**a) for (p,k,m),a in sorted(results.items())])
for panel,issued,correct in [('pooled',5,0),('matched',21,12),('all_named',194,115)]:
    a = results[panel,'all',1]
    assert (a['correct']+a['wrong'],a['correct'])==(issued,correct)

# Independent membership test for the four pooled 6i cases.
for cell,w,x in queries:
    if w.isdigit() or cell[2]!='6i':
        continue
    for omit in [None]+sorted({d for d,u in history(cell)}):
        for minimum in (1,2):
            profiles = defaultdict(list)
            for (key_data,d,u),v in groups.items():
                if key_data==cell[1:] and d<cell[0] and d!=omit:
                    profiles[u].append([sum(z)/len(z) for z in zip(*v)][:-1])
            templates = {u:[sum(z)/len(z) for z in zip(*v)] for u,v in profiles.items()
                         if len(v)>=minimum}
            def squared(a,b):
                return sum((p-q)**2 for p,q in zip(a,b))
            passed = {u for u,a in templates.items() if len(templates)>=2 and all(
                4*squared(x[:-1],a)<squared(a,b) for t,b in templates.items() if t!=u)}
            name = score(cell,x,minimum,omit)['name']
            assert passed==({name} if name else set())
