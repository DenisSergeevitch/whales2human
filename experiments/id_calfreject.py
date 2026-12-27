"""Chronological #2333 replay on pooled S24G / S01 rows."""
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

root, frozen = map(Path,sys.argv[1:])
source = root/'S01/DominicaCodas.csv'
groups = load(source)
book = root/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(book.read_bytes()).hexdigest()=='832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
assert sha256(frozen.read_bytes()).hexdigest()=='7bee6fdbb1bcfabce84b389dbe17f8b32603f355ff1051799c93bc5339d36733'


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


def decide(cell,x):
    day,*key = cell
    history = defaultdict(list)
    for (k,t,w),batch in groups.items():
        if t<day and k==tuple(key):
            history[w].append(center(batch))
    assert not {'6070','6068'}.intersection(history)
    templates = {w:center(v) for w,v in history.items()}
    for mode,s in [('shape',slice(None,-1)),('duration',slice(-1,None))]:
        pick = gated = ''
        if x and len(templates)>=2:
            ranked = sorted((dist(x[s],a[s]),w) for w,a in templates.items())
            (d,w),(second,_) = ranked[:2]
            if d<second:
                pick = w
                margin = min(dist(templates[w][s],a[s]) for i,a in templates.items() if i!=w)
                if d<margin/2:
                    gated = w
        yield mode,templates,pick,gated


counts = defaultdict(Counter)
for cell,panel,x in queries:
    for mode,templates,pick,gated in decide(cell,x):
        item = counts[mode,cell]
        item[panel] += 1
        item['eligible'] += bool(x)
        item['roster'] = len(templates)
        item['supported'] += bool(x) and len(templates)>=2
        item['offers'] += bool(pick)
        item['kept'] += bool(gated)

expected = Counter()
with frozen.open() as f:
    for r in csv.DictReader(f):
        for mode in ('shape','duration'):
            expected[mode,r['day'],r['unit'],r['kind'],int(r['num']),r['actual'],r[mode]] += 1
observed = Counter()
for (k,d,w),batch in groups.items():
    if d.year==2005:
        continue
    cell = (d,*k)
    for x in batch:
        for mode,templates,pick,gated in decide(cell,x):
            observed[mode,d.isoformat(),*k,w,gated] += 1
            if cell not in cells:
                continue
            item = counts[mode,cell]
            item['named'] += 1
            item['returns'] += w in templates
            item['named_offers'] += bool(pick)
            item['named_kept'] += bool(gated)
            item['correct'] += w==pick
            item['correct_kept'] += w==gated
            item['return_offers'] += w in templates and bool(pick)
            item['return_kept'] += w in templates and bool(gated)
assert expected==observed
fields = ('linked visible eligible supported offers kept named returns named_offers '
          'named_kept correct correct_kept return_offers return_kept').split()


def write(label,rows):
    with (here/f'id-calfreject-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


write('cells',[dict(mode=m,day=d,unit=u,kind=k,n=n,roster=a['roster'],
                    **{j:a[j] for j in fields}) for (m,(d,u,k,n)),a in sorted(counts.items())])
summary = []
for mode in ('shape','duration'):
    for day in ['']+sorted({k[0] for k in cells}):
        for panel in ('all','shared','correct'):
            v = [a for (m,k),a in counts.items() if m==mode and k[0]!=day
                 and (panel=='all' or (a['offers'] and
                       (a['named_offers'] if panel=='shared' else a['correct'])))]
            weighted = sum(a['offers']*a['correct_kept']/a['correct'] for a in v if a['correct'])
            summary.append(dict(mode=mode,omit=day,panel=panel,cells=len(v),
                                **{j:sum(a[j] for a in v) for j in fields},
                                weighted_correct_retention=weighted/sum(a['offers'] for a in v)
                                if panel=='correct' and v else ''))
write('summary',summary)

# Independent check of the half-separation decision. A query lies inside
# at most one open ball. Test all balls without choosing a nearest name.
def squared(a,b):
    return sum((x-y)**2 for x,y in zip(a,b))


for cell,_,x in queries:
    if x is None:
        continue
    for mode,templates,pick,gated in decide(cell,x):
        if len(templates)<2:
            continue
        def select(v):
            return v[:-1] if mode=='shape' else v[-1:]
        winners = {w for w,a in templates.items() if all(
            4*squared(select(x),select(a)) < squared(select(a),select(b))
            for u,b in templates.items() if u!=w)}
        assert winners == ({gated} if gated else set())
