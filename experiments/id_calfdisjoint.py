"""Chronological routing with disjoint click counts."""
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
    with (here/f'id-calfdisjoint-{label}.csv').open('w',newline='') as f:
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

import numpy as np

rng = np.random.default_rng(2517)
draws = 512
history = defaultdict(lambda:defaultdict(list))
classes = defaultdict(lambda:defaultdict(list))
records = {}
for day in sorted({r[0] for r in rows}):
    profiles = {k:{w:center(v) for w,v in ref.items()} for k,ref in history.items()}
    centroids = {n:{t:center(v) for t,v in ref.items()} for n,ref in classes.items()}
    batch = []
    add_id,add_type = defaultdict(list),defaultdict(list)
    for d,w,(u,k,n),g,length in rows:
        if d!=day:
            continue
        valid = 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1
        x = tuple(i/sum(g) for i in g) if valid else None
        t = closest(x,centroids.get(n,{})) if x else ''
        names = {choice:offer(x,choice,n,t,profiles)[1] for choice in [None,3,4,8]}
        batch.append((w,u,n,(n,t) if x else None,names))
        if x and k!='NOISE' and w!=pool:
            add_type[n,k].append(x)
            if len(w)==4 and w.isdigit() and int(w)>0:
                for choice in (u,None):
                    add_id[(choice,n,k),w].append(x)
    for (n,t),v in add_type.items():
        classes[n][t].append(center(v))
    for (key,w),v in add_id.items():
        history[key][w].append(center(v))
    records[day]=batch
assert {u for u,n,t in history if u is not None}=={3,4,8}
features = sorted({f for batch in records.values() for w,u,n,f,names in batch if f})


def thin(hist,k):
    samples = rng.multivariate_hypergeometric(hist,k,size=draws)
    assert np.all(samples.sum(axis=1)==k)
    return samples/k


def choose(h,p):
    if not p:
        return np.zeros(draws,dtype=int)
    names = np.array(sorted(p))
    costs = np.stack([np.square(h-p[u]).sum(axis=1) for u in names])
    winner = names[costs.argmin(axis=0)]
    winner[(costs==costs.min(axis=0)).sum(axis=0)>1] = 0
    return winner


def votes(hist):
    return np.array([hist[f] for f in features])


def exact_choice(hist,p):
    return predict(hist,p) or 0


past = defaultdict(Counter)
seen = Counter()
reduced = defaultdict(Counter)
sim = {}
support = Counter()
results = defaultdict(lambda:np.zeros((draws,7),dtype=int))
columns = ['n','unit_issued','unit_hit','issued','hit','wrong','pooled_error']
for d,batch in sorted(records.items()):
    hist = Counter(f for w,u,n,f,names in batch if f)
    mixed = len({u for w,u,n,f,names in batch})>1
    original = {u:{f:a/seen[u] for f,a in v.items()} for u,v in past.items()}
    cache = {}
    add = defaultdict(Counter)
    for w,u,n,f,names in batch:
        if (n,f) not in cache:
            peers = hist.copy()
            if f:
                peers[f]-=1
            rest = Counter({g:v for g,v in peers.items() if g[0]!=n})
            k = rest.total()
            profiles = {i:{g:a/support[c,i] for g,a in v.items()}
                        for (c,i),v in reduced.items() if c==n}
            random_profiles = {i:v/support[c,i] for (c,i),v in sim.items() if c==n}
            random = choose(thin(votes(peers),k),random_profiles) if k else np.zeros(draws,int)
            cache[n,f] = k,dict(original=exact_choice(peers,original),
                                disjoint=exact_choice(rest,profiles),random=random,global_all=0)
        k,choices = cache[n,f]
        named = len(w)==4 and w.isdigit() and int(w)>0
        labels = ['all','mixed' if mixed else 'single','count_'+str(n),
                  'peers' if k else 'empty','named' if named else 'pooled' if w==pool else 'unknown']
        if named and d==first[w]:
            labels.append('first')
        for method,choice in choices.items():
            choice = np.asarray(choice)
            if method=='global_all':
                issued = np.full(draws,bool(names[None]))
                hit = np.full(draws,names[None]==w)
            else:
                issued = np.isin(choice,[i for i in (3,4,8) if names[i]])
                hit = np.isin(choice,[i for i in (3,4,8) if names[i]==w])
            a = np.broadcast_arrays(np.ones(draws,int),choice!=0,choice==u,issued,hit,
                                    named & issued & ~hit,(w==pool) & issued)
            data = np.column_stack(a)
            for label in labels:
                results[method,label,d] += data
        if f:
            add[u][f]+=1
    for u,h in sorted(add.items()):
        past[u].update(normalize(h))
        seen[u]+=1
        for n in range(3,11):
            other = Counter({f:v for f,v in h.items() if f[0]!=n})
            k = other.total()
            if k:
                reduced[n,u].update(normalize(other))
                support[n,u]+=1
                sim[n,u] = sim.get((n,u),0)+thin(votes(h),k)

summary = []
dates = []
for m,l in sorted({(m,l) for m,l,d in results}):
    series = {d:v for (a,b,d),v in results.items() if a==m and b==l}
    for d,v in series.items():
        dates.append(dict(method=m,panel=l,day=d,**dict(zip(columns,v.mean(axis=0)))))
    count = sum(series.values())
    accuracy = sum(v[:,2]/v[:,0] for v in series.values())
    for omit in ['']+(sorted(series) if l=='all' else []):
        v = count-series[omit] if omit else count
        acc = accuracy-series[omit][:,2]/series[omit][:,0] if omit else accuracy
        days = len(series)-bool(omit)
        a = np.column_stack([v,acc/days])
        for stat,line in [('mean',a.mean(axis=0)),('q025',np.quantile(a,.025,axis=0)),
                          ('q975',np.quantile(a,.975,axis=0))]:
            if stat=='mean' or (m=='random' and not omit):
                summary.append(dict(method=m,panel=l,omit=omit,days=days,stat=stat,
                                    **dict(zip(columns+['day_accuracy'],line))))
write('summary',summary)
write('days',dates)
for mode,expected in [('original',[4116,4107,1163,315,125,83,0]),
                      ('global_all',[4116,0,0,403,65,111,8])]:
    assert np.all(sum(results[mode,'all',d] for d in records)==expected)

# Rebuild the disjoint rule directly from earlier rows, one count at a time.
for n in range(3,11):
    archive = defaultdict(list)
    for d,batch in sorted(records.items()):
        h = Counter(f for w,u,c,f,names in batch if f and c!=n)
        templates = {u:center(v) for u,v in archive.items()}
        selected = closest(votes(h)/h.total(),templates) if h else ''
        target = [(w,names) for w,u,c,f,names in batch if c==n]
        if target:
            hits = sum(names.get(selected,'')==w for w,names in target)
            assert hits==results['disjoint','count_'+str(n),d][0,4]
        for unit in {u for w,u,c,f,names in batch}:
            v = Counter(f for w,u,c,f,names in batch if f and c!=n and u==unit)
            if v:
                archive[unit].append(votes(v)/v.total())
