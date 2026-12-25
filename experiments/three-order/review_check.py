"""Post-review sensitivity checks for #490. No role is treated as a verified caller."""

import sys
from collections import Counter
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import mean, median, stdev

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coordination import (
    DEV,
    TAGS,
    US,
    N,
    book,
    matrices,
    read_views,
    table,
    windows,
    write,
)


def detection(values, observed):
    """Descriptive location-shift benchmark in integer count units."""
    n = len(values)
    assert n == N

    def tail(k):
        return (1 + sum(x >= k for x in values)) / (n + 1)

    critical = next(k for k in range(max(values) + 2) if tail(k) <= 0.05)

    def power(k):
        return sum(x + k >= critical for x in values) / n

    shift = next(k for k in range(critical + 1) if power(k) >= 0.8)
    assert tail(critical - 1) > 0.05 and power(shift - 1) < 0.8
    return (
        observed,
        round(mean(values), 5),
        round(stdev(values), 5),
        tail(observed),
        critical,
        shift,
        round(power(shift - 1), 5),
        round(power(shift), 5),
    )


def pulse(row):
    x = [Decimal(row[f'IPI{i}'] or 0) for i in range(1, 5)]
    valid = [a for a in x if 1 <= a <= 10]
    return median(valid) if len(valid) >= 3 else None


def role_checks(raw, motifs, out):
    records = []
    limit = Decimal('0.15')
    for r in motifs:
        rows = [raw[int(i)] for i in r['lines'].split()]
        assert [x['Whale'] for x in rows] == r['roles'].split()
        types = {x['guy_coda_type'] for x in rows}
        ipi = list(map(pulse, rows))
        stable = near = separate = None
        if None not in ipi:
            pairs = [ipi[k::3] for k in range(3)]
            stable = int(all(abs(a - b) <= limit for a, b in pairs))
            gap = min(abs(x - y) for x, y in combinations(map(median, pairs), 2))
            near, separate = int(gap <= limit), int(stable and gap > 2 * limit)
            assert separate == int(r['ipi_pass'])
        else:
            assert not r['ipi_pass']
        records.append((r['tag'], r['lines'], int(types == {'1+1+3'}), stable, near, separate))
    write(out, 'role_checks.csv', 'tag lines all_113 stable near separated', records)
    assert len(records) == 49 and sum(x[3] is not None for x in records) == 46
    assert [sum(x[i] or 0 for x in records) for i in range(2, 6)] == [18, 17, 18, 1]
    assert [x[1] for x in records if x[-1]] == ['327 328 329 330 331 332']
    assert (
        sum(len({raw[int(i)]['guy_coda_type'] for i in r['lines'].split()}) == 1 for r in motifs)
        == 18
    )
    run = [raw[i] for i in range(585, 599)]
    assert {r['guy_coda_type'] for r in run if r['Whale'] == '3'} == {'4R2'}
    assert pulse(raw[587]) is None
    for role in '123':
        values = [pulse(r) for r in run if r['Whale'] == role and pulse(r) is not None]
        print('585-598 role, n, median IPI (ms)', role, len(values), median(values))


def fixed_starts(q, selected):
    """Count guaranteed fixed endpoints, not all immobile marks."""
    last = {}
    endpoints = set()
    for r in q:
        key = r.rec, r.role
        prev = last.get(key)
        if prev is None or r.time - prev.time > 10 * US:
            endpoints.add(r.line)
            if prev is not None:
                endpoints.add(prev.line)
        last[key] = r
    endpoints.update(x.line for x in last.values())
    return len(endpoints & selected)


def audit(folder, out):
    views = dict(read_views(folder))['S19A']  # verifies all three hashes
    raw = dict(enumerate(table(folder / TAGS), 2))
    motifs = [r for r in table(out / 'motifs.csv') if r['source'] == 'S19A']
    role_checks(raw, motifs, out)
    for tag in DEV:
        t, w, rec, n = matrices(views[tag])
        # Drop the same-REC filter only. Do not mix tags or resimulate this control.
        real = windows(t, w, rec, n)
        unbounded = windows(t, w, 0 * rec, n)
        assert (real[1] == unbounded[1]).all()

    # There are two extra 061b IDs in the workbook. Use the actual intersection.
    def keys(rows):
        return {int(r['codaNUM2018']): r['REC'] for r in rows if r['Tag'] == 'sw061b'}

    a = keys(raw.values())
    b = keys(book(folder / 'Results.xlsx', 'allcodas'))
    assert len(a) == 1270 and len(b) == 1272 and a.items() <= b.items()
    assert sum(v == 'sw061b00' for v in a.values()) == 838
    assert sum(v == 'sw061b00' for v in b.values()) == 839
    selected = {int(i) for r in motifs if r['tag'] == 'sw061b' for i in r['lines'].split()}
    assert len(selected) == 123 and fixed_starts(views['sw061b'], selected) == 23
    hist = Counter(int(r['created']) for r in table(out / 'deletions.csv'))
    assert hist == {0: 2428, 1: 24, 2: 7, 3: 2, 4: 1}
    print('New windows per single deletion', sorted(hist.items()))
    dev = [r for r in table(out / 'summary.csv') if r['source'] == 'S19A' and r['split'] == 'dev']
    assert {r['tag'] for r in dev} == set(DEV)
    pooled = table(out / 'pace_draws.csv')
    results = []
    for key in ('repeat', 'clusters'):
        observed = sum(int(r[key]) for r in dev)
        draws = [int(r[key]) for r in pooled]
        results.append((key, *detection(draws, observed)))
    assert [(r[1], r[5], r[6]) for r in results] == [(49, 50, 22), (17, 18, 6)]
    write(
        out,
        'detection.csv',
        'measure observed mean sd upper_tail critical shift80 power_previous power_at_shift',
        results,
    )
    print('Pooled pace checks', results)


if __name__ == '__main__':
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
