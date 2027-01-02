"""Chronological routing with season-start model."""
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
    with (here/f'id-calfseason-{label}.csv').open('w',newline='') as f:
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
    for day,w,(u,k,n),g,length in rows:
        if day==d:
            valid = 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1
            batch.append((w,u,k,n,tuple(i/sum(g) for i in g) if valid else None))
    daily,routes = score(batch,current)
    yearly,_ = score(batch,frozen)
    if current is frozen:
        assert daily==yearly
    add_id,add_type,add_unit = defaultdict(list),defaultdict(list),defaultdict(Counter)
    for (w,u,k,n,x),t,a,b in zip(batch,routes,daily,yearly):
        named = len(w)==4 and w.isdigit() and int(w)>0
        panel = 'named' if named else 'pooled' if w==pool else 'unknown'
        all_support = all(z[m][3] for z in (a,b) for m in z)
        all_true = all_support and named and all(z[m][4] for z in (a,b) for m in z)
        for m in a:
            common = a[m][3] and b[m][3]
            true = common and named and a[m][4] and b[m][4]
            for label,valid in [('all',True),('common',common),('truth',true),
                                ('every',all_support),('every_truth',all_true)]:
                if not valid:
                    continue
                for schedule,r in [('day',a[m]),('year',b[m])]:
                    choice,reason,pred,supported,enrolled,seen,known = r
                    values = Counter(n=1,unit_absent=not seen,unit_hit=u==choice,
                                     id_absent=named and not known,competitors=supported,
                                     true_in_gallery=named and enrolled,
                                     correct=pred==w,wrong=named and bool(pred) and pred!=w,
                                     pooled_error=panel=='pooled' and bool(pred),
                                     unscored=panel=='unknown' and bool(pred),issued=bool(pred))
                    values.update({s:int(reason==s) for s in ('invalid','no_unit','no_route','small','radius')})
                    results[schedule,m,label,d,panel,w].update(values)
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

write('dates',[dict(schedule=s,method=m,support=l,day=d,panel=p,label=w,**v)
               for (s,m,l,d,p,w),v in sorted(results.items())])
totals = defaultdict(Counter)
calendar = defaultdict(set)
for (s,m,l,d,p,w),v in results.items():
    periods = ['all',str(d.year)]
    if d.year>2005:
        periods.extend(['later']+['omit_'+str(y) for y in archive if y>2005 and y!=d.year])
    for period in periods:
        for panel in ('all',p):
            key = (s,m,l,period,panel)
            totals[key].update(v)
            calendar[key].add(d)
summary = []
for key,v in sorted(totals.items()):
    s,m,l,period,panel = key
    summary.append(dict(schedule=s,method=m,support=l,period=period,panel=panel,
                        dates=len(calendar[key]),**v))
write('summary',summary)
for m,h,e,pool_errors,offers in [('peer',125,83,0,315),('own',101,130,0,483),
                              ('global_all',65,111,8,403),('local',139,85,5,247)]:
    z=totals['day',m,'all','all','all']
    assert (z['correct'],z['wrong'],z['pooled_error'],z['issued'])==(h,e,pool_errors,offers)

# Reconstruct frozen name templates directly from pre-year workbook rows.
for year,(profiles,centroids,unit_profiles,names,cutoff) in archive.items():
    daily_values = defaultdict(list)
    for d,w,(u,k,n),g,length in rows:
        if (d.year<year and len(w)==4 and w.isdigit() and k!='NOISE'
                and 3<=n<=10 and length>0 and min(g)>0 and copies[d,g]==1):
            daily_values[u,n,k,w,d].append(tuple(v/sum(g) for v in g))
    expected = defaultdict(list)
    for (u,n,k,w,d),v in daily_values.items():
        expected[u,n,k,w].append(center(v))
    assert {key:center(v) for key,v in expected.items()}=={
        (u,n,k,w):a for (u,n,k),p in profiles.items() if u is not None for w,a in p.items()}
    assert names=={key[-1] for key in expected}
for row in summary:
    assert row['issued']==sum(row[k] for k in ['correct','wrong','pooled_error','unscored'])
    assert row['n']==sum(row[k] for k in ['invalid','no_unit','no_route','small','radius','issued'])
