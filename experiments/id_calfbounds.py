"""Chronological routing with partial identification of missing outcomes."""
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
    with (here/f'id-calfbounds-{label}.csv').open('w',newline='') as f:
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
count_profiles = defaultdict(Counter)
predictions = []
membership = {}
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
    by_count = {u:{f:a/days[u] for f,a in h.items()} for u,h in count_profiles.items()}
    mixed = len({v[1] for v in batch})>1
    add_id,add_type,add_unit = defaultdict(list),defaultdict(list),defaultdict(Counter)
    for i,(w,u,k,n,x,t) in enumerate(batch):
        others = hist.copy()
        if x:
            others[n,t]-=1
        counts = Counter()
        for (c,r),v in others.items():
            counts[c]+=v
        assert counts==Counter(c for j,(_,_,_,c,v,r) in enumerate(batch) if i!=j and v)
        choices = dict(peer_type=predict(others,unit_profiles),peer_count=predict(counts,by_count),
                       own_type=predict(Counter({(n,t):1}),unit_profiles) if x else None,
                       own_count=predict(Counter({n:1}),by_count) if x else None,global_all=None)
        features = range(3,11)
        dense = {a:tuple(mean(h[f]/h.total() for h in earlier) for f in features)
                 for a,earlier in archive.items()}
        for name,h in [('peer_count',counts),('own_count',Counter({n:1}) if x else Counter())]:
            if h:
                check = closest(tuple(h[f]/h.total() for f in features),dense) or None
                assert check==choices[name]
        named = len(w)==4 and w.isdigit() and int(w)>0
        panel = 'named' if named else 'pooled' if w==pool else 'unknown'
        if named:
            assert membership.setdefault(w,u)==u
        names = tuple(offer(x,choice,n,t,profiles)[1] if choice or m=='global_all' else ''
                      for m in ['peer_type','own_type','global_all'] for choice in [choices[m]])
        predictions.append((day,u,w,names))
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
    for u,h in add_unit.items():
        days[u]+=1
        units[u].update(normalize(h))
        counts = Counter()
        for (c,r),v in h.items():
            counts[c]+=v
        count_profiles[u].update(normalize(counts))
        archive[u].append(counts)

assert len(membership)==15 and not {'6070','6068','59871'}.intersection(membership)
assert len(predictions)==4116
for j,target in enumerate([(315,125,107),(483,101,252),(403,65,219)]):
    assert (sum(bool(a[j]) for d,u,w,a in predictions),sum(a[j]==w for d,u,w,a in predictions),
            sum(w in ('0','59871') and bool(a[j]) for d,u,w,a in predictions))==target


def outcomes(w,u,names,scenario):
    if w not in ('0','59871') or (w=='59871' and scenario=='unit_fixed'):
        valid = {w}
    else:
        valid = {'other'}|{name for name in names if name and
                          (scenario=='free' or membership[name]==u)}
    return {(int(names[0]==v)-int(names[1]==v),int(names[0]==v)-int(names[2]==v))
            for v in valid}


def categorize(a,b):
    if a==b:
        return 'same' if a else 'neither'
    return 'different' if a and b else 'peer_only' if a else 'other_only'


summary = []
joint = []
shape = []
for j,opponent in enumerate(['own','global'],1):
    for query in ('0','59871'):
        freq = Counter(categorize(a[0],a[j]) for d,u,w,a in predictions if w==query)
        shape.append(dict(opponent=opponent,query=query,**{k:freq[k] for k in
                          ['neither','same','different','peer_only','other_only']}))
write('overlap',shape)
for scenario in ['free','unit','unit_fixed']:
    records = defaultdict(Counter)
    possible = {(0,0)}
    for d,u,w,names in predictions:
        states = outcomes(w,u,names,scenario)
        if states!={(0,0)}:
            possible = {(a+x,b+y) for a,b in possible for x,y in states}
        for j in (1,2):
            issue = int(bool(names[0]))-int(bool(names[j]))
            values = [state[j-1] for state in states]
            fixed = w not in ('0','59871')
            records[d,u,j].update(issue=issue,low=min(values),high=max(values),
                known=min(values) if fixed else 0,
                peer_possible=not fixed and max(values)>0,other_possible=not fixed and min(values)<0)
    for x in sorted({p[0] for p in possible}):
        ys = sorted(y for a,y in possible if x==a)
        assert len(ys)==max(ys)-min(ys)+1
        joint.append(dict(scenario=scenario,hit_delta_own=x,hit_delta_global_min=min(ys),
                          hit_delta_global_max=max(ys)))
    for j,opponent in enumerate(('own','global'),1):
        for field in ('all','date','unit'):
            for omit in ([''] if field=='all' else sorted({k[int(field=='unit')] for k in records})):
                a = Counter()
                for (d,u,index),v in records.items():
                    if j!=index or (field=='unit' and u==omit) or (field=='date' and d==omit):
                        continue
                    a.update(v)
                assert a['low']==a['known']-a['other_possible']
                assert a['high']==a['known']+a['peer_possible']
                if field=='all':
                    assert min(p[j-1] for p in possible)==a['low']
                    assert max(p[j-1] for p in possible)==a['high']
                    print(scenario,opponent,a)
                summary.append(dict(scenario=scenario,opponent=opponent,field=field,omit=omit,
                                    **a,wrong_min=a['issue']-a['high'],wrong_max=a['issue']-a['low']))
    print('joint',len(possible),'both fewer hits',any(a<0 and b<0 for a,b in possible),
          'both more errors',any(a< -168 and b< -88 for a,b in possible))
write('summary',summary)
write('joint',joint)

assert len({d for d,u,w,a in predictions})==78
for j,name in enumerate(('own','global'),1):
    for scenario in ('free','unit'):
        target = next(r for r in summary if r['field']=='all' and
                      r['scenario']==scenario and r['opponent']==name)
        base = sum((a[0]==w)-(a[j]==w) for d,u,w,a in predictions if w not in ('0','59871'))
        for col,index in [('peer_possible',0),('other_possible',j)]:
            count = sum(1 for d,u,w,a in predictions if w in ('0','59871') and
                        a[index] and a[0]!=a[j] and (scenario=='free' or membership[a[index]]==u))
            assert count==target[col] and base==target['known']

with (here/'id-calfbounds-summary.csv').open() as stream:
    saved=list(csv.DictReader(stream))
assert len(saved)==528
assert all(all(value!='' for key,value in r.items() if key!='omit') for r in saved)
assert len({(r['scenario'],r['opponent'],r['field'],r['omit']) for r in saved})==528
