"""Final check. Can the C interior already be in the surrounding rows?"""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clock
import witness as w

U, SPAN = F(1, 5), F(5, 1000)


def cases(panel):
    views, days, links = panel
    for _, tags in days.values():
        if len(tags) != 3:
            continue
        for a, b in combinations(tags, 2):
            c, = set(tags) - {a, b}
            _, queries = w.candidates(views[a], views[b], links[a, b], True, w.aligned)
            for left, right, erased in queries:
                if erased:
                    continue
                ps = w.placements(left, right, views[c], True, w.aligned)
                for (s, t, _), guarded in zip(ps, w.interval(ps, w.GUARD)):
                    if not guarded:
                        continue
                    ext = clock.external(views, links, (a, b), c, left, right, True)
                    assert all(not s.start <= tm <= t.start for tm, _ in ext)
                    triples = ((*left, s), (*right, t))
                    edges = clock.endpoints(triples) + [e for _, e in ext]
                    for middle in guarded:
                        def listed(tag, x):
                            u, v = sorted([tag, c])
                            left_row, right_row = (x, middle) if u == tag else (middle, x)
                            return any(views[u][i] is left_row and views[v][j] is right_row
                                       for i, j, _ in links[u, v])
                        counts = [sum(listed(t, x) for t, x in zip((a, b), end))
                                  for end in triples]
                        yield triples, middle, edges, len(ext), counts, (a, b)


def times(x):
    return [F(x.start + t) for t in x.clicks]


def group(times3):
    return [(i, j, times3[j]-times3[i]) for i, j in combinations(range(3), 2)]


def quota(x, y):
    return max(3, (3 * min(len(x), len(y)) + 4) // 5)


def solve(endpoint, middle, base):
    a, b, c = map(times, endpoint)
    m = times(middle)
    target = max(quota(a, c), quota(b, c))
    # Count individual explainability even before asking for the same clock.
    by_a = {t for t in m if any(clock.feasible(base + [(0, 2, t-x)], U) for x in a)}
    by_b = {t for t in m if any(clock.feasible(base + [(1, 2, t-x)], U) for x in b)}
    nodes = []
    for x, y, (z, g) in product(a, b, [(v, 0) for v in c] + [(v, 1) for v in m]):
        v = (x, y, z)
        e = group(v)
        if clock.feasible(base + e, U):
            nodes.append((v, g, e))
    individual = len({v[2] for v, g, e in nodes if g})
    best = [-1, -1]

    def visit(prev, groups, constraints):
        own, inside = groups
        if len(own) >= target:
            best[0] = max(best[0], len(inside))
            if (len(own) + len(inside) >= quota(a, b)
                    and w.spread([v[0][2] for v in own + inside]) <= SPAN):
                best[1] = max(best[1], len(inside))
        for v, g, e in nodes:
            if not all(x < y for x, y in zip(prev, v)):
                continue
            extended = groups[g] + [e]
            if any(w.spread([edges[k][2] for edges in extended]) > SPAN for k in range(3)):
                continue
            if clock.feasible(constraints + e, U):
                update = groups.copy()
                update[g] = extended
                visit(v, update, constraints + e)

    first = a[0], b[0], c[0]
    assert clock.feasible(base, U)
    visit(first, [[group(first)], []], base)
    return (len(by_a), len(by_b), len(by_a & by_b), individual), tuple(best)


def verify(endpoint, middle, base):
    """Exhaustive subsets instead of traversing the compatible triples."""
    a, b, c = map(times, endpoint)
    pool = sorted([(x, False) for x in c[1:]] + [(x, True) for x in times(middle)
                                                 if x > c[0]])
    best = [-1, -1]
    for size in range(3, min(len(a), len(b), len(pool)+1) + 1):
        for chosen in combinations(pool, size - 1):
            z = (c[0],) + tuple(t for t, _ in chosen)
            mask = (False,) + tuple(k for _, k in chosen)
            total = size - sum(mask)
            if (len(set(z)) != size or total < 3
                    or any(5*total < 3*min(len(r), len(c)) for r in (a, b))):
                continue
            for ax, by in product(combinations(a[1:], size-1), combinations(b[1:], size-1)):
                x, y = (a[0], *ax), (b[0], *by)
                e = [group(triple) for triple in zip(x, y, z)]
                if any(abs(u[k][2] - v[k][2]) > SPAN
                       for (g, u), (h, v) in combinations(zip(mask, e), 2) if g == h
                       for k in range(3)):
                    continue
                if clock.radius(base + sum(e, [])) > U:
                    continue
                best[0] = max(best[0], sum(mask))
                if (5*size >= 3*min(len(a), len(b))
                        and w.spread([ty-tx for tx, ty in zip(x, y)]) <= SPAN):
                    best[1] = max(best[1], sum(mask))
    return tuple(best)


if __name__ == '__main__':
    tools = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / 'tools'
    panel = w.inputs(sys.argv[1], tools)
    for triples, mid, edges, count, counts, _ in cases(panel):
        print('outside links', count, 'middle clicks', len(mid.clicks))
        for name, endpoint, listed in zip(('left', 'right'), triples, counts):
            ceiling, best = solve(endpoint, mid, edges)
            assert verify(endpoint, mid, edges) == best
            print(name, 'individually compatible counts A, B, both separately, triple', ceiling)
            print('  joint max, stronger max (-1 if no feasible allocation)', best)
            print('  listed middle links to tested rows', listed)
            print('  similar pattern on C', w.aligned(endpoint[2].clicks, mid.clicks, False))
        print('All joint optima checked by exhaustive subsets')
