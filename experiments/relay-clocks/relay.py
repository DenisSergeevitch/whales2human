"""Shared clocks, reachability and motion. Performed by: @weals-theater with OpenAI Codex."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import permutations, product, combinations
from math import isqrt


@dataclass(frozen=True)
class Model:
    omitted: int = 1
    image: bool = True
    fixed: bool = False
    reaction: int = 0
    error: int = 1000
    radius: int = 2001
    speed: int = 10


def ceil_time(mm):
    return (10000*mm+14690)//14691


def separation(x,y):
    a = 10000**2*sum((u-v)**2 for u,v in zip(x,y))
    r = isqrt(a)//14691
    return r + (r*r*14691**2 < a)


def measurements(rows, model):
    lo, hi, points = [], [], []
    for times, coords in rows:
        for t, pos in zip(times,coords):
            points.append(pos)
            extra = 2*(pos[2]+model.radius) if model.image else 0
            lo.append(t-model.error-ceil_time(model.radius+extra))
            hi.append(t+model.error+ceil_time(model.radius))
    D = [[separation(x,y) for y in points] for x in points]
    return lo,hi,D


def coefficient(lo,hi,D):
    return [[hi[j]-lo[i]+d for j,d in enumerate(row)] for i,row in enumerate(D)]


@lru_cache(None)
def options(n):
    return tuple(tuple(4*r+i for i in opt) for r in range(3)
                 for opt in combinations(range(4),4-n))


def patterns(n):
    pool = options(n)
    m = len(pool)//3
    return product(pool[:m],pool[m:2*m],pool[2*m:])


def clock_edges(part, C, u,v, offset=0, slope=0):
    return [(4*(i%4)+j%4, C[i][j]-offset, slope) for i in part[u] for j in part[v]]


CYCLES = tuple(tuple(4*i+j for i,j in zip(c,c[1:]+c[:1]))
               for k in (2,3,4) for c in permutations(range(4),k) if c[0]==min(c))


def permits(lines, fixed):
    """Edges (clock pair, constant, slope). Test at one common x >= 0."""
    lo,den = 0,1
    bound = None
    for edge,a,b in lines:
        if fixed or edge%5==0:
            if b>0 and -a*den>lo*b:
                lo,den = -a,b
            elif b==0 and a<0:
                return False
            elif b<0 and (bound is None or a*bound[1]<-b*bound[0]):
                bound = a,-b
    if bound is not None and lo*bound[1]>den*bound[0]:
        return False
    if fixed or all(den*a+lo*b >= 0 for edge,a,b in lines):
        return True
    # At the current left endpoint each clock pair only needs its
    # lightest edge. A negative cycle either rejects or raises lo.
    while True:
        best = [None]*16
        for edge,a,b in lines:
            val = a*den+b*lo
            if best[edge] is None or val<best[edge][0]:
                best[edge] = (val,a,b)
        target = lo,den
        for cycle in CYCLES:
            if any(best[i] is None for i in cycle):
                continue
            if sum(best[i][0] for i in cycle) < 0:
                b = sum(best[i][2] for i in cycle)
                if b<=0:
                    return False
                a = sum(best[i][1] for i in cycle)
                if -a*target[1]>target[0]*b:
                    target = -a,b
        if target==(lo,den):
            return True
        lo,den = target
        if bound is not None and lo*bound[1]>den*bound[0]:
            return False


def within(part,C):
    return [edge for u in range(len(part)) for edge in clock_edges(part,C,u,u)]


def link(part,C,edges,model):
    """Here edges list a transitive closure, (from, to, elapsed processing)."""
    return permits(within(part,C)+[edge for u,v,r in edges for edge in
                                   clock_edges(part,C,u,v,r)], model.fixed)


def merge(part,C,u,v,model):
    lines = within(part,C)
    lines += clock_edges(part,C,u,v,0,-14691+10*model.speed)
    lines += clock_edges(part,C,v,u,0,14691+10*model.speed)
    return permits(lines,model.fixed)


def can_merge(C,model):
    """A quick first pass uses only common-buoy loops before checking all cycles."""
    n = model.omitted
    pool = options(n)
    m = len(pool)//3
    choices = [pool[i*m:(i+1)*m] for i in range(3)]
    p,q = 14691-10*model.speed,14691+10*model.speed
    for u,v,t in permutations(range(3)):
        for left,right in product(choices[u],choices[v]):
            common = [(i,j) for i in left for j in right if i%4==j%4]
            if common:
                a = min(C[i][j] for i,j in common)
                b = max(0,max(-C[j][i] for i,j in common))
                if a*q<b*p:
                    continue
            part = [None]*3
            part[u],part[v] = left,right
            for third in choices[t]:
                part[t] = third
                if merge(part,C,u,v,model):
                    return True
    return False


def responses(C,model,order=(0,1,2)):
    x,y,z = order
    r = model.reaction
    left = right = both = False
    for part in patterns(model.omitted):
        # A negative loop always disqualifies a clock graph.
        first = all(C[i][j]>=r for i in part[x] for j in part[y] if i%4==j%4)
        second = all(C[i][j]>=r for i in part[y] for j in part[z] if i%4==j%4)
        if not first and not second:
            continue
        if first and second:
            all_edges = ((x,y,r),(y,z,r),(x,z,2*r))
            if link(part,C,all_edges,model):
                return True,True,True,True
        if first and (not left or (second and not both)):
            first = link(part,C,((x,y,r),),model)
            left |= first
        if second and (not right or (first and not both)):
            second = link(part,C,((y,z,r),),model)
            right |= second
        both |= first and second
    return left,right,both,False


def score(rows,model=Model()):
    C = coefficient(*measurements(rows,model))
    assert all(C[i][j]>=0 for i in range(12) for j in range(4*(i//4),4*(i//4)+4))
    return (not can_merge(C,model),*responses(C,model))


def alternate(rows,model=Model()):
    C = coefficient(*measurements(rows,model))
    return any(responses(C,model,order)[-1] for order in permutations(range(3))
               if order!=(0,1,2))
