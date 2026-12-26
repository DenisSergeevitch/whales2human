"""Chronological routing with agreement of unit routes."""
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
    with (here/f'id-calfconsensus-{label}.csv').open('w',newline='') as f:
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
    for schedule,decisions,(templates,type_model,*_) in [('daily',daily,current),('year',yearly,frozen)]:
        peer = [a['peer'][2] for a in decisions]
        own = [a['own'][2] for a in decisions]
        agreed = [p if p==q else '' for p,q in zip(peer,own)]
        quota = sum(bool(p) for p in agreed)
        ranking = []
        for i,p in enumerate(peer):
            if not p:
                continue
            w,u,k,n,x = batch[i]
            route = closest(x,type_model.get(n,{}))
            unit = decisions[i]['peer'][0]
            roster = templates[unit,n,route]
            radius = min(dist(roster[p],z) for name,z in roster.items() if name!=p)/2
            ratio = dist(roster[p],x)/radius
            assert ratio<1
            ranking.append((ratio,gaps[i],i))
        keep = {i for ratio,g,i in sorted(ranking)[:quota]}
        ranked = [p if i in keep else '' for i,p in enumerate(peer)]
        assert len(keep)==quota
        # Independent cutoff check using squared distances and a candidate rank count.
        direct = {}
        for i,p in enumerate(peer):
            if p:
                w,u,k,n,x = batch[i]
                t = closest(x,type_model.get(n,{}))
                library = templates[decisions[i]["peer"][0],n,t]
                def squared(v):
                    return sum((a-b)**2 for a,b in zip(v,library[p]))
                direct[i] = (4*squared(x)/min(squared(v) for j,v in library.items() if j!=p),gaps[i])
        assert keep=={i for i,v in direct.items() if sum(y<v for y in direct.values())<quota}
        assert all(not p or p==q for p,q in zip(agreed,own))
        for method,offers in [('peer',peer),('own',own),('agreement',agreed),('ranked',ranked)]:
            for i,(p,(w,u,k,n,x)) in enumerate(zip(offers,batch)):
                named = len(w)==4 and w.isdigit() and int(w)>0
                panel = 'named' if named else 'pooled' if w==pool else 'unknown'
                metrics = dict(n=1,named=named,issued=bool(p),correct=p==w,
                               wrong=named and bool(p) and p!=w,
                               pooled_error=w==pool and bool(p),
                               unscored=panel=='unknown' and bool(p),
                               first=named and d==first[w] and bool(p),
                               overlap=bool(p and agreed[i] and ranked[i]),
                               retained=bool(p and p==peer[i] and p==w))
                results[schedule,method,d,w].update({k:int(a) for k,a in metrics.items()})


def rates(v):
    count = v['correct']+v['wrong']
    assert v['issued']==count+v['pooled_error']+v['unscored']
    return dict(**v,coverage=v['issued']/v['n'] if v['n'] else '',
                precision=v['correct']/count if count else '',
                lower=v['correct']/v['issued'] if v['issued'] else '',
                upper=(v['correct']+v['unscored'])/v['issued'] if v['issued'] else '')


write('days',[dict(schedule=s,method=m,day=d,label=w,**rates(v))
              for (s,m,d,w),v in sorted(results.items())])
summary = []
for s in ('daily','year'):
    for m in ('peer','own','agreement','ranked'):
        cases = {(d,w):v for (a,b,d,w),v in results.items() if a==s and b==m}
        for period in ('all','later','2005'):
            panel = {(d,w):v for (d,w),v in cases.items() if period=='all' or
                     (d.year>2005 if period=='later' else d.year==2005)}
            for field in (['all','day','name'] if period!='2005' else ['all']):
                values = [''] if field=='all' else sorted({d for d,w in panel}) if field=='day' else sorted(
                    {w for d,w in panel if len(w)==4 and w.isdigit()})
                for omit in values:
                    counts = Counter()
                    for (d,w),v in panel.items():
                        if omit not in (d,w):
                            counts.update(v)
                    summary.append(dict(schedule=s,method=m,period=period,field=field,omit=omit,**rates(counts)))
write('summary',summary)
for s,m,h,e,p in [('daily','peer',95,63,0),('year','peer',66,49,1),
                  ('daily','own',71,110,0),('year','own',66,106,2)]:
    z=next(r for r in summary if (r['schedule'],r['method'],r['period'],r['field'])==(s,m,'later','all'))
    assert (z['correct'],z['wrong'],z['pooled_error'])==(h,e,p)
