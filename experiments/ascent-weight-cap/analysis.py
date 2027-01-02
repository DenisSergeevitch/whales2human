from fractions import Fraction as F
from itertools import combinations

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


rows = read("movement-placebo/results.txt",
    "45a37a4179aa1135fe65cb3325353752066cdced17d5fd8d53f311ff7ed6ad9f")

data = {}
for r in rows:
    p=r.split()
    if len(p)>2 and p[0]=='block' and p[1].isdigit():
        data[int(p[1])] = (F(p[-2]),F(p[-1]),int(p[2]))
assert len(data)==7


def breaks(keys):
    cut = {F(0),F(1)}
    for i,j in combinations(keys,2):
        x,y,_ = data[i]
        u,v,_ = data[j]
        d=x-y-u+v
        if d:
            t=(v-y)/d
            if 0<t<1:
                cut.add(t)
    return sorted(cut)


def fill(keys,c,t):
    gains = {k:t*data[k][0]+(1-t)*data[k][1] for k in keys}
    left = F(1)
    weights = {}
    for k in sorted(keys,key=gains.get,reverse=True):
        weights[k]=min(c,left)
        left-=weights[k]
    assert left==0
    return sum(weights[k]*gains[k] for k in keys),weights


def outcome(weights):
    return tuple(sum(weights[k]*data[k][j] for k in weights) for j in [0,1])


def solve(keys,c,verbose=False):
    cuts = breaks(keys)
    value,t = min((fill(keys,c,u)[0],u) for u in cuts)
    # At the minimizing coefficient, sort tied blocks in either adjacent order.
    i=cuts.index(t)
    a=fill(keys,c,(cuts[max(0,i-1)]+t)/2)[1]
    b=fill(keys,c,(cuts[min(len(cuts)-1,i+1)]+t)/2)[1]
    x,y = outcome(a)
    u,v = outcome(b)
    if min(x,y)==value:
        w=a
    elif min(u,v)==value:
        w=b
    else:
        p=(v-u)/(x-y-u+v)
        w={k:p*a[k]+(1-p)*b[k] for k in keys}
    assert sum(w.values())==1 and min(w.values())>=0 and max(w.values())<=c
    assert min(outcome(w))==value
    if verbose:
        print("cap",str(c),"maximin",float(value),"weights",
              ' '.join(f'{k}:{float(w[k]):.6f}' for k in keys if w[k]))
    return value


keys = sorted(data)
caps = [F(1,n) for n in range(len(keys),0,-1)]
for c in caps:
    solve(keys,c,True)
n = sum(d[2] for d in data.values())
print("n-weighted",n,*map(float,outcome({k:F(data[k][2],n) for k in keys})))
for a,b in zip(caps,caps[1:]):
    if solve(keys,a)<=0<solve(keys,b):
        roots=[]
        for t in breaks(keys):
            x,y=fill(keys,a,t)[0],fill(keys,b,t)[0]
            if x<=0:
                roots.append(a-x*(b-a)/(y-x))
        c=max(roots)
        assert solve(keys,c,True)==0
        print("break-even",float(c))
for k in keys:
    print("omit",k,float(solve([j for j in keys if j!=k],F(1))))
