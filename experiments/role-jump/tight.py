"""Restrict test contexts after scoring the original transfer roster."""
import csv
from decimal import Decimal
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.special import expit


def masks(m, r, c, test):
    _, extra, bad, roles, _ = m['groups'](r, c)
    flags = []
    for g, ((date, _, _, n), events) in enumerate(extra):
        for a, b in zip(events, events[1:]):
            if a.rline in bad or b.rline in bad:
                continue
            i = len(flags)
            assert test['group'][i] == g and test['day'][i] == date.isoformat()
            assert test['prev'][i] == a.role and test['y'][i] == a.role ^ b.role
            first, second = roles[a.rline], roles[b.rline]
            same = all(first[k].upper() not in m['p']['MISSING'] and first[k] == second[k]
                       for k in ('REC', 'Bout'))
            duration = sum(Decimal(first[f'ICI{j}']) for j in range(1, n))
            gap = b.time - a.time
            assert np.isclose(np.log(float(gap)), test['X'][i, 0], atol=1e-12, rtol=0)
            flags.append((same, gap <= 10, gap >= duration))
    assert len(flags) == len(test['y']) == 312
    same, close, clear = np.array(flags).T
    return dict(all=np.ones(len(flags), bool), same=same, close=close, clear=clear,
                same_close=same & close, strict=same & close & clear)


def main(r, c, helper):
    m = runpy.run_path(str(helper))
    train, test = m['data'](r, c)
    z = m['logits'](train, test)
    y = test['y']
    loss = np.logaddexp(0, z) - y[:, None]*z
    p = expit(z)
    switch = p >= .9
    keep = switch | (1-p >= .9)
    wrong = keep & (switch != y[:, None])
    focal = keep & (switch != test['prev'][:, None])
    units = test['unit']
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        fields = 'screen scope groups units pairs changes base shape unit_gain pair_gain'.split()
        out.writerow(fields + [j+'_'+k for j in ('base','shape')
                               for k in ('issued','wrong','focal1','false1')])
        for name, mask in masks(m, r, c, test).items():
            for u in ['pooled', *np.unique(units)]:
                k = mask if u == 'pooled' else mask & (units == u)
                row = [name, u, len(set(test['group'][k])), len(set(units[k])), k.sum(), y[k].sum()]
                if k.any():
                    b, s = m['mean_loss'](loss, test, k)
                    row.extend(f'{v:.9f}' for v in (b, s, b-s, np.mean(loss[k, 0]-loss[k, 1])))
                else:
                    row.extend(['']*4)
                out.writerow(row + [a[k, j].sum() for j in (0, 1)
                                    for a in (keep, wrong, focal, focal & wrong)])


if __name__ == '__main__':
    driver = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).with_name('transfer.py')
    main(Path(sys.argv[1]), Path(sys.argv[2]), driver)
