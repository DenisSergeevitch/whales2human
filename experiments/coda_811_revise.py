"""22 December 2026. Adjacent waveform similarity and B-only level after initial scoring."""
from itertools import pairwise
from math import hypot,log10
from pathlib import Path
from statistics import mean
import runpy

import numpy as np

here = Path(__file__).resolve()
public = here.stem.startswith("coda_")
source = runpy.run_path(str(here.with_name("coda_811.py" if public else "main.py")))
other = runpy.run_path(str(here.with_name("coda_811_check.py" if public else "check.py")))


def direct(cuts):
    def corr(a,b):
        full = np.correlate(a,b,'full')
        return max(abs(full[105:136]))/(np.linalg.norm(a)*np.linalg.norm(b))
    def level(a):
        return 20*log10(np.linalg.norm(a))
    values = []
    for (a,b),(u,v) in pairwise(cuts):
        predicted = level(u)+level(b)-level(a)
        values.append([corr(a,u),corr(b,v),abs(level(v)-predicted),
                       abs(level(v)-level(b)),abs(level(u)-level(a))])
    return np.mean(values,axis=0)


def explicit(cuts):
    def similarity(x,y):
        u,v = x/hypot(*x),y/hypot(*y)
        return max(abs(u[max(0,k):121+min(0,k)]@v[max(0,-k):121-max(0,k)])
                   for k in range(-15,16))
    a,b = zip(*cuts)
    da,db = [[10*log10((y@y)/(x@x)) for x,y in pairwise(seq)] for seq in (a,b)]
    return [mean(similarity(x,y) for x,y in pairwise(seq)) for seq in (a,b)]+[
        mean(abs(y-x) for x,y in zip(da,db)),mean(map(abs,db)),mean(map(abs,da))]


def fmt(v):
    return ' '.join(f'{x:.7f}' for x in v)


rows,marks = source["read"]()
independent = {(a,b):(good,seq,t) for a,b,good,seq,t in other['matching']()}
for (a,b),links in source["links"](rows):
    good,seq,times = independent[a,b]
    assert sorted(links)==sorted(good)
    x,y = source["audio"](a),source["audio"](b)
    for mode in ["main","screen"]:
        xx = other["cut"](a,times[a],[q for i,_ in good for q in seq[i]],mode)
        yy = other["cut"](b,times[b],[q for _,j in good for q in seq[j]],mode)
        results = []
        nsteps = 0
        for i,j in links:
            cuts = []
            for t,u in zip(rows[i],rows[j]):
                p = source["pulse"](x,t,marks[a],mode)
                q = source["pulse"](y,u,marks[b],mode)
                if p is not None and q is not None:
                    cuts.append((p,q))
            check = [(xx[t],yy[u]) for t,u in zip(seq[i],seq[j]) if t in xx and u in yy]
            assert len(cuts)==len(check)
            if len(cuts)<3:
                continue
            v = direct(cuts)
            np.testing.assert_allclose(v,explicit(check),rtol=0,atol=1e-10)
            print('case',a,b,mode,i[1],j[1],len(cuts)-1,fmt(v))
            results.append(v)
            nsteps += len(cuts)-1
        z = np.array(results)
        diff = z[:,3]-z[:,2]
        leave = [(diff.sum()-g)/(len(diff)-1) for g in diff]
        print('means',a,b,mode,len(results),nsteps,fmt(z.mean(0)))
        print('gain',a,b,mode,fmt([diff.mean(),min(leave),max(leave)]),'wins',int((diff>0).sum()))
print('Both signal readers and score implementations agree.')
