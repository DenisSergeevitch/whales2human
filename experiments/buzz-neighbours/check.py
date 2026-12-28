"""Separate direct enumeration of the allowed binary words. No imports from the scorer."""
import csv
import hashlib
import math
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations


def read(path):
    with open(path, "rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    if actual != "390cceb2dd5bf21c4d41544200f6036419ca21ff27c7c35ec318c9fbd7cbcc74":
        raise ValueError("wrong version")
    groups = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            groups[r["individual_id"], r["deployment_id"], r["dive_id"]].append(
                (float(r["buzz_start_s"]), r["buzz_type"], r["vertical_direction_before"]))
    return groups


def score(mask, edges):
    return (edges & ~(mask ^ (mask >> 1))).bit_count()


def enumerate_dive(group):
    # Each bit is a slot, with 1 for A. An edge starts only at a two-label matchable site.
    n = len(group)
    full = (1 << n) - 1
    ends = 1 | (1 << (n-1))
    up, unknown, a = 0, 0, 0
    known = []
    for i, (_, value, direction) in enumerate(sorted(group)):
        if float(direction) < 0:
            up |= 1 << i
        if value == "?":
            unknown |= 1 << i
        else:
            known.append(i)
        if value == "A":
            a |= 1 << i
    valid = full ^ unknown
    edges = valid & (valid >> 1)
    h = [Counter() for _ in range(7)]
    blocks = []
    for offset in range(4):
        pieces = [(1 << offset)-1] + [15 << j for j in range(offset, n, 4)]
        blocks.append([(b, (a & b).bit_count()) for b in pieces if b])
    for chosen in combinations(known, a.bit_count()):
        mask = sum(1 << i for i in chosen)
        k = score(mask, edges)
        h[0][k] += 1
        if (a & ends) == (mask & ends):
            h[1][k] += 1
            if (mask & up).bit_count() == (a & up).bit_count():
                h[2][k] += 1
        for j, cuts in enumerate(blocks):
            if all((mask & b).bit_count() == needed for b, needed in cuts):
                h[3+j][k] += 1

    # All subsets of the ambiguous bits give all possible binary completions.
    bits, low, high = unknown, n*n, -n*n
    while True:
        x = a | bits
        z = x.bit_count()
        val = n*score(x, full >> 1) - z*(z-1) - (n-z)*(n-z-1)
        low = min(low, val)
        high = max(high, val)
        if not bits:
            break
        bits = (bits-1) & unknown
    return score(a, edges), h, Fraction(low, n), Fraction(high, n)


def joint(tables):
    result = {0: 1}
    for table in tables:
        nxt = Counter()
        for a, x in table.items():
            for b, y in result.items():
                nxt[a+b] += x*y
        result = nxt
    return result


def coupled(group):
    distributions = []
    cuts = {Fraction(), Fraction(1)}
    for table in group:
        cdf = []
        cumulative = 0
        for i in range(max(table)+1):
            cumulative += table[i]
            cdf.append(Fraction(cumulative, sum(table.values())))
        distributions.append(cdf)
        cuts.update(cdf)
    result = Counter()
    points = sorted(cuts)
    for a, b in zip(points, points[1:]):
        midpoint = (a+b)/2
        result[sum(bisect_right(q, midpoint) for q in distributions)] += b-a
    return result


def tail(table, observed):
    size = sum(table.values())
    low = sum(table[i] for i in range(observed+1))
    high = size - low + table[observed]
    return min(1, 2*min(low, high)/size)


def crosscheck(table, observed):
    # Independent tail inversion in log space.
    print("histogram sha256", hashlib.sha256(str(sorted(table.items())).encode()).hexdigest())
    for lower in (True, False):
        left, right = .01, 10.
        for _ in range(60):
            theta = (left + right)/2
            mass = {k: math.log(v) + k*math.log(theta) for k, v in table.items()}
            peak = max(mass.values())
            p = {k: math.exp(v-peak) for k, v in mass.items()}
            cdf = sum(v for k, v in p.items() if (k >= observed if lower else k <= observed))
            if (cdf < .025*sum(p.values())) == lower:
                left = theta
            else:
                right = theta
        print(f"interval endpoint {theta:.8f}")


def main():
    groups = read(sys.argv[1])
    all_tables, whales = [], defaultdict(list)
    k = low = high = edges = 0
    for (w, _, _), g in groups.items():
        observed, tables, a, b = enumerate_dive(g)
        all_tables.append(tables)
        whales[w].append(tables[0])
        k += observed
        low += a
        high += b
        edges += len(g)-1
    print(k, "agreements", sum(sum(h[0].values()) for h in all_tables), "orders enumerated across dives")
    print("completion extremes", float(low/edges), float(high/edges))
    for j, group in enumerate(zip(*all_tables)):
        pool = joint(group)
        print(f"model {j} p={tail(pool,k):.8g}")
        if j == 0:
            crosscheck(pool, k)
    components = [(joint(g), coupled(g)) for g in whales.values()]
    for w in (5, 10, 100):
        mixtures = []
        for base, same in components:
            den = sum(base.values())
            vals = {n: (100-w)*base[n] + w*same[n]*den for n in set(base) | set(same)}
            assert all(v.denominator == 1 for v in vals.values())
            mixtures.append({n: int(v) for n, v in vals.items() if v})
        print(f"{w}% shared p={tail(joint(mixtures),k):.8g}")


if __name__ == "__main__":
    main()
