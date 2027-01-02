"""Recount the paired decisions and invert sampling without replacement exactly."""
from argparse import ArgumentParser
from collections import Counter
from math import comb
from pathlib import Path
import csv

HERE=Path(__file__).resolve().parent


def allowed(population,n,observed,k):
    """At least 5% probability of observing as few or fewer switches when k exist."""
    total=sum(comb(k,j)*comb(population-k,n-j) for j in range(observed+1))
    return 20*total>=comb(population,n)


def upper(m,n,r):
    if not (0<=r<=n<=m):
        raise ValueError('Incompatible count')
    lo,hi=0,m+1
    while hi-lo>1:
        mid=(lo+hi)//2
        if allowed(m,n,r,mid):
            lo=mid
        else:
            hi=mid
    return lo


def read(path):
    with path.open(newline='') as f:
        data={}
        for row in csv.DictReader(f):
            key=(row['station'],row['recording'],int(row['start']),int(row['index']))
            if key in data:
                raise ValueError('Duplicate key')
            data[key]=row
    return data


def changed(before,after):
    """Only newly created narrow gaps. Return whether neither extra count increases."""
    if len(before)!=3 or len(after)!=3 or not set(before+after)<={'0','1'}:
        raise ValueError('Three binary flags required')
    if before[0]+after[0]!='01':
        raise ValueError('Expected a new narrow gap')
    return int(after[1]<=before[1] and after[2]<=before[2])


def main(path):
    panel=[x.split() for x in (HERE/'panel.txt').read_text().splitlines() if x.startswith('total ')]
    (_,count,h,m,base,*_),=panel
    count,h,m,base=map(int,(count,h,m,base))
    if not 0<=base<=h<=count or not 0<=m<=h:
        raise ValueError('Invalid panel')
    draw=read(HERE/'draw.csv')
    data=read(path)
    n=len(draw)
    if n!=min(48,m) or draw.keys()!=data.keys():
        raise ValueError('The sample and results must have the same keys')
    print('passing directions / H / M / joint losses with frozen labels',count,h,m,base)
    if not h:
        print('No new narrow gaps, no decision')
        return
    print('deterministic ceiling (%)',f'{100*m/h:.5f}')
    print('draws / files / UTC dates',n,len({k[:2] for k in draw}),len({k[1][:8] for k in draw}))
    print('station / sampled / retained both runs* / loss only after refit / loss only frozen / lost both runs / unresolved')
    print('* retained means at least one extra method registers the increase')
    counts=Counter()
    missing=Counter()
    flips=[]
    for station in sorted({k[0] for k in draw}):
        part=Counter()
        for key,r in data.items():
            if key[0]!=station:
                continue
            ref=draw[key]
            b,f=ref['before'],ref['after']
            if ref['candidate']!='1' or b[1]!='0' or f[2]>b[2] or changed(b,f)!=int(ref['lost']):
                raise ValueError('Not in the candidate stratum')
            if r['status']!='ok':
                part['unresolved']+=1
                missing[r['status']]+=1
                print('unresolved',*key,r['status'])
                continue
            a=r['new']
            if (r['before']!=b or r['fixed']!=f or a[0]+a[2]!=f[0]+f[2] or
                    r['old_missing']!=ref['missing'] or r['old_tie']!=ref['tie'] or
                    r['narrow_deleted']!=ref['removed']):
                raise ValueError(('Mismatch with the frozen draw',key))
            state=changed(b,f),changed(b,a)
            part[state]+=1
            if state[0]!=state[1]:
                flips.append((*key,f,a))
        print(station,sum(part.values()),part[0,0],part[0,1],part[1,0],part[1,1],part['unresolved'])
        counts.update(part)
    bad=sum(missing.values())
    print('total',sum(counts.values()),counts[0,0],counts[0,1],counts[1,0],counts[1,1],bad)
    for label in ('old_missing','new_missing','old_tie','new_tie'):
        print(label,sum(int(r[label]) for r in data.values() if r['status']=='ok'))
    print('number of tracks changed',
          sum(r['tracks_before']!=r['tracks_after'] for r in data.values() if r['status']=='ok'))
    for line in flips:
        print('switch',*line)
    k=upper(m,n,len(flips)+bad)
    print('possible switches in sample',len(flips),len(flips)+bad)
    print('one-sided 95% upper count among candidates',k,'upper % of H',f'{100*k/h:.5f}')
    print('bound strictly below five percent',20*k<h)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('results',nargs='?',type=Path,default=HERE/'refits.csv')
    main(p.parse_args().results)
