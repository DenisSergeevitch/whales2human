"""Threshold certificate for the three nonwearer onset inputs in the later tags."""
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
import runpy
import json
import sys

S = 10**6
D = S//5
BIG = 10**20
BANDS = ((0,D,1),(D,4*D,1),(4*D,8*S,5))


def interval(gaps,r,cap):
    # r required hits among marks, clipped at cap. The first mark always opens.
    seq = [BIG]+sorted(gaps,reverse=True)+[0]*(cap+1)
    return (1 if r==cap else seq[r+1]+1,seq[r])


def intersect(intervals):
    lo,hi = 1,BIG
    for a,b in intervals:
        lo,hi = max(lo,a),min(hi,b)
    return lo,hi


def restrictions(b,t,gaps):
    out = []
    for lo,hi,cap in BANDS:
        def bounds(seq):
            return bisect_right(seq,t-hi),bisect_right(seq,t-lo)
        i,j = bounds(b.other_clicks)
        x,y = bounds(b.other)
        out.append(interval(gaps[i:j],min(cap,y-x),cap))
    return out


def phases(blocks):
    # Each block starts at a knot. Count its right-open span plus any
    # adjustment for the exact knot, separately from its right limit.
    jumps = defaultdict(int)
    points = defaultdict(int)
    jumps[0] = 0
    for a,b,on,mid in blocks:
        if mid:
            jumps[0] += b//D-a//D
            jumps[a%D] += 1
            jumps[b%D] -= 1
        points[a%D] += int(on)-int(mid)
    level = 0
    counts = []
    for t in sorted(jumps.keys()|points.keys()):
        level += jumps[t]
        counts.extend((level,level+points[t]))
    return min(counts),max(counts)


def certificate(b,cells,g):
    gaps = [BIG]+[v-u for u,v in zip(b.other_clicks,b.other_clicks[1:])]
    blocks = []
    all_ranges = []
    for _,a,z in cells(b):
        pt = restrictions(b,a,gaps)
        mid = restrictions(b,(a+z)/2,gaps) if z>a else None
        all_ranges.append(pt)
        if mid:
            all_ranges.append(mid)
        blocks.append((a,z,pt,mid))
    bands = [intersect(p) for p in zip(*all_ranges)]
    assert all(lo<=g<=hi for lo,hi in bands[:2])
    if bands[2][0]<=bands[2][1]:
        assert bands[2][0]<=g<=bands[2][1]
        return dict(bands=bands,optimum=intersect(bands))
    h = bands[2][1]
    assert g>h
    def forced(predicate):
        return phases((a,z,predicate(u),v is not None and predicate(v)) for a,z,u,v in blocks)
    small = forced(lambda q:q[2][0]>h)
    large = forced(lambda q:q[2][1]==h)
    assert small[0]>large[1]
    lo,hi = intersect(w for p in all_ranges if p[2][1]>h for w in p)
    assert max(lo,h+1)<=g<=hi
    return dict(bands=bands,optimum=(max(lo,h+1),hi),split=h,lower=small,upper=large)


def run(data):
    folder = Path(__file__).parent
    c = runpy.run_path(str(folder/"burst_clocks.py"))
    lib = runpy.run_path(str(folder/"burst_input.py"))
    cells = runpy.run_path(str(folder/"burst_phases.py"))["cells"]
    streams = lib["earlier"](Path(data))
    cost,ranges = c["train"](streams,lib["CUTOFF"],lib["DEV"])
    g = ranges[0][0]
    byname = {}
    for n in sorted(set(lib["LATER"]+lib["ALT"])):
        b = c["tape"](streams[n],BIG,g)
        cert = certificate(b,cells,g)
        byname[n] = cert
        yield dict(key=n,**cert)
    for k in ("LATER","ALT"):
        bounds = [intersect(byname[n]["bands"][j] for n in lib[k]) for j in range(3)]
        opt = intersect(byname[n]["optimum"] for n in lib[k])
        assert all(opt[0]<=a<=z<=opt[1] for a,z in ranges)
        yield dict(key=k,bands=bounds,optimum=opt,min_errors=cost,winners=ranges)


def test():
    assert interval([3,5],1,1)==(1,5)
    assert interval([3,5],1,5)==(4,5)
    assert interval([3,5],0,5)==(6,BIG)
    assert interval([3,3],1,5)==(4,3)
    assert phases([(0,D,False,True)])==(0,1)
    assert phases([(1,2*D+1,True,True),(1,1,True,False)])==(2,3)
    print("Capped count and phase endpoint checks passed")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA or --test")
    if sys.argv[1]=="--test":
        test()
    else:
        for record in run(sys.argv[1]):
            print(json.dumps(record))
