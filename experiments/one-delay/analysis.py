"""Compatibility of optimal click matchings across entire time blocks."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, combinations, product
from functools import cache
from fractions import Fraction
from decimal import getcontext
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
DIGEST = {
    'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'tools/coda-pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'tools/shared-clicks.csv': '6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2',
    'experiments/s19a-rows/rows.csv': 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494'
}


def read(key):
    p = Path(sys.argv[1]) if key == 'S19A' else ROOT / key
    assert sha256(p.read_bytes()).hexdigest() == DIGEST[key]
    with p.open(encoding='utf-8-sig', newline='') as f:
        return [r for r in csv.DictReader(f) if r.get('table', 'S19A') == 'S19A']

getcontext().prec = 64
S = 10**24
SKIPS = {'sw078c': 16346*S, 'sw091a': 6432*S}


def ticks(text):
    v = D(text or 0)*S
    assert int(v) == v
    return int(v)


class Link(NamedTuple):
    day: str
    block: tuple
    lines: tuple
    x: tuple
    y: tuple
    shared: bool


def load():
    rows = {i: r for i, r in enumerate(read('S19A'), 2)}
    flags = {int(r['line']) for r in read('experiments/s19a-rows/rows.csv')}
    shared = {int(r[k]) for r in read('tools/shared-clicks.csv') for k in ('line', 'other_line')}
    times = Counter((r['Tag'], ticks(r['TsTo'])) for r in rows.values())
    source = read('tools/coda-pairs.csv')
    assert len(source) == 461
    prior, newer = {}, {}
    usage = Counter((tuple(sorted((r['tag'], r['other_tag']))), int(r[k]))
                    for r in source for k in ('line', 'other_line'))
    for r in source:
        a, b = sorted((int(r['line']), int(r['other_line'])), key=lambda i: rows[i]['Tag'])
        if int(r['part']):
            continue
        eligible_prior = True
        eligible_newer = not {a, b} & flags
        sides, keys = [], []
        for i in (a, b):
            u = rows[i]
            tag, t = u['Tag'], ticks(u['TsTo'])
            n = int(D(u['nClicks']))
            gaps = [ticks(u[f'ICI{j}']) for j in range(1, 41)]
            if tag == 'sw106a' and t >= 30625*S:
                break
            if not 3 <= n <= 41 or min(gaps[:n-1]) < 15*S//1000:
                break
            eligible_prior &= times[tag, t] == 1
            eligible_newer &= not any(g > 0 for g in gaps[n-1:])
            points = tuple(accumulate(gaps[:n-1], initial=t))
            skip = SKIPS.get(tag, -1)
            sides.append(points)
            keys.append((tag, u['REC'], u['Bout'], t >= skip))
        else:
            tags = tuple(k[0] for k in keys)
            assert tags == tuple(sorted((r['tag'], r['other_tag'])))
            assert tags[0][:5] == tags[1][:5]
            eligible_prior &= all(usage[tags, i] == 1 for i in (a, b))
            if not (eligible_prior or eligible_newer):
                continue
            for k, points in zip(keys, sides):
                assert not points[0] < SKIPS.get(k[0], -1) <= points[-1]
            link = Link(tags[0][2:5], tuple(keys), (a, b), *sides, bool({a, b} & shared))
            if eligible_prior:
                prior[a, b] = link
            if eligible_newer:
                newer[a, b] = link
    common = [prior[k] for k in prior if k in newer]
    only_prior = sorted(prior.keys() - newer.keys())
    only_newer = sorted(newer.keys() - prior.keys())
    print('Original', len(source), '4516, 5862, common', len(prior), len(newer), len(common))
    print('Only 4516', only_prior, 'only 5862', only_newer)
    assert only_prior == [(1458, 1473), (3513, 3608)]
    assert only_newer == [(2266, 2561), (2267, 2562)]
    assert len(prior) == len(newer) == 441
    assert sum(len(q.x) == len(q.y) for q in prior.values()) == 433
    assert sum(len(q.x) == len(q.y) for q in newer.values()) == 432
    primary = [q for q in common if not q.shared]
    assert len(primary) == 369 and primary == [q for q in newer.values() if not q.shared]
    return primary, list(prior.values()), list(newer.values()), common


class Rule:
    def __init__(self, v, sigma_us):
        c = 1500
        k = 2*c*v / (c*c + v*v)
        self.p, self.q = k.numerator, k.denominator
        self.relax = False
        self.width = self.q * 4 * sigma_us * S // 10**6

    def compatible(self, first, second):
        dx, dy = second[0]-first[0], second[1]-first[1]
        return ((dx*dy > 0 or self.relax) and
                abs(dy-dx)*self.q <= self.p*(abs(dx)+abs(dy)) + self.width)

    def options(self, x, y):
        """Depth first search, consider all next positions, longest first."""
        best = []

        def extend(i, j, path):
            if not best or len(path) > len(best[0]):
                best.clear()
            if not best or len(path) == len(best[0]):
                best.append(path)
            for a in range(i, len(x)):
                if len(path) + len(x)-a < len(best[0]):
                    break
                for b in range(j, len(y)):
                    if len(path) + min(len(x)-a, len(y)-b) < len(best[0]):
                        break
                    point = x[a], y[b]
                    if all(self.compatible(k, point) for k in path):
                        extend(a+1, b+1, path + (point,))

        extend(0, 0, ())
        assert len(set(best)) == len(best)
        assert set(best) == self.reversed_options(x, y)
        return tuple(best)

    def reversed_options(self, x, y):
        """Build backwards. A new match has to satisfy two accumulated
        inequalities on the later matches, independent of their count.
        """
        paths = set()
        k = 0
        todo = [(len(x), len(y), (), None, None)]
        while todo:
            i, j, path, lower, upper = todo.pop()
            if len(path) + min(i, j) < k:
                continue
            if len(path) > k:
                paths.clear()
                k = len(path)
            if len(path) == k:
                paths.add(path)
            for a in range(max(0, k-len(path)-1), i):
                for b in range(max(0, k-len(path)-1), j):
                    u, v = x[a], y[b]
                    d, t = self.q*(v-u), self.p*(u+v)
                    left, right = d-t-self.width, d+t+self.width
                    if lower is not None:
                        if d-t < lower or d+t > upper:
                            continue
                        left, right = max(lower, left), min(upper, right)
                    todo.append((a, b, ((u, v),)+path, left, right))
        return paths


def independent_set(neighbors):
    """Branch on the highest remaining conflict degree."""
    @cache
    def solve(mask):
        ids = [j for j in range(len(neighbors)) if mask & (1 << j)]
        if not ids:
            return ()
        degree, j = max(((neighbors[i] & mask).bit_count(), i) for i in ids)
        if degree == 0:
            return tuple(ids)
        left = mask ^ (1 << j)
        include = (j,) + solve(left & ~neighbors[j])
        exclude = solve(left)
        return max(include, exclude, key=len)
    return solve((1 << len(neighbors))-1)


def block(rule, choices):
    """Conflict graph on all possible alignments. Same-link alternatives conflict."""
    vertices = [(i, path) for i, options in enumerate(choices) for path in options]
    masks = [0] * len(vertices)
    for i, j in combinations(range(len(vertices)), 2):
        qi, a = vertices[i]
        qj, b = vertices[j]
        if qi == qj or any(not rule.compatible(x, y) for x, y in product(a, b)):
            masks[i] |= 1 << j
            masks[j] |= 1 << i
    kept = independent_set(masks)
    # Independent link-by-link enumeration. No conflict matrix is consulted.
    order = sorted(range(len(choices)), key=lambda i: len(choices[i]))
    best = 0

    def assign(i, n, points):
        nonlocal best
        if n + len(order)-i <= best:
            return
        if i == len(order):
            best = n
            return
        for path in choices[order[i]]:
            if all(rule.compatible(x, y) for x, y in product(points, path)):
                assign(i+1, n+1, points+path)
        assign(i+1, n, points)

    assign(0, 0, ())
    assert len(kept) == best
    survival = {vertices[i][0] for i in kept}
    combined = [p for i in kept for p in vertices[i][1]]
    assert all(rule.compatible(a, b) for a, b in combinations(combined, 2))
    assert len(survival) == best
    return sorted(set(range(len(choices))) - survival)


def run(roster, v, sigma, name='primary', first=False, verbose=False,
        relax=False, within_sigma=None):
    print('roster v sigma_us anchors_only', name, v, sigma, first)
    rule = Rule(v, sigma)
    rule.relax = relax
    inner = Rule(v, within_sigma or sigma)
    byblock = defaultdict(list)
    counts = defaultdict(Counter)
    optima = Counter()
    misses = 0
    for r in roster:
        opts = inner.options(r.x, r.y)
        optima[len(opts)] += 1
        misses += len(r.x) + len(r.y) - 2*len(opts[0])
        if first:
            opts = tuple(sorted({(o[0],) for o in opts}))
        byblock[r.block].append((r, opts))
    if name == '4516':
        assert misses == 153
    print('Individual unmatched', misses, 'options per link distribution', sorted(optima.items()))
    for entries in byblock.values():
        day = entries[0][0].day
        gone = block(rule, [opts for q, opts in entries])
        counts[day].update(blocks=1, links=len(entries), conflict=bool(gone), omitted=len(gone))
        if gone and verbose:
            print('One optimum, keep all others in block', entries[0][0].lines,
                  'omit', *(entries[i][0].lines for i in gone))
            for (a, left), (b, right) in combinations(entries, 2):
                if all(any(not rule.compatible(x, y) for x, y in product(u, w))
                       for u, w in product(left, right)):
                    print('Incompatible across all alternatives', a.lines, b.lines)
                    for u, w in product(left, right):
                        x, y = next((x, y) for x, y in product(u,w) if not rule.compatible(x,y))
                        dx, dy = y[0]-x[0], y[1]-x[1]
                        limit = (rule.p*(abs(dx)+abs(dy)) + rule.width)/rule.q
                        print('Example conflict, ranks then signed dx dy and lag bound (ms)',
                              a.x.index(x[0])+1, a.y.index(x[1])+1,
                              b.x.index(y[0])+1, b.y.index(y[1])+1,
                              *(f'{t*1000/S:.6f}' for t in (dx,dy,limit)))
                    break
    total = sum(counts.values(), Counter())
    for day, d in sorted(counts.items()):
        print(day, d['blocks'], d['links'], d['conflict'], d['omitted'],
              'without', total['omitted']-d['omitted'])
    print('Total blocks, links, conflicts, omissions',
          *(total[k] for k in ('blocks','links','conflict','omitted')))
    return counts


def tests():
    rule = Rule(Fraction(0), 500)
    e = S//1000
    # At constant speed zero the allowed lag range is 2 ms.
    a = (((0, 0),),)
    b = (((S, S+4*e),),)
    c = (((S*2, S*2+2*e),),)
    assert block(rule, [a, b]) and not block(rule, [a, c])
    assert not block(rule, [a, b+(((S, S+e),),)])
    # Endpoint alternatives -2,+2. The two other links at -1,+1
    # admit one another but need opposite endpoint choices.
    x = (((0, -2*e),), ((0, 2*e),))
    y = (((S, S-e),),)
    z = (((S*2, S*2+e),),)
    assert all(not block(rule, pair) for pair in combinations([x,y,z], 2))
    assert len(block(rule, [x,y,z])) == 1
    print('Toy order, exact boundary and common-choice checks passed')


def main():
    tests()
    roster, prior, newer, common = load()
    v = Fraction(9, 2)
    print('Date columns: blocks, links, incompatible blocks, omissions, leave-date-out omissions')
    run(prior, v, 500, name='4516')
    run(newer, v, 500, name='5862')
    run(common, v, 500, name='common')
    strict = run(roster, v, 500, verbose=True)
    loose = run(roster, v, 2500, verbose=True)
    clean = sum(d['omitted'] for day, d in strict.items() if day not in ('078', '091'))
    print('Strict away from clock-skip dates', clean,
          'contrast passes', clean > 0 and not any(d['omitted'] for d in loose.values()))
    run(roster, v, 1000)
    run(roster, Fraction(9), 500)
    run(roster, v, 500, first=True)
    print('Post hoc: across links ignore order but keep the absolute lag inequality')
    run(roster, v, 500, name='relaxed', relax=True)
    run(roster, v, 2500, name='relaxed', relax=True)
    print('Post hoc: freeze the 500 us within-link alignments, loosen between links')
    run(roster, v, 2500, name='original-options', within_sigma=500)


if __name__ == '__main__':
    main()
