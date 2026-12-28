"""Chronological routing with purged donor control."""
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
    with (here/f'id-calfcontextnull-{label}.csv').open('w',newline='') as f:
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


batches = defaultdict(list)
for day,w,(u,k,n),g,length in rows:
    valid = 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1
    x = tuple(i/sum(g) for i in g) if valid else None
    batches[day].append((w,u,k,n,x))
calendar = sorted(batches)
sizes = {d:sum(bool(x) for w,u,k,n,x in b) for d,b in batches.items()}
assert len(calendar)==78 and min(sizes.values())>1
closest_day = {d:min(reversed(calendar[:j]),key=lambda t:abs(sizes[t]-sizes[d]+1))
               for j,d in enumerate(calendar) if j>=2}


def predict_batch(batch,centroids):
    for w,u,k,n,x in batch:
        yield w,u,k,n,x,closest(x,centroids.get(n,{})) if x else ''


scores = defaultdict(Counter)
pair_count = Counter()
for donor in calendar[:-1]:
    history = defaultdict(lambda:defaultdict(list))
    classes = defaultdict(lambda:defaultdict(list))
    units = defaultdict(Counter)
    days = Counter()
    seen = set()
    for j,day in enumerate(calendar):
        if day==donor:
            continue
        centroids = {n:{t:center(v) for t,v in ref.items()} for n,ref in classes.items()}
        batch = list(predict_batch(batches[day],centroids))
        add_id,add_type,add_unit = defaultdict(list),defaultdict(list),defaultdict(Counter)
        if j>=2 and day>donor:
            assert seen==set(calendar[:j])-{donor}
            profiles = {k:{w:center(v) for w,v in ref.items()} for k,ref in history.items()}
            enrolled = {u for u,n,t in profiles}
            unit_profiles = {u:{f:a/days[u] for f,a in hist.items()} for u,hist in units.items()}
            hist = Counter((n,t) for w,u,k,n,x,t in batch if x)
            borrowed = Counter((n,t) for w,u,k,n,x,t in predict_batch(batches[donor],centroids) if x)
            substitute = predict(borrowed,unit_profiles)
            frequent = mode(days)
            real = {}
            pair = defaultdict(Counter)
            budgets = Counter()
            for w,u,k,n,x,t in batch:
                token = (n,t) if x else None
                if token not in real:
                    others = hist.copy()
                    if x:
                        others[token]-=1
                    real[token] = predict(others,unit_profiles)
                for method,choice in [('real',real[token]),('donor',substitute),('frequent',frequent)]:
                    name = offer(x,choice,n,t,profiles)[1] if choice is not None else ''
                    named = len(w)==4 and w.isdigit() and int(w)>0
                    group = 'named' if named else 'pooled' if w==pool else 'unknown'
                    budgets[method] += bool(name)
                    pair[method,u,group].update(n=1,unit_hit=u==choice,
                        unit_issued=choice is not None,guess_enrolled=choice in enrolled,
                        issued=bool(name),correct=w==name,
                        wrong=named and bool(name) and name!=w,
                        pooled_error=w==pool and bool(name),
                        unscored=group=='unknown' and bool(name))
            for panel in (['all','closest'] if donor==closest_day[day] else ['all']):
                pair_count[panel,day]+=1
                for (method,u,group),v in pair.items():
                    scores[panel,day,u,group,method].update(v)
                    for other in ['donor','frequent']:
                        if method not in ('real',other):
                            continue
                        k = min(budgets['real'],budgets[other])
                        f = k/budgets[method] if budgets[method] else 0
                        scores[panel,day,u,group,method].update(
                            {other+'_'+key:f*v[key] for key in
                             ['issued','correct','wrong','pooled_error','unscored']})
        for w,u,k,n,x,t in batch:
            if x:
                add_unit[u][n,t]+=1
                if k!='NOISE' and w!=pool:
                    add_type[n,k].append(x)
                    if len(w)==4 and w.isdigit() and int(w)>0:
                        add_id[(u,n,k),w].append(x)
        for (n,t),v in add_type.items():
            classes[n][t].append(center(v))
        for (k,w),v in add_id.items():
            history[k][w].append(center(v))
        for u,h in add_unit.items():
            days[u]+=1
            units[u].update(normalize(h))
        seen.add(day)

assert sum(pair_count.values())==sum(range(2,78))+76
records = []
for (panel,d,u,g,m),v in sorted(scores.items()):
    a = pair_count[panel,d]
    assert a==(1 if panel=='closest' else calendar.index(d))
    z = {key:v[key]/a if key in v else '' for key in scores[panel,d,u,g,'real']}
    records.append(dict(panel=panel,day=d,unit=u,group=g,method=m,donors=a,**z))
write('days',records)
summary = []
for panel in ('all','closest'):
    for method in ('real','donor','frequent'):
        subset = [r for r in records if r['panel']==panel and r['method']==method]
        for field in ('all','day','unit','only_unit','only_group'):
            column = field.removeprefix('only_')
            for value in ([''] if field=='all' else sorted({r[column] for r in subset})):
                v = [r for r in subset if field=='all' or (r[column]==value)==field.startswith('only_')]
                by_day = defaultdict(Counter)
                for r in v:
                    by_day[r['day']].update(n=r['n'],hit=r['unit_hit'])
                totals = {k:sum(r[k] for r in v) if v[0][k]!='' else '' for k in z}
                summary.append(dict(panel=panel,method=method,field=field,value=value,
                    days=len(by_day),accuracy=mean(a['hit']/a['n'] for a in by_day.values()),
                    named=sum(r['n'] for r in v if r['group']=='named'),**totals))
write('summary',summary)

# Independent checks on each expected budget and its partition of outcomes.
for panel,d in pair_count:
    group = [r for r in records if r['panel']==panel and r['day']==d]
    for other in ['donor','frequent']:
        money = []
        for method in ('real',other):
            v = [r for r in group if r['method']==method]
            assert sum(r['n'] for r in v)==len(batches[d])
            budget = sum(r[other+'_issued'] for r in v)
            money.append(budget)
            outcomes = sum(r[other+'_'+key] for r in v
                           for key in ['correct','wrong','pooled_error','unscored'])
            assert abs(outcomes-budget)<1e-8
        assert abs(money[0]-money[1])<1e-8
