"""Chronological routing with hidden query type."""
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
    with (here/f'id-calfblind-{label}.csv').open('w',newline='') as f:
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


def blind(x,unit,n,centroids,profiles):
    route = closest(x,centroids.get(n,{})) if x else ''
    return route,offer(x,unit,n,route,profiles),offer(x,unit,n,'*',profiles)


history = defaultdict(lambda:defaultdict(list))
classes = defaultdict(lambda:defaultdict(list))
out = []
for day in sorted({r[0] for r in rows}):
    profiles = {k:{w:center(v) for w,v in ref.items()} for k,ref in history.items()}
    centroids = {n:{t:center(v) for t,v in ref.items()} for n,ref in classes.items()}
    add_id,add_type = defaultdict(list),defaultdict(list)
    for d,w,(unit,kind,n),g,length in rows:
        if d!=day:
            continue
        valid = 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1
        x = tuple(i/sum(g) for i in g) if valid else None
        route,routed,merged = blind(x,unit,n,centroids,profiles)
        typed = kind and kind!='NOISE'
        manual = offer(x,unit,n,kind if typed else '',profiles)
        category = ('invalid' if not valid else 'noise' if not typed else 'missing' if not route
                    else 'same' if kind==route else 'different')
        if category=='same':
            assert routed==manual
        named = len(w)==4 and w.isdigit() and int(w)>0
        panel = 'named' if named else 'pooled' if w==pool else 'unknown'
        labels = [panel]
        if panel in ('named','pooled'):
            labels.append(panel+('_first' if first[w]==day else '_later'))
        if named and day!=first[w]:
            labels.append('enrolled' if w in profiles.get((unit,n,kind),{}) else 'not_enrolled')
        for mode,(reason,pred) in [('manual',manual),('routed',routed),('merged',merged)]:
            measures = Counter({s:int(s==reason) for s in ['invalid','no_route','small','radius','issued']})
            measures.update(n=1,changed=pred!=manual[1],lost=bool(manual[1] and not pred),
                            gained=bool(pred and not manual[1]),switched=bool(pred and manual[1] and pred!=manual[1]))
            if panel!='unknown':
                measures.update(hit=pred==w,wrong=bool(pred and pred!=w),
                                lost_hit=manual[1]==w and pred!=w,gained_hit=manual[1]!=w and pred==w,
                                lost_wrong=bool(manual[1] and manual[1]!=w and (not pred or pred==w)),
                                gained_wrong=bool(pred and pred!=w and (not manual[1] or manual[1]==w)))
            else:
                measures.update(hit=0,wrong=0,lost_hit=0,gained_hit=0,lost_wrong=0,gained_wrong=0)
            out.append((day,labels,mode,category,kind,route,measures))
        if x and typed and w!=pool:
            add_type[n,kind].append(x)
            if named:
                for t in (kind,'*'):
                    add_id[(unit,n,t),w].append(x)
    for (n,t),v in add_type.items():
        classes[n][t].append(center(v))
    for (k,w),v in add_id.items():
        history[k][w].append(center(v))

summary,detail = [],[]
totals = defaultdict(Counter)
by_day = defaultdict(Counter)
routes = defaultdict(Counter)
for day,labels,mode,category,kind,route,measures in out:
    for label in labels:
        totals[label,mode].update(measures)
        by_day[label,mode,day].update(measures)
        routes[label,mode,category].update(measures)
for (label,mode),total in sorted(totals.items()):
    for omit in ['']+sorted(d for l,m,d in by_day if l==label and m==mode):
        counts = total.copy()
        if omit:
            counts.subtract(by_day[label,mode,omit])
        summary.append(dict(panel=label,mode=mode,omit=omit,**counts))
for (label,mode,category),counts in sorted(routes.items()):
    detail.append(dict(panel=label,mode=mode,category=category,**counts))
write('summary',summary)
write('routing',detail)
for label,hit,wrong in [('named',143,85),('named_first',0,11),('pooled',0,4)]:
    manual = totals[label,'manual']
    assert (manual['hit'],manual['wrong'])==(hit,wrong)

# Independent check on scored names and pooled labels. Build histories
# backward from each query day and use all open balls, without ranking IDs.
def valid_for_check(day,n,g,length):
    return 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1

check = Counter()
for d in sorted({r[0] for r in rows}):
    types,ids = defaultdict(lambda:defaultdict(list)),defaultdict(lambda:defaultdict(list))
    for day,w,(u,k,n),g,length in rows:
        if day>=d or k=='NOISE' or w==pool or not valid_for_check(day,n,g,length):
            continue
        vector = tuple(v/sum(g) for v in g)
        types[n,k][day].append(vector)
        if w.isdigit() and len(w)==4:
            for t in (k,'*'):
                ids[u,n,t,w][day].append(vector)
    for day,w,(u,k,n),g,length in rows:
        if day!=d or (w!=pool and len(w)!=4) or not valid_for_check(day,n,g,length):
            continue
        def sq(a,b):
            return sum((p-q)**2 for p,q in zip(a,b))
        x = tuple(v/sum(g) for v in g)
        ranking = sorted((sq(x,center([center(v) for v in group.values()])),i)
                         for (count,i),group in types.items() if count==n)
        route = ranking[0][1] if ranking and (len(ranking)==1 or ranking[0][0]<ranking[1][0]) else ''
        for mode,choice in [('merged','*'),('routed',route)]:
            candidates = {name:center([center(v) for v in group.values()])
                          for (unit,count,t,name),group in ids.items() if (unit,count,t)==(u,n,choice)}
            for name,a in candidates.items():
                if len(candidates)>=2 and all(4*sq(x,a)<sq(a,b) for i,b in candidates.items() if i!=name):
                    check['pooled' if w==pool else 'named',mode,'hit' if w==name else 'wrong'] += 1
for (panel,mode,metric),v in check.items():
    assert totals[panel,mode][metric]==v
print(check)
