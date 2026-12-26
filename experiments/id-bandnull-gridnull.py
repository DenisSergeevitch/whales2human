"""Exact fixed-volume reference for pre-screen conflict rejection on S04."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path
import sys

inputs, strict, grid = map(Path, sys.argv[1:])
src = grid.read_bytes()
if sha256(src).hexdigest() != 'bdaf89a73a040b914f8aee003b17d16261a7828e372a7a93d23de2b70b9f3ad5':
    raise ValueError('Expected the original #3306 cropgrid')
# Cropgrid checks strictagree against its own pinned digest before execution.
g = {}
exec(compile(src.split(b'\ntotals = ')[0], str(grid), 'exec'), g)
m = g['m']


def collect():
    records = []
    for day, files in m['inventory']('S04'):
        x, fs = m['sf'].read(files['.flac'])
        assert fs == 60000 and x.ndim == 1
        y = m['sosfiltfilt'](m['sos'], m['resample_poly'](x, 8, 5))
        t = m['detect'](y, 24, 960)
        calls = g['group'](y, t, True)
        veto = g['conflicts'](calls)[0]
        marks, rows = m['references'](files['.xls'], True)
        match = m['align'](t, marks)
        truth = Counter(frozenset(match[j] for j in v) for v in rows if v <= match.keys())
        for call in calls:
            if g['screen'](t, call):
                assert truth[call] <= 1
                records.append((day, files['.xls'].stem, len(call), truth[call], call not in veto))
    return records


def null(records, day, rule):
    cells = defaultdict(Counter)
    for _, file, size, hit, kept in records:
        key = (file, size) if rule == 'file_count' else ()
        cells[key].update(n=1, h=hit, k=int(kept), observed=hit*kept)
    total = sum(cells.values(), Counter())
    observed = total['observed']
    pmf = {0: 1}
    denominator = 1
    mu = Fraction()
    partial = varying = flexible_n = flexible_k = 0
    for cell in cells.values():
        n, h, k = (cell[z] for z in ('n', 'h', 'k'))
        weights = {i: comb(h, i)*comb(n-h, k-i) for i in range(max(0, k+h-n), min(h, k)+1)}
        assert sum(weights.values()) == comb(n, k) and cell['observed'] in weights
        denominator *= comb(n, k)
        mu += Fraction(k*h, n)
        partial += int(0 < k < n)
        if len(weights) > 1:
            varying += 1
            flexible_n += n
            flexible_k += k
        new = Counter()
        for x, a in pmf.items():
            for i, b in weights.items():
                new[x+i] += a*b
        pmf = new
    assert sum(pmf.values()) == denominator
    assert sum(i*w for i, w in pmf.items()) == mu*denominator
    upper = sum(w for i, w in pmf.items() if i >= observed)
    summary = dict(day=day, rule=rule, files=len({row[1] for row in records}),
                   cells=len(cells), partial=partial, varying=varying,
                   varying_pool=flexible_n, varying_kept=flexible_k,
                   pool=total['n'], exact=total['h'], kept=total['k'], retained_exact=observed,
                   expected=float(mu), excess=float(observed-mu), minimum=min(pmf),
                   maximum=max(pmf), at_least_observed=upper/denominator)
    distribution = [dict(day=day, rule=rule, hits=i, ways=w, total=denominator,
                         probability=w/denominator) for i,w in sorted(pmf.items())]
    return summary, distribution


def save(suffix, rows):
    with Path(__file__).with_suffix('').with_name(Path(__file__).stem+suffix+'.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


data = collect()
stats, dist = [], []
for date, check in [('May20',(178,79,126,66)), ('May23',(61,38,48,33)), ('all',(239,117,174,99))]:
    subset = [r for r in data if date == 'all' or r[0] == date]
    for mode in ('file_count','unconditional'):
        summary, rows = null(subset, date, mode)
        assert tuple(summary[k] for k in ('pool','exact','kept','retained_exact')) == check
        stats.append(summary)
        dist.extend(rows)
save('', stats)
save('-distribution', dist)
