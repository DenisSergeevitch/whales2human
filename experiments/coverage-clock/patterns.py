"""Offset-blind eight-click pattern matching. All comparisons use exact ticks."""
from collections import Counter, defaultdict
from itertools import pairwise, product
from read_clocks import UNIT


WIDTH = UNIT//250


def sequences(t, reverse=False):
    for i in range(len(t)-7):
        a = tuple(t[i:i+8])
        if all(UNIT//4 <= y-x <= 2*UNIT for x,y in pairwise(a)):
            if reverse:
                a = tuple(a[0]+a[-1]-v for v in reversed(a))
            yield i, a


def find(x, y, alternate=False):
    # Every duration of corresponding subpatterns must agree within WIDTH.
    # Index three such comparisons, then test the full pattern.
    def key(t):
        if alternate:
            return ((t[6]-t[1])//WIDTH,(t[5]-t[2])//WIDTH,(t[4]-t[3])//WIDTH)
        return ((t[7]-t[0])//WIDTH,(t[4]-t[0])//WIDTH,(t[2]-t[0])//WIDTH)

    index = defaultdict(list)
    for i,a in x.items():
        index[key(a)].append(i)
    steps = list(product((-1,0,1), repeat=3))
    pairs = set()
    for j,b in y.items():
        u,v,w = key(b)
        for p,q,r in steps:
            for i in index.get((u+p,v+q,w+r), ()):
                a = x[i]
                if alternate:
                    ok = all(abs((a[k]-a[h])-(b[k]-b[h]))<=WIDTH
                             for k in range(1,8) for h in range(k))
                else:
                    lags = [s-t for s,t in zip(a,b)]
                    ok = max(lags)-min(lags)<=WIDTH
                if ok:
                    pairs.add((i,j))
    return pairs


def match(A, B, reverse=False):
    x = dict(sequences(A))
    y = dict(sequences(B,reverse))
    pairs = find(x,y)
    assert pairs == find(x,y,True)
    degree_a = Counter(i for i,j in pairs)
    degree_b = Counter(j for i,j in pairs)
    unique = sorted((j,i) for i,j in pairs if degree_a[i]==degree_b[j]==1)
    occupied_a, occupied_b, hits = set(),set(),[]
    for j,i in unique:
        left, right = range(i,i+8), range(j,j+8)
        if occupied_a.isdisjoint(left) and occupied_b.isdisjoint(right):
            occupied_a.update(left)
            occupied_b.update(right)
            hits.append((x[i],y[j]))
    return hits, (len(x),len(y),len(pairs),len(unique),len(hits))


def test():
    # Irregular intervals avoid accidental reversal symmetry.
    a = [0,301,770,1650,2570,3200,4170,5050]
    a = [v*(UNIT//1000) for v in a]
    b = [v+80*UNIT for v in a]
    b[-1] += WIDTH
    assert len(match(a,b)[0])==1
    assert not match(a,b,True)[0]
    b[-1] += 1
    assert not match(a,b)[0]
    assert not match(a+[v+100*UNIT for v in a],a)[0]
    assert len(match(a+[6*UNIT],a+[6*UNIT])[0])==1
