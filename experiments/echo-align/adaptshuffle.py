"""Average threshold decisions over component-disjoint early-score donors."""
import csv
from fractions import Fraction
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def expected(mask, issued, own, keep):
    valid = mask & keep[None, :]
    n = valid.sum(axis=1)[keep]
    assert n.min() > 0
    count = (issued & valid).sum(axis=1)[keep]
    own = own[keep]
    # Group by denominator to retain exact arithmetic for omission signs.
    def total(selected):
        return sum(Fraction(int(count[selected & (n == d)].sum()), int(d))
                   for d in np.unique(n))

    return total(~own), Fraction(int(own.sum())) - total(own)


def format_count(value):
    return f'{float(value):.6f}'


def summary(shape, db, label, mask, scores, cutoff, omissions):
    for k, outcome in enumerate(('echo', 'other', 'swap'), 1):
        issued = scores[:, k, None] - scores[None, :, 0] >= cutoff[:, None]
        own = issued.diagonal()
        gain, loss = expected(mask, issued, own, np.ones(len(own), dtype=bool))
        changes = [g - l for g, l in (expected(mask, issued, own, keep) for keep in omissions)]
        yield dict(shape=shape, db=db, donor=label, outcome=outcome,
                   pairs=len(own), donors_min=mask.sum(1).min(), donors_max=mask.sum(1).max(),
                   own=int(own.sum()), borrowed=format_count(int(own.sum()) + gain - loss),
                   added=format_count(gain), removed=format_count(loss),
                   omit_min=format_count(min(changes)), omit_max=format_count(max(changes)),
                   omit_lower=sum(v < 0 for v in changes), omit_higher=sum(v > 0 for v in changes))


def run(directory, manifest, helper):
    sys.path.insert(0, str(helper.parent))
    adapt = runpy.run_path(str(helper))
    panels = adapt['data'](directory, manifest)

    donors, _, _ = adapt['parent'].inventory(directory, manifest)
    fixed = panels['fixed', 15]
    keys = sorted(fixed)
    assert len(keys) == 200 and len(donors) == 100
    mask = np.array([[set(x).isdisjoint(y) for y in keys] for x in keys])
    assert (mask.sum(1) == 193).all()
    parity = np.array([(donors[a][0] + donors[b][0]) % 2 for a, b in keys])
    matched = mask & (parity[:, None] == parity[None, :])
    omissions = [np.array([d not in pair for pair in keys]) for d in donors]
    assert all(keep.sum() == 196 for keep in omissions)
    calibration = np.array([fixed[k][1] - fixed[k][0] for k in keys])
    assert np.isfinite(calibration).all()
    cutoff = np.array([sorted(calibration[eligible], reverse=True)[154] for eligible in mask])
    for shape in ('six', 'unequal', 'A', 'B'):
        for db in (15, 10):
            panel = panels[shape, db]
            assert panel.keys() == fixed.keys()
            scores = np.stack([panel[k] for k in keys])
            assert scores.shape == (200, 4) and np.isfinite(scores).all()
            for label, valid in (('all', mask), ('orientation', matched)):
                yield from summary(shape, db, label, valid, scores, cutoff, omissions)


if __name__ == '__main__':
    args = list(map(Path, sys.argv[1:]))
    rows = list(run(*args[:2], args[2] if len(args) > 2 else HERE/'adapt.py'))
    with (HERE/'adaptshuffle.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
