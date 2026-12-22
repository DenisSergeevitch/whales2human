"""T-1231. Calculate the exact fractions of admissible 15 s grid phases."""
from bisect import bisect_left
from math import isfinite
from pathlib import Path
import runpy
import sys

import numpy as np


GRID = 15_000


def opportunities(tracks, day, shift, lo, hi):
    """Yield age and the inclusive interval of qualifying grid points, in ms."""
    for side,other in [('a','b'),('b','a')]:
        dx = shift if side=='b' else 0
        dy = shift if other=='b' else 0
        b_track = tracks[day+other]
        b_starts = [m.start+dy for m in b_track]
        for a in tracks[day+side]:
            t = a.end+dx
            k = bisect_left(b_starts,t)-1
            if k<0 or t>hi or t>=b_track[k].end+dy:
                continue
            if min(a.start+dx,b_starts[k])<lo:
                continue
            if not all(m.label=='RC' and isfinite(m.depth) and isfinite(m.pitch)
                       for m in [a,b_track[k]]):
                continue
            first = max(a.start+dx+5000,b_starts[k]+5000,t-GRID)
            last = min(t-1,hi-GRID)
            yield t-b_starts[k],first,last


def sweep(cases,day,shift,population):
    # Sort once. Evaluate the CDF at the last occurrence of every distinct age.
    cases = sorted(cases)
    age,first,last = np.array(cases).T
    width = np.maximum(last-first+1,0)
    end = np.r_[np.diff(age)!=0,True]
    truth = np.arange(1,len(age)+1)[end]/len(age)
    weights = GRID/np.maximum(width,1)
    values = []
    for begin in range(0,GRID,250):
        phases = np.arange(begin,begin+250)[:,None]
        used = ((phases-first)%GRID)<width
        counts = used.sum(axis=1)
        assert min(counts)>0
        errors = []
        for mass in (used,used*weights):
            cdf = mass.cumsum(axis=1)[:,end]
            errors.append(np.abs(cdf/cdf[:,[-1]]-truth).max(axis=1))
        for i,(n,a,b) in enumerate(zip(counts,*errors)):
            p = i+begin
            print('cdf',day,shift,population,p,len(age),n,f'{a:.6f}',f'{b:.6f}')
            values.append((a,b,float(weights[used[i]].max()),n))
    plain,corrected,peak,n = np.array(values).T
    worst = int((corrected-plain).argmax())
    print('summary',day,shift,population,len(age),int(n.min()),int(n.max()),
          int(sum(corrected<plain-1e-12)),*np.median([plain,corrected],axis=1),
          max(plain),max(corrected),max(peak),worst,plain[worst],corrected[worst])


def main(path):
    api = runpy.run_path(str(Path(__file__).with_name('coda_1120.py')))
    tracks = api['read'](path)
    for day,(a,b,_,_) in api['SCHEDULE'].items():
        for shift in (0,-2000,2000):
            rows = list(opportunities(tracks,day,shift,a*1000,b*1000))
            sweep(rows,day,shift,'all')
            sweep([r for r in rows if r[1]<=r[2]],day,shift,'supported')


if __name__=='__main__':
    main(Path(sys.argv[1]))
