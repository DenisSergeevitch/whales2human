"""T-1230. Rejoin minutes and marginalize whole stretches.

Share the T-368 reader and T-547 regression solver only.
"""

import argparse
import csv
from dataclasses import replace
from itertools import permutations, product
from pathlib import Path
import runpy

import numpy as np


def histories(tag):
    valid = tag.base & np.isfinite([tag.z, tag.stroke, tag.mark]).all(axis=0)
    return np.flatnonzero(np.convolve(valid, np.ones(5), 'valid') == 5) + 4


def join(tags, members):
    rows, stretches = {}, []
    for a, b in permutations(members, 2):
        donor, rec = tags[a], tags[b]
        # On two complete minute grids, each A slot maps to just one B start.
        usable = set(histories(rec) + 1)
        last = None
        for j in histories(donor):
            i = (donor.t[j] + 900 - rec.t[0] + 599) // 600
            if i not in usable or i >= len(rec.t) or not rec.base[i]:
                continue
            if not (rec.z[i] >= 20 and np.isfinite(rec.mark[i])):
                continue
            lag = (rec.t[i] - donor.t[j]) / 10 - 60
            assert 30 <= lag < 90
            if last != i - 1:
                stretches.append([])
            last = i
            z, s, m = rec.z, rec.stroke, rec.mark
            d, u, x = donor.z, donor.stroke, donor.mark
            f = (z[i], z[i]-z[i-1], z[i]-z[i-5], s[i-1], sum(s[i-5:i])/5,
                 m[i-1], m[i-2], sum(m[i-5:i]), d[j], d[j]-d[j-1],
                 d[j]-d[j-4], u[j], sum(u[j-4:j+1])/5, sum(x[j-4:j]),
                 x[j-1], abs(z[i]-d[j]), lag)
            stretches[-1].append(len(rows))
            rows[b, rec.row[i], a] = (f, x[j], m[i], donor.row[j])
    return rows, stretches


def marginalize(train, test, stretches, fit):
    x, y = np.array([(v[1], v[2]) for v in test.values()]).T
    h, c = (fit(train, test, n, 2) for n in (8, 17))
    update = np.log(1.5) * (x - 1/(1 + np.exp(-fit(train, test, 17, 1))))
    odds = np.exp(np.column_stack([h, h+update, c, c+update]))
    odds = odds[:, :, None] * np.array([.25, .5, 1, 2, 4])
    p = odds / (1 + odds)
    hit = np.where(y[:, None, None], p, 1-p)
    loss = np.zeros(4)
    pred = np.empty((len(y), 4))
    for run in stretches:
        # Marginal likelihood of each observed prefix, including the empty one.
        marginal = np.cumprod(hit[run], axis=0).mean(axis=2)
        loss -= np.log(marginal[-1])
        ratio = marginal / np.vstack([np.ones(4), marginal[:-1]])
        pred[run] = np.where(y[run, None], ratio, 1-ratio)
    return loss/len(y), pred


def compare_rows(path):
    """Index the optional --details block. No fitted values are read by the models."""
    with path.open(encoding='utf-8') as f:
        header = next(line for line in f if line.startswith('B,br,A,ar,'))
        records = csv.DictReader(f, fieldnames=header.strip().split(','))
        rows = {}
        for r in records:
            if r['B'].startswith('pooled'):
                break
            key = (r['B'], int(r['br']), r['A'])
            assert key not in rows
            rows[key] = [float(r[k]) for k in ('ar', 'X', 'Y', 'running_H', 'running_D',
                                               'running_C', 'running_F')]
    return rows


def check(train, test, stretches, fit, details, expected):
    loss, pred = marginalize(train, test, stretches, fit)
    x, y = np.array([(v[1], v[2]) for v in test.values()]).T
    if expected is not None:
        ref = np.array([expected.pop(k) for k in test])
        np.testing.assert_array_equal(ref[:, :3], [[v[3], v[1], v[2]] for v in test.values()])
        np.testing.assert_allclose(ref[:, 3:], pred, rtol=0, atol=1e-12)
    if details:
        for ((b, rb, a), (_, cue, target, ra)), probs in zip(test.items(), pred):
            print(a, ra, b, rb, int(cue), int(target), *probs)
    print('minutes, stretches, A and B starts', len(y), len(stretches),
          int(x.sum()), int(y.sum()), 'misses', ((pred >= .5) != y[:, None]).sum(axis=0))
    return loss


def clock_grid(train, tags, names, fit):
    """Post hoc. Shift the second device itself, in tenths of seconds."""
    second = names[1]
    boundary = {'241b': 50, '259b': 60}.get(second)
    offsets = [-150, 0, 150]
    if boundary:
        offsets.extend([boundary-1, boundary, boundary+1])
    views = {}
    for k in offsets:
        tag = tags[second]
        moved = {**tags, second: replace(tag, t=tag.t+k)}
        test, runs = join(moved, names)
        _, pred = marginalize(train, test, runs, fit)
        views[k] = {}
        for (key, (_, x, y, ar)), probs in zip(test.items(), pred):
            logp = np.log(probs if y else 1-probs)
            views[k][key] = (logp[1::2] - logp[::2], ar, x, y, probs[1])
    common = sorted(views[0].keys() & views[-150].keys() & views[150].keys())
    means = {}
    for k, view in views.items():
        means[k] = np.mean([view[key][0] for key in common], axis=0)
        n = sum(view[key][1] != views[0][key][1] for key in common)
        print(second, k/10, 'rows / A changed / H-D / C-F', len(common), n, *means[k])
        if boundary and k in (0, boundary, boundary+1):
            b, rb, a = ('241a', 28350, '241b') if second == '241b' else ('259b', 43964, '259a')
            print('example B row / A row / X Y D', b, rb, a, *view[b, rb, a][1:])
    return means


def compare_clocks(grids):
    combos = np.array([np.mean([g[k] for g, k in zip(grids, keys)], axis=0)
                       for keys in product([-150, 0, 150], repeat=4)])
    print('81 min/max/positive', combos.min(axis=0), combos.max(axis=0), (combos > 0).sum(axis=0))
    print('common nominal', np.mean([g[0] for g in grids], axis=0))
    for i, j in product([49, 50, 51], [59, 60, 61]):
        print('241b,259b', i/10, j/10,
              np.mean([grids[0][i], grids[1][0], grids[2][0], grids[3][j]], axis=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--clocks', action='store_true', help='post hoc clock boundary check')
    parser.add_argument('--compare', type=Path, help='output of score.py with --details')
    args = parser.parse_args()
    expected = compare_rows(args.compare) if args.compare else None
    ref = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'buzz-within/score.py'))
    tags = ref['source']['read'](args.folder, False)
    train = {}
    for names in ref['EARLY'].values():
        train.update(join(tags, names)[0])
    print('training rows, targets', len(train), len({k[:2] for k in train}))
    losses = []
    grids = []
    for group, names in ref['LATE'].items():
        scores = check(train, *join(tags, names), ref['fit'], args.details, expected)
        print(group, 'adaptive H D C C+cue', *scores)
        losses.append(scores)
        if args.clocks:
            grids.append(clock_grid(train, tags, names, ref['fit']))
    means = np.mean(losses, axis=0)
    if expected is not None:
        assert not expected
        print('All source keys, flags and running probabilities agree.')
    print('equal pairs', *means, 'saving', means[0]-means[1])
    if args.clocks:
        print('omit 259, C-F', np.mean([v[2]-v[3] for v in losses[:3]]))
        compare_clocks(grids)


if __name__ == '__main__':
    main()
