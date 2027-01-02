"""Forward planted-lag paths after missing first marks. No global search."""
from itertools import combinations, product
from pathlib import Path
import csv
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def paths(x, y, start, own, copied):
    """Report any entirely own path and any path containing a background mark."""
    clean = background = False

    def walk(k, i, lo, hi, used):
        nonlocal clean, background
        if k == 6:
            clean |= used <= own
            background |= bool(used-copied)
            return
        u = x[order[k+1]]-x[0]
        step = 3*(order[k+1]-order[k])
        for j in range(i+1, min(i+step+1, len(y))):
            diff = y[j]-y[start]-u
            lower, upper = max(lo, (diff-.002)/u), min(hi, (diff+.002)/u)
            if lower <= upper:
                walk(k+1, j, lower, upper, used | {j})

    for omitted in range(1, 7):
        order = [k for k in range(8) if k != omitted]
        walk(0, start, -.001, .001, {start})
    return clean, background


def check(s, y, lag, anchor, own, copied):
    labels = ['eligible','clean','outside','near_start','local_clean','background',
              'bg_start','rescue','local']
    if len(s) != 8 or min(np.diff(s)) < .1 or max(np.diff(s)) > 2 or np.std(np.diff(s)) <= .025:
        return dict.fromkeys(labels, 0)
    clean = anchor is not None and paths(s, y, anchor, own, copied)[0]
    k = y.searchsorted(s[0]-lag)
    near = []
    for side in (-1, 1):
        j = k-1 if side == -1 else k
        while 0 <= j < len(y) and abs((s[0]-y[j])-lag) <= .002:
            near.append(j)
            j += side
    found = {j: paths(s, y, j, own, copied) for j in near}
    local_clean = any(a for a, _ in found.values())
    background = any(b for _, b in found.values())
    bg_start = any(j not in copied and b for j, (_, b) in found.items())
    assert local_clean == bool(clean and anchor in near)
    return dict(zip(labels, map(int, [True, clean, clean and anchor not in near, bool(near),
                                      local_clean, background, bg_start, background and not local_clean,
                                      local_clean or background])))


def support(groups, key):
    # Every eligible first lag is within 2 ms of the same planted lag.
    options = [[None]+[minute for minute, flags in group if flags[key]] for group in groups]
    best = 0
    for choice in product(*options):
        selected = sorted(m for m in choice if m is not None)
        if all(b-a >= 2 for a, b in zip(selected, selected[1:])):
            best = max(best, len(selected))
    return best


def score(old, api, pairs):
    rows = []
    for index, (x, y, _, _) in enumerate(pairs):
        plant = api.plant(old, x, y, 363990+index)
        row = dict(pair=index, planted=int(plant is not None))
        groups = [[] for _ in range(4)]
        if plant is not None:
            lag, _, _, starts, z = plant
            source = np.stack([x[i:i+8] for i in starts])
            z = z + .0005*(source-source[:, :1])
            trains = [r[1:] if j < 2 else r for j, r in enumerate(z)]
            mixed = np.unique(np.concatenate([y, *trains]))
            assert len(mixed) == len(y)+30
            ranks = [set(mixed.searchsorted(t)) for t in trains]
            copied = set.union(*ranks)
            for j, start in enumerate(starts):
                for shift in range(2 if j < 2 else 1):
                    s = x[start+shift:start+shift+8]
                    anchor = None if j < 2 and not shift else min(ranks[j])
                    if anchor is not None:
                        assert abs(s[0]-mixed[anchor]-lag) <= .002
                    flags = check(s, mixed, lag, anchor, ranks[j], copied)
                    prefix = 'shift' if shift else 'orig' if j < 2 else 'last'
                    for k, count in flags.items():
                        key = prefix+'_'+k
                        row[key] = row.get(key, 0)+count
                    groups[j].append((int(s[0]//60), flags))
        for mode, g in [('original', [v[:1] for v in groups]), ('either', groups)]:
            for k in ('clean','local'):
                n = support(g, k)
                row[mode+'_'+k] = n
                row[mode+'_'+k+'_hit'] = int(n >= 3)
        rows.append(row)
    return rows


if __name__ == '__main__':
    driver = Path(sys.argv[2]) if len(sys.argv)>2 else HERE/'id_clocktransfer.py'
    rows = score(*runpy.run_path(str(driver))['load'](Path(sys.argv[1])))
    names = list(dict.fromkeys(k for row in rows for k in row))
    total = {k: sum(row.get(k, 0) for row in rows) for k in names if k != 'pair'}
    with (HERE/'id-clockendpoint.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=names, restval=0, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows+[dict(pair='all', **total)])
