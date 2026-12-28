"""Exact agreement reference on accepted two-rank slots within quarters."""
from collections import Counter
import csv
from itertools import combinations
from math import comb
from pathlib import Path
import runpy
import sys


def distribution(a, b):
    n, x, y = len(a), sum(a), sum(b)
    mass = Counter({n-x-y+2*k: comb(x, k)*comb(n-x, y-k)
                    for k in range(max(0, x+y-n), min(x, y)+1)})
    # Verify by allocating every set of high slots without the overlap formula.
    check = Counter()
    for chosen in combinations(range(n), y):
        check[sum(v == (i in chosen) for i, v in enumerate(a))] += 1
    assert mass == check and sum(mass.values()) == comb(n, y)
    return mass


def combine(left, right):
    counts = Counter()
    for i, n in left.items():
        for j, m in right.items():
            counts[i+j] += n*m
    return counts


def summarize(bout, panel, selected, groups):
    counts = Counter({0: 1})
    n = high_a = high_b = observed = shifted = changed = movable = informative = 0
    for q in groups:
        a, b = ([r[k] for r in selected if r['q'] == q] for k in ('a', 'b'))
        assert set(a+b) <= {0, 1}
        n += len(a)
        high_a += sum(a)
        high_b += sum(b)
        observed += sum(x == y for x, y in zip(a, b))
        shifted += sum(x == b[i-1] for i, x in enumerate(a))
        changed += sum(x != b[i-1] for i, x in enumerate(b))
        movable += len(b) if len(set(b)) > 1 else 0
        dist = distribution(a, b)
        informative += len(b) if len(dist) > 1 else 0
        counts = combine(counts, dist)
    assert observed in counts and shifted in counts
    total = sum(counts.values())
    tail = sum(c for k, c in counts.items() if k >= observed)
    expected = sum(k*c for k, c in counts.items())/total
    return dict(bout=bout, panel=panel, quarter=groups[0]+1 if len(groups) == 1 else 'all',
                accepted=n, high_a=high_a, high_b=high_b, observed=observed,
                shifted=shifted, changed=changed, movable=movable, informative=informative,
                minimum=min(counts), maximum=max(counts), expected=f'{expected:.6f}',
                upper_count=tail, allocations=total, upper_fraction=f'{tail/total:.12g}')


def evaluate(bouts):
    assert [len(rows) for rows in bouts] == [22, 21]
    for bout, rows in enumerate(bouts, 1):
        assert sum(r['a'] == r['b'] for r in rows) == [22, 13][bout-1]
        assert [r['index'] for r in rows] == sorted(set(r['index'] for r in rows))
        assert all(r['q'] in range(4) for r in rows)
        for k in (0, 1, 2):
            selected = [r for r in rows if not k or (r[f'a{k}'] and r[f'b{k}'])]
            name = f'both{k}' if k else 'all'
            yield summarize(bout, name, selected, range(4))
            for q in range(4):
                yield summarize(bout, name, selected, [q])


if __name__ == '__main__':
    driver = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).with_name('id_rankhold.py')
    rows = list(evaluate(runpy.run_path(str(driver))['records'](Path(sys.argv[1]))))
    with Path(__file__).with_name('id-ranknull.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
