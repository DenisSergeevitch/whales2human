"""Integer necessary conditions. Each edge (i,j,w) means v[j] <= v[i]+w."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from math import ceil, floor, isqrt
from typing import NamedTuple

import numpy as np

TICK = 10**6   # ticks per ms
ROOT = 10**9   # units per mm
RAYS = ('DD', 'DR', 'RD', 'RR')


@dataclass(frozen=True)
class Mark:
    t: tuple           # A,B timestamps as exact ms
    z: tuple           # depth caps in mm
    row: tuple = ()    # source lines and ordinals


@dataclass(frozen=True)
class Budget:
    C: int = 1500
    U: int = 10
    V: int = 10
    mu: F = F(1, 2)
    drift: F = F(1, 10000)


class Tag(NamedTuple):
    lo: int
    hi: int
    extra: int


class Limit(NamedTuple):
    # The two bounds for a fixed ray and the looser bounds for DR or RD.
    lo: int
    hi: int
    dr: int
    rd: int

    def choose(self, a, b):
        return self.dr if a+b == 'DR' else self.lo, self.rd if a+b == 'RD' else self.hi


def root_up(value):
    n = isqrt(floor(value*ROOT**2))
    return F(n+(n*n < value*ROOT**2), ROOT)


def local(event, p):
    return tuple(Tag(floor(TICK*(t-p.mu)), ceil(TICK*(t+p.mu)),
                     ceil(F(2*z*TICK, p.C-p.V))) for t, z in zip(event.t, event.z))


def geometry(t, e, z, p):
    """Bounds for both orders from the same two rounded radicals."""
    u, v = t-e, t+e
    a = p.V*abs(u)
    b = p.V*abs(v)
    ra, rb = root_up(a*a+z), root_up(b*b+z)
    previous = p.C*u-a, p.C*u-ra
    following = p.C*v+b, p.C*v+rb

    def signed(lo, hi):
        return Limit(floor(lo[0]*TICK/(p.C+p.U)), ceil(hi[0]*TICK/(p.C-p.U)),
                     floor(lo[1]*TICK/(p.C+p.U)), ceil(hi[1]*TICK/(p.C-p.U)))

    forward = signed(previous, following)
    reverse = signed(tuple(-x for x in following), tuple(-x for x in previous))
    return forward, reverse, max(-previous[1], following[1])/(p.C-p.U)


class Pair:
    def __init__(self, i, j, events, budget):
        self.i, self.j = i, j
        p = budget
        a, b = events[i], events[j]
        dt = [y-x for x, y in zip(a.t, b.t)]
        e = 2*p.mu + p.drift*max(map(abs, dt))
        parts = [geometry(t, e, 4*x*y, p) for t, x, y in zip(dt, a.z, b.z)]
        self.forward, self.reverse, h = zip(*parts)
        bias = [p.drift*abs(t) for t in dt]
        k = F(p.U+p.V, p.C-p.V)
        self.delay = tuple(ceil(TICK*(x+k*min(h))) for x in bias)
        self.tie = tuple(ceil(TICK*x) for x in bias)

    def window(self, a, b, order, g):
        """Allowed x_i - x_j. Order 1 means i emits before j, 0 is a copy."""
        bounds = self.forward
        if order == -1:
            bounds = self.reverse
            a, b = b, a
        lo, hi = zip(*(lim.choose(x, y) for lim, x, y in zip(bounds, RAYS[a], RAYS[b])))
        if order == 0:
            return (0, 0) if a+b == 3 and max(lo) <= 0 <= min(hi) else None
        l, h = max(g, *lo), min(hi)
        if l <= h:
            return (l, h) if order == 1 else (-h, -l)

    def choices(self, g, copies=True, left=range(4), right=range(4)):
        for a, b in product(left, right):
            for o in ((1, -1, 0) if copies else (1, -1)):
                interval = self.window(a, b, o, g)
                if interval:
                    yield a, b, o, interval


class Problem:
    def __init__(self, events, budget=Budget()):
        self.events = events
        self.nodes = [local(event, budget) for event in events]
        self.pairs = {(i, j): Pair(i, j, events, budget)
                      for i, j in combinations(range(len(events)), 2)}


def between(src, dest, low, high):
    return (src, dest, high), (dest, src, -low)


def observation(n, tags, label):
    for side, tag in enumerate(tags):
        d = n + 1 + 2*side
        yield from between(d, d+1, 0, tag.extra)
        r = int(RAYS[label][side] == 'R')
        yield from between(n, d+r, tag.lo, tag.hi)


def connect(i, j, pair, interval, tie, latent):
    yield from between(j, i, *interval)
    if latent:
        for side, length in enumerate(pair.tie if tie else pair.delay):
            for k in (1+2*side, 2+2*side):
                yield from between(i+k, j+k, -length, length)


def graph(problem, labels, rank, g, latent=True, copies=True):
    """Labels and emission ranks are dictionaries with the same retained indices."""
    assert set(labels) == set(rank) and all(x in range(4) for x in labels.values())
    size = 5 if latent else 1
    nodes = {i: size*j for j, i in enumerate(sorted(labels))}
    edges = []
    if latent:
        for i, n in nodes.items():
            edges.extend(observation(n, problem.nodes[i], labels[i]))
    for i, j in combinations(nodes, 2):
        o = (rank[i] < rank[j]) - (rank[i] > rank[j])
        assert copies or o
        pair = problem.pairs[i, j]
        window = pair.window(labels[i], labels[j], o, g)
        assert window is not None, (i, j, o)
        edges.extend(connect(nodes[i], nodes[j], pair, window, not o, latent))
    return size*len(nodes), edges


def potentials(count, edges):
    """Bellman-Ford with all zero starts. Verify the final potentials in integers."""
    if not edges:
        return [0]*count
    a, b, w = np.array(edges, dtype=np.int64).T
    assert count*int(max(abs(w))) < 2**62
    d = np.zeros(count, dtype=np.int64)
    for _ in range(count):
        need = d[a]+w
        changed = need < d[b]
        if not changed.any():
            v = d.tolist()
            assert all(v[j]-v[i] <= c for i, j, c in edges)
            return v
        np.minimum.at(d, b[changed], need[changed])
    return None


def independent_pairs(problem, chosen, labels, g, copies=True):
    """Only pair intervals. Useful for diagnosing a genuine schedule obstruction."""
    return all(any(problem.pairs[i, j].choices(g, copies, [labels[i]], [labels[j]]))
               for i, j in combinations(sorted(chosen), 2))

