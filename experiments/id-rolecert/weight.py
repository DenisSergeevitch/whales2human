"""Coherent bounds, flips and locks for two weighting schemes."""
from collections import Counter
import csv
from pathlib import Path
import runpy
import sys

import numpy as np

EPS = 1e-10


def combine(a,b,op,initial):
    result = np.full(len(a)+len(b)-1, initial)
    for i,x in enumerate(a):
        result[i:i+len(b)] = op(result[i:i+len(b)], x+b)
    return result


def budgets(arrays, base):
    if abs(base)<=EPS:
        return "unresolved","unresolved"
    flips = locks = np.zeros(1)
    for values in arrays:
        m = len(values).bit_length()-1
        assert 1<<m == len(values)
        v = -np.sign(base)*values
        size = np.array([i.bit_count() for i in range(len(values))])
        best = np.full(m+1,-np.inf)
        np.maximum.at(best,size,v)
        flips = combine(flips,best,np.maximum,-np.inf)
        # Each free set permits every submask. Maximize over those first.
        worst = v.copy()
        for bit in range(m):
            halves = worst.reshape(-1,2,1<<bit)
            halves[:,1] = np.maximum(halves[:,1],halves[:,0])
        lock = np.full(m+1,np.inf)
        np.minimum.at(lock,m-size,worst)
        locks = combine(locks,lock,np.minimum,np.inf)
    assert abs(flips[0]+abs(base)) < EPS and abs(locks[0]-max(flips)) < EPS
    return next((i for i,z in enumerate(flips) if z>EPS),"never"), next(i for i,z in enumerate(locks) if z < -EPS)


def main(records):
    days = sorted({d for d,_,_ in records})
    counts = Counter()
    for d,n,_ in records:
        counts[d] += n
    assert min(counts.values())>0
    largest = max(days,key=counts.get)
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow("panel weight ordinal starts pairs observed all_swapped lower upper width_share min_flip min_lock".split())
    for panel,selected in [("all",days),("omit_largest",[d for d in days if d!=largest])]:
        total = sum(counts[d] for d in selected)
        for scheme in ("date","start"):
            weighted = {d:[v/(counts[d]*len(selected) if scheme=="date" else total)
                           for day,_,v in records if d==day] for d in selected}
            combined = [v for rows in weighted.values() for v in rows]
            width = sum(np.ptp(v) for v in combined)
            for d,rows in [*weighted.items(),(None,combined)]:
                scale = (len(selected) if scheme=="date" else total/counts[d]) if d else 1
                arr = [v*scale for v in rows]
                observed,swapped,lo,hi = np.sum([[x[0],x[-1],min(x),max(x)] for x in arr],axis=0)
                share = sum(np.ptp(v) for v in rows)/width if width else 0
                if panel=="all" and scheme=="date" and not d:
                    assert np.allclose([observed,lo,hi],[-.002471,-.011051,.009520],atol=5.1e-7,rtol=0)
                out.writerow([panel,scheme,days.index(d)+1 if d else "pool",counts[d] if d else total,
                              sum(len(x).bit_length()-1 for x in arr),
                              *(f"{v:.9f}" for v in [observed,swapped,lo,hi,share]),
                              *budgets(arr,observed)])


if __name__ == "__main__":
    path = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).with_name("maps.py")
    main(runpy.run_path(str(path))["load"](Path(sys.argv[1])))
