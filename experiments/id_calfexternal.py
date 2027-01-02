"""Chronological routing with additional S01 name checks."""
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
    with (here/f'id-calfexternal-{label}.csv').open('w',newline='') as f:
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


def score(batch,snapshot):
    profiles,centroids,units,ids,cutoff = snapshot
    routes = [closest(x,centroids.get(n,{})) if x else '' for w,u,k,n,x in batch]
    h = Counter((n,t) for (w,u,k,n,x),t in zip(batch,routes) if x)
    output = []
    for (w,u,k,n,x),t in zip(batch,routes):
        others = h.copy()
        if x:
            others[n,t]-=1
        choices = dict(peer=predict(others,units),
                       own=predict(Counter({(n,t):1}),units) if x else None,
                       local=u,global_all=None)
        decisions = {}
        for m,choice in choices.items():
            roster = profiles.get((choice,n,t),{})
            if choice is None and m!='global_all':
                reason,pred = 'no_unit',''
                roster = {}
            else:
                reason,pred = offer(x,choice,n,t,profiles)
            supported = bool(x and t and len(roster)>=2)
            decisions[m] = (choice,reason,pred,supported,w in roster,u in units,w in ids)
        output.append(decisions)
    return output,routes


history = defaultdict(lambda:defaultdict(list))
classes = defaultdict(lambda:defaultdict(list))
units = defaultdict(Counter)
days = Counter()
ids = set()
archive = {}
last = None
results = defaultdict(Counter)
forecasts = []
for d in sorted({r[0] for r in rows}):
    profiles = {k:{w:center(v) for w,v in ref.items()} for k,ref in history.items()}
    centroids = {n:{t:center(v) for t,v in ref.items()} for n,ref in classes.items()}
    unit_profiles = {u:{f:a/days[u] for f,a in hist.items()} for u,hist in units.items()}
    current = (profiles,centroids,unit_profiles,frozenset(ids),last)
    frozen = archive.setdefault(d.year,current)
    assert frozen[-1] is None or frozen[-1].year<d.year
    batch = []
    gaps = []
    for day,w,(u,k,n),g,length in rows:
        if day==d:
            valid = 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1
            gaps.append(g)
            batch.append((w,u,k,n,tuple(i/sum(g) for i in g) if valid else None))
    daily,routes = score(batch,current)
    yearly,_ = score(batch,frozen)
    if current is frozen:
        assert daily==yearly
    add_id,add_type,add_unit = defaultdict(list),defaultdict(list),defaultdict(Counter)
    for (w,u,k,n,x),t,a,b in zip(batch,routes,daily,yearly):
        named = len(w)==4 and w.isdigit() and int(w)>0
        panel = 'named' if named else 'pooled' if w==pool else 'unknown'
        if x:
            add_unit[u][n,t]+=1
            if k!='NOISE' and w!=pool:
                add_type[n,k].append(x)
                if named:
                    ids.add(w)
                    for scope in (u,None):
                        add_id[(scope,n,k),w].append(x)
    for (n,t),v in add_type.items():
        classes[n][t].append(center(v))
    for (key,w),v in add_id.items():
        history[key][w].append(center(v))
    for u,h in add_unit.items():
        days[u]+=1
        units[u].update(normalize(h))
    last=d
    for i,((w,u,k,n,x),a,b) in enumerate(zip(batch,daily,yearly)):
        forecasts.append((d,w,u,n,a,b))

from datetime import datetime
from itertools import groupby
root = Path(sys.argv[1])


def key(r, workbook):
    d = (date(1899,12,30)+timedelta(days=int(r['Date'])) if workbook else
         datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date())
    return (d, int(r['nClicks']), round(float(r['Length' if workbook else 'Duration']),4),
            tuple(round(float(r[f'ICI{i}'] or 0),4) for i in range(1,10)))


s01 = root/'S01/DominicaCodas.csv'
assert sha256(s01.read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
lookup = defaultdict(list)
earliest = {}
with s01.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['Date'][-4:]<='2010':
            key_data = key(r,False)
            lookup[key_data].append(r)
            earliest[r['IDN']] = min(earliest.get(r['IDN'],key_data[0]),key_data[0])
book = openpyxl.load_workbook(path,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
data = sorted([dict(zip(header,v)) for v in sheet],key=lambda r:r['Date'])
book.close()
freq = Counter(key(r,True) for r in data)
unit = {i+1:u for i,u in enumerate('ADFJNRTUV')}
member = {}
for d,w,u,n,a,b in forecasts:
    if len(w)==4 and w.isdigit():
        assert member.setdefault(w,u)==u
assert len(member)==15
cases = []
for (d,w,u,n,a,b),r in zip(forecasts,data,strict=True):
    k = key(r,True)
    assert (d,u,w,n)==(k[0],int(r['Unit']),str(r['WhaleID']),k[1])
    if w=='0':
        assert freq[k]==len(lookup[k])==1 and unit[u]==lookup[k][0]['Unit']
        s = lookup[k][0]['IDN']
        if len(s)==4 and s.isdigit() and int(s)>0:
            assert s not in member
            cases.append(('extra',d,u,n,s,a,b))
    elif w in member and d==first[w]:
        cases.append(('first',d,u,n,w,a,b))
assert Counter(v[0] for v in cases)=={'extra':82,'first':242}
assert sum(any(a[m][2] for m in ['peer','own','global_all']) for p,d,u,n,s,a,b in cases if p=='extra')==31
common = set.intersection(*[{(d,u,n) for p,d,u,n,*_ in cases if p==q} for q in ['extra','first']])
details = defaultdict(Counter)
summary = defaultdict(Counter)
support = defaultdict(set)
for p,d,u,n,s,a,b in cases:
    for sched,decisions in [('daily',a),('year',b)]:
        enrolled = any(member[w]==u for w in member if any(
            t<d and (sched=='daily' or t.year<d.year) and k==w and typ!='NOISE'
            and copies[t,g]==1 and min(g)>0 and length>0 and 3<=c<=10
            for t,k,(v,typ,c),g,length in rows))
        labels = ['all','covered_unit' if u in member.values() else 'outside_unit',
                  'unit_history' if decisions['local'][5] else 'no_unit_history',
                  'has_name' if enrolled else 'no_names',
                  'local_support' if decisions['local'][3] else 'no_local_support']
        if (d,u,n) in common:
            labels.append('matched')
        if p=='extra' and d==earliest[s]:
            labels.append('earliest')
        for m in ['peer','own','global_all','local','consensus']:
            if m=='consensus':
                left,right = decisions['peer'],decisions['own']
                ready = left[3] and right[3]
                pred = left[2] if left[2]==right[2] else ''
                reason = 'issued' if pred else 'disagree' if ready else 'unavailable'
            else:
                choice,reason,pred,ready,*_ = decisions[m]
            assert pred!=s
            metrics = dict(n=1,supported=int(ready),wrong=int(bool(pred)),
                           cross=int(bool(pred) and member[pred]!=u),abstain=int(not pred),
                           **{k:int(reason==k) for k in ('invalid','no_unit','no_route','small',
                                                        'radius','disagree','unavailable')})
            details[sched,p,m,d,unit[u],s].update(metrics)
            for label in labels:
                group = (sched,p,m,label)
                summary[group].update(metrics)
                support[group].add((d,s))
write('details',[dict(schedule=z,panel=p,method=m,day=d,unit=u,name=w,**v)
                for (z,p,m,d,u,w),v in sorted(details.items())])
write('summary',[dict(schedule=z,panel=p,method=m,subset=l,
                      days=len({d for d,w in support[z,p,m,l]}),
                      names=len({w for d,w in support[z,p,m,l]}),**v)
                 for (z,p,m,l),v in sorted(summary.items())])
print('Shared day, unit and count',common)

# Check the additional links directly on unrounded measurements and
# reconstruct total issues by disjoint daily membership patterns.
patterns = Counter()
for (d,w,u,n,a,b),r in zip(forecasts,data,strict=True):
    if w!='0':
        continue
    (matched,) = lookup[key(r,True)]
    identity = matched['IDN']
    if not (len(identity)==4 and identity.isdigit() and int(identity)):
        continue
    fields = [f'ICI{i}' for i in range(1,10)]
    assert max(abs(float(r[k])-float(matched[j])) for k,j in
               [('Length','Duration')]+[(i,i) for i in fields])<1e-12
    patterns[tuple(m for m in ['peer','own','global_all'] if a[m][2])] += 1
assert patterns.total()==82 and patterns[()]==51
assert all(v['wrong']+v['abstain']==v['n'] for v in details.values())
print(patterns)
