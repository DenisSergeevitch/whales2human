"""Recompute the comparisons in the adjacent plan from the pinned release."""

from fractions import Fraction
from itertools import product
from hashlib import sha256
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode("utf-8-sig").splitlines()


rows = read('first-arrival-order/result.txt',
            '070ce1fc965efd3282790085f40bdcfead62dea0ec5805f2b5c39ed50c26d3f7')


def analyze(day, wins):
    records = [r.split() for r in rows[1:]
               if r.startswith(str(day)+' ') and len(r.split()[1]) == 1]
    n, local, joint, diff = [[int(r[col]) for r in records] for col in (7, 9, 10, 14)]
    total = next(r.split() for r in rows if r.startswith(f'{day} all '))
    assert [sum(x) for x in [n, local, joint, diff]] == [int(total[j]) for j in (7,9,10,14)]
    gaps = [a-b for a, b in zip(local, joint)]
    choices = [range(max(0, g), min(a, size-b, (d+g)//2)+1)
               for g, a, b, d, size in zip(gaps, local, joint, diff, n)]
    # local-only wins w imply a-w shared hits, at most size-d.
    choices = [[w for w in ch if a-w <= size-d] for ch, a, d, size in zip(choices, local, diff, n)]
    feasible = [w for w in product(*choices) if sum(w) == wins]
    assert feasible
    print('date', day, 'allocations', len(feasible))
    for omit in [-1]+list(range(len(n))):
        keep = [i for i in range(len(n)) if i != omit]
        lead = sum(gaps[i] for i in keep)
        need = max(0, lead//2+1)
        fractions = []
        for w in feasible:
            costs = sorted(Fraction(k, n[i]) for i in keep for k in range(1, w[i]+1))
            cap = costs[need-1] if need else Fraction(0)
            assert sum(min(w[i], n[i]*cap) // 1 for i in keep) >= need
            if need:
                assert sum(min(w[i], (n[i]*cap.numerator-1)//cap.denominator)
                           for i in keep) < need
            fractions.append(cap)
        lo, hi = min(fractions), max(fractions)
        print('all' if omit == -1 else 'omit-'+records[omit][1],
              lead, need, str(lo), str(hi), round(100*float(lo), 4), round(100*float(hi), 4),
              'all' if hi <= Fraction(1,20) else 'none' if lo > Fraction(1,20) else 'some')


print('subset local_lead min_edits easiest hardest as_percent at_5pct')
# The plan cites the two totals in the parent report.
page = read('first-arrival-order/README.md',
            'ab511fe94a0e5d0b56740ba10494b58f6b43d736acdd77d2a68e4b5ae4212d3c')
assert any('47 times' in line and '118, 6 and 1' in line for line in page)
analyze(25, 47)
analyze(30, 118)
