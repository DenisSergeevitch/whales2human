"""T-4306. Post hoc use of the exact one-per-slot count thresholds in T-4142.

Run with assertions. --solve optionally regenerates capacity.json.
"""
from fractions import Fraction as F
import json
from pathlib import Path
from runpy import run_path
import sys


HERE = Path(__file__).resolve().parent
cut = run_path(str(HERE/'cut.py'))
shared = run_path(str(HERE/'shared.py'))
check = run_path(str(HERE/'check.py'))
LIMIT = F(218, 3109)-F(1, 100)
GRID = 100000


def rows():
    return {(pct, row[2]): row for pct, row in
            json.loads((HERE/'shared.json').read_text(encoding='ascii'))}


def majority(cap, k, scaled=True):
    """Enclose the width for majority with the stated shared probability cap."""
    prob = check['prob']
    v = sum(prob(k, j, F(1, 5))*((2*j < k)-(2*j > k)) for j in range(k+1))
    v = v*(1-cap)+cap*F(3, 5)
    g, h = check['penalty'](120000//k)
    assert h < v
    if scaled:
        return (1-v+2*g)/(1+v), (1-v+2*h)/(1+v)
    return 1-v+g, 1-v+h


def best(bounds):
    return min(x for x, _ in bounds), min(y for _, y in bounds)


def comparison(interval, limit):
    lo, hi = interval
    assert lo <= hi
    if hi < limit:
        return 'Y'
    if lo >= limit:
        return 'N'
    raise ArithmeticError('unresolved decision')


def crossing(enclosure):
    lo, hi = 0, GRID
    while lo+1 < hi:
        mid = (lo+hi)//2
        if comparison(enclosure(F(mid, GRID)), LIMIT) == 'Y':
            lo = mid
        else:
            hi = mid
    assert comparison(enclosure(F(lo, GRID)), LIMIT) == 'Y'
    assert comparison(enclosure(F(hi, GRID)), LIMIT) == 'N'
    return lo, hi


def verify():
    by = rows()
    frozen = by[0, 9]
    kvals = range(1, 10)
    scaled = lambda cap: best([majority(cap, k) for k in kvals])
    plain = lambda cap: best([majority(cap, k, False) for k in kvals])
    fixed = lambda cap: shared['bound'](frozen, cap)
    print('caps in percent, each column tests 28 bad / none at 218 / 322')
    print('cap frozen scaled ordinary optimized')
    for pct in shared['CAPS']:
        cap = F(pct, 100)
        limits = []
        for k in kvals:
            row = by[pct, k]
            low = shared['lower'](row, cap, check['penalty'](120000//k)[0])
            limits.append((low, shared['bound'](row, cap)[1]))
        def both(v):
            return ''.join(comparison(v, F(count, 3109)-F(1, 100))
                           for count in (218, 322))
        print(pct, *(both(v) for v in (fixed(cap), scaled(cap), plain(cap), best(limits))))
    print('218 threshold: passing and failing caps in units of 0.001 percentage points')
    print('frozen', *crossing(fixed))
    print('scaled', *crossing(scaled))
    path = HERE/'capacity.json'
    if '--solve' in sys.argv:
        # Locate a candidate grid pair. The exact verifiers below decide both ends.
        gen = run_path(str(HERE/'generate.py'))
        def proposed(cap):
            values = []
            for k in kvals:
                row = gen['proposal'](k, 2, 120000, 4096, float(100*cap))
                g = check['penalty'](120000//k)[0]
                values.append((shared['lower'](row, cap, g),
                               shared['bound'](row, cap)[1]))
            return best(values)
        yes, no = crossing(proposed)
        data = dict(yes=yes, no=no,
                    scores=cut['search'](9, F(yes, GRID), True, LIMIT),
                    fail=[cut['search'](k, F(no, GRID), False, LIMIT) for k in kvals])
        path.write_text(json.dumps(data, indent=1)+'\n', encoding='ascii', newline='\n')
    data = json.loads(path.read_text(encoding='ascii'))
    a, b = data['yes'], data['no']
    assert 0 < a < b < GRID and b == a+1
    z = list(map(F, data['scores']))
    assert len(z) == 10 and cut['passes'](z, F(a, GRID), LIMIT)
    assert len(data['fail']) == 9
    for k, atoms in enumerate(data['fail'], 1):
        assert cut['lower'](k, F(b, GRID), [list(map(F, u)) for u in atoms]) >= LIMIT
    print('optimized', a, b)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O.')
    verify()
