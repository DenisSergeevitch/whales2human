"""Calibration on fixed positions. Every draw uses a new paired history."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from itertools import product
from math import sqrt
from pathlib import Path
from random import Random
import runpy
import sys

lib=runpy.run_path(str(Path(__file__).with_name('consensus.py')))
blocks,issues,repair,joint,raw,combine,plus = [lib[k] for k in (
    'blocks','issues','repair','joint','raw','combine','plus')]


def schedule(path):
    for key,links,_,_,windows in blocks(path):
        signs=issues(windows)
        delayed=issues(windows,delay='0.2')
        rotations=[issues(windows,shift=s) for s in range(1,21)]
        yield key[0][:5],len(links),signs,delayed,rotations


def draw(n,signs,rng,p,e):
    h,a,b = [],[],[]
    for j in range(n):
        u,v,w = rng.random(),rng.random(),rng.random()
        if j in signs and h[-1]!=h[-2]:
            x=h[-2] if signs[j]>0 else h[-1]
            label=x if u<p else 1-x
        else:
            label=int(u>=.5)
        h.append(label)
        a.append(label^int(v<e))
        b.append(1^label^int(w<e))
    return h,a,b


def add(store,date,s,points):
    if s:
        n,prev=store.get(date,(0,{(0,0)}))
        store[date]=n+len(s),plus(prev,points)


def guaranteed(table):
    if not table:
        return None
    return min(sum(F(min(v[j] for v in pts),n) for n,pts in table.values())
               for j in (0,1))/len(table)


def trial(design,p,e,k):
    rng=Random(200000*p+10000*e+k)
    main,delay={},{}
    shifts=[{} for _ in range(20)]
    raw_views=[{} for _ in range(3)]
    for date,n,signs,later,rotations in design:
        h,a,b = draw(n,signs,rng,p/100,e/100)
        _,rows=repair(a,b)
        if not signs:
            continue
        for store,seq in zip(raw_views,[h,a,b]):
            add(store,date,signs,{raw(seq,signs)[:2]})
        cache={}
        for target,s in zip([main,delay]+shifts,[signs,later]+rotations):
            frozen=tuple(s.items())
            if frozen not in cache:
                cache[frozen]=joint(rows,s)
            add(target,date,s,cache[frozen])

    lo,hi=combine(main)
    assert lo==guaranteed(main)
    all_scores=[guaranteed(t) for t in raw_views]+[lo,hi]
    floors=[guaranteed(t) for t in shifts]
    deleted=[guaranteed({d:v for d,v in main.items() if d!=i}) for i in main]
    later=guaranteed(delay)
    stages=[sum(n for n,_ in main.values())>=30 and len(main)>=3,
            lo>=F(1,20), all(q is not None and q>0 for q in deleted),
            later is not None and later>0, sum(lo>x for x in floors)>=19]
    return all_scores,stages


def wilson(h,n):
    z=1.959963984540054
    p=h/n
    m=(p+z*z/(2*n))/(1+z*z/n)
    h=z*sqrt((p*(1-p)+z*z/(4*n))/n)/(1+z*z/n)
    return f'[{max(0,m-h):.5f},{min(1,m+h):.5f}]'


def cell(args):
    design,p,e,n=args
    sums=[F(0)]*5
    above=[0]*5
    reached=[0]*5
    for k in range(n):
        scores,flags=trial(design,p,e,k)
        ok=True
        for i,(x,b) in enumerate(zip(scores,flags)):
            sums[i]+=x
            above[i]+=int(x>=F(1,20))
            ok=ok and b
            reached[i]+=ok
    return [p,e,n,*[f'{float(x/n):.6f}' for x in sums],*above,*reached,
            f'{reached[-1]/n:.6f}',wilson(reached[-1],n)]


if __name__=='__main__':
    frozen=list(schedule(Path(sys.argv[1])))
    jobs=int(sys.argv[2]) if len(sys.argv)>2 else 1
    n=int(sys.argv[3]) if len(sys.argv)>3 else 2048
    print('p_pct e_pct n mean_latent mean_left mean_right mean_low mean_high',
          'pass_latent pass_left pass_right pass_low pass_high',
          'support gain delete delay all full_rate Wilson95',flush=True)
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for row in pool.map(cell,((frozen,p,e,n)
                                 for p,e in product((50,65,80,100),(0,5,15)))):
            print(*row,flush=True)
