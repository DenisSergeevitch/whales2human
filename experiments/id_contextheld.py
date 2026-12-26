"""Hidden ID refits. Data loader and functions from calfcontext b0a2d01bd plan."""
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
    with (here/f'id-contextheld-{label}.csv').open('w',newline='') as f:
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


ids = {w for w in first if len(w)==4 and w.isdigit() and int(w)>0}
assert len(ids)==15
batches = defaultdict(list)
for day,w,(u,k,n),g,length in rows:
    valid = 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1
    x = tuple(i/sum(g) for i in g) if valid else None
    batches[day].append((w,u,k,n,x))

results = defaultdict(dict)
for hidden in sorted(ids):
    last = max(d for d,w,*_ in rows if w==hidden)
    for training in ('full','held','strict'):
        history = defaultdict(lambda:defaultdict(list))
        classes = defaultdict(lambda:defaultdict(list))
        units = defaultdict(Counter)
        days = Counter()
        zeros = 0
        for day in sorted(batches):
            if day>last:
                break
            centroids = {n:{t:center(v) for t,v in ref.items()} for n,ref in classes.items()}
            batch = [(w,u,k,n,x,closest(x,centroids.get(n,{})) if x else '')
                     for w,u,k,n,x in batches[day]]
            mixed = len({v[1] for v in batch})>1
            shared = any(v[0] in ids-{hidden} for v in batch)
            if any(w==hidden for w,*_ in batch):
                profiles = {k:{w:center(v) for w,v in ref.items()} for k,ref in history.items()}
                masked = {k:{w:v for w,v in ref.items() if w!=hidden} for k,ref in profiles.items()}
                if training!='full':
                    assert masked==profiles
                unit_profiles = {u:{f:a/days[u] for f,a in hist.items()} for u,hist in units.items()}
                for i,(w,u,k,n,x,t) in enumerate(batch):
                    if w!=hidden:
                        continue
                    for branch in {'full':['full','gallery'],'held':['held'],'strict':['strict','oracle']}[training]:
                        roster = masked if branch=='gallery' else profiles
                        peers = Counter((c,r) for j,(a,_,_,c,v,r) in enumerate(batch)
                                        if v and j!=i and (branch!='oracle' or a!=hidden))
                        route = predict(peers,unit_profiles)
                        pred = offer(x,route,n,t,roster)[1] if route else ''
                        count = len(roster.get((route,n,t),{}))
                        actual = len(roster.get((u,n,t),{}))
                        if branch!='full':
                            assert pred!=hidden
                        results[hidden,day,i,mixed,shared][branch] = dict(
                            rows=1,units_zero=int(len(units)==0),units_one=int(len(units)==1),units_two=int(len(units)==2),units_many=int(len(units)>2),unit_seen=int(u in units),competing_units=int(len(units)>=2),
                            eligible_unit=int(u in units and len(units)>=2),
                            no_peers=int(not peers),routed=int(bool(route)),right=int(route==u),
                            frequent=int(mode(days)==u),routed_two=int(count>=2),true_two=int(actual>=2),
                            correct=int(pred==hidden),wrong=int(bool(pred) and pred!=hidden),
                            wrong_right=int(bool(pred) and pred!=hidden and route==u),
                            prior_zero=int(zeros>0))
            add_id,add_type,add_unit = defaultdict(list),defaultdict(list),defaultdict(Counter)
            for w,u,k,n,x,t in batch:
                if x is None or (training!='full' and w==hidden) or (training=='strict' and w not in ids):
                    continue
                zeros+=int(w=='0')
                add_unit[u][n,t]+=1
                if k!='NOISE' and w!=pool:
                    add_type[n,k].append(x)
                    if w in ids:
                        add_id[(u,n,k),w].append(x)
            for (n,t),v in add_type.items():
                classes[n][t].append(center(v))
            for (key,w),v in add_id.items():
                history[key][w].append(center(v))
            for u,h in add_unit.items():
                days[u]+=1
                units[u].update(normalize(h))
        if training=='strict':
            assert not zeros

summary = defaultdict(Counter)
assert len(results)==1537
for (hidden,day,i,mixed,shared),arms in results.items():
    assert len(arms)==5
    phase = 'first' if first[hidden]==day else 'later'
    if phase=='first':
        assert arms['held']==arms['gallery']==arms['full']
    labels = ['all','mixed' if mixed else 'single','shared' if shared else 'solo','id_'+hidden]
    for col in ('eligible_unit','routed_two','true_two'):
        if all(arms[m][col] for m in ['full','held','strict']):
            labels.append('common_'+col)
    for m,v in arms.items():
        for label in labels:
            summary[phase,label,m,day].update(v)

write('days',[dict(phase=p,panel=l,model=m,date=d,**v) for (p,l,m,d),v in sorted(summary.items())])
totals = defaultdict(Counter)
dates = defaultdict(set)
for (phase,label,m,d),v in summary.items():
    for p in (phase,'total'):
        totals[p,label,m].update(v)
        dates[p,label,m].add(d)
check = totals['total','all','full']
assert (check['right'],check['correct'],check['wrong'])==(860,125,83)
write('summary',[dict(phase=p,panel=l,model=m,days=len(dates[p,l,m]),**v)
                 for (p,l,m),v in sorted(totals.items())])
macro = []
for p in ('first','later','total'):
    for m in ('full','gallery','held','strict','oracle'):
        values = [v for (phase,l,arm),v in totals.items() if phase==p and arm==m and l.startswith('id_')]
        macro.append(dict(phase=p,model=m,ids=len(values),
                          **{k:round(mean(v[k]/v['rows'] for v in values),6)
                             for k in ['right','frequent','wrong','wrong_right','routed_two']}))
write('macro',macro)
