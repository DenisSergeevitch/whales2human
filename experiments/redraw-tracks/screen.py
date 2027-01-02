"""Clock times on ten deployments. Freeze candidate and sample keys before refitting."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import file_digest
from pathlib import Path
from typing import NamedTuple
import csv
import gzip
import sys

import duckdb
import numpy as np

HERE=Path(__file__).resolve().parent
META=HERE.parent/'whale-minutes'
C3,C6,C10=np.cos(np.radians([3.,6.,10.]))+1e-9
KEYS='station recording start index'.split()


def read(path):
    with (gzip.open if path.suffix=='.gz' else open)(path,'rt') as f:
        return list(csv.DictReader(f))


def pinned(folder):
    stations=[]
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        sha,name=line.split()
        pq=name.endswith('.parquet')
        p=(folder if pq else META)/name
        with p.open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=sha:
                raise ValueError(name)
        if pq:
            stations.append(p.stem)
    if len(stations)!=10:
        raise ValueError('Expected ten releases')
    return sorted(stations)


def include(station):
    days={r['day'] for r in read(META/'days.csv') if r['kind']=='sperm' and r['recorder']==station}
    target={r['recording'] for r in read(META/'whales'/(station+'.csv.gz'))
            if int(r['steady'])>=60 and .5<=float(r['uneven'] or 0)<10}
    out={}
    for r in read(META/'recordings'/(station+'.csv.gz')):
        key=r['recording']
        if key not in target or key[:8] not in days or float(r['fit'] or 0)<70:
            continue
        if station=='VAC2019-510' and '20191026'<=key[:8]<='20200714':
            continue
        t=datetime.strptime(key,'%Y%m%dT%H%M%SZ')
        seconds=int(r['seconds'])
        if t.date()==(t+timedelta(seconds=seconds-1)).date():
            out[key]=seconds
    return out


class Marks(NamedTuple):
    t: np.ndarray
    u: np.ndarray
    label: np.ndarray

    def window(self,a):
        i,j=self.t.searchsorted([a-15.,a+18.])
        return Marks(*(v[i:j] for v in self))


def lists(db,path,names):
    # Include unassigned and off-track detections. No earlier filtering by a track ID.
    for j in range(0,len(names),48):
        batch=names[j:j+48]
        x=db.execute("""
            SELECT recording, second::DOUBLE AS t, bearing::DOUBLE AS b,
                   height::DOUBLE AS h, coalesce(whale,-1)::INT AS w
            FROM read_parquet(?)
            WHERE NOT echo AND khz<4.6 AND recording IN (SELECT unnest(?))
            ORDER BY recording,second
            """,[str(path),batch]).fetchnumpy()
        stamp=x['recording']
        b,h=np.radians(x['b']),np.radians(x['h'])
        v=np.column_stack((np.cos(b)*np.cos(h),np.sin(b)*np.cos(h),np.sin(h)))
        cut=np.r_[0,np.flatnonzero(stamp[1:]!=stamp[:-1])+1,len(stamp)]
        found=set()
        for left,right in zip(cut[:-1],cut[1:]):
            if left==right:
                continue
            found.add(stamp[left])
            m=Marks(x['t'][left:right],v[left:right],x['w'][left:right])
            if not np.all(np.diff(m.t)>0) or not np.isfinite(m.u).all():
                raise ValueError((path.name,stamp[left]))
            yield stamp[left],m
        if sorted(found)!=batch:
            raise ValueError('Missing selected file')


def thin(t):
    return t[np.r_[True,np.diff(t)>.12]] if len(t) else t


def pace(q,a):
    if len(q)<9:
        return None
    d=np.diff(q)
    local=np.array([np.median(d[max(0,i-5):i+6]) for i in range(len(d))])
    good=d[(local>.3)&(local<2.)&(abs(d/local-1)<.25)]
    if len(good)<8:
        return None
    m=np.median(good)
    if max(d.max(),q[0]-a+15)<max(4.,3*m) and a-q[-1]<=2*m:
        return m


def directions(x,a):
    end=x.t.searchsorted(a)
    if end<9:
        return
    u=x.u[:end]
    neighbours=u@u.T>C3
    count=neighbours.sum(1)
    earlier=[]
    while count.max()>=9:
        k=count.argmax()
        g=np.median(u[neighbours[k]],axis=0)
        g/=np.linalg.norm(g)
        count[u@g>C6]=0
        count[k]=0
        m=pace(thin(x.t[:end][u@g>C3]),a)
        if m is None or abs(np.degrees(np.arcsin(g[2])))>=70:
            continue
        bearing=np.degrees(np.arctan2(g[1],g[0]))
        if any(abs((bearing-a0+180)%360-180)<15.-1e-6 for a0 in earlier):
            continue
        earlier.append(bearing)
        yield g,m


def gap(q,a,m):
    t=thin(q)
    k=t.searchsorted(a)-1
    if k<0:
        raise ValueError('No earlier train')
    return int(np.any((t[k:]<=a+5)&(np.diff(t[k:],append=a+18)>=max(4.,3*m))))


def vote(labels):
    ids=labels[labels>=0]
    if len(ids)==0:
        return -1,0
    n=np.bincount(ids)
    return int(n.argmax()),int((n==n.max()).sum()>1)


def measurement(x,a,g,m,removed=False):
    cos=x.u@g
    narrow=cos>C3
    post=x.t>=a
    code,tie=vote(x.label[narrow&~post])
    same=narrow|(post&(x.label==code)) if code>=0 else narrow
    wider=narrow|(post&(cos>C10))
    edit=narrow&(x.t>=a+2.125)&(x.t<=a+7.125)
    keep=~edit if removed else np.ones(len(x.t),bool)
    flags=tuple(gap(x.t[keep&k],a,m) for k in (narrow,same,wider))
    return flags,code,tie,x.t[edit]


def qualify(before,after):
    # Change must be positive. In particular a pre-existing gap cannot increase.
    h=after[0]>before[0]
    lost_wide=after[2]<=before[2]
    lost_track=after[1]<=before[1]
    return int(h),int(h and lost_wide and before[1]==0),int(h and lost_wide and lost_track)


def bits(f):
    return ''.join(map(str,f))


def evaluate(station,stamp,all_marks,a):
    x=all_marks.window(a)
    for i,(g,m) in enumerate(directions(x,a)):
        before,code,tie,edit=measurement(x,a,g,m)
        after,_,_,_=measurement(x,a,g,m,True)
        h,candidate,lost=qualify(before,after)
        yield dict(station=station,recording=stamp,start=a,index=i,before=bits(before),
                   after=bits(after),h=h,candidate=candidate,lost=lost,missing=int(code<0),
                   tie=tie,removed=len(edit))


def key(r):
    return r['station'],r['recording'],int(r['start']),int(r['index'])


def sample(records):
    options=sorted((r for r in records if int(r['candidate'])),key=key)
    if len(options)!=len({key(x) for x in options}):
        raise ValueError('Duplicate key')
    ix=np.random.default_rng(394827).choice(len(options),size=min(len(options),48),replace=False)
    return [options[k] for k in ix]


def groups(records):
    sites=defaultdict(list)
    for r in records:
        sites[r['station']].append(r)
    return sorted(sites.items())+[('total',records)]


def report(records):
    print('site / directions / H / M / joint losses / ties / unlabelled / H files / H dates / max H in file / M files / M dates / max M in file')
    for station,group in groups(records):
        c=Counter()
        for row in group:
            for k in ['h','candidate','lost','tie','missing']:
                c[k]+=int(row[k])
        by=[]
        for label in ['h','candidate']:
            files=Counter((x['station'],x['recording']) for x in group if int(x[label]))
            by.extend([len(files),len({r[:8] for s,r in files}),max(files.values(),default=0)])
        print(station,len(group),*(c[k] for k in ['h','candidate','lost','tie','missing']),*by)


def write(path,rows,fields):
    with path.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('tables',type=Path)
    p.add_argument('--draw',type=Path,required=True,help='new CSV for the frozen draw')
    p.add_argument('--cases',type=Path,help='optional new local CSV of all windows')
    a=p.parse_args()
    cases=[]
    with duckdb.connect(config={'threads':1,'memory_limit':'256MB'}) as db:
        for s in pinned(a.tables):
            files=include(s)
            print(s,'files',len(files),flush=True)
            for stamp,x in lists(db,a.tables/(s+'.parquet'),sorted(files)):
                for start in range(90,files[stamp]-29,30):
                    cases.extend(evaluate(s,stamp,x,start))
    report(cases)
    chosen=sample(cases)
    print('sampled cases, files, dates',len(chosen),len({key(r)[:2] for r in chosen}),
          len({r['recording'][:8] for r in chosen}))
    fields=KEYS+'before after h candidate lost missing tie removed'.split()
    write(a.draw,chosen,fields)
    if a.cases:
        write(a.cases,cases,fields)


if __name__=='__main__':
    main()
