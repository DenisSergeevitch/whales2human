"""Conditional path simulation using the verified pairs. No external dependencies."""
from collections import defaultdict,Counter
from pathlib import Path
from random import Random
from statistics import fmean
import sys

paths = []
last = None
strata = defaultdict(lambda:[[],[]])
for line in Path(sys.argv[1]).read_text().splitlines():
    q = line.split()
    if q[0]!='pair':
        continue
    _,day,i,j,a,b,span,streak,gap,*_ = q
    if last!=i:
        paths.append((day,[a]))
    paths[-1][1].append(b)
    strata[day,a][int(float(gap)<=2)].append(int(a!=b))
    last = j
for key,(v,w) in sorted(strata.items()):
    if v and w:
        print('both',key,sum(w),len(w),sum(v),len(v))


def score(z):
    return [sum(a==b for a,b in zip(z,z[1:])),
            sum(a==c!=b for a,b,c in zip(z,z[1:],z[2:])),
            sum(a!=b for a,b in zip(z[:-2],z[1:]))]


rng = Random(1571)
n = 1999
total = [[0]*3 for _ in range(n)]
rest = [[0]*3 for _ in range(n)]
observed = [0]*3
reduced = [0]*3
variable = 0
for d,z in paths:
    edges = defaultdict(list)
    for a,b in zip(z,z[1:]):
        edges[a].append(b)
    actual = score(z)
    for k,v in enumerate(actual):
        observed[k]+=v
        if d!='sw061b':
            reduced[k]+=v
    values = set()
    for j in range(n):
        while True:
            pool = {a:rng.sample(w,len(w)) for a,w in edges.items()}
            seq = [z[0]]
            while pool.get(seq[-1]):
                seq.append(pool[seq[-1]].pop())
            if len(seq)==len(z):
                break
        assert seq[-1]==z[-1]
        v = score(seq)
        assert v[0]==actual[0]
        values.add(v[1])
        v[0] = score(rng.sample(z,len(z)))[0]
        for k,r in enumerate(v):
            total[j][k]+=r
            if d!='sw061b':
                rest[j][k]+=r
    variable += len(values)>1
print('variable',variable,len(paths))
for key,obs,sample in [('all',observed,total),('omit061',reduced,rest)]:
    for k,w in enumerate(zip(*sample)):
        vals = sorted(w)
        print(key,k,obs[k],fmean(vals),vals[49],vals[-50],sum(x>=obs[k] for x in vals))
    rates = sorted(r/s for _,r,s in sample)
    print(key,'rate',obs[1]/obs[2],fmean(rates),rates[49],rates[-50],sum(x>=obs[1]/obs[2] for x in rates))
