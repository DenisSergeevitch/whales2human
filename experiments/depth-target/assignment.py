"""Sharp reassignment limits. Performed by: @weals-theater with OpenAI Codex."""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import linear_sum_assignment

from inputs import nearest, M


@dataclass(frozen=True)
class Result:
    n: int = 0
    varying: int = 0
    observed: tuple = (0,0,0,0)
    upper: tuple = (0,0,0,0)
    lower: tuple = (0,0,0,0)

    def __add__(self,other):
        def add(a,b):
            return tuple(x+y for x,y in zip(a,b))
        return Result(self.n+other.n,self.varying+other.varying,
                      add(self.observed,other.observed),add(self.upper,other.upper),
                      add(self.lower,other.lower))

    def support(self,k=3):
        return self.n>0 and min(self.upper[:k])>=5000*self.n


def projection(w,shared=False,guard=True):
    duration = w.e-w.s+(12*M if guard else 0)
    anchor = w.before[-1] if guard else w.unguarded[1]
    change = w.listener_change
    scale = 30*M
    if shared:
        change += w.caller_change
        scale *= 2
    return tuple(max(0,nearest(anchor*scale+change*t,scale))
                 for t in (duration,duration+60*M))


def graph(rows,strict):
    c = np.array([w.target for w in rows])
    z = np.array([w.wearer for w in rows])
    allowed = abs(c-z[:,None])>=10000
    if strict:
        for x,tol in [(z,20000), (np.array([w.listener_change for w in rows]),3000),
                      (np.array([w.caller_change for w in rows]),3000)]:
            allowed &= abs(x-x[:,None])<=tol
    assert np.diag(allowed).all()
    # With all self-assignments present an edge is usable if and only
    # if it closes a directed cycle, including itself for the diagonal.
    reach = allowed.copy()
    for i in range(len(rows)):
        reach |= reach[:,i,None]&reach[i,:]
    return allowed & reach.T


def opt(cost,valid):
    """Minimum verified by a feasible integer dual and a primal assignment."""
    n = len(cost)
    penalty = (int(abs(cost).max())+1)*(2*n+1)
    assert penalty*(2*n+1)<2**52
    a = np.where(valid,cost,penalty)
    src,dst = linear_sum_assignment(a)
    assert np.all(valid[src,dst])
    paid = a[src,dst]
    # v[j]-v[dst[i]] <= a[i,j]-paid[i]. Start all v at zero.
    adj = a-paid[:,None]
    v = np.zeros(n,dtype=np.int64)
    for _ in range(n):
        nxt = np.minimum(v,(v[dst,None]+adj).min(axis=0))
        if np.array_equal(nxt,v):
            break
        v = nxt
    u = paid-v[dst]
    assert (u[:,None]+v<=a).all() and u.sum()+v.sum()==paid.sum()
    return int(paid.sum())


def describe(matrix,valid):
    observed = int(np.trace(matrix))
    if ((matrix==np.diag(matrix)[:,None]) | ~valid).all():
        return observed,0,0
    return observed,observed-opt(matrix,valid),observed+opt(-matrix,valid)


def matrices(rows,ideal=False,signed=False,guard=True):
    c = np.array([w.target for w in rows])
    def gain(segments):
        a,b = np.array(segments).T
        if signed:
            return np.sign(c-a[:,None])*(b-a)[:,None]
        return abs(c-a[:,None])-abs(c-b[:,None])
    pre = gain([w.before if guard else w.unguarded[:2] for w in rows])
    later = [w.after if guard else w.unguarded[2:] for w in rows]
    if ideal:
        later = [(x,z) for (x,y),z in zip(later,c)]
    f = gain(later)
    own = gain([projection(w,False,guard) for w in rows])
    shared = gain([projection(w,True,guard) for w in rows])
    return f,f-pre,f-own,f-shared


def evaluate(rows,strict=False,ideal=False,signed=False,guard=True):
    if not rows:
        return Result()
    valid = graph(rows,strict)
    scores = matrices(rows,ideal,signed,guard)
    vals = [describe(m,valid) for m in scores]
    f = scores[0]
    changes = int(((f!=np.diag(f)[:,None])&valid).any(axis=1).sum())
    return Result(len(rows),changes,*map(tuple,zip(*vals)))


def day(blocks,**kw):
    return sum((evaluate(rows,**kw) for rows in blocks),Result())
