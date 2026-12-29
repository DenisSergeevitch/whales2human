"""Independent metric completion by LP, with a rational lower certificate."""
from itertools import combinations
from math import sqrt
import os

for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key] = '1'
from scipy.optimize import linprog
from travel import M


def solve(data, mode, reaction=0):
    """mode is 'limit', 'reply' (specified delay) or 'free' (no direction).
    Variables are all unknown distances, signed emission times and
    optionally maximum own-branch receiver distance. Solve in metres.
    """
    s = len(data.ids)
    a, b = s, s+1
    edges = [p for p in combinations(range(s+2), 2) if p[1] >= s]
    pos = {e:i for i,e in enumerate(edges)}
    u,v,w = range(len(edges),len(edges)+3)
    count = w+int(mode != 'limit')
    rows, values, over = [],[],[]

    def add(terms, rhs=0):
        line = [0]*count
        approx, upper = rhs, rhs
        for term, sign in terms:
            if isinstance(term, tuple):
                i,j = sorted(term)
                if j < s:
                    approx -= sign*sqrt(data.squares[i][j])
                    upper -= sign*(data.lower[i][j] if sign > 0 else data.upper[i][j])
                    continue
                term = pos[i,j]
            line[term] += sign
        rows.append(line)
        values.append(approx/M)
        over.append(upper)

    for edge in edges:
        add([(edge,-1)])
    # Receiver-only triangles already hold by construction in three-space.
    for i,j,k in combinations(range(s+2),3):
        if k >= s:
            for x,y,z in ((i,j,k),(j,k,i),(k,i,j)):
                add([((x,y),1), ((x,z),-1), ((y,z),-1)])
    for i,(l,h) in enumerate(data.bounds):
        src, sent = (a,u) if i < data.n else (b,v)
        add([((i,src),1),(sent,1)],h)
        add([((i,src),-1),(sent,-1)],-l)
        if mode != 'limit':
            add([((i,src),1),(w,-1)])
    cost = [0]*count
    if mode == 'limit':
        cost[u],cost[v],cost[pos[a,b]] = 1,-1,1
    else:
        cost[w] = 1
        if mode == 'reply':
            add([(u,1),(v,-1),((a,b),1)],-reaction)
        else:
            assert mode == 'free'
    sol = linprog(cost,A_ub=rows,b_ub=values,bounds=(None,None),method='highs')
    if sol.status == 2:
        return None
    if not sol.success:
        raise ArithmeticError('Unresolved full metric LP')
    if mode == 'limit':
        return -sol.fun*M

    # Turn the primal into an exact witness and round the dual outwards.
    marks = []
    for i in data.ids:
        src, sent = (a,u) if i < data.n else (b,v)
        marks.append(round((sol.x[sent]+sol.x[pos[i,src]])*M))
    high = data.witness(marks,reaction if mode == 'reply' else None)
    if high is None:
        raise ArithmeticError('LP mark repair failed at the chosen precision')
    scale = 10**9
    weights = [max(0,round(float(-v)*scale)) for v in sol.ineqlin.marginals]
    residual = [c*scale+sum(d*t for d,t in zip(column,weights))
                for c,column in zip(cost,zip(*rows))]
    absolute = max(abs(z) for pair in data.bounds for z in pair)
    diameter = max(max(row) for row in data.upper)
    box = absolute+diameter+2*high
    low = (-sum(h*t for h,t in zip(over,weights))-box*sum(map(abs,residual)))//scale
    assert type(low) is int and low <= high
    assert low-10 <= sol.fun*M <= high+10
    return low, high
