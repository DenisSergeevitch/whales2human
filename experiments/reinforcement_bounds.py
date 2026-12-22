"""Sharp cardinality and depth-count bounds for the F02 matching question."""
from bisect import bisect_right
from math import degrees, inf
from pathlib import Path
import runpy
import sys

f = runpy.run_path(str(Path(__file__).with_name("reinforcement_match.py")))
data = f["d"]


def capacity(ids,space):
    n,last = 0,-space
    for j in ids:
        if j-last>=space:
            n += 1
            last = j
    return n


def recurrence(ids,space):
    values = [0]
    for j in ids:
        values.append(max(values[-1],1+values[bisect_right(ids,j-space)]))
    return values[-1]


def optimum(ids,space,count,costs):
    # Prefix i contains the first i anchors. A predecessor ends by j-space.
    prev = [bisect_right(ids,j-space) for j in ids]
    old = [0]*(len(ids)+1)
    decisions = []
    for _ in range(count):
        take = bytearray(len(ids))
        curr = [inf]
        for i,k in enumerate(prev):
            value = old[k]+costs[i]
            take[i] = int(value<curr[-1])
            curr.append(min(value,curr[-1]))
        old = curr
        decisions.append(take)
    assert old[-1]!=inf
    picks,pos = [],len(ids)
    for flags in reversed(decisions):
        while pos and not flags[pos-1]:
            pos -= 1
        assert pos>0
        picks.append(ids[pos-1])
        pos = prev[pos-1]
    picks.reverse()
    assert len(picks)==count and all(y-x>=space for x,y in zip(picks,picks[1:]))
    return old[-1],picks


def first_limit(delta,space):
    possible = sorted(set(delta.values()))
    def indices(cut):
        return [j for j,d in delta.items() if d<=cut]
    if not possible or capacity(list(delta),space)<20:
        return None
    low,high = -1,len(possible)-1
    while low+1<high:
        mid = (low+high)//2
        if capacity(indices(possible[mid]),space)>=20:
            high = mid
        else:
            low = mid
    cutoff = possible[high]
    earlier = [j for j,v in delta.items() if v<cutoff]
    good = indices(cutoff)
    assert recurrence(earlier,space)<20<=recurrence(good,space)
    return cutoff,len(good),capacity(earlier,space),capacity(good,space)


def bounds(label,t,p,h,delta,space,cut,details):
    ids = [j for j,v in delta.items() if v<=cut]
    n = capacity(ids,space)
    assert recurrence(ids,space)==n
    size = min(n,20)
    outcomes = []
    for end in (200,300):
        for sign in (1,-1):
            values = [sign*int(p[j+end]-p[j]>=3) for j in ids]
            value,which = optimum(ids,space,size,values)
            assert all(delta[j]<=cut for j in which)
            assert sign*value==sum(p[j+end]-p[j]>=3 for j in which)
            outcomes.append(sign*value)
            if details:
                print("witness",*label,end,sign,*which)
    print("bound",*label,cut,len(ids),n,size,*outcomes)
    if details and size:
        costs = [sum((p[j-a]-p[t-a])**2+((h[j-a]-h[t-a])/5)**2
                     for a in range(0,101,10))/11 for j in ids]
        total,picks = optimum(ids,space,size,costs)
        assert all(delta[j]<=cut for j in picks)
        changes = [p[j+200]-p[j] for j in picks]
        print("best",*label,total,size,sum(x>=3 for x in changes),min(changes),max(changes),
              sum(p[j+300]-p[j]>=3 for j in picks),*picks)


def evaluate(folder,rows,case):
    s = data["tag_data"](folder,case.tag)
    p,h = s["p"],list(map(degrees,s["pitch"]))
    bad = f["mask"](p,h)
    pool = [j for j in range(100,len(p)-300)
            if 0<=p[j]<=10 and bad[j+301]==bad[j-100]]
    coords = {j:f["coordinates"](p,h,j) for j in pool}
    starts = sorted(r.clicks[0] for r in rows if r.tag==case.tag)
    def distant(j):
        a,b = j*data["STEP"],30*data["SEC"]
        i = bisect_right(starts,a+b)
        return i==0 or starts[i-1]<a-b
    for shift in range(-10,11):
        t = case.clicks[0]//data["STEP"]+shift
        target = f["coordinates"](p,h,t)
        deviation = {j:max(abs(x-y)/s for x,y,s in zip(z,target,f["SCALE"]))
                     for j,z in coords.items() if abs(t-j)>600}
        configs = [("primary",400,deviation)]
        if not shift:
            configs += [("close",100,deviation),("far",600,deviation),
                        ("nearby",400,{j:v for j,v in deviation.items() if abs(t-j)<=18000}),
                        ("no-marks",400,{j:v for j,v in deviation.items() if distant(j)})]
        for kind,space,delta in configs:
            tag = case.row,shift,kind
            limit = first_limit(delta,space)
            bounds((*tag,"fixed"),t,p,h,delta,space,2,not shift)
            if limit:
                print("limit",*tag,*limit)
                bounds((*tag,"minimal"),t,p,h,delta,space,limit[0],not shift)
            else:
                print("infeasible",*tag,capacity(list(delta),space))


if __name__=="__main__":
    root = Path(sys.argv[1])
    table = data["calls"](root)
    for i in f["CASES"]:
        c, = [r for r in table if r.row==i]
        evaluate(root,table,c)
