"""T-793. Maximal run after conditioning on the number of regular gaps."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, groupby
from math import comb, log
from pathlib import Path
import csv
import sys

import numpy as np
from scipy.io import loadmat


def longest(flags):
    return max((len(list(g)) for ok,g in groupby(flags) if ok),default=0)


@lru_cache(None)
def expected(n, k):
    # m failure-delimited slots. Inclusion/exclusion for slots with at least s passes.
    m = n-k+1
    counts = [comb(n-i,m-1) for i in range(k+1)]
    num = sum((-1)**(j+1)*comb(m,j)*sum(counts[j::j]) for j in range(1,min(k,m)+1))
    return num/counts[0]


def read(root):
    pin = root/'data/manifest.csv'
    assert sha256(pin.read_bytes()).hexdigest()=='d261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d'
    with pin.open(encoding='utf-8-sig') as f:
        hashes = {row['path']:row['sha256'] for row in csv.DictReader(f)}
    def rows(name):
        key = 'data/dswp/buzz_'+name+'.csv'
        assert sha256((root/key).read_bytes()).hexdigest()==hashes[key]
        with (root/key).open(encoding='utf-8-sig') as f:
            yield from csv.DictReader(f)
    marks = defaultdict(list)
    for r in rows("clicks"):
        v = marks[r['event_id']]
        assert len(v)+1==int(r['click_index'])
        v.append(float(r['click_time_from_buzz_start_s']))
    for r in rows("events"):
        t = marks.pop(r['event_id'])
        assert int(r['n_clicks'])==len(t)
        yield r['individual_id'],(r['deployment_id'],r['dive_id']),int(r['buzz_order_in_dive']),np.array(t)
    assert not marks
    mat = root/'sw17_196a_data.mat'
    assert sha256(mat.read_bytes()).hexdigest()=='8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004'
    for d in loadmat(mat,simplify_cells=True)['whale']:
        if np.isfinite(d['buzz_no']):
            trains = [d['CLbuzz']] if d['buzz_no']==1 else d['CLbuzz']
            for j,t in enumerate(trains,1):
                yield 'external',int(d['dive_no']),j,np.ravel(t)


def prepare(root):
    events = defaultdict(dict)
    for individual,dive,j,t in read(root):
        t = t-t[0]
        g = np.diff(t)
        if len(g)<9 or not np.isfinite(t).all() or min(g)<=0:
            continue
        m = np.median(g)
        flags = abs(g/m-1)<=.10
        k,n,r = int(sum(flags)),len(g),longest(flags)
        slot = events[individual,dive]
        assert j not in slot
        slot[j] = ([j,log(t[-1]),log(m),log(len(t))],t[9]/t[-1],
                   [r/n,(r-expected(n,k))/n,k/n])
    allrows = []
    for (individual,dive),items in events.items():
        for j in sorted(items):
            if j+1 in items:
                allrows.append((individual,dive,*items[j],items[j+1][-1]))
    return allrows


def score(rows, person, mode, detail=None):
    x,y,groups = [],[],defaultdict(list)
    for whale,dive,base,cue,self_values,future in rows:
        if person!='external' and whale=='external':
            continue
        if whale==person:
            groups[dive].append(len(x))
        hist = [self_values[mode]]+([self_values[2]] if mode==1 else [])
        x.append([*base,*hist,cue])
        y.append(future[mode])
    x,y = np.array(x),np.array(y)
    use = np.ones(len(x),bool)
    for ix in groups.values():
        use[ix] = False
    z = (x-x[use].mean(0))/x[use].std(0)
    avg = y[use].mean()
    def fit(a):
        u = a[use]
        return np.linalg.solve(u.T@u+np.eye(u.shape[1]),u.T@(y[use]-avg))
    h = z[:,:-1]@fit(z[:,:-1])+avg
    coef = fit(z)
    p = z@coef+avg
    losses = []
    for dive,ix in groups.items():
        q = z[ix].copy()
        q[:,-1] = np.roll(q[:,-1],-(len(ix)//2))
        shuffled = q@coef+avg
        losses.append(abs(np.column_stack([h[ix],p[ix],shuffled])-y[ix,None]).mean(0))
        if detail is not None:
            for i,a in zip(ix,shuffled):
                print(dive,int(x[i,0]),y[i],h[i],p[i],a,sep='\t',file=detail)
    mat = np.array(losses)
    delta = mat[:,0]-mat[:,1]
    print('panel',person,mode,'train test dives',use.sum(),(~use).sum(),len(mat),
          'MAE',mat.mean(0),'gain',delta.mean(),'slope',coef[-1],'wins',sum(delta>0))
    if person=='external' and mode==1:
        draws = np.random.default_rng(35).choice(delta,size=(10000,len(delta))).mean(1)
        print("CI",np.quantile(draws,[.025,.975]),"minimum omission",
              (delta.sum()-max(delta))/(len(delta)-1))
        for d,l in zip(groups,mat):
            print('dive',d,len(groups[d]),*l)
    return delta.mean()


def main(root,out):
    for n in range(1,13):
        for k in range(n+1):
            a = [longest(i in ix for i in range(n)) for ix in combinations(range(n),k)]
            assert expected(n,k)==sum(a)/len(a)
    rows = prepare(root)
    score(rows,'external',0)
    with out.open('x') as stream:
        score(rows,'external',1,stream)
    score(rows,'external',2)
    people = sorted({r[0] for r in rows}-{'external'})
    gains = [score(rows,w,1) for w in people]
    print('individuals, mean, wins',len(gains),np.mean(gains),sum(g>0 for g in gains))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
