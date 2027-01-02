"""Cross-week sensitivity of the primary two-path pulse-spacing panel."""
import csv
import math
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.optimize import linear_sum_assignment

SOURCE = Path(__file__).resolve().parents[1] / 'dual-viewpoint-ipi/full-tracks.tsv'
DIGEST = 'c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46'
FACTORS = (2, 4, 8, 16, 32)


class Track(NamedTuple):
    week: str
    deployment: str
    early: int
    late: int
    line: int


def hundredths(text):
    x = Decimal(text) * 100
    assert x == int(x)
    return int(x)


def read():
    assert sha256(SOURCE.read_bytes()).hexdigest() == DIGEST
    with SOURCE.open(newline='') as fp:
        rows = list(csv.DictReader(fp, delimiter='\t'))
    assert len(rows) == 561
    selected = defaultdict(list)
    for line, r in enumerate(rows, 2):
        options = []
        for first, second in [('d1', 'e2'), ('e1', 'd2')]:
            a, b = r[first+'_ipi_ms'], r[second+'_ipi_ms']
            if not a or not b:
                continue
            q = min(Decimal(r[k+'_q']) for k in (first, second))
            if q >= 2:
                options.append((q, hundredths(a), hundredths(b)))
        if options:
            _, early, late = max(options, key=lambda v: v[0])
            assert line not in (326, 327, 328)
            if line == 539:
                assert Decimal(r['dt_med_ms']) == Decimal('34.87')
            selected[r['ocean']].append(Track(r['iso_week'], r['deployment'], early, late, line))
    return selected


def assign(matrix, multiply=False):
    """Propose with doubles, certify against all reassignment cycles exactly."""
    n = len(matrix)
    proposal = np.full((n, n), np.inf)
    for i, row in enumerate(matrix):
        for j, x in enumerate(row):
            if i != j:
                proposal[i, j] = -math.log(x) if multiply else -float(x)
    src, dst = linear_sum_assignment(proposal)
    assert list(src) == list(range(n))
    win = list(map(int, dst))
    assert sorted(win) == list(range(n)) and all(i != j for i, j in enumerate(win))
    # Edge i -> k if row i can take row k's assigned column. Edge gain
    # is measured against i keeping its own column. A competing assignment
    # decomposes into cycles. Potentials bound each gain by telescoping
    # differences (or ratios), so no cycle can increase the objective.
    one = F(1 if multiply else 0)
    value = one
    edges = []
    for i, j in enumerate(win):
        base = matrix[i][j]
        value = value * base if multiply else value + base
        for k, col in enumerate(win):
            if col != i:
                candidate = matrix[i][col]
                gain = F(candidate, base) if multiply else candidate-base
                edges.append((i, k, gain))
    pot = [one] * n
    for _ in range(n-1):
        for i, k, gain in edges:
            new = pot[i] * gain if multiply else pot[i] + gain
            pot[k] = max(pot[k], new)
    for i, k, gain in edges:
        assert pot[k] >= (pot[i] * gain if multiply else pot[i] + gain)
    return value, win


def hits(tracks):
    return sum(abs(t.early - t.late) <= 15 for t in tracks)


def success(early, late):
    return F(sum(abs(early - t.late) <= 15 for t in late), len(late))


def model(tracks):
    weeks = sorted({t.week for t in tracks})
    groups = [[t for t in tracks if t.week == w] for w in weeks]
    p = [[[success(t.early, g) for t in query] for g in groups] for query in groups]
    return weeks, groups, p


def matrix(p, fn):
    return [[fn(values) for values in row] for row in p]


def chance(p, observed, available):
    bounds = []
    for u in FACTORS:
        moment = matrix(p, lambda x: math.prod(1 + (u-1)*z for z in x))
        largest, perm = assign(moment, True)
        check = math.prod(1 + (u-1)*q for i, j in enumerate(perm) for q in p[i][j])
        assert check == largest
        bounds.append(largest / u**observed)
    return min(bounds + [F(available >= observed)]), bounds


def number(q):
    return f'{float(q):.5f}'


def panel(label, tracks, show=False):
    weeks, groups, p = model(tracks)
    n, m, obs = len(tracks), len(weeks), hits(tracks)
    if m < 2:
        print(label, 'fewer than two weeks')
        return None
    weight = matrix(p, sum)
    opt, chosen = assign(weight)
    got = sum(success(t.early, groups[j]) for i, j in enumerate(chosen) for t in groups[i])
    assert got == opt
    observed_equal = sum(F(hits(g), len(g)) for g in groups) / m
    eq, _ = assign(matrix(p, lambda x: sum(x)/len(x)))
    gap = (obs-opt) / n
    print(label, m, n, obs, number(opt), number(100*gap), number(100*observed_equal),
          number(100*eq/m), number(100*(observed_equal-eq/m)))
    if show:
        pairs = [(i, j) for i in range(m) for j in range(m) if i != j]
        nx = sum(len(groups[i])*len(groups[j]) for i, j in pairs)
        together = sum(weight[i][j]*len(groups[j]) for i, j in pairs)
        print('All decoys', together, nx, number(100*together/nx), '%')
        average = sum(weight[i][j] for i, j in pairs) / (m-1)
        reuse = sum(max(row[j] for j in range(m) if j != i) for i, row in enumerate(weight))
        individual = sum(max(p[i][j][k] for j in range(m) if i != j)
                         for i in range(m) for k in range(len(groups[i])))
        possible, chosen2 = assign(matrix(p, lambda x: sum(q > 0 for q in x)))
        assert average <= opt <= reuse <= individual
        assert opt <= possible
        print('Expected counts under uniform week derangement, optimal assignment,',
              'reused weeks, individual choice', number(average), opt, number(reuse), number(individual))
        print('Maximum possible count with targeted late draws', possible)
        print('Origin, n, optimal destination, n, expected hits, support-optimal destination')
        for i, j in enumerate(chosen):
            print(weeks[i], len(groups[i]), weeks[j], len(groups[j]),
                  weight[i][j], weeks[chosen2[i]])
        bound, each = chance(p, obs, possible)
        print('Moment bounds, u=2,4,8,16,32', *(f'{float(v):.8g}' for v in each))
        print('Upper bound (decimal display)', f'{float(bound):.8g}', 'exact', bound)
    return gap


def check_toy():
    data = [Track('a', '', 400, 400, 1), Track('a', '', 408, 410, 2),
            Track('b', '', 407, 410, 3), Track('c', '', 401, 780, 4),
            Track('c', '', 750, 400, 5), Track('d', '', 790, 795, 6)]
    weeks, groups, p = model(data)
    expected, possible, tails = [], [], []
    mgf = defaultdict(list)
    for perm in permutations(range(len(weeks))):
        if any(i == j for i, j in enumerate(perm)):
            continue
        draws = [groups[j] for i, j in enumerate(perm) for _ in groups[i]]
        counts = [sum(abs(t.early - z.late) <= 15 for t, z in zip(data, draw))
                  for draw in product(*draws)]
        expected.append(F(sum(counts), len(counts)))
        possible.append(max(counts))
        tails.append(F(sum(v >= hits(data) for v in counts), len(counts)))
        for u in FACTORS:
            mgf[u].append(F(sum(u**v for v in counts), len(counts)))
    assert max(expected) == assign(matrix(p, sum))[0]
    assert max(possible) == assign(matrix(p, lambda x: sum(q > 0 for q in x)))[0]
    bound, values = chance(p, hits(data), max(possible))
    assert bound >= max(tails)
    for u, val in zip(FACTORS, values):
        assert val == max(mgf[u])/u**hits(data)
    assert assign([[0, 1, 1], [1, 0, 1], [1, 1, 0]])[0] == 3
    print('Exact toy enumeration and tie checks passed')


def main():
    check_toy()
    data = read()
    assert set(data) == {'Atlantic', 'Pacific'}
    for ocean, expected in [('Atlantic', (154, 129, 14)), ('Pacific', (50, 43, 19))]:
        tracks = data[ocean]
        weeks = sorted({t.week for t in tracks})
        assert (len(tracks), hits(tracks), len(weeks)) == expected
        print(ocean, 'scenario weeks N hits max_expected gap_pp',
              'equal_week_pct equal_week_max_pct equal_week_gap_pp')
        results = [panel('all', tracks, True)]
        for w in weeks:
            results.append(panel('omit_'+w, [t for t in tracks if t.week != w]))
        print('Minimum planned gap pp', number(min(results)*100),
              'passes', all(v >= F(1, 4) for v in results))
        for dep in sorted({t.deployment for t in tracks}):
            panel('omit_'+dep, [t for t in tracks if t.deployment != dep])
        if ocean == 'Pacific':
            assert sum(t.line == 539 for t in tracks) == 1
            panel('omit_line_539', [t for t in tracks if t.line != 539])


if __name__ == '__main__':
    main()
