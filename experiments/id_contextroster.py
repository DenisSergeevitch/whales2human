"""Unit roster decomposition. Reuse contextheld d5c3007a9 conventions."""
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
    with (here/f'id-contextroster-{label}.csv').open('w',newline='') as f:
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
    for types in ('broad','strict'):
        history = defaultdict(lambda:defaultdict(list))
        classes = defaultdict(lambda:defaultdict(list))
        units = defaultdict(Counter)
        days = Counter()
        for day in sorted(batches):
            if day>last:
                break
            centroids = {n:{t:center(v) for t,v in ref.items()} for n,ref in classes.items()}
            batch = [(w,u,k,n,x,closest(x,centroids.get(n,{})) if x else '')
                     for w,u,k,n,x in batches[day]]
            mixed = len({v[1] for v in batch})>1
            if any(w==hidden for w,*_ in batch):
                gallery = {k:{w:center(v) for w,v in ref.items()} for k,ref in history.items()}
                assert all(hidden not in ref for ref in gallery.values())
                roster = {a:{u:{f:r/days[b,u] for f,r in h.items()}
                             for (b,u),h in units.items() if b==a} for a in ('all','named')}
                roster['restricted'] = {u:roster['all'][u] for u in roster['named']}
                for i,(w,u,k,n,x,t) in enumerate(batch):
                    if w!=hidden:
                        continue
                    peers = Counter((c,r) for j,(_,_,_,c,v,r) in enumerate(batch) if v and j!=i)
                    for arm,profiles in roster.items():
                        route = predict(peers,profiles)
                        name = offer(x,route,n,t,gallery)[1] if route else ''
                        assert name!=hidden
                        results[hidden,day,i,mixed][types+'_'+arm] = dict(
                            rows=1,zero=int(not profiles),one=int(len(profiles)==1),
                            competitive=int(len(profiles)>1 and u in profiles),
                            routed=int(bool(route)),right=int(route==u),
                            two_names=int(len(gallery.get((route,n,t),{}))>=2),
                            wrong=int(bool(name)),wrong_right=int(bool(name) and route==u))
            add_id,add_type,add_unit = defaultdict(list),defaultdict(list),defaultdict(Counter)
            for w,u,k,n,x,t in batch:
                if x is None or w==hidden:
                    continue
                add_unit['all',u][n,t]+=1
                if w in ids:
                    add_unit['named',u][n,t]+=1
                if k!='NOISE' and w!=pool:
                    if types=='broad' or w in ids:
                        add_type[n,k].append(x)
                    if w in ids:
                        add_id[(u,n,k),w].append(x)
            for (n,t),v in add_type.items():
                classes[n][t].append(center(v))
            for (key,w),v in add_id.items():
                history[key][w].append(center(v))
            for key,h in add_unit.items():
                days[key]+=1
                units[key].update(normalize(h))

assert len(results)==1537
totals = defaultdict(Counter)
dates = defaultdict(set)
animals = defaultdict(Counter)
paired = defaultdict(Counter)
edges = [('broad_all','broad_restricted'),('broad_restricted','broad_named'),
         ('broad_named','strict_named'),('broad_all','strict_all'),
         ('strict_all','strict_restricted'),('strict_restricted','strict_named'),
         ('broad_restricted','strict_restricted'),('broad_all','strict_named')]
for (hidden,day,i,mixed),arms in results.items():
    panels = ['all','mixed' if mixed else 'single','first' if first[hidden]==day else 'later']
    if all(v['competitive'] for v in arms.values()):
        panels.append('common')
    if arms['strict_named']['one']:
        panels.append('one_strict')
    for panel in panels:
        dates[panel].add(day)
        for arm,v in arms.items():
            totals[panel,arm].update(v)
            animals[panel,arm,hidden].update(v)
        for a,b in edges:
            old,new = arms[a],arms[b]
            paired[panel,a,b].update(gain=new['right']>old['right'],loss=new['right']<old['right'],
                                     new_wrong=new['wrong']>old['wrong'],stopped=new['wrong']<old['wrong'])
for arm,goal in [('broad_all',(665,100,83,374)),('strict_named',(1136,159,121,858))]:
    assert tuple(totals['all',arm][k] for k in ('right','wrong','wrong_right','two_names'))==goal
assert totals['common','strict_named']['rows']==1124
for (panel,a,b),v in paired.items():
    assert totals[panel,b]['right']-totals[panel,a]['right']==v['gain']-v['loss']
    assert totals[panel,b]['wrong']-totals[panel,a]['wrong']==v['new_wrong']-v['stopped']
write('paired',[dict(panel=p,old=a,new=b,**v) for (p,a,b),v in paired.items()])
write('ids',[dict(panel=p,model=m,ID=w,**v) for (p,m,w),v in sorted(animals.items())])
summary = []
for (p,m),v in sorted(totals.items()):
    sample = [r for (q,a,w),r in animals.items() if q==p and a==m]
    macro = {'macro_'+k:round(mean(r[k]/r['rows'] for r in sample),6)
             for k in ('right','wrong','one')}
    summary.append(dict(panel=p,model=m,days=len(dates[p]),ids=len(sample),**v,**macro))
write('summary',summary)
