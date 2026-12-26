"""Count ordered contrasts on distinct clicks, capped at three."""
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
from statistics import median
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired import graph, higher, overlaps, patterns, possible, prepare, spacings, triples


def count(low, mid, high=None):
    # Longest chain of admissible index tuples in the product order.
    # In the pair test the zero last index is just a placeholder.
    done = []
    for j, y in enumerate(mid):
        left = [i for i, x in enumerate(low) if higher(x, y)]
        right = [0] if high is None else [k for k, z in enumerate(high) if higher(y, z)]
        for i, k in product(left, right):
            n = 1 + max((size for a, b, c, size in done
                         if a < i and b < j and (high is None or c < k)), default=0)
            if n == 3:
                return n
            done.append((i, j, k, n))
    return max((z[-1] for z in done), default=0)


def audit(v, span, original):
    keys = sorted(i for i in v if len(v[i]) >= 3)
    def score(t):
        return count(*(v[i] for i in t))

    for t in original:
        scores = {p: score(p) for p in permutations(t)}
        print('   original', t, 'sizes', *(len(v[i]) for i in t),
              'best', max(scores.values()), '2184 middle',
              max(n for p, n in scores.items() if p[1] == 2184))
    # A chain necessarily contains both its directed pair chains.
    good = {(i, j) for i, j in permutations(keys, 2) if score((i, j)) == 3}
    for ov in (True, False):
        pairs = [p for p in combinations(keys, 2) if (p in span) == ov]
        print('   overlap', ov, 'repeat/eligible/total',
              sum(p in good or p[::-1] in good for p in pairs), len(pairs),
              sum((p in span) == ov for p in combinations(sorted(v), 2)))
    paths = {(i, j, k) for i, j in good for k in keys
             if i != k and (j, k) in good and score((i, j, k)) == 3}
    found = {tuple(sorted(t)) for t in paths}
    print('   triples repeat/eligible/total', len(found), comb(len(keys), 3),
          comb(len(v), 3), 'including 2184', sum(2184 in p for p in found),
          '2184 middle', len({tuple(sorted(t)) for t in paths if t[1] == 2184}))
    print('   repeated orderings', sorted(paths))
    if 2184 in v:
        print('   max with 2184 middle',
              max(score((i, 2184, k)) for i, k in permutations(set(v)-{2184}, 2)))
    within = [i for i in keys if any(higher(x, y) and higher(y, z)
                                     for x, y, z in permutations(v[i], 3))]
    print('   within-series single contrast/eligible', within, len(keys))


def halves(g):
    for pair in combinations(range(len(g)), 2):
        yield [tuple(map(median, zip(*(x for j, x in enumerate(g) if (j in pair) == side))))
               for side in (True, False)]


def split_controls(v, original):
    # Post hoc. Explore all original triples with at least four paired readings.
    for t in original:
        if min(len(v[i]) for i in t) < 4:
            continue
        assert all(len(v[i]) <= 5 for i in t)
        a, b, c = sorted(t, key=lambda i: median(x[0] for x in v[i]))
        n = ok = 0
        for x, y, z in product(*(halves(v[i]) for i in (a, b, c))):
            n += 1
            ok += all(higher(l, m) and higher(m, h) for l, m, h in zip(x, y, z))
        print('   exploratory two vs remainder, both halves', (a, b, c), ok, n)


def run(directory):
    for first, pairs, seq in prepare(directory):
        span = overlaps(seq)
        print('bout at', first, 'aligned pairs', sum(map(len, seq.values())),
              'series', len(seq), 'overlap', len(span))
        for limit in ('parent', 'all', 12, 13):
            v = spacings(seq, limit)
            centers, edges = graph(v, span)
            ts = triples(v, edges)
            print(' gate', limit, 'pairs', sum(map(len, v.values())), 'usable', len(centers),
                  'edges', len(edges), 'two', possible(seq, edges), patterns(first, seq, edges))
            print('   median triangles', ts)
            if limit == 'parent':
                original = ts
            else:
                audit(v, span, original)
            if limit == 'all':
                split_controls(v, original)
        print('   gate ticks, usable series, median graph fits two, triangles')
        for limit in range(25):
            centers, edges = graph(spacings(seq, limit), span)
            print('  ', limit, len(centers), possible(seq, edges), len(triples(seq, edges)))


if __name__ == '__main__':
    run(sys.argv[1])
