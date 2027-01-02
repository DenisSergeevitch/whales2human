from collections import defaultdict
from statistics import mean

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


rows = read("rise-clock/results.txt",
    "ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808")

cases=defaultdict(dict)
for r in rows:
    if r.startswith("case sw"):
        _,tag,tick,c,side,_,_,b,p,l,_ = r.split()
        tick=int(tick)
        assert tick not in cases[tag]
        cases[tag][tick]=(int(side)==1,float(b),float(p),float(l))
assert sum(map(len,cases.values()))==194


def schedule(tag,model,lock):
    grid=cases[tag]
    last=-lock
    chosen=[]
    for t in sorted(grid):
        if t-last>=lock and grid[t][model]>=.5:
            last=t
            chosen.append(t)
    ready=sorted(t for t,row in grid.items() if row[model]>=.5)
    verify=[]
    while ready:
        verify.append(ready[0])
        ready=[t for t in ready if t>=verify[-1]+lock]
    assert chosen==verify
    return set(chosen)


for lock in (3,1):
    dates=defaultdict(list)
    print("lock",10*lock,"s, eligible",sum(map(len,cases.values())))
    for j,name in enumerate("BCL",1):
        hit=false=blocked=missed=0
        example=None
        for tag,g in sorted(cases.items()):
            take=schedule(tag,j,lock)
            suppressed=schedule(tag,j,1)-take
            good=sum(g[t][0] for t in take)
            missed+=sum(row[0] for row in g.values())-good
            hit+=good
            false+=len(take)-good
            blocked+=len(suppressed)
            if suppressed and not example:
                t=min(suppressed)
                example=(tag,max(u for u in take if u<t),t,int(g[t][0]))
            dates[tag[:-1],j].append((2*good-len(take))/len(g))
        print(name,"hits false blocked unwarned-positive",hit,false,blocked,missed,
              "example tag issued blocked outcome",example)
    values=[]
    for d in sorted({k for k,j in dates}):
        v=[mean(dates[d,j]) for j in (1,2,3)]
        values.append(v)
        print(d,*(round(a,5) for a in v))
    print("equal dates B C L",*(round(mean(c),6) for c in zip(*values)))
    for ix in (0,2):
        delta=[v[1]-v[ix] for v in values]
        loo=[mean(delta[:i]+delta[i+1:]) for i in range(len(delta))]
        print("C minus","BCL"[ix],"gain, omit range",
              *(round(x,6) for x in [mean(delta),min(loo),max(loo)]))
