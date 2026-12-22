"""Sharp overlap bounds for the F02 controls. Times are integer tenths of seconds."""
from bisect import bisect_right
from collections import deque
from itertools import combinations
from math import degrees
from pathlib import Path
import runpy
import sys

b = runpy.run_path(str(Path(__file__).with_name("reinforcement_bounds.py")))
f,d = b["f"],b["data"]


def duration(times,h):
    return h+sum(min(h,y-x) for x,y in zip(times,times[1:]))


def union(ids,n,h):
    """Max union length for n intervals, with backtracking."""
    assert 0<n<=len(ids) and all(x<y for x,y in zip(ids,ids[1:]))
    scores = [h]*len(ids)
    links = []
    for order in range(1,n):
        new = [0]*len(ids)
        back = [-1]*len(ids)
        recent = deque()
        far = (-1,-1)
        first = order-1
        for i in range(order,len(ids)):
            # Disjoint next interval earns h. Overlap earns ids[i]-ids[j].
            while first<i and ids[first]<=ids[i]-h:
                far = max(far,(scores[first]+h,first))
                first += 1
            while recent and recent[0][1]<first:
                recent.popleft()
            if first<i:
                value = scores[i-1]-ids[i-1]
                while recent and recent[-1][0]<=value:
                    recent.pop()
                recent.append((value,i-1))
            best = far
            if recent:
                best = max(best,(recent[0][0]+ids[i],recent[0][1]))
            new[i],back[i] = best
        links.append(back)
        scores = new
    total,k = max((v,i) for i,v in enumerate(scores))
    chosen = [ids[k]]
    for link in reversed(links):
        assert 0<=link[k]<k
        k = link[k]
        chosen.append(ids[k])
    chosen.reverse()
    assert len(chosen)==n and total==duration(chosen,h)
    return total,chosen


def verify():
    tests = 0
    for m in range(1,9):
        for ids in combinations(range(8),m):
            for h in (1,2,4,10):
                for n in range(1,m+1):
                    best = max(len({i for j in c for i in range(j,j+h)})
                               for c in combinations(ids,n))
                    assert best==union(ids,n,h)[0]
                    tests += 1
    print("verified",tests)


def right(ids,gap):
    i = len(ids)-1
    out = []
    while i>=0:
        out.append(ids[i])
        i = bisect_right(ids,ids[i]-gap,0,i)-1
    return out[::-1]


def gap_limit(ids,n):
    low,high = 1,ids[-1]-ids[0]+1
    while low+1<high:
        mid = (low+high)//2
        if len(right(ids,mid))>=n:
            low = mid
        else:
            high = mid
    selected = right(ids,low)[:n]
    assert len(selected)==n and min(y-x for x,y in zip(selected,selected[1:]))==low
    assert b["recurrence"](ids,low)>=n>b["recurrence"](ids,high)
    return low,selected


def study(folder,case):
    s = d["tag_data"](folder,case.tag)
    p,h = s["p"],list(map(degrees,s["pitch"]))
    bad = f["mask"](p,h)
    coords = [(j,f["coordinates"](p,h,j)) for j in range(100,len(p)-300)
              if 0<=p[j]<=10 and bad[j+301]==bad[j-100]]
    for shift in range(-10,11):
        t = case.clicks[0]//d["STEP"]+shift
        target = f["coordinates"](p,h,t)
        ids = [j for j,c in coords if abs(j-t)>600 and
               all(abs(x-y)<=2*scale for x,y,scale in zip(c,target,f["SCALE"]))]
        assert len(ids)>=20
        gap,witness = gap_limit(ids,20)
        print("gap",case.row,shift,len(ids),gap,len(right(ids,gap+1)),*witness)
        for end in (200,300):
            cap = b["recurrence"](ids,end)
            assert cap==len(right(ids,end))
            covered,picks = union(ids,20,end)
            assert (covered==20*end)==(cap>=20)==(gap>=end)
            print("union",case.row,shift,end,cap,covered,1-covered/(20*end),*picks)


if __name__=="__main__":
    verify()
    root = Path(sys.argv[1])
    table = d["calls"](root)
    for i in f["CASES"]:
        c, = [r for r in table if r.row==i]
        study(root,c)
