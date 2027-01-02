"""Post hoc robust ROC and tolerance checks on the identical frozen roster."""
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace
import hashlib
import runpy
import sys


def load():
    p = Path(__file__).with_name('missing_mark_graph.py')
    if (not __debug__ or p.is_symlink() or not p.is_file() or p.stat().st_size>100_000 or
        hashlib.sha256(p.read_bytes()).hexdigest()!=
        '6c6d012fda4ed3acdacfec236f0859ed3222289b3cc92818d6496ab52cf6d378'):
        raise ValueError('Check graph module and enable assertions')
    return SimpleNamespace(**runpy.run_path(str(p)))


h = load()


def successes(graph, allowed):
    return sum(g & ~allowed == 0 for g in graph)


def bounds(graph, n, budget, witness=False):
    """Compute supported frontier at a rational false positive count."""
    p = len(graph)
    lower = 0, graph.count(0), 0
    full = h.union(graph)
    upper = full.bit_count(),p,full
    if budget >= upper[0]:
        return F(p), upper,upper
    while True:
        x,y,_ = lower
        u,v,_ = upper
        assert x <= budget < u and y < v
        slope = F(v-y,u-x)
        a,b = slope.denominator,slope.numerator
        r = h.solve(graph,n,(a,b))
        denied = set(r.left)
        mask = h.union(row for i,row in enumerate(graph) if i not in denied)
        f,t = mask.bit_count(),successes(graph,mask)
        assert f == len(r.right) and t == p-len(r.left)
        gap = a*(t-y)-b*(f-x)
        assert gap >= 0
        if gap == 0:
            if witness:
                print("support weights",a,b,"cost",r.cost,"flow edges",len(r.flow))
            return y + slope*(budget-x),lower,upper
        assert x < f < u
        if f <= budget:
            lower = f,t,mask
        else:
            upper = f,t,mask


def report(graph,n):
    budget = F(n,20)
    p = len(graph)
    tp,low,high = bounds(graph,n,budget,True)
    lo,_,_ = low
    hi,_,_ = high
    print("FP cap",budget,"lower FP/TP",low[:2],"upper",high[:2],
          "high probability",(budget-lo)/(hi-lo) if hi!=lo else 0)
    print("best mix TPR",tp/p,float(tp/p))


def test():
    # Exhaust all 3 x 3 graphs and all pairs of deterministic budgets.
    for encoded in range(512):
        graph = [(encoded >> (3*i)) & 7 for i in range(3)]
        tp = [max(successes(graph,m) for m in range(8) if m.bit_count()==k)
              for k in range(4)]
        for b in (F(3,20), F(3,2)):
            brute = max((tp[i]*(j-b)+tp[j]*(b-i))/(j-i)
                        for i in range(4) for j in range(4) if i<=b<j)
            assert bounds(graph,3,b)[0] == brute
    print("Synthetic ROC checks passed")


def critical(yes,no,g0,g1):
    """Find exact adjacent conflict thresholds surrounding .8."""
    moves = []
    left = [r.views() for r in yes]
    right = [r.views() for r in no]
    for i, (x,y) in enumerate(zip(g0,g1)):
        assert x & ~y == 0
        for j in h.bits(y & ~x):
            p,q = yes[i].total,no[j].total
            dist = min(max(abs(a*q-d*p),abs(b*q-e*p))
                       for a,b,_ in left[i] for d,e,_ in right[j])
            radius = F(dist, 2*p*q)
            assert h.RADIUS < radius <= 2*h.RADIUS
            moves.append((radius,i,j))
    moves.sort()
    points = sorted(set(r for r,_,_ in moves))

    def solve(radius):
        graph = g0.copy()
        for r,i,j in moves:
            if r>radius:
                break
            graph[i] |= 1 << j
        a, cover = h.score(graph,len(no))
        return a,cover.cost

    a,b = 0,len(points)-1
    assert h.score(g0,len(no))[0] >= F(4,5) > h.score(g1,len(no))[0]
    while a < b:
        j = (a+b)//2
        if solve(points[j])[0] < F(4,5):
            b = j
        else:
            a = j+1
    print("new edges",len(moves),"distinct radii",len(points))
    for title,r in [("before",points[a-1] if a else h.RADIUS),("at",points[a])]:
        v,cost = solve(r)
        print(title,r,float(r),"cost",cost,"BA",v,float(v))
        assert (v >= F(4,5)) == (title=="before")
        adj = h.conflicts(yes,no,h.normal,2*r)
        assert h.score(adj,len(no))[0] == v
    print("added edges at crossing",sum(r==points[a] for r,_,_ in moves))


def mixtures(yes,no):
    # Pre-specified question. The nonuniform weights below were chosen later.
    # Split each row into equally weighted scenarios. Give no rank information.
    # Native fours get identical replicas. A hit now protects one scenario's box.
    for weights in [(1,1,1), (3,1,1), (1,3,1), (1,1,3)]:
        def copies(rows):
            return [h.Row(r.date, v) for r in rows
                    for v,n in zip(r.views(),weights,strict=True) for _ in range(n)]
        left,right = copies(yes),copies(no)
        # Each copy is a four. Its three views are identical.
        g = h.conflicts(left,right,h.normal,2*h.RADIUS,2)
        value,proof = h.score(g,len(right))
        print('mixture',weights,'cover',proof.cost,'BA',value,float(value),flush=True)


if __name__ == "__main__":
    test()
    if len(sys.argv)==1:
        sys.exit(0)
    yr,nr = h.read(Path(sys.argv[1]))
    gs = []
    for r in (h.RADIUS, 2*h.RADIUS):
        g = h.conflicts(yr,nr,h.normal,2*r)
        print("radius",r,flush=True)
        report(g,len(nr))
        gs.append(g)
    critical(yr,nr,*gs)
    mixtures(yr,nr)
