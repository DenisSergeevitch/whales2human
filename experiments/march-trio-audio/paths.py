"""Bound surface delay and enumerate alternatives for one tagged event."""
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from functools import cache
from hashlib import sha256
from itertools import combinations, permutations
from math import ceil, floor
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scan

TRIO = scan.TRIO
CENTERS = np.array([2.6333333, 3.1333333, 2.9083333])


def spectral(root, rows):
    meta = scan.read_csv(root / 'codamd.csv',
                         'e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899')
    spectra = scan.read_csv(root / 'clickspec.csv',
                            'f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60')
    pairs = scan.read_csv(root / 'focal-coarticulation-metadata.csv',
                          '2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22')
    for line in sorted(TRIO + scan.FLANKS):
        key = rows[line]['codaNUM2018']
        labels = [r for r in meta if r['codanum'] == key]
        clicks = sorted(int(r['clicknum']) for r in spectra if r['codanum'] == key)
        if labels:
            assert len(labels) == 1
            assert abs(float(labels[0]['Duration']) - float(rows[line]['Duration'])) <= .001
        print('coverage', line, key, len(labels), clicks)
    for line, prefix in ((812, ''), (813, 'prev')):
        r = pairs[line-2]
        assert r[prefix+'codanum'] == rows[364]['codaNUM2018']
        origin = datetime.fromisoformat(r[prefix+'tagondt'])
        def elapsed(field):
            stamp, frac = r[prefix+field].split('.')
            dt = datetime.fromisoformat(stamp) - origin
            return Decimal(int(dt.total_seconds())) + Decimal('0.' + frac)
        a, b = elapsed('codadt'), elapsed('codaenddt')
        assert a == Decimal(rows[364]['TsTo']) and b-a == Decimal(rows[364]['Duration'])
        print('CETI', line, r[prefix+'clicknum'], r[prefix+'audidx'], a, b)


def pressure(root, rows, t):
    wear = scan.read_csv(scan.HERE / 'experiments/behaviour-labels/deployments.csv',
                         'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
    pins = (scan.HERE / 'experiments/inputs.sha256').read_text().splitlines()
    all_times = [float(rows[i]['TsTo'])+scan.offsets(rows[i]) for i in TRIO+scan.FLANKS]
    x = floor(min(s[0] for s in all_times))-2
    y = ceil(max(s[-1] for s in all_times))+2
    windows = {'a': (x+4986-30, y+4986+30), 'b': (x, y), 'c': (x-3834-30, y-3832+30)}
    for suffix, (left, right) in windows.items():
        name = 'sw15_061' + suffix
        rel = 'S06/' + name + 'prh10.mat'
        path = root / rel
        assert [sha256(path.read_bytes()).hexdigest(), rel] in [s.split() for s in pins]
        data = loadmat(path, variable_names=['p', 'fs'])
        assert data['fs'].item() == 10
        p = data['p'].astype(float).ravel()
        mask, = [r for r in wear if r['tag'] == name]
        start, end = float(mask['on_whale_s']), float(mask['off_whale_s'])
        print('window', suffix, left, right, start <= left and right < end and 10*right < len(p))
        if suffix == 'b':
            depth, bounds = p, (start, end)
    limits = {0: 0.}
    common = min(t[4::5])-max(t[::5])
    for guard in (1, 10, 30, 60):
        start, end = floor(min(t))-2-guard, ceil(max(t))+2+guard
        assert bounds[0] <= start and end < bounds[1] and end*10 < len(depth)
        segment = depth[start*10:end*10+1]
        assert np.isfinite(segment).all()
        z = float(segment.max())+5.76
        lag = 2*z/1435
        limits[guard] = .015 + 1.0001*lag
        print('guard, depth bound m, lag ms, threshold ms, overlap lower ms', guard, z,
              1000*lag, 1000*limits[guard], 1000*((common-.015)/1.0001-lag))
    return sorted(set(limits.values()))


def label(j):
    return f'{TRIO[j//5]}.{j%5+1}'


def timing(t, pulse, limit):
    edges = [(i, j) for i, j in combinations(range(15), 2)
             if i//5 != j//5 and abs(t[i]-t[j]) <= limit]

    @cache
    def matching(pool):
        if not pool:
            return 0
        i = min(pool)
        rest = pool - {i}
        return max([matching(rest)] + [1+matching(rest-{j}) for j in rest if (i, j) in edges])

    print('T ms', limit*1000, 'possible copies', [(label(i), label(j)) for i, j in edges],
          'max AB/AC/BC/all', [matching(frozenset(i for i in range(15) if i//5 in allowed))
                              for allowed in ((0, 1), (0, 2), (1, 2), (0, 1, 2))])
    for protect in (False, True):
        drops(t, pulse, limit, protect)


def drops(t, pulse, limit, protect):
    for count in range(7):
        solutions = []
        for dropped in combinations(range(15), count):
            if protect and 10 in dropped:
                continue
            kept = [[j for j in range(15) if j//5 == k and j not in dropped] for k in range(3)]
            if min(map(len, kept)) < 3:
                continue
            if any(t[a[-1]] - t[b[0]] <= limit for a, b in permutations(kept, 2)):
                solutions.append(dropped)
        if solutions:
            print('protect 365.1', protect, 'minimum loss', count, 'solutions', [list(map(label, s)) for s in solutions])
            for i in sorted(set().union(*solutions)):
                prior = [t[i]-s for s in t if s < t[i]]
                print('removed', label(i), 'nearest prior ms', min(prior)*1000 if prior else None,
                      'IPI minus center ms', pulse[i]-CENTERS[i//5])
            return
    print('protect 365.1', protect, 'no permitted deletion')


def regroup(t, pulse, limits):
    # Ternary digits encode one destination for each mark. The smallest
    # pairwise gap in the input guarantees every within-row spacing.
    assert min(np.diff(np.sort(t))) >= .015
    src = np.arange(15)//5
    support = np.abs(pulse[:, None]-CENTERS) <= .05
    print('original support', [int(support[src == k, k].sum()) for k in range(3)])
    best, examples = defaultdict(lambda: 16), defaultdict(list)
    nfree = nfixed = 0
    for start in range(0, 3**15, 100000):
        index = np.arange(start, min(start+100000, 3**15))
        dest = ((index[:, None] // (3**np.arange(15))) % 3).astype(np.int8)
        sizes = np.column_stack([(dest == k).sum(axis=1) for k in range(3)])
        allowed = ((sizes >= 3) & (sizes <= 7)).all(axis=1)
        dest, sizes = dest[allowed], sizes[allowed]
        fixed = (sizes == 5).all(axis=1)
        nfree += len(dest)
        nfixed += int(fixed.sum())
        if not len(dest):
            continue
        low, high, ok = [], [], np.ones(len(dest), dtype=bool)
        for k in range(3):
            use = dest == k
            low.append(np.where(use, t, np.inf).min(axis=1))
            high.append(np.where(use, t, -np.inf).max(axis=1))
            ok &= (use & support[:, k]).sum(axis=1) >= 3
        need = np.minimum.reduce([high[i]-low[j] for i, j in permutations(range(3), 2)])
        costs = (dest != src).sum(axis=1)
        # Keyed variants let us test which clicks the cheapest repair needs.
        frozen = support[np.arange(15), src]
        protected = [('none', np.ones(len(dest), dtype=bool)), ('365.1', dest[:, 10] == 2),
                     ('all supported', (dest[:, frozen] == src[frozen]).all(axis=1))]
        for limit in limits:
            for name, mask in protected:
                for five in (False, True):
                    for band in (False, True):
                        key = limit, name, five, band
                        keep = (need <= limit) & mask & (costs <= best[key])
                        if five:
                            keep &= fixed
                        if band:
                            keep &= ok
                        if not keep.any():
                            continue
                        cost = int(costs[keep].min())
                        if cost < best[key]:
                            best[key] = cost
                            examples[key] = []
                        for v in dest[keep & (costs == cost)]:
                            examples[key].append([(label(i), TRIO[v[i]]) for i in np.flatnonzero(v != src)])
    print('partitions fixed / flexible', nfixed, nfree)
    assert nfixed == 756756
    for key in sorted(best):
        print('T, protected, fixed, profile, moves, witnesses', key,
              best[key] if examples[key] else None, examples[key])


if __name__ == '__main__':
    root = Path(sys.argv[1])
    rows = scan.calls(root)
    spectral(root, rows)
    t = np.concatenate([float(rows[i]['TsTo'])+scan.offsets(rows[i]) for i in TRIO])
    pulse = np.array([float(rows[i][f'IPI{j}']) for i in TRIO for j in range(1, 6)])
    assert len(t) == 15
    print('minimum depth for 365.1 echo', (min(t[10]-s for s in t if s < t[10])-.015)*1435/2/1.0001)
    limits = pressure(root, rows, t)
    for limit in limits:
        timing(t, pulse, limit)
    regroup(t, pulse, limits)
