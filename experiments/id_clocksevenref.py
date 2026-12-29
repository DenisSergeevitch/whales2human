"""Inspect all feasible marked pairings at the published reference origins."""
import csv
from collections import defaultdict
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory

import numpy as np


def witnesses(x, y, i, j, width):
    gaps = np.diff(x[i:i+width])
    if len(gaps) != width-1 or gaps.min() < .1 or gaps.max() > 2 or gaps.std() <= .025:
        return
    for omit in range(1, 7) if width == 8 else [None]:
        partial = [(((i, j),), -.001, .001)]
        for k in range(1, width):
            if k == omit:
                continue
            u = x[i+k]-x[i]
            extended = []
            for path, low, high in partial:
                a, b = path[-1]
                for z in range(b+1, min(len(y), b+1+3*(i+k-a))):
                    residual = (y[z]-y[j])-u
                    left = max(low, (residual-.002)/u)
                    right = min(high, (residual+.002)/u)
                    if left <= right:
                        extended.append((path+((i+k, z),), left, right))
            partial = extended
        for path, _, _ in partial:
            yield path


def analyze(name, hits, x, y, exact, driver):
    n, edge, veto = driver['vote'](hits, x, y)
    def band(start):
        return {(i, j) for i, j in hits if 0 <= x[i]-y[j]-start <= 2}
    counts = {}
    for start in {x[i]-y[j] for i, j in hits}:
        minutes = {int(x[i]//60) for i, j in band(start)}
        kept = []
        for m in sorted(minutes):
            if not kept or m >= kept[-1]+2:
                kept.append(m)
        counts[start] = len(kept)
    valid = [s for s in counts if counts[s] >= 3]
    span = max(valid)-min(valid) if valid else 0
    assert (n, edge) == max(((c, s) for s,c in counts.items()), key=lambda p:(p[0], -p[1]))
    assert veto == (span > 2)
    selected = band(edge)
    components = []
    pairs = set()
    total = ambiguous = 0
    for i, j in sorted(selected):
        paths = set()
        for w in ([8] if name == 'cap' else [8, 7]):
            paths.update(witnesses(x, y, i, j, w))
            for path in witnesses(y, x, j, i, w):
                paths.add(tuple((a, b) for b, a in path))
        assert paths
        total += len(paths)
        ambiguous += len(paths) > 1
        used = {p for path in paths for p in path}
        pairs.update(used)
        marks = {(side, p[side]) for p in used for side in (0, 1)}
        adjacent = [c for c in components if c & marks]
        components = [c for c in components if not c & marks] + [marks.union(*adjacent)]
    original = {(i+k, j+k) for i, j in exact for k in range(8)}
    result = dict(method=name, origins=len(hits), exact=len(hits & exact), band=len(selected),
                  minutes=n, edge_s=f'{edge:.6f}', qualifying=len(valid), span_ms=f'{1000*span:.6f}',
                  veto=int(veto), reference=int(n >= 3 and not veto and abs(edge-1870) <= 5),
                  paths=total, multiple_paths=ambiguous, components=len(components),
                  pairs=len(pairs), original_pairs=len(original & pairs))
    for k, side in enumerate('xy'):
        partners = defaultdict(set)
        for p in pairs:
            partners[p[k]].add(p[1-k])
        result[side+'_marks'] = len(partners)
        result[side+'_multiple'] = sum(len(v)>1 for v in partners.values())
    return result


def main(root, helper):
    driver = runpy.run_path(str(helper))
    old, _, stamps = runpy.run_path(str(Path(__file__).with_name('id_clockloss.py')))['load'](root)
    x, y = stamps['sw14_119a'], stamps['sw14_119b']
    exact = set(old.matches(old.windows(x, 8), old.windows(y, 8), False))
    assert len(exact) == 21
    with TemporaryDirectory() as tmp:
        binaries = driver['build'](tmp)
        cap, seven = [driver['full'](old, binaries[w], x, y, w) for w in (8, 7)]
    rows = [analyze(name, hits, x, y, exact, driver)
            for name, hits in [('cap', cap), ('union', cap | seven)]]
    with Path(__file__).with_name('id-clocksevenref.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2
         else Path(__file__).with_name('id_clockseven.py'))
