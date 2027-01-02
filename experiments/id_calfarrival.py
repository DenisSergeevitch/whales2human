"""Chronological native S24G first-appearance control."""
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
first_type = {}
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
    first_type[name,key] = min(first_type.get((name,key),day),day)
    rows.append((day,name,key,gaps,duration))
book.close()
assert len(rows)==4116 and len(first)==18
pool_days = {d for d,w,*_ in rows if w==pool}
assert len(pool_days)==5


def write(label,records):
    with (here/f'id-calfarrival-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def center(v):
    return tuple(map(mean,zip(*v)))


def valid(day,key,gaps,duration):
    return (3<=key[2]<=10 and key[1] and key[1]!='NOISE' and duration>0 and
            min(gaps)>0 and copies[day,gaps]==1)


def profile(day,key,training):
    hist = defaultdict(list)
    counts = Counter()
    for (d,w),batch in training[key].items():
        if d<day:
            hist[w].append(center(batch))
            counts[w]+=len(batch)
    assert not {pool,'0','6070','6068'}.intersection(hist)
    return {w:center(v) for w,v in hist.items()},counts


def predict(value,templates,counts):
    choices = dict(shape='',duration='',mode='')
    if len(templates)>=2:
        for method,s in [('shape',slice(None,-1)),('duration',slice(-1,None))]:
            (d,w),(second,_),*_ = sorted((dist(value[s],v[s]),i) for i,v in templates.items())
            radius = min(dist(templates[w][s],v[s]) for i,v in templates.items() if i!=w)/2
            if d<second and d<radius:
                choices[method] = w
        a,b = counts.most_common(2)
        if a[1]>b[1]:
            choices['mode'] = a[0]
    return choices


def totals(v):
    return dict(n=len(v),invalid=sum(r['size']==-1 for r in v),
                empty=sum(r['size']==0 for r in v),one=sum(r['size']==1 for r in v),
                supported=sum(r['size']>=2 for r in v),
                **{m+'_hit':sum(r[m]==r['name'] for r in v) for m in ['shape','duration','mode']},
                **{m+'_wrong':sum(bool(r[m]) and r[m]!=r['name'] for r in v)
                   for m in ['shape','duration','mode']})


details = []
summary = []
for include in (0,1):
    training = defaultdict(lambda:defaultdict(list))
    query = []
    for day,w,key,gaps,duration in rows:
        if w=='0' or (not include and w=='59871'):
            continue
        x = None
        if valid(day,key,gaps,duration):
            x = (*[g/sum(gaps) for g in gaps],duration)
            if w!=pool:
                training[key][day,w].append(x)
        query.append((day,w,key,x))
    groups = defaultdict(list)
    calls = []
    for d,w,key,x in query:
        templates,counts = profile(d,key,training)
        status = ('pooled' if w==pool else 'first' if first[w]==d else
                  'enrolled' if w in templates else 'new_type' if first_type[w,key]==d else 'missing')
        if status in ('first','pooled'):
            assert w not in templates
        result = predict(x,templates if x else {},counts)
        row = dict(day=d,name=w,key=key,status=status,size=len(templates) if x else -1,**result)
        calls.append(row)
        groups[d,w,key,status].append(row)
    for (d,w,(u,k,n),s),v in sorted(groups.items()):
        details.append(dict(include_59871=include,day=d,name=w,unit=u,kind=k,clicks=n,
                            status=s,**totals(v)))
    shared = {(r['day'],r['key']) for r in calls if r['status']=='pooled' and r['size']>=2}
    for panel in ['first','first_off_pool','first_shared','pooled','pooled_first',
                  'enrolled','new_type','missing']:
        subset = [r for r in calls if r['status']==panel or
                  (panel=='pooled_first' and r['status']=='pooled' and r['day']==first[pool]) or
                  (panel=='first_off_pool' and r['status']=='first' and r['day'] not in pool_days) or
                  (panel=='first_shared' and r['status']=='first' and (r['day'],r['key']) in shared)]
        for omit in ['']+sorted({r['day'] for r in subset}):
            v = [r for r in subset if r['day']!=omit]
            ready = [r for r in v if r['size']>=2]
            summary.append(dict(include_59871=include,panel=panel,omit=omit,
                                names=len({r['name'] for r in ready}),days=len({r['day'] for r in ready}),
                                **totals(v)))
write('cells',details)
write('summary',summary)

# Independent whole-day replay. Update the gallery only after evaluating
# every query in a day. Test membership in open balls by squared distance.
history = defaultdict(lambda:defaultdict(list))
seen = set()
check = Counter()
for d in sorted({r[0] for r in rows}):
    pending = defaultdict(list)
    for day,w,k,g,duration in rows:
        if day!=d or (w!=pool and len(w)!=4) or not valid(day,k,g,duration):
            continue
        vector = tuple(v/sum(g) for v in g)
        if w!=pool:
            pending[k,w].append(vector)
        if w in seen or len(history[k])<2:
            continue
        templates = {i:center(v) for i,v in history[k].items()}
        def sq(a,b):
            return sum((x-y)**2 for x,y in zip(a,b))
        accepted = [i for i,a in templates.items() if all(
            4*sq(vector,a)<sq(a,b) for j,b in templates.items() if j!=i)]
        assert len(accepted)<=1 and w not in templates
        group = 'pool' if w==pool else 'named'
        check[group] += 1
        check[group+'_wrong'] += len(accepted)
    seen.update(w for day,w,*_ in rows if day==d and w!=pool)
    for (k,w),batch in pending.items():
        history[k][w].append(center(batch))
print(check)
assert check==Counter(named=35,named_wrong=11,pool=87,pool_wrong=4)
