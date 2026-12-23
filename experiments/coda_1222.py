"""T-1222. Exact min/max on the integer delay grid. Times and delays in ms."""
from bisect import bisect_right
from math import isfinite
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.ndimage import minimum_filter1d, maximum_filter1d


def warnings(api, data, day, shift):
    a,b = day+"a",day+"b"
    tracks = {a:data[a], b:[r._replace(start=r.start+shift,end=r.end+shift)
                             for r in data[b]]}
    lo,hi = [x*1000 for x in api["SCHEDULE"][day][:2]]
    first = {}
    for sender,listener in [(a,b),(b,a)]:
        B = tracks[listener]
        times = [m.start for m in B]
        for m in tracks[sender]:
            s = (m.end-1)//15000*15000
            j = bisect_right(times,s)-1
            if j<0 or s<lo or s+15000>hi:
                continue
            if not all(r.label=="RC" and lo<=r.start<=s-5000 and r.end>s and
                       isfinite(r.depth) and isfinite(r.pitch) for r in (m,B[j])):
                continue
            key = (listener,B[j].row)
            if key in first:
                continue
            # Every selected end is within joint coverage on this release.
            assert B[j].end<=hi
            if j+1<len(B) and times[j+1]<=hi:
                flag = int(api["switch"](B,j))
            else:
                flag = -1 if B[j].end+1000>hi else 0
            first[key] = (m.end,B[j].end-m.end,flag)
    return sorted(first.values())


def test(rows,lo,hi,cap,rates,kind):
    d = np.arange(cap+1)
    left,right = {"flat":(cap//2,cap//2),"rise":(cap//4,cap*3//4),
                  "free":(None,None)}[kind]
    near = np.zeros(cap+1,dtype=np.int32)
    far = near.copy()
    if left is not None:
        near[d!=left], far[d!=left] = 10**6,-10**6
    t0 = lo
    loose_low = loose_high = 0
    line_low = line_high = 0
    for t,gap,label in rows:
        step = min(cap,(t-t0)*rates//1000)
        near = minimum_filter1d(near,2*step+1,mode="nearest")
        far = maximum_filter1d(far,2*step+1,mode="nearest")
        hit = (d<gap)&(gap<=d+90000)
        low = hit & (label==1)
        high = hit & (label!=0)
        near += low
        far += high
        if left is not None:
            use = (1000*abs(d-left)<=(t-lo)*rates)&(1000*abs(d-right)<=(hi-t)*rates)
            line = left+(right-left)*(t-lo)//(hi-lo)
        else:
            use = slice(None)
            line = cap//2
        loose_low += int(low[use].all())
        loose_high += int(high[use].any())
        line_low += int(low[line])
        line_high += int(high[line])
        t0 = t
    ok = slice(None) if right is None else 1000*abs(d-right)<=(hi-t0)*rates
    lower,upper = near[ok].min(),far[ok].max()
    assert loose_low<=lower<=upper<=loose_high
    return loose_low,loose_high,int(lower),int(upper),line_low,line_high


def main(path):
    api = runpy.run_path(str(Path(__file__).with_name("coda_1120.py")))
    data = api["read"](path)
    for day,(lo,hi,_,sec) in api["SCHEDULE"].items():
        for shift in (0,-2000,2000):
            rows = warnings(api,data,day,shift)
            for kind in ("flat","rise","free"):
                for rate in (14,7,28):
                    result = test(rows,lo*1000,hi*1000,sec*1000,rate,kind)
                    print("range",day,shift,kind,rate,len(rows),*result)


if __name__=="__main__":
    main(Path(sys.argv[1]))
