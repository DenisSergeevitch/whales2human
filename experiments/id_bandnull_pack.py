"""Exact maximum-size triangle packings checked by independent binary programs."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import lcm, prod
from pathlib import Path
from statistics import mean
import csv
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

here = Path(__file__).parent


def read(key, digest):
    path = here/f'id-{key}.csv'
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key, rows):
    with (here/f'id-bandnull-pack-{key}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


triangles = read('bandnull-triangles','0e6fb988f27a9f0ec4a6a8b934cc9a7f32c6a9c8c9283b67265d59c1be6c55c2')
crop = {r['clip']:r['group'] for r in read('audiopauses-members',
        'e5c1a42662e96ff8bad2c1e6f5718a8db616ec4bab9665c391b0fe4849edb79f') if r['mode']=='possible'}
unit = lcm(*(2*int(r['n']) for r in triangles))
by = defaultdict(list)
owner = {}
for r in triangles:
    components = {crop[i] for i in r['clips'].split()}
    e = r['episode']
    assert len(components)==3 and all(owner.setdefault(i,e)==e for i in components)
    scores = []
    for k in ('pulse','early'):
        den = 2*int(r['n'])
        num = round(float(r[k])*den)
        assert num/den==float(r[k])
        scores.append(num*(unit//den))
    scores.append(scores[0]-scores[1])
    by[e].append((r,components,scores))

metrics = ['pulse','early','difference']
witnesses = []
bounds = {}


def solve(e, rows):
    ids = sorted(set.union(*(s for r,s,v in rows)))
    bits = [sum(1<<ids.index(c) for c in s) for r,s,v in rows]
    incident = {1<<j:[i for i,b in enumerate(bits) if b&(1<<j)] for j in range(len(ids))}
    scores = [tuple(z for v in values for z in (-v,v)) for r,s,values in rows]

    @lru_cache(None)
    def pack(pool):
        # A packing either skips the pivot or uses exactly one incident triangle.
        options = [(bit,[i for i in ix if bits[i]&pool==bits[i]])
                   for bit,ix in incident.items() if bit&pool]
        if not options:
            return 0,1,((0,()),)*6
        bit,choices = min(options,key=lambda pair:len(pair[1]))
        best,n,extreme = pack(pool^bit)
        for i in choices:
            k,count,old = pack(pool^bits[i])
            if k+1<best:
                continue
            new = tuple((v+d,path+(i,)) for (v,path),d in zip(old,scores[i]))
            if k+1>best:
                best,n,extreme = k+1,count,new
            else:
                n += count
                extreme = tuple(map(max,extreme,new))
        return best,n,extreme

    k,count,extrema = pack((1<<len(ids))-1)
    pack.cache_clear()
    # Use component membership directly, independent of the bit masks.
    A = np.array([[int(c in s) for r,s,v in rows] for c in ids])
    constraints = [LinearConstraint(A,0,1)]

    def verify(values, target):
        result = milp(-np.array(values),integrality=1,bounds=Bounds(0,1),
                      constraints=constraints,options={'mip_rel_gap':0})
        assert result.success and result.mip_gap==0 and abs(-result.fun-target)<1e-6
        pick = np.rint(result.x).astype(int)
        assert max(A@pick)==1 and sum(pick)==k and pick@values==target

    verify([1]*len(rows),k)
    constraints.append(LinearConstraint(np.ones(len(rows)),k,k))
    out = dict(n=k,packings=count,greedy=sum(int(r['greedy']) for r,s,v in rows))
    for j,(value,chosen) in enumerate(extrema):
        sign = (-1,1)[j%2]
        metric = metrics[j//2]
        endpoint = metric+('_low','_high')[j%2]
        verify([sign*v[j//2] for r,s,v in rows],value)
        assert len(chosen)==k and len(set.union(*(rows[i][1] for i in chosen)))==3*k
        assert sum(rows[i][2][j//2] for i in chosen)==sign*value
        out[endpoint] = F(sign*value,k*unit)
        witnesses.append(dict(episode=e,endpoint=endpoint,rate=out[endpoint],
                              triangles='|'.join(rows[i][0]['clips'] for i in sorted(chosen))))
    return out


for e,rows in by.items():
    bounds[e] = solve(e,rows)
summary = []
for mode in ('all','episode','omit'):
    for key in ([''] if mode=='all' else sorted(by)):
        pool = [b for e,b in bounds.items() if mode=='all' or (mode=='episode')==(key==e)]
        record = dict(mode=mode,key=key,episodes=len(pool),greedy=sum(b['greedy'] for b in pool),
                      maximum=sum(b['n'] for b in pool),packings=prod(b['packings'] for b in pool))
        for metric in metrics:
            for side in ('low','high'):
                k = metric+'_'+side
                record[k] = mean(b[k] for b in pool)
        summary.append(record)
write('bounds',summary)
write('witnesses',witnesses)
