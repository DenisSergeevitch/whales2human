"""Balance #2333 issued returns. No future membership in the predictors."""
from collections import Counter,defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_verification import load

groups=load(Path(sys.argv[1]))
path=Path(sys.argv[2])
if sha256(path.read_bytes()).hexdigest()!='7bee6fdbb1bcfabce84b389dbe17f8b32603f355ff1051799c93bc5339d36733':
    raise ValueError(path)
with path.open() as f:
    rows=list(csv.DictReader(f))
assert Counter((v['day'],v['unit'],v['kind'],int(v['num']),v['actual']) for v in rows)==Counter({
    (d.isoformat(),*k,n):len(batch) for (k,d,n),batch in groups.items() if d.year>2005})


def write(name,data):
    with (here/f'id-fourbalance-{name}.csv').open('w',newline='') as f:
        out=csv.DictWriter(f, fieldnames=data[0],lineterminator='\n')
        out.writeheader()
        out.writerows(data)


def mode(c):
    winners=[n for n in c if c[n]==max(c.values())]
    return winners[0] if len(winners)==1 else ''


def cell(v):
    return v['day'],v['unit'],v['kind'],int(v['num'])


def split(part,k):
    z=defaultdict(list)
    for v in part:
        z[k(v)].append(v)
    return z


def frac(part,m,keys):
    if not keys:
        return mean(v['actual']==v[m] for v in part)
    return mean(frac(g,m,keys[1:]) for g in split(part,lambda v:v[keys[0]]).values())


data=[]
calendar={}
for (day,unit,kind,num),part in split(rows,cell).items():
    dates=defaultdict(set)
    by_day=defaultdict(Counter)
    for (key,t,n),batch in groups.items():
        d=t.isoformat()
        if key==(unit,kind,num) and d<day:
            by_day[d][n]+=len(batch)
            dates[n].add(d)
    overall=sum(by_day.values(),Counter())
    last=max(by_day,default='')
    latest=mode(by_day[last]) if last else ''
    for v in part:
        assert v['frequency']==mode(overall) and v['roster'].split()==sorted(overall)
        data.append(dict(**v,last=last,latest=latest))
    calendar[day,unit,kind,num]=dates
methods=['shape','frequency','latest']
enrolled=[r for r in data if r['status']=='return' and int(r['size'])>=2]
offered=[r for r in enrolled if r['shape']]
new=[r for r in data if r['status']!='return' and r['shape']]
assert len(enrolled)==721 and len(offered)==161 and len(new)==33
print('newcomer errors',len(new),'frequency offers',sum(bool(v['frequency']) for v in new),
      'latest offers',sum(bool(v['latest']) for v in new))
summary=[]
def summarize(part,group,value):
    for weighting,keys in [('calls',[]),('id_day',['actual','day']),('day_id',['day','actual'])]:
        if not part:
            continue
        z=dict(group=group,value=value,weighting=weighting,n=len(part),
               ids=len({v['actual'] for v in part}),days=len({v['day'] for v in part}))
        for m in methods:
            z[m]=frac(part,m,keys)
            z[m+'_hits']=sum(v['actual']==v[m] for v in part)
            z[m+'_ties']=sum(not v[m] for v in part)
        summary.append(z)
        if group in ('all','intersection'):
            print(*z.values())


summarize(offered,'all','all')
summarize([v for v in offered if v['latest'] and v['frequency']],'intersection','all')
for k in ('actual','day','kind','unit','num'):
    for val,p in sorted(split(offered,lambda r:r[k]).items()):
        summarize(p,k,val)
        summarize([r for r in offered if r[k]!=val],'drop_'+k,val)
write('balance',summary)
write('offers',offered+new)

cells=[]
for name,source in [('returns',enrolled),('offers',offered)]:
    for common in (False,True):
        chosen=[]
        for k,part in sorted(split(source,cell).items()):
            ids=sorted({v['actual'] for v in part})
            past=calendar[k]
            pairs=[(a,b) for a,b in combinations(ids,2) if not common or past[a]&past[b]]
            active={u for pair in pairs for u in pair}
            z=[v for v in part if v['actual'] in active]
            if not z:
                continue
            chosen.extend(z)
            row=dict(source=name,common=int(common),day=k[0],unit=k[1],kind=k[2],num=k[3],
                     ids=' '.join(sorted(active)),pairs=' '.join(a+'-'+b for a,b in pairs),
                     n=len(z),issued=sum(bool(v['shape']) for v in z))
            for m in methods:
                row[m]=frac(z,m,['actual']) if name=='offers' else ''
            cells.append(row)
        sub=[v for v in cells if v['source']==name and v['common']==int(common)]
        print(name,common,'cells',len(sub),'n',len(chosen),'issued',sum(bool(v['shape']) for v in chosen),
              'days',len({v['day'] for v in chosen}),'ids',len({v['actual'] for v in chosen}),
              'units',len({v['unit'] for v in chosen}))
        if sub and name=='offers':
            print('balanced cells',*(mean(v[m] for v in sub) for m in methods))
write('cells',cells)
