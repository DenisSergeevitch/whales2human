"""Additional registration checks. Performed by: @weals-theater with OpenAI Codex."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from itertools import permutations, product, combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import relay
import sample

BASE = relay.Model()
FULL = replace(BASE,omitted=0)
NO_IMAGE = replace(FULL,image=False)
DIRECT = replace(NO_IMAGE,fixed=True)
NOMINAL = replace(DIRECT,radius=0)
PATH = ((0,1,0),(1,2,0),(0,2,0))


def widen(C,e):
    return [[x*e.denominator+2*e.numerator for x in line] for line in C]


def gaps(C):
    """Minimum extra microseconds on each side under station comparisons alone."""
    p,q = 14591,14791
    candidates = []
    for u,v in permutations(range(3),2):
        for pair in combinations(range(4),2):
            a = max(-C[4*v+i][4*u+i] for i in pair)
            b = min(C[4*u+i][4*v+i] for i in pair)
            candidates.append(max(F(0),F(-b,2),F(p*a-q*b,2*(p+q))))
    return min(candidates)


def motion(C):
    lo = gaps(C)
    def success(e):
        return relay.can_merge(widen(C,e),BASE)
    if success(lo):
        return lo,lo
    hi = F(1)
    while hi<=lo or not success(hi):
        hi *= 2
    while hi-lo>1:
        mid = (lo+hi)/2
        if success(mid):
            hi = mid
        else:
            lo = mid
    return lo,hi


def cause(C):
    common = offsets = False
    for part in relay.patterns(1):
        a,b,_ = PATH
        x = relay.link(part,C,(a,),BASE)
        y = relay.link(part,C,(b,),BASE)
        common |= (x and y)
        offsets |= relay.link(part,C,(a,b),BASE)
    return 'omissions' if not common else 'offsets' if not offsets else 'shared arrival'


def price(C):
    loops = [(i,) for i in range(0,16,5)]
    def cost(part):
        lines = relay.within(part,C)
        for u,v,r in PATH:
            lines += relay.clock_edges(part,C,u,v)
        w = [None]*16
        for edge,a,_ in lines:
            if w[edge] is None or a<w[edge]:
                w[edge] = a
        z = F(0)
        for cycle in [*loops,*relay.CYCLES]:
            if all(w[i] is not None for i in cycle):
                z = max(z,F(-sum(w[i] for i in cycle),2*len(cycle)))
        return z
    out = min(cost(part) for part in relay.patterns(1))
    assert out>0
    assert relay.responses(widen(C,out),BASE)[-1]
    assert not relay.responses(widen(C,out-F(1,100)),BASE)[-1]
    return out


def assign(rows,perm):
    return tuple((tuple(rows[p[u]][0][j] for j,p in enumerate(perm)),
                  tuple(rows[p[u]][1][j] for j,p in enumerate(perm))) for u in range(3))


def matchings(rows):
    for p in product(permutations(range(3)),repeat=3):
        yield assign(rows,((0,1,2),*p))


def reassigned(rows,m):
    return any(relay.can_merge(relay.coefficient(*relay.measurements(new,m)),m)
               for new in matchings(rows))


def sorted_marks(rows):
    order = [sorted(range(3),key=lambda u: rows[u][0][j]) for j in range(4)]
    return assign(rows,order)


def sort_tests(rows):
    ordered = sorted_marks(rows)
    ans = []
    part = next(relay.patterns(0))
    for model in (FULL,DIRECT,NOMINAL):
        a,b,d = relay.measurements(ordered,model)
        ans.append(relay.link(part,relay.coefficient(a,b,d),PATH,model))
    guard = all(ordered[v][0][j]-ordered[u][0][j] >= 2000+d[4*u+j][4*v+j]
                for j in range(4) for u,v in combinations(range(3),2))
    assert not guard or ans[-1]
    return (*ans,guard)


def run(items):
    sources, links = [], []
    for *_,rows in items:
        t,a,b,c,d = relay.score(rows)
        if t:
            sources.append(rows)
        if a and b and not d:
            links.append(rows)
    print('three required',len(sources),'separate failures',len(links))
    tables = [relay.coefficient(*relay.measurements(rows,BASE)) for rows in sources]
    prices = [motion(C) for C in tables]
    print('positive station bound',sum(gaps(C)>0 for C in tables))
    print('station bound attained',sum(a==b for a,b in prices))
    print('range of source thresholds in us',
          *(fn(pair[i] for pair in prices) for fn in (min,max) for i in (0,1)))
    for tol in (1000,2000):
        print('still require three at extra',tol,'us',
              sum(not relay.can_merge(widen(C,F(tol)),BASE) for C in tables))
    graphs = [relay.coefficient(*relay.measurements(rows,BASE)) for rows in links]
    print('joint failure reasons',sorted(Counter(cause(C) for C in graphs).items()))
    values = [price(C) for C in graphs]
    print('relay tolerance range in us',min(values),max(values))
    print('another order can relay',sum(relay.alternate(row) for row in links))
    print('sorted matching, primary all, fixed direct, nominal, sufficient',
          *map(sum,zip(*(sort_tests(row) for *_,row in items))),flush=True)
    for name,m in [('all',FULL),('one wrong',BASE),('all direct',NO_IMAGE)]:
        print('three required with arbitrary matching',name,
              sum(not reassigned(row,m) for row in sources),flush=True)


if __name__ == '__main__':
    items,days,profile = sample.load(*map(Path,sys.argv[1:]))
    run(items)
