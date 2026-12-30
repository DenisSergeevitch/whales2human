"""Descriptive transfer of both second-stage detectors to the previously seen jitter cases."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import variable_test as vt
import jitter
import numpy as np


def batch(key):
    tag, i = key
    raw, delay, errors = zip(*(jitter.draw(tag, k) for k in range(i, i+5)))
    z = vt.variable.search(np.concatenate(raw), np.repeat(delay, 4, axis=0))
    assert z.shape == (20, 172) and np.isfinite(z).all() and max(errors) < 1.e-5
    return z


def examples(t, pool):
    tasks = [(t, i) for i in range(170000, 174000, 5)]
    return np.concatenate(pool.map(batch, tasks, chunksize=1))


def present(get, fits, cut):
    print('FIXED', *('%.17g' % x for x in cut))
    print('OLD panel arm fit FP weak_FP weak_hits strong_hits caps')
    for t in 'NV':
        pred = vt.predict(fits, get(t)).reshape(4000, 2, 2, 2) > cut
        for a, arm in enumerate(('common', 'independent')):
            for m, name in enumerate(vt.NAMES[1:]):
                bg, hit = pred[:, a, :, m].T
                counts = bg.sum(), bg[::2].sum(), hit[::2].sum(), hit[1::2].sum()
                assert tuple(counts) == jitter.track.counts(pred[:, a, :, m].ravel())
                print('OLD', t, arm, name, *counts, bg.sum() <= 40 and bg[::2].sum() <= 20)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = vt.argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, default=2)
    with vt.Pool(parser.parse_args().jobs) as pool:
        def get(t, arm, i, n):
            return vt.compute(pool, t, arm, i, n)
        present(lambda t: examples(t, pool), *vt.train(get))
