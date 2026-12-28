"""Refit after nonzero circular shifts of shape distance within dates."""
from pathlib import Path
import random
import runpy
import sys

import numpy as np


def main(r, c, model):
    m = runpy.run_path(str(model))
    x, y, dates, units = m['load'](r, c)
    groups = [np.flatnonzero(dates == d) for d in np.unique(dates)]
    assert x.shape == (len(y), 6) and len(groups) == 13
    base = np.asarray(m['score'](x[:, :5], y, dates, units))
    assert base.shape == (12,)

    def gain(features):
        return np.mean(base - m['score'](features, y, dates, units))

    observed = gain(x)
    rng = random.Random(3796)
    shifted = []
    z = x.copy()
    for _ in range(199):
        for g in groups:
            if len(g) > 1:
                k = rng.randrange(1, len(g))
                z[g, 5] = np.roll(x[g, 5], k)
                assert np.array_equal(z[g, 5], x[g[np.arange(len(g)) - k], 5])
        shifted.append(gain(z))
    assert np.isfinite(shifted).all() and np.isfinite(observed)
    n = np.count_nonzero(shifted >= observed)
    print('pairs, singleton dates', len(y), sum(len(g) == 1 for g in groups))
    print('baseline, observed gain', base.mean(), observed)
    print('rotations mean, min, median, max', np.mean(shifted), min(shifted),
          np.median(shifted), max(shifted))
    print('at least observed, adjusted fraction', n, (1+n)/200)


if __name__ == '__main__':
    helper = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).with_name('model.py')
    main(Path(sys.argv[1]), Path(sys.argv[2]), helper)
