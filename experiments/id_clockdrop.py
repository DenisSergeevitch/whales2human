"""Conditional survival of planted witnesses at fixed origin timestamps."""
from collections import Counter
import csv
from itertools import combinations
from math import comb
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
MODES = (0., .05, .10, .20, 'one')


def eligible(t):
    gaps = np.diff(t)
    return gaps.min() >= .1 and gaps.max() <= 2 and gaps.std() > .025


def paths(x, y):
    """Fixed x[0], y[0]. Return any forward extension and any 8-to-7 match."""
    want = x-x[0]
    rel = y-y[0]
    seven = len(y) >= 7 and eligible(y[:7]) and any(
        np.max(np.abs(np.delete(want, k)-rel[:7])) <= .002 for k in range(1, 7))

    def visit(indices):
        if len(indices) == 8:
            return eligible(y[indices])
        last = indices[-1]
        for j in range(last+1, min(last+4, len(y))):
            if .1 <= y[j]-y[last] <= 2 and abs(rel[j]-want[len(indices)]) <= .002:
                if visit(indices+[j]):
                    return True
        return False

    return visit([0]), seven


def masks(x, y, z):
    """Each deletion mask counts once even if multiple paths match."""
    assert eligible(x) and np.all(np.diff(z) > 0)
    idx = np.searchsorted(y, z)
    assert np.array_equal(y[idx], z)
    direct = bool(eligible(z) and max(np.diff(idx)) <= 3 and
                  np.max(np.abs((z-z[0])-(x-x[0]))) <= .002)
    counts = Counter()
    for mask in range(256):
        if mask & 1:  # no original receiving start
            continue
        lost = [k for k in range(1, 8) if mask & (1 << k)]
        kept = np.delete(y, idx[lost])
        eight, seven = paths(x, kept)
        pure = seven and all(t in z for t in kept[:7])
        if pure:
            assert len(lost) == 1
        exact = direct and not lost
        if exact:
            assert eight
        for label, good in [('original', exact), ('any8', eight), ('any7', seven),
                            ('pure7', pure), ('union', eight or seven)]:
            if good:
                counts[label, len(lost)] += 1
    return direct, counts


def survival(window_counts, method, p):
    dist = np.array([1.])
    for c in window_counts:
        q = c[method, 1]/8 if p == 'one' else sum(
            c[method, k] * p**k * (1-p)**(8-k) for k in range(9))
        dist = np.convolve(dist, [1-q, q])
    return sum(dist[3:])


def replay(old, search, x, y, index):
    lag, _, union, starts, copies = search.plant(old, x, y, 352600+index)
    assert len(union) == len(y)+32 and np.all(np.diff(copies.ravel()) > 0)
    assert min(np.diff(x[starts]//60)) >= 2
    offsets = x[starts]-copies[:, 0]
    assert np.ptp(offsets) <= 2 and max(abs(offsets-lag)) <= 2
    hits = set()
    raw = search.score(old, x, union, hits)
    parent, recovered = search.recover(raw, lag)
    support, edge = raw[-1]
    direct = band = detected = 0
    counts = []
    for i, z in zip(starts, copies):
        j = int(np.searchsorted(union, z[0]))
        # No possible path from this origin can use a different copied train.
        end = np.searchsorted(y, z[0])+22
        local = np.union1d(y[end-22:end], z)
        assert np.array_equal(local[:22], union[j:j+22])
        ok, c = masks(x[i:i+8], local, z)
        counts.append(c)
        direct += int(ok)
        assert not ok or (i, j) in hits
        detected += int((i, j) in hits)
        band += int(ok and edge <= x[i]-z[0] <= edge+2)
    result = []
    for p in MODES:
        q = 0. if p == 'one' else (1-p)**8
        exact = sum(comb(direct,k)*q**k*(1-q)**(direct-k) for k in range(3, direct+1))
        probs = {m: survival(counts, m, p) for m in ['original', 'any8', 'union']}
        assert abs(probs['original']-exact) < 1e-12
        result.append(dict(loss=p, **probs))
    return dict(parent=parent, recovered=recovered, support=support, direct=direct,
                direct_in_band=band, detected=detected, sufficient=int(direct >= 3),
                recovered_direct=int(recovered and band >= 3),
                any8_one=sum(c['any8', 1] for c in counts),
                any7_one=sum(c['any7', 1] for c in counts),
                any7_masks=sum(c["any7", k] for c in counts for k in range(9)),
                rescued_masks=sum(c["union", k] for c in counts for k in range(1, 9)),
                pure7_one=sum(c['pure7', 1] for c in counts),
                union_one=sum(c['union', 1] for c in counts)), result


def write(name, rows):
    with (HERE/f'id-clockdrop-{name}.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(root, folder):
    helper = runpy.run_path(str(folder/'id_clockloss.py'))
    old, search, stamps = helper['load'](root)
    dates = list(combinations(old.DAYS, 2))
    raw, trials = [], []
    for i, x, y in helper['pairs'](old, stamps):
        stats, survival_rows = replay(old, search, x, y, i)
        raw.append(dict(pair=i, **stats))
        trials.append(survival_rows)
        assert stats["direct"] == stats["detected"] == stats["direct_in_band"]
        assert stats["support"] == stats["direct"] and stats["recovered"] == stats["sufficient"]
    assert len(raw) == 28 and sum(r['recovered'] for r in raw) == 25
    out = []
    for omit in [None]+old.DAYS:
        kept = [i for i, pair in enumerate(dates) if omit not in pair]
        for j, p in enumerate(MODES):
            row = dict(omit=omit or 'none', loss=p, mixes=len(kept))
            for method in ('original', 'any8', 'union'):
                n = sum(trials[i][j][method] for i in kept)
                row[method] = f'{n:.9f}'
                row[method+'_rate'] = f'{n/len(kept):.9f}'
            out.append(row)
    write('origins', raw)
    write('survival', out)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
