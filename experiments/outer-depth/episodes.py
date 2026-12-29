"""One selected triple per recording, no retries after an unmeasurable outcome."""
from collections import defaultdict, Counter
import csv
from datetime import datetime
from decimal import Decimal
import gzip
from hashlib import sha256
from io import StringIO
from itertools import combinations
import math
from pathlib import Path
from typing import NamedTuple

MANIFEST = '24c71f393fcaa7dbcb194f0b253cedf865a3e3c4a6e760820c4eb2c32dfc9d3e'


def inputs(root):
    root=Path(root)
    day,*pins=Path(__file__).with_name('inputs.txt').read_text(encoding='utf8').splitlines()
    raw=(root/'days.csv').read_bytes().replace(b'\r\n',b'\n')
    if sha256(raw).hexdigest()!=day:
        raise ValueError('Wrong release of day index')
    data={'days.csv':list(csv.DictReader(StringIO(raw.decode('utf-8-sig'))))}
    kinds=('whales','recordings','minutes')
    ids=defaultdict(set)
    found={}
    for kind in kinds:
        for path in (root/kind).glob('*.csv.gz'):
            b=path.read_bytes()
            digest=sha256(b).hexdigest()
            if digest not in pins:
                continue
            key=kind+'/'+path.name
            ids[kind].add(path.name.removesuffix('.csv.gz'))
            found[key]=digest
            data[key]=list(csv.DictReader(StringIO(gzip.decompress(b).decode('utf-8-sig'))))
    if Counter(found.values())!=Counter(pins):
        raise ValueError('Expected the exact multiset of compressed input hashes')
    common=ids['whales']
    assert len(common)==4 and all(ids[kind]==common for kind in kinds)
    day_rows=[r for r in data['days.csv'] if r['recorder'] in common]
    names=sorted(common,key=lambda k:min(r['day'] for r in day_rows if r['recorder']==k))
    assert len({(r['recorder'],r['day']) for r in day_rows})==len(day_rows)
    order=[kind+'/'+name+'.csv.gz' for kind in kinds for name in names]
    rebuilt=day+'  days.csv\n'+''.join(found[k]+'  '+k+'\n' for k in order)
    if sha256(rebuilt.encode()).hexdigest()!=MANIFEST:
        raise ValueError('Manifest differs from locked plan')
    for name in names:
        tracks,files,minutes=(data[k+'/'+name+'.csv.gz'] for k in kinds)
        recordings={r['recording'] for r in files}
        days={r['day'] for r in day_rows if r['recorder']==name}
        assert len(recordings)==len(files)
        pairs={(r['recording'],r['whale']) for r in tracks}
        assert len(pairs)==len(tracks)
        assert all(rec in recordings and rec[:8] in days for rec,k in pairs)
        assert all((r['recording'],r['whale']) in pairs for r in minutes)
        assert len({(r['recording'],r['whale'],r['minute']) for r in minutes})==len(minutes)
    data['order']=names
    return data


def runs(data):
    names=data['order']
    days={(r['recorder'],r['day']):r['kind'] for r in data['days.csv'] if r['recorder'] in names}
    first=min(d for k,d in days if k==names[-1])
    last=max(d for k,d in days if k!=names[-1])
    spans=[]
    prev=None
    for d in sorted(set(d for k,d in days)):
        now=datetime.strptime(d,'%Y%m%d')
        if prev is None or (now-prev).days>1:
            spans.append([])
        spans[-1].append(d)
        prev=now
    phases={}
    for i,g in enumerate(spans):
        phase='train' if g[-1]<first else 'test' if g[0]>last else 'out'
        for d in g:
            phases[d]=(phase,i)
    for k,d in days:
        if phases[d][0]!='out':
            assert (phases[d][0]=='test')==(k==names[-1])
    return days,phases


class Minute(NamedTuple):
    depth: float
    angle: int
    interval: float


class Case(NamedTuple):
    phase: str
    group: int
    start: str
    kind: str
    before: tuple
    now: tuple
    after: tuple


def val(x):
    return float(x) if x else math.nan


def angle(a,b):
    return abs((a.angle-b.angle+1800)%3600-1800)


def angle10(x):
    if x:
        v=Decimal(x)*10
        assert int(v)==v
        return int(v)


def good(x):
    return math.isfinite(x.depth) and x.interval>0 and x.angle is not None


def choose(obs,end,step):
    for m in (range(1,end-1) if step==1 else range(end-2,0,-1)):
        keys=sorted(k for k in obs[m] if k in obs[m-step] and
                    good(obs[m][k]) and good(obs[m-step][k]))
        ranked=[]
        for trio in combinations(keys,3):
            if len({obs[m][u].depth for u in trio})<3:
                continue
            sep=min(angle(obs[i][a],obs[i][b])
                    for i in (m,m-step) for a,b in combinations(trio,2))
            if sep>=200:
                ranked.append((-sep,trio))
        if ranked:
            picked=min(ranked)[1]
            order=sorted(picked,key=lambda k:obs[m][k].depth)
            return m,tuple(order)


def eligible(r):
    return val(r['steady'])>=60 and 0.5<=val(r['uneven'])<10 and not (
        val(r['interval'])>=1.4 and val(r['low'])>=0.9)


def episodes(data,step=1,quiet=False,method=choose):
    days,phases=runs(data)
    totals=defaultdict(Counter)
    results=[]
    for d,(phase,group) in phases.items():
        totals[phase]['days']+=1
    for name in data['order']:
        def rows(kind):
            return data[kind+'/'+name+'.csv.gz']
        tracks=defaultdict(set)
        for r in rows('whales'):
            if eligible(r):
                tracks[r['recording']].add(int(r['whale']))
        obs=defaultdict(lambda:defaultdict(dict))
        for r in rows('minutes'):
            start,w,m=r['recording'],int(r['whale']),int(r['minute'])
            if w in tracks[start]:
                assert w not in obs[start][m]
                obs[start][m][w]=Minute(val(r['depth']),angle10(r['bearing']),val(r['interval']))
        for r in rows('recordings'):
            start=r['recording']
            if int(r['whales'] or '0')<3:
                continue
            d=start[:8]
            phase,group=phases[d]
            kind=days[name,d]
            counts=totals[phase]
            counts['3+ tracks']+=1
            if phase=='out' or kind=='other' or not val(r['fit'])>=70:
                continue
            if len(tracks[start])<3:
                continue
            counts['after track and day filters']+=1
            end=int(Decimal(r['seconds'])//60)
            picked=method(obs[start],end,step)
            if not picked:
                continue
            m,order=picked
            before,now=[tuple(obs[start][i][w] for w in order) for i in (m-step,m)]
            after=tuple(obs[start][m+step][w].depth if w in obs[start][m+step]
                        else math.nan for w in (order[0],order[-1]))
            assert all(0<=d<=1500 or math.isnan(d) for d in after)
            counts['issued']+=1
            counts['measured '+str(sum(map(math.isfinite,after)))]+=1
            results.append(Case(phase,group,start,kind,before,now,after))
    if not quiet:
        for phase in ('train','out','test'):
            n=len({g for f,g in phases.values() if f==phase})
            print(phase,'runs',n,sorted(totals[phase].items()))
    return sorted(results,key=lambda x:(x.group,x.start))


def features(row):
    a,m,b=row.now
    z=[p.depth for p in row.now]
    moves=[p.depth-q.depth for p,q in zip(row.now,row.before)]
    gap=b.depth-a.depth
    x=z+[u*u for u in z]+moves+[m.depth-a.depth,b.depth-m.depth,gap,gap*gap]
    x.extend(u*v for u,v in zip(z,moves))
    x.extend(math.log(row.now[i].interval) for i in (0,2))
    x.extend(math.log(row.now[i].interval/row.before[i].interval) for i in (0,2))
    x.extend((math.log(row.before[1].interval),angle(a,m)/10,angle(b,m)/10))
    speed=math.log(row.before[1].interval/m.interval)
    targets=[row.after[0]-a.depth,b.depth-row.after[1]]
    return x,targets+[speed]
