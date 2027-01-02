"""Fixed-origin, copied-mark witnesses, without an offset search."""
import csv
from itertools import combinations
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def count(x, z, keep, bound):
    u, v = x-x[0], z-z[0]
    assert np.all(np.diff(v[keep]) > 0) and keep[0] == 0
    passed = aligned = tested = 0
    for omit in range(1, 7):
        a = tuple(i for i in range(1, 8) if i != omit)
        for b in combinations(keep[1:], 6):
            tested += 1
            t = u[list(a)]
            diff = v[list(b)]-t
            lo = max(-bound, max((diff-.002)/t))
            hi = min(bound, min((diff+.002)/t))
            works = lo <= hi
            # Verify with pairwise inequalities using positive elapsed times.
            check = (np.all(diff-.002 <= bound*t) and np.all(diff+.002 >= -bound*t)
                     and np.all(np.outer(diff-.002, t) <= np.outer(t, diff+.002)))
            assert works == check
            passed += int(works)
            aligned += int(works and a == b)
    return tested, passed, aligned


def trials(old, search, stamps, pairs):
    rows = []
    for i, x, y in pairs(old, stamps):
        plant = search.plant(old, x, y, 363900+i, minimum=3)
        if plant is not None:
            lag, _, _, starts, copies = plant
            source = x[np.array(starts)[:, None]+np.arange(8)]
            assert set(starts) <= set(old.windows(x, 8)[0])
            assert min(np.diff(source[:, 0]//60)) >= 2
            offsets = source[:, 0]-copies[:, 0]
            assert np.ptp(offsets) <= 2 and max(abs(offsets-lag)) <= 2
        for arm in ('original', 'joint'):
            for method, bound in [('zero', 0.), ('bounded', .001)]:
                row = dict(pair=i, arm=arm, method=method, planted=int(plant is not None))
                for k in ('tested', 'passed', 'aligned', 'seven', 'eight', 'starts', 'aligned_starts'):
                    row[k] = 0
                row.update({f"trains_{k}_paths": 0 for k in range(7)})
                if plant is not None:
                    for j, (s, z) in enumerate(zip(source, copies)):
                        keep = list(range(8))
                        if arm == 'joint':
                            z = z + .0005*(s-s[0])
                            if j < 2:
                                keep.remove(3)
                        n, hits, matched = count(s, z, keep, bound)
                        row['tested'] += n
                        assert hits == matched and hits <= 6
                        row[f"trains_{hits}_paths"] += 1
                        row['passed'] += hits
                        row['aligned'] += matched
                        row['seven' if len(keep) == 7 else 'eight'] += int(hits > 0)
                        row['starts'] += int(hits > 0)
                        row['aligned_starts'] += int(matched > 0)
                row['supported'] = int(row['starts'] >= 3)
                rows.append(row)
    return rows


def summary(rows, dates):
    out = []
    for arm in ('original', 'joint'):
        for method in ('zero', 'bounded'):
            for scope in ['all', 'disjoint'] + dates:
                indices = {i for i, (a, b) in enumerate(combinations(dates, 2))
                           if (dates.index(a) % 2 == 0 and dates.index(b) == dates.index(a)+1
                               if scope == 'disjoint' else scope not in (a, b))}
                kept = [r for r in rows if r['arm'] == arm and r['method'] == method and r['pair'] in indices]
                assert len(indices) == len(kept)
                result = dict(arm=arm, method=method, scope=scope, mixes=len(kept))
                for k in kept[0]:
                    if k not in ('pair', 'arm', 'method'):
                        result[k] = sum(r[k] for r in kept)
                for k in range(5):
                    result[f'with_{k}'] = sum(r['starts'] == k for r in kept)
                out.append(result)
    return out


if __name__ == '__main__':
    m = runpy.run_path(str(HERE/'id_clockloss.py'))
    old, search, stamps = m['load'](Path(sys.argv[1]))
    rows = trials(old, search, stamps, m['pairs'])
    for suffix, data in [('pairs', rows), ('summary', summary(rows, old.DAYS))]:
        with (HERE/f'id-clockpath-{suffix}.csv').open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(data)
