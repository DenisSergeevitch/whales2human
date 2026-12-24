"""Bounds conditional on fixed windows, on an exact common clock."""
from bisect import bisect_right
from collections import defaultdict, Counter
from fractions import Fraction as F
from math import lcm
from pathlib import Path
from typing import NamedTuple
import json
import runpy
import sys

BANDS = ((-10,-5),(-5,-2),(-2,0),(0,2),(2,5),(5,10),(-5,0),(0,5),(-10,0),(0,10))
MAY = ((27,12.47),(19,8.80),(7,6.88),(7,6.18),(15,11.18),(19,16.93),
       (26,15.68),(22,17.36),(53,28.14),(41,34.12))
TAG = {"sw140a":(36,33,8,3.96851484),"sw140b":(116,110,29,14.53492032),
       "sw143a":(106,105,16,9.63767493)}


class Span(NamedTuple):
    sheet: str
    origin: int
    length: int
    event: bool
    reach: int


def source(root,may,extra=None):
    code = "mirror_may.py" if may else "mirror_data.py"
    m = runpy.run_path(str(Path(__file__).with_name(code)))
    if may:
        raw,groups = m["prepare"](root,extra)
        s = lcm(10,*(x.denominator for v in raw.values() for side in v for x in side),
                *(x.denominator for block in groups.values() for r in block
                  for x in (r.length,r.origin,r.reach)))
        def tick(t):
            assert (t*s).denominator==1
            return int(t*s)
        streams = {k:tuple([tick(t) for t in side] for side in val) for k,val in raw.items()}
        spans = {k:[Span(r.sheet,tick(r.origin),tick(r.length),r.event,tick(r.reach))
                    for r in v] for k,v in groups.items()}
        return s,streams,spans,{k:k[:5] for k in groups}
    raw,days,groups,_ = m["prepare"](root)
    streams = {k:tuple([r.start for r in v if r.role==b] for b in (0,1))
               for k,v in raw.items()}
    spans = {k:[Span(r.tag,r.origin,r.length,r.event,r.reach) for r in v]
             for k,v in groups.items()}
    return m["S"],streams,spans,days


def weights(spans,s,guard):
    result = defaultdict(lambda:[0,F()])
    cases = 0
    for i,r in enumerate(spans):
        d = r.length
        def usable(w):
            return w.length>=d and (not guard or w.reach>=w.origin+d+3*s//2)
        if not (r.event and usable(r)):
            continue
        members = [(j,w) for j,w in enumerate(spans) if usable(w)]
        n = len(members)
        cases+=1
        for j,w in members:
            cell = result[w.sheet,w.origin+d]
            cell[0]+=int(j==i)
            cell[1]+=F(1,n)
    assert sum(o for o,e in result.values())==sum(e for o,e in result.values())==cases
    return dict(result)


def geometry(t,b,s):
    # Closed neighborhoods intersect the left-open, right-closed lead band.
    h = s//2
    intervals = [(v-h,v+h) for v in b[bisect_right(b,t):bisect_right(b,t+s+h)]]
    right = t+h
    for lo,hi in intervals:
        if lo>right:
            break
        right = max(right,hi)
    return bool(intervals),right>=t+s,intervals


def classify(t,a,b,s):
    local = Counter()
    for lo,hi in BANDS:
        local[lo,hi] = int(bisect_right(a,t+lo*(s//10))<bisect_right(a,t+hi*(s//10)))
    marks = a[bisect_right(a,t+s//2):bisect_right(a,t+s)]
    p,f,intervals = geometry(t,b,s)
    near = [any(lo<=x<=hi for lo,hi in intervals) for x in marks]
    local.update(possible=int(p),forced=int(f),positive=int(bool(marks)),
                 can=int(p and bool(marks)),must=int(f and bool(marks)),
                 near=int(bool(marks) and all(near)),either=int(any(near)),
                 multiple=int(len(near)>1))
    assert local["must"]<=local["near"]<=local["either"]<=local["can"]
    return local


def aggregate(records):
    actual,exp = Counter(),Counter()
    low = high = 0
    for (o,e),v in records:
        for x,k in v.items():
            actual[x]+=o*k
            exp[x]+=e*k
        left,right = (o-e)*v["must"],(o-e)*v["can"]
        low+=min(left,right)
        high+=max(left,right)
    d = actual["positive"]-exp["positive"]
    assert low<=actual["near"]-exp["near"]<=high
    assert low<=actual["either"]-exp["either"]<=high
    return dict(bands=[[actual[k],float(exp[k])] for k in BANDS],
                local={k:[actual[k],float(exp[k])] for k in actual if isinstance(k,str)},
                bounds=[float(v) for v in (low,high,d-high,d-low)],
                events=sum(w[0] for w,v in records))


def collect(root,may,guard,extra=None):
    s,streams,groups,days = source(root,may,extra)
    allsets = defaultdict(list)
    for k,spans in groups.items():
        w = weights(spans,s,guard)
        if not w:
            continue
        rec = [(pair,classify(t,*streams[sheet],s)) for (sheet,t),pair in w.items()]
        for key in ["all",days[k],k]+(["omission"] if k!=("sw140b" if may else "sw061b") else []):
            allsets[key].extend(rec)
    result = {k:aggregate(v) for k,v in allsets.items()}
    if extra and not guard:
        main = result["all"]
        assert main["events"]==234
        a,b = main["bands"][8]
        assert a==51 and abs(b-27.5374)<.000051
        expected = (2.22,2.07,.90,1.22,1.16,1.10)
        for (x,y),ratio in zip(main["bands"],expected):
            assert abs(x/y-ratio)<.00501
    elif may and not guard:
        for k,(n,m,x,y) in TAG.items():
            a,b = result[k]["bands"][8]
            assert len(groups[k])==n and result[k]["events"]==m
            assert a==x and abs(y-b)<5.01e-9,(k,a,b)
        assert result["all"]["events"]==248
        for (x,y),(a,b) in zip(MAY,result["all"]["bands"]):
            assert x==a and abs(y-b)<.00501,(a,b,x,y)
    if not may and not guard:
        assert result["all"]["events"]==959
        assert abs(result["all"]["bands"][5][1]-100.207955)<1e-5
    return result


def test():
    # Compare the interval sweep against independent endpoint and midpoint checks.
    for s in (10,20):
        for x in range(-2,2*s):
            for y in range(x,2*s):
                p,f,_ = geometry(0,[x,y],s)
                brute = [any(v>0 and abs(j-2*v)<=s for v in (x,y)) for j in range(s+1,2*s+1)]
                assert p==any(brute) and f==all(brute)
    assert geometry(0,[15],10)[:2]==(True,False)
    assert geometry(0,[0],10)[:2]==(False,False)
    assert geometry(0,[1,11],10)[:2]==(True,True)
    assert classify(0,[5,6,9,10],[1,15],10)["near"]==0
    assert classify(0,[5,6,9,10],[1,15],10)["either"]==1
    print("Band endpoints, exact coverage and mixed lead cases passed")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA or --test")
    if sys.argv[1]=="--test":
        test()
    else:
        for may in (True,False):
            for guard in (False,True):
                for key,summary in sorted(collect(Path(sys.argv[1]),may,guard).items()):
                    print(json.dumps(dict(may=may,guard=guard,key=key,**summary),allow_nan=False))
