"""Chronological routing with factorial update schedules."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from math import dist
from pathlib import Path
from statistics import mean
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(path.read_bytes()).hexdigest()=='832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
book = openpyxl.load_workbook(path,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
pool = '6070/6068'
rows = []
copies = Counter()
first = {}
for v in sheet:
    r = dict(zip(header,v))
    day = date(1899,12,30)+timedelta(days=int(r['Date']))
    name = str(r['WhaleID'])
    n = int(r['nClicks'])
    key = (int(r['Unit']),r['CodaName'],n)
    gaps = tuple(round(float(r[f'ICI{i}']),4) for i in range(1,n))
    duration = round(float(r['Length']),4)
    copies[day,gaps]+=1
    first[name] = min(first.get(name,day),day)
    rows.append((day,name,key,gaps,duration))
book.close()
assert len(rows)==4116 and len(first)==18
pool_days = {d for d,w,*_ in rows if w==pool}
assert len(pool_days)==5


def write(label,records):
    with (here/f'id-calfupdate-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def center(v):
    return tuple(map(mean,zip(*v)))

def closest(x,templates):
    if not templates:
        return ''
    ranked = sorted((dist(x,v),k) for k,v in templates.items())
    if len(ranked)>1 and ranked[0][0]==ranked[1][0]:
        return ''
    return ranked[0][1]


def offer(x,unit,n,kind,profiles):
    if x is None:
        return 'invalid',''
    if not kind:
        return 'no_route',''
    roster = profiles.get((unit,n,kind),{})
    if len(roster)<2:
        return 'small',''
    w = closest(x,roster)
    if w and dist(x,roster[w]) < min(dist(roster[w],v) for i,v in roster.items() if i!=w)/2:
        return 'issued',w
    return 'radius',''


def mode(counts):
    if counts:
        winners = [u for u in counts if counts[u]==max(counts.values())]
        if len(winners)==1:
            return winners[0]
    return None


def normalize(hist):
    return {f:n/hist.total() for f,n in hist.items() if n}


def predict(hist,centroids):
    if not hist.total() or not centroids:
        return None
    h = normalize(hist)
    scores = {u:-sum((h.get(k,0)-a.get(k,0))**2 for k in sorted(h.keys()|a.keys()))
              for u,a in centroids.items()}
    return mode(scores)

from copy import deepcopy
from fractions import Fraction
from itertools import product

reference = Path(sys.argv[2])
assert sha256(reference.read_bytes()).hexdigest()=='2484782d34cf944ffd58ee2bfe857fb7b5cd6809059bee19997bd649604ea012'
data = defaultdict(list)
for day,w,(u,k,n),g,length in rows:
    valid = 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1
    data[day].append((w,u,k,n,tuple(i/sum(g) for i in g) if valid else None))
baseline = (defaultdict(dict),defaultdict(dict),defaultdict(list),set())
switches = [''.join(v) for v in product('01',repeat=3)]
results = defaultdict(Counter)


def step(d,state,setting):
    classes,units,history,ids = state
    centroids = {n:{t:center(v) for t,v in ref.items()} for n,ref in classes.items()}
    unit_profiles = {u:{f:a/len(v) for f,a in sum(v,Counter()).items()} for u,v in units.items()}
    profiles = defaultdict(dict)
    for (u,n,t,w),v in history.items():
        profiles[u,n,t][w]=center(v)
    batch = data[d]
    routes = [closest(x,centroids.get(n,{})) if x else '' for w,u,k,n,x in batch]
    h = Counter((n,t) for (w,u,k,n,x),t in zip(batch,routes) if x)
    add_type,add_unit,add_name = defaultdict(list),defaultdict(Counter),defaultdict(list)
    for (w,u,k,n,x),t in zip(batch,routes):
        others = h.copy()
        if x:
            others[n,t]-=1
        choice = predict(others,unit_profiles)
        roster = profiles.get((choice,n,t),{})
        reason,pred = offer(x,choice,n,t,profiles) if choice is not None else ('no_unit','')
        named = len(w)==4 and w.isdigit() and int(w)>0
        panel = 'named' if named else 'pooled' if w==pool else 'unknown'
        metrics = Counter(n=1,unit_absent=u not in units,unit_hit=u==choice,
                          id_absent=named and w not in ids,competitors=len(roster)>=2,
                          true_in_gallery=named and w in roster,correct=pred==w,
                          wrong=named and bool(pred) and pred!=w,
                          pooled_error=w==pool and bool(pred),
                          unscored=panel=='unknown' and bool(pred),issued=bool(pred))
        metrics.update({s:int(reason==s) for s in ('invalid','no_unit','no_route','small','radius')})
        results[setting,d,panel,w].update({k:int(a) for k,a in metrics.items()})
        if x:
            add_unit[u][n,t]+=1
            if k!='NOISE' and w!=pool:
                add_type[n,k].append(x)
                if named:
                    add_name[u,n,k,w].append(x)
    if setting[0]=='1':
        for (n,t),v in add_type.items():
            classes[n].setdefault(t,[]).append(center(v))
    if setting[1]=='1':
        for u,h in add_unit.items():
            units.setdefault(u,[]).append(Counter(normalize(h)))
    if setting[2]=='1':
        for key,v in add_name.items():
            history[key].append(center(v))
            ids.add(key[-1])


for year in sorted({d.year for d in data}):
    for setting in switches:
        state = deepcopy(baseline)
        for day in sorted(d for d in data if d.year==year):
            step(day,state,setting)
        if setting=='111':
            baseline=state
checked = 0
with reference.open() as stream:
    for r in csv.DictReader(stream):
        if r['method']=='peer' and r['support']=='all':
            s = '000' if r['schedule']=='year' else '111'
            v = results[s,date.fromisoformat(r['day']),r['panel'],r['label']]
            assert v and all(v[k]==int({'False':0,'True':1}.get(r[k],r[k])) for k in v),(r,v)
            checked+=1
assert checked==sum(k[0] in ('000','111') for k in results)
print('Verified endpoint groups:',checked)
write('dates',[dict(setting=s,day=d,panel=p,label=w,**v) for (s,d,p,w),v in sorted(results.items())])

totals = defaultdict(Counter)
for (s,d,p,w),v in results.items():
    periods = [str(d.year)]
    if d.year>2005:
        periods += ['later']+['omit_'+str(y) for y in range(2007,2011) if y!=d.year]
        if d!=date(2008,5,4):
            periods.append('omit_20080504')
    for period in periods:
        totals[period,s].update(v)
write('summary',[dict(period=k,setting=s,**v) for (k,s),v in sorted(totals.items())])
effects = []
for period in sorted({p for p,s in totals}):
    base = totals[period,'000']
    terms = {}
    for mask in range(1,8):
        s = f'{mask:03b}'
        v = totals[period,s].copy()
        v.subtract(base)
        for part,values in terms.items():
            if mask&part==part:
                v.subtract(values)
        terms[mask]=v
        effects.append(dict(period=period,measure='term',setting=s,**v))
    averages = []
    for bit,label in [(4,'T'),(2,'U'),(1,'I')]:
        changes = []
        for mask in range(8):
            if bit&mask:
                continue
            before,after = f'{mask:03b}',f'{mask|bit:03b}'
            delta = totals[period,after].copy()
            delta.subtract(totals[period,before])
            changes.append(delta)
            effects.append(dict(period=period,measure=label,setting=before+'-'+after,**delta))
        avg = {k:sum(Fraction(v[k],mask.bit_count()) for mask,v in terms.items() if mask&bit)
               for k in base}
        for k in avg:
            assert avg[k]==sum(Fraction(v[k],6 if i in (1,2) else 3) for i,v in enumerate(changes))
        averages.append(avg)
        effects.append(dict(period=period,measure='average',setting=label,**avg))
    assert all(sum(a[k] for a in averages)==totals[period,'111'][k]-base[k] for k in base)
write('effects',effects)
