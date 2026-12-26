"""Exact episode-balanced bounds on maximum component matchings."""
import csv
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from math import lcm, prod
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

here = Path(__file__).resolve().parent


def read(key, digest):
    path = here / ('id-' + key + '.csv')
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key, rows):
    with (here / f'id-bandstereo-{key}.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


members = read('audiopauses-members', 'e5c1a42662e96ff8bad2c1e6f5718a8db616ec4bab9665c391b0fe4849edb79f')
rows = read('bandstereo-pairs', 'ab786b97da63c562751b74809148ac929cc044b10bc14097f9e357561c8229e5')
crop = {r['clip']: r['group'] for r in members if r['mode']=='possible'}
episode = {r['clip']: r['group'] for r in members if r['mode']=='episode'}
assert len({(crop[i],episode[i]) for i in crop}) == len(set(crop.values()))
base = ['pulse_spectrum','early_spectrum','pulse_level','pulse_profile']
metrics = base + ['minus_'+k for k in base[1:]]
scale = lcm(*(2*int(r['n']) for r in rows))


def scores(row):
    d = 2*int(row['n'])
    units = []
    for key in base:
        x = float(row[key])
        u = round(d*x)
        assert 0<=u<=d and u/d==x
        units.append(u*(scale//d))
    return units + [units[0]-v for v in units[1:]]


def solve(pool):
    vertices = sorted({crop[r[k]] for r in pool for k in ('a','b')})
    ends = [(vertices.index(crop[r['a']]),vertices.index(crop[r['b']])) for r in pool]
    assert all(a!=b for a,b in ends)
    adj = defaultdict(list)
    for j,(a,b) in enumerate(ends):
        adj[a].append((b,j))
        adj[b].append((a,j))
    # Enumerate disjoint branches once per remaining vertex mask.
    @lru_cache(None)
    def visit(mask):
        if not mask:
            return 0,1,[]
        a = (mask & -mask).bit_length()-1
        rest = mask ^ (1<<a)
        options = [(rest,None)] + [(rest^(1<<b),j) for b,j in adj[a] if rest & (1<<b)]
        k = max(visit(m)[0]+int(j is not None) for m,j in options)
        best = [(m,j) for m,j in options if visit(m)[0]+int(j is not None)==k]
        return k,sum(visit(m)[1] for m,_ in best),best

    full = (1<<len(vertices))-1
    k,count,_ = visit(full)
    incidence = np.array([[v in e for e in ends] for v in range(len(vertices))],dtype=float)
    constraints = [LinearConstraint(incidence,0,1)]

    def optimize(weights):
        result = milp(-np.array(weights,dtype=float), bounds=Bounds(0,1),
                      integrality=np.ones(len(pool)), constraints=constraints,
                      options={'mip_rel_gap':0})
        assert result.success and result.mip_gap==0
        pick = np.flatnonzero(result.x>.5)
        assert len(pick)==k and np.all(incidence[:,pick].sum(axis=1)<=1)
        return sum(weights[j] for j in pick)

    assert optimize([1]*len(pool))==k
    # Independent count by increasing edge index, with a vertex-capacity bound.
    masks = [(1<<a)|(1<<b) for a,b in ends]
    def count_edges(indices, need):
        if not need:
            return 1
        union = 0
        for j in indices:
            union |= masks[j]
        if union.bit_count()<2*need:
            return 0
        return sum(count_edges([t for t in indices[h+1:] if not masks[t]&masks[j]], need-1)
                   for h,j in enumerate(indices))

    assert count_edges(list(range(len(pool))),k)==count
    constraints.append(LinearConstraint(np.ones((1,len(pool))),k,k))
    bounds = {}
    for key,values in zip(metrics,zip(*(scores(r) for r in pool))):
        for side,sign in [('low',-1),('high',1)]:
            weights = [sign*x for x in values]

            @lru_cache(None)
            def extreme(mask):
                if not mask:
                    return 0,()
                choices = []
                for m,j in visit(mask)[2]:
                    value,pick = extreme(m)
                    choices.append((value,pick) if j is None else (value+weights[j],pick+(j,)))
                return max(choices)

            v,pick = extreme(full)
            assert v==optimize(weights)
            assert len(pick)==k and len({i for j in pick for i in ends[j]})==2*k
            assert v==sum(weights[j] for j in pick)
            witness = ' '.join(pool[j]['a']+'/'+pool[j]['b'] for j in sorted(pick))
            bounds[key,side] = Fraction(sign*v,k*scale),witness
            extreme.cache_clear()
    visit.cache_clear()
    return k,count,bounds


summary, witnesses = [], []
for panel in ('matched','level'):
    groups = defaultdict(list)
    for r in rows:
        if r['panel']==panel:
            assert episode[r['a']]==episode[r['b']]==r['episode']
            groups[r['episode']].append(r)
    sizes,counts,limits = {},{},{}
    for e,pool in sorted(groups.items()):
        sizes[e],counts[e],limits[e] = solve(pool)
        for (key,side),(v,pick) in limits[e].items():
            witnesses.append(dict(panel=panel,episode=e,metric=key,side=side,exact=v,clip_pairs=pick))
    for cut,d in [('all','')]+[(c,e) for c in ('episode','omit') for e in sorted(groups)]:
        es = [e for e in groups if not d or (e==d)==(cut=='episode')]
        data = dict(panel=panel,cut=cut,episode=d,episodes=len(es),
                    pool=sum(len(groups[e]) for e in es),
                    greedy=sum(int(r['greedy']) for e in es for r in groups[e]),
                    maximum=sum(sizes[e] for e in es),sets=prod(counts[e] for e in es))
        for key in metrics:
            low,high = [mean(limits[e][key,side][0] for e in es) for side in ('low','high')]
            summary.append(dict(**data,metric=key,low=low,high=high,
                                low_pct=round(float(low)*100,5),high_pct=round(float(high)*100,5)))
        if cut!='omit':
            print(data)
write('bounds',summary)
write('witnesses',witnesses)
