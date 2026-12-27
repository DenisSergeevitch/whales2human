"""Chronological routing with mixed-day context."""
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
    with (here/f'id-calfcontext-{label}.csv').open('w',newline='') as f:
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


history = defaultdict(lambda:defaultdict(list))
classes = defaultdict(lambda:defaultdict(list))
units = defaultdict(Counter)
days = Counter()
last = None
daily = defaultdict(Counter)
archive = defaultdict(list)
for day in sorted({r[0] for r in rows}):
    profiles = {k:{w:center(v) for w,v in ref.items()} for k,ref in history.items()}
    centroids = {n:{t:center(v) for t,v in ref.items()} for n,ref in classes.items()}
    unit_profiles = {u:{f:a/days[u] for f,a in hist.items()} for u,hist in units.items()}
    batch = []
    hist = Counter()
    for d,w,(u,k,n),g,length in rows:
        if d!=day:
            continue
        valid = 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1
        x = tuple(i/sum(g) for i in g) if valid else None
        t = closest(x,centroids.get(n,{})) if x else ''
        batch.append((w,u,k,n,x,t))
        if x:
            hist[n,t]+=1
    # Independent dense replay from stored historical histograms.
    features = sorted(set(hist).union(*(h.keys() for past in archive.values() for h in past)))
    dense = {u:center([tuple(h[k]/h.total() for k in features) for h in past])
             for u,past in archive.items()}
    mixed = len({v[1] for v in batch})>1
    add_id,add_type,add_unit = defaultdict(list),defaultdict(list),defaultdict(Counter)
    for i,(w,u,k,n,x,t) in enumerate(batch):
        others = hist.copy()
        if x:
            others[n,t]-=1
        assert others.total()==hist.total()-int(bool(x))
        predicted = predict(others,unit_profiles)
        rebuilt = Counter((c,r) for j,(_,_,_,c,v,r) in enumerate(batch) if i!=j and v)
        assert others==rebuilt
        if rebuilt:
            target = tuple(rebuilt[k]/rebuilt.total() for k in features)
            assert predicted==(closest(target,dense) or None)
        named = len(w)==4 and w.isdigit() and int(w)>0
        panel = 'named' if named else 'pooled' if w==pool else 'unknown'
        subsets = ['all',panel,'mixed' if mixed else 'single','seen' if u in units else 'unseen']
        if named and first[w]==day:
            subsets.append('first')
        if mixed:
            subsets.append('mixed_'+panel)
        for method,choice in [('context',predicted),('frequent',mode(days)),('last',last),
                              ('local',u),('global',None)]:
            if method!='global' and choice is None:
                reason,pred = 'no_unit',''
            else:
                reason,pred = offer(x,choice,n,t,profiles)
            values = Counter(n=1,unit_issued=choice is not None,unit_hit=u==choice,
                             without_peers=not others.total(),issued=bool(pred),hit=pred==w,
                             named_error=named and bool(pred) and pred!=w,
                             pooled_error=w==pool and bool(pred),unscored=panel=='unknown' and bool(pred),
                             small=reason=='small',radius=reason=='radius')
            for label in subsets:
                daily[method,label,day].update(values)
        if x:
            add_unit[u][n,t]+=1
            if k!='NOISE' and w!=pool:
                add_type[n,k].append(x)
                if named:
                    for scope in (u,None):
                        add_id[(scope,n,k),w].append(x)
    for (n,t),v in add_type.items():
        classes[n][t].append(center(v))
    for (key,w),v in add_id.items():
        history[key][w].append(center(v))
    if add_unit:
        last = mode({u:h.total() for u,h in add_unit.items()})
    for u,h in add_unit.items():
        archive[u].append(h)
        days[u]+=1
        units[u].update(normalize(h))

write('days',[dict(method=m,panel=l,day=d,**v) for (m,l,d),v in sorted(daily.items())])
summary = []
for m,l in sorted({(m,l) for m,l,d in daily}):
    groups = {d:v for (a,b,d),v in daily.items() if a==m and b==l}
    for omit in ['']+sorted(groups):
        keep = [v for d,v in groups.items() if d!=omit]
        totals = Counter({key:0 for key in next(iter(groups.values()))})
        for v in keep:
            totals.update(v)
        acc = mean(v['unit_hit']/v['n'] for v in keep) if keep and m!='global' else ''
        summary.append(dict(method=m,panel=l,omit=omit,days=len(keep),**totals,day_accuracy=acc))
        if not omit and l=='all' and m in ('local','global'):
            assert (totals['hit'],totals['named_error'],totals['pooled_error'],totals['issued'])==(
                (139,85,5,247) if m=='local' else (65,111,8,403))
write('summary',summary)
