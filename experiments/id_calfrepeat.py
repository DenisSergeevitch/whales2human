"""Conditional repeat errors across fixed historical unit and type rosters."""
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


from itertools import combinations
from math import comb

for (k,d,w),batch in groups.items():
    if (d,*k) in cells:
        queries.extend(((d,*k),w,x) for x in batch)
assert len(queries)==273

def decide(cell,x):
    day,*key = cell
    history = defaultdict(list)
    counts = Counter()
    for (k,t,w),batch in groups.items():
        if t<day and k==tuple(key):
            history[w].append(center(batch))
            counts[w] += len(batch)
    assert not {'6070','6068'}.intersection(history)
    templates = {w:center(v)[:-1] for w,v in history.items()}
    picks = dict(shape='',gated='',frequent='')
    if x and len(templates)>=2:
        ranked = sorted((dist(x[:-1],a),w) for w,a in templates.items())
        (d,w),(second,_) = ranked[:2]
        if d<second:
            picks['shape'] = w
            margin = min(dist(templates[w],a) for i,a in templates.items() if i!=w)
            if d<margin/2:
                picks['gated'] = w
        top = counts.most_common(2)
        if top[0][1]>top[1][1]:
            picks['frequent'] = top[0][0]
    return counts,picks


def write(label,rows):
    with (here/f'id-calfrepeat-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def expected(left,right):
    return sum(left[i]*right[i] for i in left)/(left.total()*right.total())


def uniform(left,right):
    return len(left.keys() & right.keys())/(len(left)*len(right))


def listing(counter):
    return ' '.join(f'{w}={n}' for w,n in sorted(counter.items()))


panels = defaultdict(list)
for cell,label,x in queries:
    day,unit,kind,n = cell
    roster,picks = decide(cell,x)
    truth = label if label.isdigit() else 'pooled'
    panel = 'named' if truth.isdigit() else 'pooled'
    for mode,name in picks.items():
        panels[mode,panel,truth,kind,n,day].append((roster,name))

daily = []
index_groups = defaultdict(dict)
for (mode,panel,truth,kind,n,day),values in sorted(panels.items()):
    wrong = Counter(w for _,w in values if w and w!=truth)
    correct = sum(w==truth for _,w in values)
    counts = values[0][0]
    rivals = Counter({w:c for w,c in counts.items() if w!=truth})
    pairs = comb(wrong.total(),2)
    same = sum(comb(nw,2) for nw in wrong.values())
    assert same==sum(a==b for a,b in combinations(wrong.elements(),2))
    item = dict(mode=mode,panel=panel,truth=truth,kind=kind,clicks=n,day=day,
                queries=len(values),roster=listing(counts),correct=correct,errors=wrong.total(),
                predictions=listing(wrong),pairs=pairs,same=same,
                rate=same/pairs if pairs else '',
                frequency=expected(rivals,rivals) if pairs else '',
                uniform=uniform(rivals,rivals) if pairs else '')
    daily.append(item)
    index_groups[mode,panel,truth,kind,n][day] = (wrong,correct,rivals)
write('daily',daily)

cross = []
coverage = []
for (mode,panel,truth,kind,n),v in sorted(index_groups.items()):
    repeated = Counter()
    correct_days = 0
    for wrong,correct,rivals in v.values():
        repeated.update(wrong.keys())
        correct_days += correct>0
    coverage.append(dict(mode=mode,panel=panel,truth=truth,kind=kind,clicks=n,days=len(v),
                         issued_days=sum(bool(w or c) for w,c,r in v.values()),
                         wrong_days=sum(bool(w) for w,c,r in v.values()),correct_days=correct_days,
                         repeated=listing(Counter({w:k for w,k in repeated.items() if k>=2}))))
    for a,b in combinations(sorted(v),2):
        x,_,left = v[a]
        y,_,right = v[b]
        pairs = x.total()*y.total()
        if not pairs:
            continue
        same = sum(x[w]*y[w] for w in x)
        assert same==sum(u==w for u in x.elements() for w in y.elements())
        cross.append(dict(mode=mode,panel=panel,truth=truth,kind=kind,clicks=n,
                          day1=a,day2=b,pairs=pairs,same=same,
                          names=' '.join(sorted(x.keys()&y.keys())),
                          frequency=pairs*expected(left,right),uniform=pairs*uniform(left,right)))
write('cross',cross)
write('coverage',coverage)

summary = []
for mode in ('shape','gated','frequent'):
    for panel in ('pooled','named'):
        rows = [r for r in daily if r['mode']==mode and r['panel']==panel]
        for field in ('all','day','kind'):
            for omit in ([''] if field=='all' else sorted({r[field] for r in rows})):
                v = [r for r in rows if field=='all' or r[field]!=omit]
                g = [r for r in v if r['pairs']]
                summary.append(dict(mode=mode,panel=panel,field=field,omit=omit,
                                    **{k:sum(r[k] for r in v) for k in
                                       ('queries','correct','errors','pairs','same')},groups=len(g),
                                    **{k:mean(r[k] for r in g) if g else '' for k in
                                       ('rate','frequency','uniform')},
                                    **{'expected_'+k:sum(r['pairs']*r[k] for r in g)
                                       for k in ('frequency','uniform')}))
write('summary',summary)
