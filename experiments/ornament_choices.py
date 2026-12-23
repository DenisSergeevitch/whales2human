"""Bounds on the excess contrast over all maximum pairings of neighboring calls."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
from types import SimpleNamespace
import json
import math
import runpy
import sys

study = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("ornament_time.py"))))
CELLS = range(0, 80, 4)
ZERO = (0,)*80


def plus(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def flatten(v, flags):
    a, b = study.table(v, flags, flags)
    return tuple(a[:40] + b[:40])


def clusters(v, distinct, lock):
    """Odd paths have a single unmatched call. Join paths that can affect one score."""
    group = []
    if lock == "cells":
        bits = study.greedy(v, distinct)
        front = list(study.mark(v, bits, False))
        back = list(study.mark(v[::-1], bits[::-1], False))[::-1]
        cells = [(x[0] and y[0], x[2]//2, y[2]//2) for x, y in zip(front, back)]
    for i, j in study.paths(v, distinct):
        if (j-i) % 2 == 0:
            continue
        choices = [t for t in range(i, j, 2)
                   if t == j-1 or not lock or not (v[t][3] or v[j-1][3])]
        if lock == "cells":
            choices = [t for t in choices if cells[t] == cells[j-1]]
        if len(choices) < 2:
            continue
        if group and choices[0] - group[-1][-1] > 4:
            yield group
            group = []
        group.append(choices)
    if group:
        yield group


def prepare(blocks, distinct, lock):
    """One constant table and a list of independent sets of possible changes."""
    constant = ZERO
    groups = []
    means = {}
    count = 1
    for v in blocks:
        bits = study.greedy(v, distinct)
        original = flatten(v, bits)
        constant = plus(constant, original)
        d = v[0][0][:3]
        mean = plus(means.get(d, ZERO), original)
        for group in clusters(v, distinct, lock):
            changes = []
            for pick in product(*group):
                b = bits.copy()
                for path, j in zip(group, pick):
                    b[path[-1]] = 1
                    b[j] = 0
                changes.append(tuple(x-y for x, y in zip(flatten(v, b), original)))
            if lock == "cells":
                assert all(not any(row[0::4] + row[1::4]) for row in changes)
            count *= len(changes)
            mean = plus(mean, tuple(F(sum(z), len(z)) for z in zip(*changes)))
            if len(set(changes)) > 1:
                groups.append(sorted(set(changes)))
        means[d] = mean
    return constant, groups, means, count


def objective(v):
    return study.excess(v)-study.excess(v[40:])


def raw(v):
    return sum(v[3:40:4])-sum(v[43:80:4])


def domain(base, others, i):
    """For each total n and ornament count, bound the number of changes h."""
    n, o, h = base[i:i+3]
    states = {(n, o): (h, h)}
    for group in others:
        values = set(row[i:i+3] for row in group)
        nxt = {}
        for (n, o), (lo, hi) in states.items():
            for a, b, c in values:
                key = n+a, o+b
                x, y = nxt.get(key, (lo+c, hi+c))
                nxt[key] = min(x, lo+c), max(y, hi+c)
        states = nxt
    return states


def prune(base, others, group, sign):
    """Remove alternatives that cannot beat a retained one in any environment."""
    @lru_cache(None)
    def limits(i):
        return domain(base, others, i)

    @lru_cache(None)
    def delta(i, u, v):
        # The other groups' observed ornament changes cancel in a difference.
        def term(x, n, o, h):
            a, b, c, z = x
            return z - F((o+b)*(h+c), max(1, n+a))
        s = sign if i < 40 else -sign
        return min(s*(term(u, n, o, h) - term(v, n, o, h))
                   for (n, o), ends in limits(i).items() for h in ends)

    def worse(a, b):
        return sum(delta(i, a[i:i+4], b[i:i+4])
                   for i in CELLS if a[i:i+4] != b[i:i+4]) >= 0

    kept = []
    for a in group:
        if not any(worse(a, b) for b in kept):
            kept = [b for b in kept if not worse(b, a)]
            kept.append(a)
    return kept


def optimize(base, groups, sign):
    """Minimize sign times the contrast, then return that signed objective."""
    groups = list(groups)
    while True:
        count = sum(map(len, groups))
        for j in range(len(groups)-1, -1, -1):
            values = prune(base, groups[:j]+groups[j+1:], groups[j], sign)
            if len(values) == 1:
                base = plus(base, values[0])
                groups.pop(j)
            else:
                groups[j] = values
        if sum(map(len, groups)) == count:
            break
    # Once every group's contributions to n and o are fixed, the objective
    # is linear in h and z. Group alternatives by those two margins first.
    bins = []
    for group in groups:
        parts = {}
        for v in group:
            key = v[0::4], v[1::4]
            parts.setdefault(key, []).append(v)
        bins.append(list(parts.values()))
    if math.prod(map(len, bins)) > 5000:
        i = max(range(len(bins)), key=lambda j: len(bins[j]))
        return min(optimize(base, groups[:i] + [part] + groups[i+1:], sign)
                   for part in bins[i])

    @lru_cache(None)
    def costs(n, o):
        unit = math.lcm(*(max(1, x) for x in n))
        coefficients = [sign * (1 if k < 10 else -1) * a * (unit // max(1, b))
                        for k, (a, b) in enumerate(zip(o, n))]
        def cost(row):
            return sign*unit*raw(row) - sum(x*h for x, h in zip(coefficients, row[2::4]))
        return unit, cost(base), {id(part): min(map(cost, part)) for group in bins for part in group}

    def evaluate(selected):
        refs = [base] + [part[0] for part in selected]
        n, o = (tuple(map(sum, zip(*(v[i::4] for v in refs)))) for i in (0, 1))
        unit, fixed, best = costs(n, o)
        return F(fixed + sum(best[id(a)] for a in selected), unit)
    return min(map(evaluate, product(*bins)))


def run(blocks, distinct, lock):
    base, groups, means, count = prepare(blocks, distinct, lock)
    result = dict(pairings=count, raw=[raw(base)+sum(f(map(raw, g)) for g in groups) for f in (min, max)],
                  adjusted=[float(sign*optimize(base, groups, sign)) for sign in (1, -1)])
    unit = math.lcm(*(x.denominator for v in means.values() for x in v))
    days = {}
    for d, v in means.items():
        w = [int(x*unit) for x in v]
        days[d] = [w[:40]+[0], w[40:]+[0]]
    r = study.reverse(days)
    result.update(mean_table=r["delta"]/unit, adjusted_tail=r["adjusted"], orientations=r["total"])
    return result


def test():
    # Exhaustive reference on short blocks. Directly enumerate disjoint edge sets.
    for n in range(3, 10):
        for gaps in product((1, 2), repeat=n-1):
            t = 0
            v = []
            for j in range(n):
                if j:
                    t += gaps[j-1]
                v.append(("a", t, str(j % 2), int(j % 4 == 2)))
            edges = [i for i, gap in enumerate(gaps) if gap == 1]
            feasible = []
            for included in product((0, 1), repeat=len(edges)):
                pairs = [i for i, h in zip(edges, included) if h]
                if all(b-a >= 2 for a, b in zip(pairs, pairs[1:])):
                    feasible.append(pairs)
            size = max(map(len, feasible))
            for lock in (False, True):
                ref = study.greedy(v, False)
                scores = []
                for pairs in feasible:
                    if len(pairs) != size:
                        continue
                    bits = [int(i in pairs or i-1 in pairs) for i in range(n)]
                    if lock and any(row[3] and x != y for x, y, row in zip(bits, ref, v)):
                        continue
                    scores.append(objective(flatten(v, bits)))
                base, groups, means, count = prepare([v], False, lock)
                assert count == len(scores)
                assert optimize(base, groups, 1) == min(scores)
                assert -optimize(base, groups, -1) == max(scores)
    # Compare against every assignment on a multi-block example where some
    # position strata can become empty and independent changes can interact.
    blocks = [[("a", j, str(j % 2), int(j == r)) for j in range(7)] for r in range(4)]
    base, groups, _, _ = prepare(blocks, False, False)
    scores = []
    for missing in product(range(0, 7, 2), repeat=4):
        total = ZERO
        for v, t in zip(blocks, missing):
            total = plus(total, flatten(v, [int(j != t) for j in range(7)]))
        scores.append(objective(total))
    assert optimize(base, groups, 1) == min(scores)
    assert optimize(base, groups, -1) == -max(scores)
    print("Maximum matching and dominance tests passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        all_blocks = study.read(*map(Path, sys.argv[1:]))
        for roster, distinct, lock in product(("all", "one"), (False, True), (False, True)):
            v = [g for g in all_blocks if roster == "all" or g[0][0] in study.ONE]
            result = run(v, distinct, lock)
            if roster == "all" and not distinct and lock:
                result["fixed_cells"] = run(v, False, "cells")
            print(json.dumps(dict(roster=roster, distinct=distinct, lock=lock,
                                  **result)), flush=True)
