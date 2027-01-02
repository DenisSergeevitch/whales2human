"""Bounds with a shared answer and direct use on an anonymous histogram."""
from argparse import ArgumentParser
from fractions import Fraction as F
from json import loads
from math import comb
from pathlib import Path
from runpy import run_path


root = Path(__file__).resolve().parent
base = run_path(str(root/'check.py'))
TOL = base['TOL']
S = base['SCALE']
decimal = base['decimal']
split, prob, penalty = (base[x] for x in ('split', 'prob', 'penalty'))
E = F(1, 5)
B = 120000
CAPS = (0, 1, 5, 10, 25, 50, 100)


def scores(row):
    """Output runs from ZERO YES to ALL YES. Files store the positive half reversed."""
    t, paid, k, _, integers, _ = row
    assert (t, paid) == (2, B) and len(integers) == (k+1)//2
    z = [F(v, S) for v in integers]
    return [-v for v in z] + ([F()] if k % 2 == 0 else []) + z[::-1]


def lower(row, cap, g):
    _, _, k, grid, _, points = row
    values = []
    for index, value in points:
        end, i = divmod(index, grid+1)
        assert end in (0, 1)
        values.append((E*i/grid, end*cap, F(value, S)))
    def delta(j, r, rate):
        p = prob(k, j, r)-prob(k, k-j, r)
        return (1-rate)*p + (rate*(1-2*r) if not j else 0)
    norm = sum(abs(v) for r, rate, v in values)
    phi = sum(abs(sum(v*delta(j, r, rate) for r, rate, v in values))
              for j in range((k+1)//2))
    factor = max(F(1), norm, phi/g)
    assert norm <= factor and phi <= factor*g
    return sum(v for r, rate, v in values)/factor


def extreme(a, depth=0):
    """Exact enclosure of maximum absolute polynomial value by subdivision."""
    lo, hi = max(abs(a[0]), abs(a[-1])), max(map(abs, a))
    if hi-lo <= TOL/10:
        return lo, hi
    assert depth < 24
    left, right = split(a, F(1, 2))
    x, y = extreme(left, depth+1), extreme(right, depth+1)
    return max(x[0], y[0]), max(x[1], y[1])


def bound(row, cap):
    """Use yes counts throughout. Maximize error on the affected interval."""
    k = row[2]
    g, h = penalty(B//k)
    z = scores(row)
    width = max(map(abs, z))
    law = []
    for p in (0, cap):
        # Shared answer expectation u*z[k]+(1-u)*z[0] in degree k.
        a = [(1-p)*v+p*((k-i)*z[0]+i*z[k])/k-1 for i, v in enumerate(z)]
        assert all(a[i]+a[k-i] == -2 for i in range(k+1))
        _, high = split(a, 1-E)
        law.append(extreme(high))
    return (max(x for x, y in law)+width*g,
            max(y for x, y in law)+width*h)


def certify(rows):
    assert set(rows) == {(p, k) for p in CAPS for k in range(1, 10)}
    original = rows[0, 9]
    print('shared_pct best_k lower upper optimized_majority_lower frozen9_lower upper passes')
    for pct in CAPS:
        cap = F(pct, 100)
        limits, majors = {}, {}
        for k in range(1, 10):
            row = rows[pct, k]
            g, _ = penalty(B//k)
            lo, hi = lower(row, cap, g), bound(row, cap)[1]
            assert 0 < lo <= hi <= lo+TOL*10, (pct, k, lo, hi)
            limits[k] = (lo, hi)
            p = sum(prob(k, j, E)*(1 if 2*j < k else (0 if 2*j == k else -1))
                    for j in range(k+1))
            weak = (1-cap)*p+cap*(1-2*E)
            assert p >= weak > g
            majors[k] = (1-weak+2*g)/(1+weak)
            assert majors[k] >= lo
        top = min(y for x, y in limits.values())
        bottom = min(x for x, y in limits.values())
        frozen = bound(original, cap)
        candidates = [k for k, (x, y) in limits.items() if x <= top]
        cut = F(135, 3109)-F(1, 100)
        test = 'yes' if top < cut else 'no' if bottom >= cut else 'unresolved'
        print(pct, ','.join(map(str, candidates)), decimal(bottom), decimal(top, True),
              decimal(min(majors.values())), decimal(frozen[0]), decimal(frozen[1], True), test)
    z = scores(original)
    print('sign scores in increasing order of YES counts')
    print(*(f'{float(v):.12f}' for v in z))
    assert z[0] < 0 < z[9] and z == [-v for v in z[::-1]]
    assert z[7] > z[8] < z[9]


def estimate(row, counts, pct):
    k = row[2]
    m = B//k
    if len(counts) != k+1 or min(counts) < 0 or sum(counts) != m:
        raise ValueError(f'Provide {k+1} nonnegative frequency counts summing to {m}.')
    z = scores(row)
    fraction = sum(N*(1+v) for N, v in zip(counts, z))/(2*m)
    correction = bound(row, F(pct, 100))[1]/2
    return fraction, correction, min(F(1), max(F(0), fraction+correction))


def show(row, counts, pct):
    est, delta, upper = estimate(row, counts, pct)
    print(f'raw {float(est):.9f} margin {float(delta):.9f} upper, rounded up {decimal(upper, True)}')
    for count, name in [(135, 'original conservative, 28 bad'),
                        (218, 'one per original slot, 28 bad'),
                        (322, 'one per original slot, none bad')]:
        print(f'{name}, strictly below {count}/3109 using unrounded upper:',
              upper < F(count, 3109))


if __name__ == '__main__':
    data = loads((root/'shared.json').read_text(encoding='utf-8'))
    rows = {(p, row[2]): row for p, row in data}
    assert len(rows) == len(data)
    par = ArgumentParser(description=__doc__)
    par.add_argument('--copy-cap', type=int, default=0, choices=CAPS, help='percent, fixed in advance')
    par.add_argument('--k', type=int, default=9, choices=range(1, 10))
    par.add_argument('--hist', nargs='+', type=int, help='frequencies from zero yes to all yes')
    args = par.parse_args()
    if args.hist is not None:
        show(rows[args.copy_cap, args.k], args.hist, args.copy_cap)
    else:
        certify(rows)
        example = rows[0, 9]
        m = B//9
        for i in range(10):
            raw, _, _ = estimate(example, [m*(j == i) for j in range(10)], 0)
            assert raw == (1+scores(example)[i])/2
        print('illustrative histogram only, 0 to 9 yes counts')
        hist = [11600, 1420, 160, 15, 5, 0, 2, 5, 26, 100]
        print(*hist)
        show(example, hist, 0)
