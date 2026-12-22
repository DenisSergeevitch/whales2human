"""Recount dive selection and errors on the same UTC tables with alternate indexing."""
from contextlib import redirect_stdout
import io
from fractions import Fraction
from pathlib import Path
import runpy
from statistics import median, mean
import sys

import numpy as np


api = runpy.run_path(str(Path(__file__).with_name('depth.py')))
teams = api['read_tables'](*map(Path, sys.argv[1:]))
minute = 600


def donor(tag, when, minimum):
    lag = when - tag.time
    w = np.flatnonzero((lag >= minute) & (lag < 21*minute))
    if len(w) != 20 or not all(tag.baseline[w]) or not np.isfinite(tag.depth[w]).all():
        return
    idx = w[tag.depth[w] >= 100]
    if not np.isfinite(tag.flag[idx]).all():
        return
    bins = tag.depth[idx] // 100
    bands = {k: tag.flag[idx[bins == k]] for k in set(bins) if sum(bins == k) >= 2}
    if len(bands) < minimum:
        return
    best = max(bands, key=lambda k: (bands[k].mean(), len(bands[k]), -k))
    common = max(bands, key=lambda k: (len(bands[k]), -k))
    if any(bands[best]):
        return 100*best+50, 100*common+50


def dives(delay, minimum, envelope):
    for team in teams:
        for b in team:
            prev = []
            for part in np.split(np.arange(len(b.time)), np.flatnonzero(b.depth <= 10)):
                if not len(part) or b.depth[part[0]] > 10 or max(b.depth[part]) < 100:
                    continue
                i = part[b.depth[part] >= 30][0]
                if part[-1]+1 == len(b.time) or part[-1]-i >= 120:
                    continue
                hits = part[(part >= i) & (b.flag[part] == 1)]
                if not len(hits):
                    continue
                hit = hits[0]
                seg = slice(i, hit+1)
                if not b.baseline[seg].all() or not np.isfinite(b.flag[seg]+b.depth[seg]).all():
                    continue
                y = b.depth[hit]
                h = prev[-3:]
                prev.append(y)
                choices = [donor(a, b.time[i]-delay*minute, minimum) for a in team if a is not b]
                valid = [z for z in choices if z is not None]
                if h and valid:
                    f = [median(h)] + [(3*median(h)+mean(v))/4 for v in zip(*valid)]
                    if envelope is not None:
                        # Reconstruct the grouped absolute errors using rational numbers.
                        a, c = [mean(Fraction(int(u)) for u in layer) for layer in zip(*valid)]
                        group = team[0].name
                        envelope.setdefault(group, []).append((Fraction(y), Fraction(median(h)), a, c))
                    yield (b.name, i, hit), [abs(y-p) for p in f+[h[-1]]] + [
                        abs(b.depth[hit+1]-p) for p in f]


for d, k, n in [(0, 2, 58), (1, 2, 59), (0, 1, 89)]:
    with redirect_stdout(io.StringIO()):
        main = api['h1'](teams, shift=d, minimum=k)
    envelope = {} if n == 58 else None
    expected = dict(dives(d, k, envelope))
    assert len(main) == len(expected) == n
    for row in main:
        err = expected.pop((row['name'], row['i'], row['hit']))
        cols = ['H', 'A', 'C', 'last', 'Hnext', 'Anext', 'Cnext']
        np.testing.assert_allclose(err, [row[c] for c in cols], rtol=0, atol=1e-8)
    if envelope:
        weights = {Fraction(1)}
        for group in envelope.values():
            for y, h, a, c in group:
                for layer in (a, c):
                    if h != layer and 0 < (y-h)/(layer-h) < 1:
                        weights.add((y-h)/(layer-h))
        gaps = [mean(mean(abs(y-((1-w)*h+w*a))-abs(y-((1-w)*h+w*c))
                          for y, h, a, c in group) for group in envelope.values())
                for w in weights]
        assert len(gaps) == 37 and min(gaps) > 0
        print("Positive knots and minimum knot difference", len(gaps), float(min(gaps)))
    print('Matched all', n, 'dives at delay', d, 'minimum layers', k)
