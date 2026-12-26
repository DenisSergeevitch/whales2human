"""Exact factorization of the R forecast into block count and placement."""
from itertools import combinations
from math import fsum
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from start import may
from score import average, curve, field, fit, inputs, records, predict
from leverage import collapse


def split(logits, y, brute):
    n, k = len(y), int(y.sum())
    mass = np.ones(1)
    for t in logits:
        mass = np.convolve(mass, [expit(-t), expit(t)])
    assert np.isclose(mass.sum(), 1)
    ll = -np.logaddexp(0, (1-2*y)*logits).sum()
    count = np.log(mass[k])
    location = ll-count
    if k in (0, n):
        assert abs(location) < 1e-10
        location = 0.
    if brute:
        normalizer = fsum(np.exp(logits[list(idx)].sum()) for idx in combinations(range(n), k))
        assert abs(location - (y@logits-np.log(normalizer))) < 1e-10
    return -np.array([ll, count, location])/np.log(2)


def report(name, groups, blocks, z, y, a, b, brute=False):
    print(name, 'z: starts/issues', *(f'{k}: {y[z==k].sum()}/{sum(z==k)}' for k in (-1, 0, 1)))
    allocation = np.zeros((len(y), 4))
    mixed = 0
    varies = np.zeros(len(y), bool)
    for key in dict.fromkeys(blocks):
        mask = np.array([v == key for v in blocks])
        assert len(set(groups[mask])) == 1
        both = 0 < y[mask].sum() < mask.sum()
        mixed += int(both)
        varies[mask] = both and np.ptp(z[mask]) > 0
        base, full = [split(t[mask], y[mask], brute) for t in (a, b)]
        delta = base-full
        if brute and both:
            print(key, 'mixed, varies in sign', bool(varies[mask][0]), 'location bits', f'{delta[2]:+.8f}')
        assert np.isclose(delta[0], delta[1:].sum())
        # Allocate block totals uniformly within block to preserve group denominators.
        allocation[mask] = np.array([base[0], full[0], delta[1], delta[2]]) / mask.sum()
    print(name, 'mixed/blocks', mixed, len(set(blocks)))
    print('vary in outcome and sign', len({b for b, ok in zip(blocks, varies) if ok}),
          'starts/issues', *(f'{k}: {y[varies & (z==k)].sum()}/{sum(varies & (z==k))}' for k in (-1, 0, 1)))
    print('group R mean_p0 mean_p1 bits0 bits1 count_gain location_gain total_gain')
    v = np.column_stack((y, expit(a), expit(b), allocation, allocation[:, 2:].sum(1)))
    if brute:
        for g in np.unique(groups):
            print(g, *(f'{t:+.8f}' for t in v[groups == g].mean(0)))
    print('mean', *(f'{t:+.8f}' for t in average(v, groups)))


def run(root):
    sheets, xt, zt, yt = may(root)
    dates = np.array([s[2:5] for s in sheets])
    for mode in ('original', 'collapsed'):
        def transform(tags):
            if mode == 'collapsed':
                for calls in tags.values():
                    calls[:] = list(map(collapse, calls))

        tags, qs, _, _, labels = records(root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv',
                                         root/'S06', transform)
        g = field.grouping(tags)
        groups = np.array([g[q.tag] for q in qs])
        blocks = [q.cue.block for q in qs]
        design = np.array([inputs(q) for q in qs])
        z = np.sign([curve(q.cue) for q in qs])
        y = labels[:, 0]
        x = np.delete(design, [5, 6, 7], axis=1)
        for m, a in [('motion', design), ('acoustic', x)]:
            base, _ = predict(a, labels, groups, (0,))
            full, _ = predict(np.column_stack((a, z)), labels, groups, (0,))
            report(mode+' '+m, groups, blocks, z, y, base[:, 0], full[:, 0])
        p, _ = fit(x, y, xt)
        f, slope = fit(np.column_stack((x, z)), y, np.column_stack((xt, zt)))
        print(mode, 'May raw sign slope', f'{slope/z.std():+.8f}')
        report(mode+' May', dates, list(sheets), zt, yt, p, f, True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
