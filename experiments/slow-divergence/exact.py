"""Minimum total overlap at fixed marginals, with one schedule per direction."""
from fractions import Fraction
from itertools import product
from math import comb
from bounds import cases
from collections import Counter


def best_cost(counts, edges):
    allowed = [[m for m in range(64) if m.bit_count()==k] for k in counts]
    neighbours = [set() for _ in counts]
    for i, j in edges:
        neighbours[i].add(j)
        neighbours[j].add(i)
    order = sorted(range(len(counts)),
                   key=lambda i:(-len(neighbours[i]), -comb(6,counts[i])))
    earlier, seen = {}, set()
    for i in order:
        earlier[i] = neighbours[i] & seen
        seen.add(i)
    assignment = {}
    best = 6*len(edges)+1
    lower = sum(max(0,counts[i]+counts[j]-6) for i,j in edges)

    def visit(depth, excess):
        nonlocal best
        if excess >= best:
            return
        if depth == len(order):
            best = excess
            return
        i = order[depth]
        def penalty(m):
            return sum((m & assignment[j]).bit_count()-max(0, counts[i]+counts[j]-6)
                       for j in earlier[i])
        choices = allowed[i] if depth else allowed[i][:1]
        for extra, m in sorted((penalty(m),m) for m in choices):
            if excess+extra >= best:
                break
            assignment[i] = m
            visit(depth+1, excess+extra)
    visit(0,0)
    return lower+best, best


def test():
    for k in [(3,3,3), (0,4,6), (2,4,3), (2,2,2)]:
        for edges in ([(0,1),(0,2)],[(0,1),(0,2),(1,2)]):
            sets = [[x for x in range(64) if x.bit_count()==s] for s in k]
            actual = min(sum((v[i]&v[j]).bit_count() for i,j in edges)
                         for v in product(*sets))
            assert actual == best_cost(k,edges)[0]


def upper(threshold):
    rows = list(cases())
    weeks = Counter(row[0] for row in rows)
    penalty = Fraction()
    limits = Fraction()
    conflict = 0
    for week, tracks, pairs, t, u in rows:
        counts = [sum(int(c,36)>=threshold for c in v[t:t+6]) for v in tracks]
        cost, extra = best_cost(counts, pairs)
        factor = Fraction(1,36*len(pairs)*weeks[week]*len(weeks))
        penalty += 6*factor*extra
        conflict += extra>0
        def observed(start):
            trains = [[int(c,36)>=threshold for c in v[start:start+6]] for v in tracks]
            return sum(sum(trains[i])*sum(trains[j]) -
                       6*sum(x and y for x,y in zip(trains[i],trains[j])) for i,j in pairs)
        limits += factor*(sum(counts[i]*counts[j] for i,j in pairs) -
                          6*cost-observed(t-6)-observed(u)+observed(u-6))
    print(threshold, 'conflicts', conflict, 'penalty',f'{float(penalty):.9f}',
          'maximum',f'{float(limits):.9f}', 'reaches 1/60',limits>=Fraction(1,60))


if __name__ == '__main__':
    test()
    upper(2)
    upper(3)
