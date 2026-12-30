"""Read T-4666 caches from rebuild.py. Estimate both margins before pairing."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path

import numpy as np
from scipy.stats import t


def panel(folder):
    array = np.load(folder/'cells.npy', allow_pickle=False)
    def rows(name):
        with (folder/(name+'.csv')).open(newline='') as f:
            return list(csv.reader(f))
    meta, actual = rows('recordings'), rows('listeners')
    if (array.shape != (129, 1000, 4, 2) or not np.isfinite(array).all()
            or len(meta) != len(array) or len(actual) != 402):
        raise ValueError('Incomplete panel')
    counts = array[:, :, :, 1]
    if ((counts < 0).any() or (counts != np.floor(counts)).any()
            or not np.array_equal(counts[:, :, 2], counts[:, :, 3])
            or (counts[:, :, 2] > counts[:, :, :2].min(2)).any()):
        raise ValueError('Unexpected bout counts')
    return array, meta, actual


def combine(array, meta, keep):
    labels = sorted({m[0] for m in meta})
    agg = np.zeros((1000, len(labels), 4, 2))
    for rec, info in zip(array, meta):
        if keep(*info):
            agg[:, labels.index(info[0])] += rec
    return agg, labels


def assess(cells, labels):
    sums, n = cells.transpose(2, 0, 1)
    control = n[1:].sum(axis=0)
    on = np.flatnonzero(n[0])
    E, count = len(on), int(n[0].sum())
    if count == 0 or not control.sum():
        raise ValueError('No cases or shifts')
    usual = np.full(len(labels), sums[1:].sum()/control.sum())
    np.divide(sums[1:].sum(axis=0), control, out=usual, where=control>0)
    centre = sums.sum(axis=0)/np.maximum(n.sum(axis=0), 1)
    totals = n.sum(axis=1)
    resid = sums - n*usual
    values = resid.sum(axis=1)/np.maximum(totals, 1)
    rank = np.abs((sums-n*centre).sum(axis=1))/np.maximum(totals, 1)
    dropped = (resid[0].sum()-resid[0, on])/np.maximum(count-n[0, on], 1)
    spread = values[1:].std()
    jack = np.sqrt((E-1)/E * np.sum((dropped-dropped.mean())**2))
    missing = int((control[on] == 0).sum())
    half = t.ppf(.975, E-1)*max(spread, jack) if E > 1 and not missing else np.inf
    return dict(n=count, e=E, obs=sums[0].sum()/count, ref=usual@n[0]/count, x=values[0],
                lo=values[0]-half, hi=values[0]+half, spread=spread, jack=jack, usual=usual,
                p=np.mean(rank >= rank[0]-1e-12), missing=missing, empty=int((totals == 0).sum()),
                left=dict(zip((labels[e] for e in on), dropped)) if E>1 else {})


def parent_check(group, labels):
    for j, target in enumerate([(69, 14, '-0.0091', '-0.0365', '0.0182', '0.462'),
                                (69, 15, '0.0310', '0.0018', '0.0602', '0.016')]):
        a = assess(group[:, :, j], labels)
        found = a['n'], a['e'], *(f"{a[k]:.4f}" for k in ('x','lo','hi')), f"{a['p']:.3f}"
        if found != target:
            raise ValueError(('Marginal replay', found, target))
    print('Published estimates, intervals and ranks verified')


def support(meta, rows, old, new):
    eligible, byrow = Counter(), defaultdict(list)
    losses = Counter()
    for rec, line, slot, x, y, a, b in rows:
        if x == 'inside':
            if y != 'inside':
                raise ValueError('Inconsistent bout')
            continue
        eligible[x == 'ok', y == 'ok'] += 1
        byrow[line].append((meta[int(rec)][0], x, y, a, b))
        losses[x, y] += 1
    joint = Counter()
    parts = np.zeros((2, 2))
    for group in byrow.values():
        former, latter = [[r for r in group if r[k] == 'ok'] for k in [1, 2]]
        same = any(r[1] == r[2] == 'ok' for r in group)
        joint[bool(former), bool(latter), same] += 1
        for k, (sample, result) in enumerate([(former, old), (latter, new)]):
            for r in sample:
                # Original within-bout weight and original encounter reference.
                diff = float(r[k+3]) - result['reference'][r[0]]
                parts[k, int(r[2-k] != 'ok')] += diff/(result['n']*len(sample))
    print('Direction counts at bout starts (X only, Y only, both, neither)',
          *(eligible[key] for key in [(1,0),(0,1),(1,1),(0,0)]))
    print('Bouts with a direction (X only, Y only, both disjoint, both paired, neither)',
          *(joint[key] for key in [(1,0,0),(0,1,0),(1,1,0),(1,1,1),(0,0,0)]))
    for pair, n in sorted(losses.items()):
        print('directions X / Y', *pair, n)
    for k, result in enumerate([old, new]):
        if abs(parts[k].sum()-result['x']) > 1e-10:
            raise ValueError('Contributions do not sum to the original estimate')
        print('XY'[k], 'contributions matched / unmatched', *(f'{a:+.8f}' for a in parts[k]))


def show(title, group, labels, details=False):
    print('\n'+title)
    results = {}
    for j, name in enumerate(['X', 'Y', 'paired X', 'paired Y', 'outer', 'curvature']):
        if j < 4:
            block = group[:, :, j]
        else:
            block = group[:, :, 3].copy()
            block[:, :, 0] += (1 if j==4 else -1)*group[:, :, 2, 0]
        r = assess(block, labels)
        results[name] = r
        r['reference'] = dict(zip(labels, r['usual']))
        print(name, 'bouts {n}, encounters {e}, observed {obs:+.6f}, shifted {ref:+.6f}, '
              'excess {x:+.6f} [{lo:+.6f}, {hi:+.6f}], rank {p:.3f}'.format(**r))
        if details or name == 'outer':
            print('  zero shifted cells', int((block[1:,:,1] == 0).sum()), 'of', block[1:,:,1].size,
                  'encounters with no shifted cases', int((block[1:,:,1].sum(0) == 0).sum()))
            print('  SD shifts {spread:.6f}, jackknife {jack:.6f}, missing controls {missing}, '
                  'empty placements {empty}'.format(**r))
            if r['left']:
                left = r['left']
                print('  dropped range',f'{min(left.values()):+.6f}',f'{max(left.values()):+.6f}',
                      'without 20181129', f"{left.get('20181129', r['x']):+.6f}")
    a, b, z = [results[key]['x'] for key in ('paired X','paired Y','outer')]
    if not np.isclose(a+b, z, atol=1e-12, rtol=0):
        raise ValueError('Different support in paired contrasts')
    if details:
        r = results['outer']
        verdict = 'unresolved'
        if r['lo'] > .0155 and r['left'] and min(r['left'].values()) > 0:
            verdict = 'above reference'
        elif r['hi'] < .0155:
            verdict = 'below reference'
        print('Outer vs +0.0155', verdict)
        print('encounter | X bouts | Y bouts | paired | outer raw | outer shifted | omitted estimate')
        for j, label in enumerate(labels):
            n = group[0,j,:3,1].astype(int)
            obs = group[0,j,2:,0].sum()/n[2] if n[2] else None
            print(label, *n, *([f'{obs:+.6f}', f"{r['usual'][j]:+.6f}",
                  f"{r['left'][label]:+.6f}"] if obs is not None else ['-', '-', '-']))
    return results


def export(folder, g, labels, meta, rows):
    """Only derived log changes, tally codes and summed paired controls."""
    import gzip
    import io
    folder.mkdir(parents=True, exist_ok=True)
    with (folder/'support.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['encounter', 'row_line', 'direction', 'earlier', 'later', 'X', 'Y'])
        for i, line, slot, x, y, a, b in rows:
            if x != 'inside':
                out.writerow([meta[int(i)][0], line, slot, x, y,
                              f'{float(a):.12f}' if x=='ok' else '',
                              f'{float(b):.12f}' if y=='ok' else ''])
    with (folder/'outer.csv.gz').open('wb') as file, gzip.GzipFile(
            filename='', mode='wb', fileobj=file, mtime=0) as data, io.TextIOWrapper(data, newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['shift', 'encounter', 'bouts', 'sum_X', 'sum_Y'])
        for k, move in enumerate(g):
            for e, row in zip(labels, move):
                if row[2, 1]:
                    out.writerow([k, e, int(row[2,1]), f'{row[2,0]:.12f}', f'{row[3,0]:.12f}'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path)
    parser.add_argument('--export', type=Path, help='write the two compact tables here')
    a = parser.parse_args()
    array, meta, actual = panel(a.work)
    g, labels = combine(array, meta, lambda *row: True)
    parent_check(g, labels)
    all_rows = show('Original sample', g, labels, True)
    support(meta, actual, all_rows['X'], all_rows['Y'])
    if a.export:
        export(a.export, g, labels, meta, actual)
    for title, keep in [('Pulse deployments', lambda e,s,r,h: s != 'BLE2018-508'),
                        ('Excluding T-1545 held recordings', lambda e,s,r,h: h == '0')]:
        sub, names = combine(array, meta, keep)
        show(title, sub, names)


if __name__ == '__main__':
    main()
