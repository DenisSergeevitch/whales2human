"""Second check only. No C link was used by witness.py to find a placement."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import witness as w


def feasible(edges, u):
    """Independent check of all difference constraints by shortest paths."""
    d = [[F(0) if i == j else None for j in range(3)] for i in range(3)]
    for i, j, x in edges:
        for a, b, t in ((i, j, x), (j, i, -x)):
            if d[a][b] is None or t+u < d[a][b]:
                d[a][b] = t+u
    for k in range(3):
        for i in range(3):
            for j in range(3):
                if d[i][k] is not None and d[k][j] is not None:
                    val = d[i][k]+d[k][j]
                    if d[i][j] is None or val < d[i][j]:
                        d[i][j] = val
    return all(d[i][i] == 0 for i in range(3))


def radius(edges):
    """Tight bound for this clock model alone."""
    vals = [[x for a, b, x in edges if (a, b) == p]
            for p in ((0, 1), (1, 2), (0, 2))]
    lo, hi = list(map(min, vals)), list(map(max, vals))
    u = max([v/2 for v in map(w.spread, vals)] +
            [(hi[0]+hi[1]-lo[2])/3, (hi[2]-lo[0]-lo[1])/3])
    assert feasible(edges, u) and feasible(edges, F(1, 5)) == (u <= F(1, 5))
    if u:
        assert not feasible(edges, u-F(1, 10**30))
    return u


def endpoints(triples):
    return [(i, j, F(triple[j].start-triple[i].start))
            for triple in triples for i, j in combinations(range(3), 2)]


def external(views, links, base, c, left, right, first):
    """Potential supporting links, selected without looking at any C time window."""
    out = []
    for side, v in enumerate(base):
        pairs = (links[v, c] if v < c else
                 [(j, i, p) for i, j, p in links[c, v]])
        x, y = views[v], views[c]
        for i, j, part in pairs:
            if part or sum(k == i or s == j for k, s, _ in pairs) != 1:
                continue
            if left[side].start <= x[i].start <= right[side].start:
                continue
            if w.aligned(x[i].clicks, y[j].clicks, first):
                out.append((y[j].start, (side, 2, F(y[j].start-x[i].start))))
    return out


def runs(panel, first):
    views, days, links = panel
    tasks = []
    for _, tags in days.values():
        if len(tags) != 3:
            continue
        for a, b in combinations(tags, 2):
            (c,) = set(tags) - {a, b}
            _, queries = w.candidates(views[a], views[b], links[a, b], first, w.aligned)
            for left, right, mid in queries:
                placements = w.placements(left, right, views[c], first, w.aligned)
                if not placements:
                    continue
                ext = external(views, links, (a, b), c, left, right, first)
                result = []
                for (s, t, _), inside in zip(placements, w.interval(placements, w.GUARD)):
                    e = endpoints([(*left, s), (*right, t)])
                    assert radius(e) <= F(1, 5)
                    disjoint = [(time, link) for time, link in ext
                                if not s.start <= time <= t.start]
                    result.append((bool(inside), e, ext, disjoint))
                tasks.append((bool(mid), result))
    return tasks


def ms(x):
    return f'{float(1000*x):.3f}'


def report(tasks, erased, positive, strict):
    counts = Counter()
    one, all_links = [], []
    for kind, results in tasks:
        if kind != erased:
            continue
        flags = set()
        for inside, e, ext, disjoint in results:
            if positive and not inside:
                continue
            kept = disjoint if strict else ext
            current = {'placed'}
            if not ext:
                current.add('no_external')
            if not kept:
                current.add('none_eligible')
            else:
                u = min(radius(e + [link]) for _, link in kept)
                one.append(u)
                if u <= F(1, 5):
                    current.add('one')
                # All means all outside A/B, not only the remaining links outside C.
                if len(kept) == len(ext):
                    v = radius(e + [link for _, link in kept])
                    all_links.append(v)
                    if v <= F(1, 5):
                        current.add('all')
            flags.update(current)
            for name in current:
                counts['p_' + name] += 1
        for name in flags:
            counts['q_' + name] += 1
    print(('erased' if erased else 'natural'), ('guarded' if positive else 'any'),
          ('disjoint' if strict else 'any-C'))
    fields = ['placed', 'no_external', 'none_eligible', 'one', 'all']
    print('  placements/questions', ' '.join(
        f'{x}={counts["p_" + x]}/{counts["q_" + x]}' for x in fields))
    for label, nums in [('one', one), ('all', all_links)]:
        print(f'  {label} finite radii in ms',
              f'n={len(nums)} range={ms(min(nums))}..{ms(max(nums))}' if nums else 'none')


if __name__ == '__main__':
    tools = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / 'tools'
    panel = w.inputs(sys.argv[1], tools)
    for first in (True, False):
        print('require first click', first)
        tasks = runs(panel, first)
        for erased in (False, True):
            for positive in (False, True):
                for strict in (True, False):
                    report(tasks, erased, positive, strict)
