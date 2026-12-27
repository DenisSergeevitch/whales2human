"""Calibrate daily peer offers on prior newcomer errors."""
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
    with (here/f'id-calfshadow-{label}.csv').open('w',newline='') as f:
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
forecasts = []
errors = {}
seen = set()
for d in sorted({r[0] for r in rows}):
    profiles = {k:{w:center(v) for w,v in ref.items()} for k,ref in history.items()}
    centroids = {n:{t:center(v) for t,v in ref.items()} for n,ref in classes.items()}
    unit_profiles = {u:{f:a/days[u] for f,a in hist.items()} for u,hist in units.items()}
    batch = []
    for day,w,(u,k,n),g,length in rows:
        if day==d:
            valid = 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1
            batch.append((w,u,k,n,tuple(i/sum(g) for i in g) if valid else None))
    routes = [closest(x,centroids.get(n,{})) if x else '' for w,u,k,n,x in batch]
    h = Counter((n,t) for (w,u,k,n,x),t in zip(batch,routes) if x)
    bound = min(errors.values(),default=None)
    today = []
    add_id,add_type,add_unit = defaultdict(list),defaultdict(list),defaultdict(Counter)
    for (w,u,k,n,x),t in zip(batch,routes):
        others = h.copy()
        if x:
            others[n,t]-=1
        choice = predict(others,unit_profiles)
        roster = profiles.get((choice,n,t),{})
        supported = bool(x and t and len(roster)>=2)
        pred = closest(x,roster) if supported else ''
        ratio = None
        if pred:
            radius = min(dist(roster[pred],v) for i,v in roster.items() if i!=pred)/2
            assert radius>0
            ratio = dist(x,roster[pred])/radius
            if ratio>=1:
                pred = ''
        keep = bool(pred and bound is not None and ratio<bound)
        named = len(w)==4 and w.isdigit() and int(w)>0
        if named and w not in seen:
            assert d==first[w] and w not in roster
            if pred:
                today.append(ratio)
        forecasts.append((d,w,u,n,pred,ratio,keep,len(errors),bound,supported))
        if x:
            add_unit[u][n,t]+=1
            if k!='NOISE' and w!=pool:
                add_type[n,k].append(x)
                if named:
                    add_id[(u,n,k),w].append(x)
    seen.update(w for w,*_ in batch)
    if today:
        errors[d] = min(today)
    for (n,t),v in add_type.items():
        classes[n][t].append(center(v))
    for (key,w),v in add_id.items():
        history[key][w].append(center(v))
    for u,h in add_unit.items():
        days[u]+=1
        units[u].update(normalize(h))
from datetime import datetime
root = Path(sys.argv[1])


def key(r, workbook):
    d = (date(1899,12,30)+timedelta(days=int(r['Date'])) if workbook else
         datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date())
    return (d, int(r['nClicks']), round(float(r['Length' if workbook else 'Duration']),4),
            tuple(round(float(r[f'ICI{i}'] or 0),4) for i in range(1,10)))


s01 = root/'S01/DominicaCodas.csv'
assert sha256(s01.read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
lookup = defaultdict(list)
with s01.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['Date'][-4:]<='2010':
            key_data = key(r,False)
            lookup[key_data].append(r)
book = openpyxl.load_workbook(path,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
data = sorted([dict(zip(header,v)) for v in sheet],key=lambda r:r['Date'])
book.close()
freq = Counter(key(r,True) for r in data)
unit = {i+1:u for i,u in enumerate('ADFJNRTUV')}
member = {}
member = {w for w in first if len(w)==4 and w.isdigit()}
assert len(member)==15 and not member.intersection(pool.split('/'))
stats = defaultdict(Counter)
dates = {}
audit = []
for (d,w,u,n,pred,ratio,keep,count,bound,supported),r in zip(forecasts,data,strict=True):
    k = key(r,True)
    assert (d,u,w,n)==(k[0],int(r['Unit']),str(r['WhaleID']),k[1])
    earlier = [v for day,v in errors.items() if day<d]
    assert len(earlier)==count and min(earlier,default=None)==bound
    dates[d] = dict(prior_error_dates=count,threshold='' if bound is None else bound,
                    new_min=errors.get(d,''))
    label = w
    panel = 'unknown'
    if w=='0':
        assert freq[k]==len(lookup[k])==1 and unit[u]==lookup[k][0]['Unit']
        s = lookup[k][0]['IDN']
        if len(s)==4 and s.isdigit() and int(s)>0:
            assert s not in member
            panel,label = 'extra',s
    elif w in member:
        panel = 'first' if d==first[w] else 'return'
    elif w==pool:
        panel = 'pooled'
    hit = int(bool(pred) and pred==label)
    wrong = int(bool(pred) and not hit and panel!='unknown')
    unresolved = int(bool(pred) and panel=='unknown')
    stage = str(count) if count<2 else '2+'
    if pred:
        audit.append(dict(day=d,panel=panel,label=label,suggested=pred,ratio=ratio,
                          retained=int(keep),**dates[d]))
    groups = [('all','all'),('panel',panel),('day',d),('label',label),
              ('prior_days',stage),('prior_panel',stage+'_'+panel),
              ('day_panel',str(d)+'_'+panel),('label_panel',label+'_'+panel)]
    if w in member:
        groups += [('named','all'),('named_stage',stage)]
    for group in groups:
        stats[group].update(queries=1,support=int(supported),offers=int(bool(pred)),
            hits=hit,wrong=wrong,unresolved=unresolved,kept=int(keep),
            kept_hits=keep*hit,kept_wrong=keep*wrong,kept_unresolved=keep*unresolved,
            lost_hits=(not keep)*hit,prevented=(not keep)*wrong,refused=int(not keep))

assert len(dates)==78 and len(audit)==315
assert stats['named','all']['hits']==125 and stats['named','all']['wrong']==83
assert stats['panel','first']['wrong']==13 and stats['panel','extra']['queries']==82
assert stats['panel','extra']['wrong']==1 and stats['panel','pooled']['queries']==160
write('offers',audit)
write('summary',[dict(scope=g,key=k,**v) for (g,k),v in sorted(stats.items())])
write('days',[dict(day=d,**v,**stats['day',d]) for d,v in dates.items()])
