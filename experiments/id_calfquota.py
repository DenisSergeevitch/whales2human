"""Equal-quota historical nearest-template comparison. Input rules from calf-rejection."""
from collections import Counter, defaultdict
from datetime import datetime, date, timedelta
from hashlib import sha256
from fractions import Fraction
from math import dist, comb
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
raw_gaps = {}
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
    if valid: raw_gaps[day,unit,kind,n,x] = tuple(gaps)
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
        pick,ratio = "",float("inf")
        if x and len(templates)>=2:
            ranked = sorted((dist(x[s],a[s]),w) for w,a in templates.items())
            (d,w),(second,_) = ranked[:2]
            if d<second:
                pick = w
                margin = min(dist(templates[w][s],a[s]) for i,a in templates.items() if i!=w)
                if margin:
                    ratio = 2*d/margin
        yield mode,templates,pick,ratio




def law(values,k):
    """Integer counts under sampling without replacement from -1/0/+1."""
    a,b,c = (values.count(x) for x in (-1,0,1))
    out = Counter()
    for i in range(min(a,k)+1):
        for j in range(min(c,k-i)+1):
            if k-i-j<=b:
                out[j-i] += comb(a,i)*comb(c,j)*comb(b,k-i-j)
    assert out.total()==comb(len(values),k)
    return out


# Independent check of selection law on every nonempty quota, via
# individual inclusion/exclusion rather than grouped hypergeometrics.
def check_law(values,k):
    ways = [Counter() for _ in range(k+1)]
    ways[0][0] = 1
    for v in values:
        for j in range(k,0,-1):
            for point,size in ways[j-1].items():
                ways[j][point+v] += size
    assert ways[k]==law(values,k)


def convolve(x,y):
    z = Counter()
    for a,m in x.items():
        for b,n in y.items():
            z[a+b] += m*n
    return z


def write(label,rows):
    with (here/f'id-calfquota-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


for key_data, rows in index.items():
    d,n,duration,*v = key_data
    gaps = v[:n-1]
    for r in rows:
        cell = (d,r['Unit'],r['CodaType'],n)
        if cell in cells and len(r['IDN'])==4 and min(gaps)>0:
            x = (*[a/sum(gaps) for a in gaps],duration)
            raw_gaps[(*cell,x)] = tuple(gaps)
for (key_data,d,w),batch in groups.items():
    if (d,*key_data) in cells:
        queries.extend(((d,*key_data),w,x) for x in batch)
assert len(queries)==273

modes = ['shape','duration']
metrics = ['correct','wrong_named','wrong_return','wrong_new','wrong_pooled']
records = []
distributions = {}
for cell in sorted(cells):
    day,unit,kind,n = cell
    panel = [(label,x) for k,label,x in queries if k==cell]
    pool = {}
    for label,x in panel:
        forecasts = {m:(pick,ratio) for m,templates,pick,ratio in decide(cell,x)}
        if not all(pick for pick,ratio in forecasts.values()):
            continue
        gaps = raw_gaps[(*cell,x)]
        assert gaps not in pool
        roster = next(decide(cell,x))[1]
        pool[gaps] = (forecasts,label,label in roster)
    offers = {m:sum(v[0][m][1]<1 for v in pool.values()) for m in modes}
    k = min(offers.values())
    record = dict(day=day,kind=kind,clicks=n,queries=len(panel),supported=len(pool),
                  shape=offers['shape'],duration=offers['duration'],K=k)
    counts, chosen = {}, {}
    for m in modes:
        chosen[m] = set(sorted(pool,key=lambda g:(pool[g][0][m][1],g))[:k])
        for g,(forecast,label,known) in pool.items():
            pooled = label in ('visible','linked')
            hit = forecast[m][0]==label
            counts[m,g] = dict(correct=hit,wrong_named=not hit and not pooled,
                               wrong_return=known and not hit,wrong_new=not pooled and not known,
                               wrong_pooled=pooled)
        for metric in metrics:
            name = m+'_'+metric
            record[name] = sum(counts[m,g][metric] for g in chosen[m])
            values = [counts[m,g][metric] for g in pool]
            check_law(values,k)
            distributions[day,kind,n,name] = law(values,k)
        assert sum(record[m+'_'+f] for f in ('correct','wrong_named','wrong_pooled'))==k
    record['delta'] = record['shape_correct']-record['duration_correct']
    record['overlap'] = len(chosen['shape'] & chosen['duration'])
    delta = [counts['shape',g]['correct']-counts['duration',g]['correct'] for g in pool]
    check_law(delta,k)
    distributions[day,kind,n,'delta'] = law(delta,k)
    records.append(record)
write('cells',records)
assert [sum(r[f] for r in records) for f in ('supported','shape','duration')]==[195,26,86]

summary = []
for field in ('all','day','kind'):
    for omit in ([''] if field=='all' else sorted({r[field] for r in records})):
        selected = [r for r in records if field=='all' or r[field]!=omit]
        for metric in ['delta']+[m+'_'+f for m in modes for f in metrics]:
            obs = sum(r[metric] for r in selected)
            distn = Counter({0:1})
            for r in selected:
                distn = convolve(distn,distributions[r['day'],r['kind'],r['clicks'],metric])
            total = distn.total()
            expectation = Fraction(sum(x*y for x,y in distn.items()),total)
            low = Fraction(sum(y for x,y in distn.items() if x<=obs),total)
            high = Fraction(sum(y for x,y in distn.items() if x>=obs),total)
            summary.append(dict(field=field,omit=omit,K=sum(r['K'] for r in selected),
                                metric=metric,observed=obs,expected=expectation,lower=low,upper=high,
                                mean=float(expectation),low=float(low),high=float(high)))
write('summary',summary)
