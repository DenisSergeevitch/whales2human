"""Best possible common tolerance for ordered or freely paired click triples."""
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired import prepare, spacings
from repeat import count


def gap(x, y):
    return min(y[0]-x[0], y[1]-x[1])


def discrepancy(x):
    return abs(x[0]-x[1])


def partners(mid, seq, lower):
    # For each position of the middle triple, list every passing partner
    # with its index in the series, recorder disagreement and smaller gap.
    for i, group in seq.items():
        options = []
        for m in mid:
            take = []
            for k, p in enumerate(group):
                delta = gap(p, m) if lower else gap(m, p)
                if delta > 12:
                    take.append((k, discrepancy(p), delta))
            if not take:
                break
            options.append(take)
        if len(options) == 3:
            # Collapse choices with identical order flag and bounds.
            result = set()
            for triplet in product(*options):
                idx, d, g = zip(*triplet)
                if len(set(idx)) == 3:
                    result.add((idx[0] < idx[1] < idx[2], max(d), min(g)))
            if result:
                yield i, result


def test(seq):
    results = [defaultdict(set), defaultdict(set)]
    for j, mid in seq.items():
        refs = {k: v for k, v in seq.items() if k != j}
        for pos in combinations(mid, 3):
            d = max(map(discrepancy, pos))
            lo = list(partners(pos, refs, True))
            if not lo:
                continue
            hi = list(partners(pos, refs, False))
            for (i, a), (k, b) in product(lo, hi):
                if i == k:
                    continue
                for (ok1, d1, g1), (ok2, d2, g2) in product(a, b):
                    bounds = max(d, d1, d2), min(g1, g2)
                    results[1][i, j, k].add(bounds)
                    if ok1 and ok2:
                        results[0][i, j, k].add(bounds)
    return results


def run(directory):
    for first, _, aligned in prepare(directory):
        print('bout at', first)
        v = spacings(aligned, 'all')
        v = {i: g for i, g in v.items() if len(g) >= 3}
        ordered, free = test(v)
        good = {(i, j) for i, j in product(v, v)
                if i != j and count(v[i], v[j]) == 3}
        assert set(ordered) == {(i, j, k) for i, j in good for k in v
                                if i != k and (j, k) in good and count(v[i], v[j], v[k]) == 3}
        for name, results in [('ordered', ordered), ('free', free)]:
            print(name, 'triples with G>12', len(results),
                  'passing common tolerance', sum(any(d < g for d, g in z)
                                                  for z in results.values()))
            print('  low middle high, min D, max(G-D), best (D,G), passing integer t')
            for key, choices in sorted(results.items()):
                best = max(g-d for d, g in choices)
                print(' ', key, min(d for d, g in choices), best,
                      sorted((d, g) for d, g in choices if g-d == best),
                      sorted(set(t for d, g in choices for t in range(d, g))))


if __name__ == '__main__':
    run(sys.argv[1])
