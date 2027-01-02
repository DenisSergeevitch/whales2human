"""Exact historical S01 comparison under one internal deletion. Python 3.11+."""
import argparse
import csv
import hashlib
import io
from bisect import bisect_left, bisect_right
from collections import Counter
from datetime import datetime
from fractions import Fraction as F
from itertools import accumulate, combinations
from pathlib import Path
from typing import NamedTuple

PIN = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
UNIT = 10000  # 100 microseconds
RADIUS = F(1, 200)


class Row(NamedTuple):
    date: str
    marks: tuple

    @property
    def total(self):
        return self.marks[-1]

    def views(self):
        # The surviving nonzero arrival times, by erased rank 2, 3 or 4.
        if len(self.marks) == 3:
            return (self.marks,)*3
        return tuple(self.marks[:j]+self.marks[j+1:] for j in range(3))


def read(path):
    if not __debug__ or path.is_symlink() or not path.is_file() or path.stat().st_size>32_000_000:
        raise ValueError('Check catalogue and enable assertions')
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != PIN:
        raise ValueError("S01 catalogue checksum mismatch")
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    yes, no = [], []
    short = 0
    for row in reader:
        day = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
        if not (2005 <= day.year <= 2012 and row["Clan"] == "EC1" and row["nClicks"] in ("4", "5")):
            continue
        times = [F(row[f"ICI{i}"])*UNIT for i in range(1, int(row["nClicks"]))]
        assert all(t.denominator == 1 for t in times)
        if min(times) < UNIT//100:
            short += 1
            continue
        item = Row(day.isoformat(), tuple(accumulate(map(int, times))))
        positive = (len(times) == 4 and min(times[:2]) > max(times[2:])
                    and 5*sum(times[:2]) >= 7*sum(times[2:]))
        (yes if positive else no).append(item)
    print("retained dates",len({r.date for r in yes+no}),"short exclusions",short)
    for name, rows in [("H", yes), ("other 5", [r for r in no if len(r.marks)==4]),
                       ("native 4", [r for r in no if len(r.marks)==3])]:
        print(name, len(rows), "dates", len({r.date for r in rows}),
              "distinct vectors", len({r.marks for r in rows}))
    return yes, no


class Index:
    """A closed-interval lookup on one ordered coordinate, returning a bit set."""
    def __init__(self, values):
        self.x, self.prefix = [], [0]
        for x, i in sorted((x, i) for i, x in enumerate(values)):
            self.x.append(x)
            self.prefix.append(self.prefix[-1] | (1 << i))

    def near(self, x, width):
        return (self.prefix[bisect_right(self.x, x+width)]
                ^ self.prefix[bisect_left(self.x, x-width)])


def normal(view):
    x, y, t = view
    return F(x, t), F(y, t)


def shifts(view):
    # All pairwise differences of the four marks, including time zero.
    return tuple(b-a for a, b in combinations((0,)+view, 2))


def conflicts(positive, negative, coordinate, width, rank="hidden"):
    # Intersect coordinates on the SAME view before folding the three rank blocks.
    n = len(negative)
    mask = (1 << n)-1
    right = [row.views() for row in negative]
    targets = [coordinate(v) for block in zip(*right) for v in block]
    index = [Index(values) for values in zip(*targets)]
    graph = []
    for row in positive:
        adjacent = 0
        for slot, view in enumerate(row.views()):
            if isinstance(rank, int) and slot+2 != rank:
                continue
            hits = (1 << (3*n))-1
            for axis, x in zip(index, coordinate(view)):
                hits &= axis.near(x, width)
            if rank == "hidden":
                adjacent |= (hits | hits >> n | hits >> (2*n)) & mask
            else:
                adjacent |= (hits >> (slot*n)) & mask
        graph.append(adjacent)
    return graph


def strip(positive, negative, transform, width=0):
    index = Index(transform(r.total) for r in negative)
    return [index.near(transform(r.total), width) for r in positive]


def bits(x):
    while x:
        b = x & -x
        yield b.bit_length()-1
        x -= b


class Result(NamedTuple):
    cost: int
    left: tuple
    right: tuple
    flow: tuple


def solve(graph, n, weights=None):
    """Bipartite blocking flow. Every left-to-right conflict arc is unlimited."""
    p = len(graph)
    a, b = weights or (n, p)
    assert min(a, b) > 0
    demand, space = [a]*p, [b]*n
    sent = [{} for _ in range(n)]
    while True:
        roots = [i for i in range(p) if demand[i]]
        vacant = sum(1 << j for j in range(n) if space[j])
        # Each breadth level uses a fresh set of right vertices.
        forward, backward = {}, {}
        reached = 0
        level = roots
        while level:
            for i in level:
                forward[i] = graph[i] & ~reached
            fresh = union(forward[i] for i in level)
            reached |= fresh
            if fresh & vacant:
                for i in level:
                    forward[i] &= vacant
                break
            level = set()
            for j in bits(fresh):
                backward[j] = [i for i in sent[j] if i not in forward]
                level.update(backward[j])
        else:
            # Final residual cut, all unsaturated left nodes on source side.
            left = tuple(i for i in range(p) if i not in forward)
            right = tuple(bits(reached))
            flow = tuple((i,j,v) for j,d in enumerate(sent) for i,v in d.items())
            answer = Result(a*len(left)+b*len(right),left,right,flow)
            verify(graph,n,answer,weights)
            return answer

        dead = 0

        def push(i, amount):
            nonlocal dead
            need = amount
            while need and (available := forward[i] & ~dead):
                bit = available & -available
                j = bit.bit_length()-1
                if vacant & bit:
                    take = min(need,space[j])
                    space[j] -= take
                    if not space[j]:
                        dead |= bit
                else:
                    # Back through earlier flow only along this level graph.
                    out = backward[j]
                    if not out:
                        dead |= bit
                        continue
                    k = out[-1]
                    cap = min(need,sent[j][k])
                    take = push(k,cap)
                    sent[j][k] -= take
                    if take < cap or not sent[j][k]:
                        out.pop()
                    if not sent[j][k]:
                        del sent[j][k]
                if take:
                    sent[j][i] = sent[j].get(i,0)+take
                    need -= take
            return amount-need

        remaining = sum(demand)
        for i in roots:
            demand[i] -= push(i,demand[i])
        assert sum(demand) < remaining


def verify(graph, n, result, weights=None):
    """A vertex cover and a feasible flow with equal costs prove optimality."""
    p = len(graph)
    left, right = set(result.left), set(result.right)
    assert left <= set(range(p)) and right <= set(range(n))
    mask = sum(1 << j for j in right)
    assert all(0 <= g < 1 << n and (i in left or not g & ~mask)
               for i, g in enumerate(graph))
    used_l, used_r = Counter(), Counter()
    for i, j, v in result.flow:
        assert 0 <= i < p and 0 <= j < n and graph[i] >> j & 1 and v > 0
        used_l[i] += v
        used_r[j] += v
    a,b = weights or (n,p)
    assert max(used_l.values(), default=0) <= a
    assert max(used_r.values(), default=0) <= b
    assert sum(used_l.values()) == result.cost == len(left)*a + len(right)*b


def score(graph, n):
    result = solve(graph, n)
    return 1-F(result.cost, 2*len(graph)*n), result


def census(pos, neg, witness=False, omit_dates=False):
    p, n = len(pos), len(neg)
    print("model,positives,negatives,edges,H_hit,negative_hit,cover_H,cover_neg,cost,denominator,best,TPR_zero_FP")
    def report(name, graph, n=n):
        acc, answer = score(graph, n)
        touched = 0
        for v in graph:
            touched |= v
        print(name, p, n, sum(g.bit_count() for g in graph), sum(bool(g) for g in graph),
              touched.bit_count(), len(answer.left), len(answer.right), answer.cost, 2*p*n,
              "%.9f"%float(acc), "%.9f"%(graph.count(0)/p), sep=",", flush=True)
        return answer

    graph = conflicts(pos, neg, normal, 2*RADIUS)
    best = report("normalized .005", graph)
    for radius in ("0", ".001", ".0025", ".01", ".02", ".05"):
        report("normalized " + radius, conflicts(pos, neg, normal, 2*F(radius)))
    for rank in ("disclosed", 2, 3, 4):
        report(f"rank {rank}", conflicts(pos, neg, normal, 2*RADIUS, rank))
    for k in (3, 4):
        rivals = [r for r in neg if len(r.marks)==k]
        report(f"only {k+1}-mark rivals", conflicts(pos, rivals, normal, 2*RADIUS), len(rivals))

    def compare(name, mask):
        report(name+" only", mask)
        return report(name+" + normalized", [a & b for a,b in zip(graph, mask)])

    bands = strip(pos, neg, lambda t: t//(UNIT//20))
    bandcover = compare("50 ms band", bands)
    for ms in (0, 1, 5, 10, 20, 100):
        compare(f"duration +/-{ms} ms", strip(pos, neg, lambda t: t, 2*ms*(UNIT//1000)))
    for ms in (1, 5, 10):
        report(f"arrival +/-{ms} ms", conflicts(pos, neg, tuple, 2*ms*(UNIT//1000)))
    report("arrival and onset +/-5 ms", conflicts(pos, neg, shifts, 20*(UNIT//1000)))

    for name, source, ids in [("positive conflict",pos,[i for i,g in enumerate(graph) if g]),
                              ("negative conflict",neg,bits(union(graph))),
                              ("positive cover",pos,best.left), ("negative cover",neg,best.right)]:
        counts = Counter(source[i].date for i in ids)
        print(name,"records",sum(counts.values()),"dates",len(counts),"largest",counts.most_common(3))
    print("band start ms,H,negative,cover H,cover negative,weighted cover cost")
    band = lambda r: r.total//(UNIT//20)
    cost = 0
    for b in sorted({band(r) for r in pos+neg}):
        nh = sum(band(r)==b for r in pos)
        nn = sum(band(r)==b for r in neg)
        ah = sum(band(pos[i])==b for i in bandcover.left)
        an = sum(band(neg[j])==b for j in bandcover.right)
        cost += n*ah+p*an
        print(50*b,nh,nn,ah,an,n*ah+p*an,sep=",")
    assert cost == bandcover.cost
    if witness:
        print("cover H",*best.left)
        print("cover negatives",*best.right)
        for i,j,v in best.flow:
            print("flow",i,j,v)
    if omit_dates:
        limits = []
        for date in sorted({r.date for r in pos+neg}):
            keep = [i for i,r in enumerate(neg) if r.date != date]
            remap = [0]*n
            for k, i in enumerate(keep):
                remap[i] = 1 << k
            adj = [sum(remap[j] for j in bits(g))
                   for r,g in zip(pos,graph) if r.date != date]
            a, _ = score(adj, len(keep))
            limits.append((a,date))
        print("dates",len(limits),"at least .8",sum(a>=F(4,5) for a,_ in limits))
        for name,(a,date) in [("min", min(limits)), ("max", max(limits))]:
            print("date omission",name,date,a,float(a))


def union(rows):
    m = 0
    for v in rows:
        m |= v
    return m


def test():
    # Exhaust all bipartite graphs through 3 by 3. Compare all left subsets.
    for p,n in [(1,3),(2,3),(3,2),(3,3)]:
        for encoded in range(1 << (p*n)):
            graph = [(encoded >> (n*i)) & ((1 << n)-1) for i in range(p)]
            brute = min((p-m.bit_count())*n+p*union(graph[i] for i in bits(m)).bit_count()
                        for m in range(1 << p))
            assert solve(graph,n).cost == brute
    a = Row("",(100,300,600,1000))
    b = Row("",(300,600,800,1000))
    c = Row("",(100,300,1000))
    assert conflicts([a],[b],normal,0) == [1]
    assert conflicts([a],[b],normal,0,"disclosed") == [0]
    assert conflicts([a],[c],normal,0,4) == [1]
    assert conflicts([a],[c],normal,0,2) == [0]
    d = Row("",(110,290,1000))
    assert conflicts([c],[d],normal,F(1,100)) == [1]
    assert conflicts([c],[d],normal,F(9,1000)) == [0]
    # Equal origin movement may align two errors in the same direction.
    e = Row("",(120,320,1020))
    f = Row("",(80,320,1020))
    assert conflicts([c],[e],tuple,10) == [0]
    assert conflicts([c],[e],shifts,20) == [1]
    assert conflicts([c],[f],shifts,20) == [0]
    print("Synthetic checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without -O so certificates are checked")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path, nargs="?")
    parser.add_argument("--witness",action="store_true")
    parser.add_argument("--omit-dates",action="store_true")
    args = parser.parse_args()
    test()
    if args.catalogue:
        census(*read(args.catalogue), args.witness, args.omit_dates)
