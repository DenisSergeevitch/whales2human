"""Chronological, unit and type conditional newcomer audit. No order within day."""
from collections import Counter,defaultdict
from datetime import datetime
import csv
from math import dist
from pathlib import Path
from statistics import mean
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_verification import load

source=Path(sys.argv[1])
groups=load(source)
dates=defaultdict(set)
prior=defaultdict(set)
raw=Counter()
with source.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        name=r['IDN']
        if not (len(name)==4 and name.isdigit() and int(name) not in (0,9999)):
            continue
        if name in ('5130','5722'):
            raw[name,r['Date'][-4:],r['CodaType']]+=1
        if not 2005<=int(r['Date'][-4:])<=2010:
            continue
        d=datetime.strptime(r['Date'],'%d/%m/%Y').date()
        k=(r['Unit'],r['CodaType'],int(r['nClicks']))
        dates[k[0],name].add(d)
        prior[k,name].add(d)
print('raw',sorted(raw.items()))


def average(rows):
    return tuple(map(mean,zip(*rows)))


def decide(templates,query):
    pairs=sorted((dist(vec,query),n) for n,vec in templates.items())
    best,name=pairs[0]
    radius=min(dist(templates[name],vec) for n,vec in templates.items() if n!=name)/2
    return (name if best<radius and best<pairs[1][0] else ''),best,radius


rows=[]
for (key,d,n),batch in sorted(groups.items()):
    if d.year==2005:
        continue
    unit,kind,num=key
    profile=defaultdict(list)
    count=Counter()
    for (k,t,u),v in sorted(groups.items()):
        if t<d and k==key:
            profile[u].append(average(v))
            count[u]+=len(v)
    status=('return' if n in count else 'screened' if min(prior[key,n])<d else
            'new_type' if min(dates[unit,n])<d else 'new_id')
    top=[u for u in count if count[u]==max(count.values())]
    popular=top[0] if len(top)==1 else ''
    for v in sorted(batch):
        r=dict(day=d.isoformat(),unit=unit,kind=kind,num=num,actual=n,status=status,
               roster=' '.join(sorted(count)),size=len(count),frequency=popular)
        for method,s in [('shape',slice(None,-1)),('duration',slice(-1,None))]:
            if len(count)>=2:
                pred,error,radius=decide({u:average(z)[s] for u,z in profile.items()},v[s])
            else:
                pred,error,radius='',None,None
            r[method],r[method+'_distance'],r[method+'_radius']=pred,error,radius
        rows.append(r)


def write(name,items):
    with (here/f'id-fourblind-{name}.csv').open('w',newline='') as f:
        w=csv.DictWriter(f, fieldnames=items[0],lineterminator='\n')
        w.writeheader()
        w.writerows(items)


write('calls',rows)
stats=[]
for panel in ['all','4D']+sorted({r['kind'] for r in rows}-{'4D'}):
    pool=[r for r in rows if panel in ('all',r['kind'])]
    for status in ['all','return','new_type','new_id','screened']:
        sub=[r for r in pool if status in ('all',r['status'])]
        part=[r for r in sub if r['size']>=2]
        for m in ['shape','duration']:
            a=[r for r in part if r[m]]
            v=dict(kind=panel,status=status,method=m,empty=sum(r['size']==0 for r in sub),
                   one=sum(r['size']==1 for r in sub),eligible=len(part),
                   dates=len({r['day'] for r in part}),ids=len({r['actual'] for r in part}),
                   issued=len(a),hits=sum(r[m]==r['actual'] for r in a),
                   freq_issued=sum(bool(r['frequency']) for r in a),
                   freq_hits=sum(r['frequency']==r['actual'] for r in a))
            stats.append(v)
            if panel in ('all','4D'):
                print(*v.values())
write('summary',stats)
for d in sorted({r['day'] for r in rows if r['kind']=='4D'}):
    for n in sorted({r['actual'] for r in rows if r['kind']=='4D' and r['day']==d}):
        z=[r for r in rows if r['kind']=='4D' and r['day']==d and r['actual']==n]
        print(d,n,len(z),z[0]['status'],z[0]['roster'],*(sorted(Counter(r[k] for r in z).items()) for k in ('shape','duration','frequency')))
