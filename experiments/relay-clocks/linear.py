"""Independent explicit metric LP for checks. Performed by: @weals-theater with OpenAI Codex."""
from itertools import combinations
from functools import lru_cache

import numpy as np
from scipy.optimize import linprog


@lru_cache(None)
def triangles():
    # Clocks 0..3, emissions 4..6. Variables for all six types of
    # distance involving at least one emitting point (three point to
    # station lists, three point to point distances).
    edges = list(combinations(range(15),2))
    loc = {e:i+7 for i,e in enumerate(edges)}
    rows = []
    for i,j,k in combinations(range(15),3):
        if k<12:
            continue
        block = np.zeros((3,7+len(edges)))
        col = [loc[i,j],loc[i,k],loc[j,k]]
        block[:,col] = 2*np.eye(3)-np.ones((3,3))
        rows.append(block)
    A = np.vstack(rows)
    return edges, loc, A


def possible(data,part,m,arrows=(),motion=None):
    """Use all triangle inequalities. No clock projection or path closure."""
    lo,hi,d = data
    edges,loc,geom = triangles()
    limits = []
    rows = []
    def add(rhs, coefficients):
        z = np.zeros(geom.shape[1])
        for k,b in coefficients:
            z[k] += b
        rows.append(z)
        limits.append(rhs)
    for u,ids in enumerate(part):
        for i in ids:
            w = ((i%4,1),(u+4,1),(loc[i,u+12],1))
            add(hi[i],w)
            add(-lo[i],[(k,-b) for k,b in w])
    for u,v,r in arrows:
        add(-r,[(u+4,1),(v+4,-1),(loc[min(u,v)+12,max(u,v)+12],1)])
    if motion is not None:
        u,v = motion
        rate = 10*m.speed/14691
        add(0,[(u+4,rate),(v+4,-rate),(loc[min(u,v)+12,max(u,v)+12],1)])
        add(0,[(u+4,1),(v+4,-1)])
    bounds = [(0,0) if m.fixed or k==0 else (None,None) for k in range(4)]
    bounds += [(None,None)]*3
    bounds += [(d[i][j],d[i][j]) if j<12 else (0,None) for i,j in edges]
    result = linprog(np.zeros(geom.shape[1]),np.vstack((geom,rows)),
                     np.r_[np.zeros(len(geom)),limits],bounds=bounds, method='highs')
    if result.status not in (0,2):
        raise RuntimeError(result.message)
    return result.success
