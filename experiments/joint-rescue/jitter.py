"""T-4992 P3.3. Equal marginal competitor shifts, different time structure."""
import argparse
from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import track
import numpy as np
from instrument import synth, STATES

ORIGINAL = '1390157a1688ff5a248b8b49d3373b8ef4ea1b122129c93881e8251aa8c44749'


def integrity():
    # Original unmodified instrument.py at a356c02323. Same windows in both checks.
    for offsets in (None, [0]*5):
        h = sha256()
        for tag in 'NV':
            for i in range(30000, 30064):
                for a in synth(tag, 8, i, rival_offsets=offsets):
                    h.update(a.tobytes())
        if h.hexdigest() != ORIGINAL:
            raise ValueError(f'Original waveform / delay / metadata mismatch: {h.hexdigest()}')
    print('original and zero shifts matched', ORIGINAL)


def draw(tag, i):
    shifts = np.random.default_rng([STATES[tag], 92503, 8, i]).integers(-60, 61, 5)
    a, d, p = synth(tag, 8, i, rival_offsets=[shifts[0]]*5)
    b, e, q = synth(tag, 8, i, rival_offsets=shifts)
    assert np.array_equal(d, e) and np.array_equal(p, q)
    diff = a.astype(float) - b.astype(float)
    err = np.abs(diff[1]-diff[0]).max()
    # Float32 rounding when a target or distractor is added after the interference.
    if not err <= 1e-5:
        raise ValueError('Mismatch in target versus background perturbation')
    return np.concatenate([a, b]), d, err


def batch(job):
    tag, start = job
    x, d, error = zip(*(draw(tag, i) for i in range(start, start+5)))
    x, tau = np.concatenate(x), np.repeat(d, 4, axis=0)
    z = np.column_stack((track.detector(x, tau)[0], track.local(x, tau), track.extra(x, tau)))
    return z, max(error)


def compare(tag, scores):
    assert scores.shape == (4000, 2, 2, 3) and np.isfinite(scores).all()
    for j, arm in enumerate(['common', 'independent']):
        y = scores[:, j].reshape(-1, 3)
        print(tag, arm, 'FP weak_FP weak_hits strong_hits caps_met')
        for name, flag in zip(track.NAMES, (y > track.CUT).T):
            c = track.counts(flag)
            print(name, *c, c[0] <= 40 and c[1] <= 20)
    # Row order within a pair is common background, target, independent background, target.
    from scipy.stats import beta, binom
    differences = []
    weak = scores[::2, :, 1, :] > track.CUT
    for name, calls in zip(track.NAMES, weak.transpose(2, 1, 0)):
        a, b = calls
        g, l = int((a & ~b).sum()), int((b & ~a).sum())
        assert g-l == a.sum()-b.sum()
        differences.append((g-l)/len(a))
        print(name, 'weak common_only independent_only difference_pp', g, l,
              '%.3f' % (100*differences[-1]))
        if name == 'Track':
            q, n = .05/4, len(a)
            lo = beta.ppf(q, g, n-g+1) if g else 0
            hi = beta.isf(q, l+1, n-l) if l < n else 1
            assert not g or abs(binom.sf(g-1, n, lo)-q) < 1e-10
            assert l == n or abs(binom.cdf(l, n, hi)-q) < 1e-10
            lower = float(lo-hi)
            print('Track lower_pp %.5f' % (100*lower))
    return lower > 0


def main(work, jobs):
    integrity()
    with Pool(jobs) as pool:
        models = track.fit(pool, work)
        track.calibrate(pool, models, work)
        passes = []
        for tag in 'NV':
            tasks = [(tag, i) for i in range(170000, 174000, 5)]
            z, errors = zip(*pool.map(batch, tasks, chunksize=1))
            z = np.concatenate(z)
            assert z.shape == (16000, 226) and np.isfinite(z).all()
            print(tag, 'max perturbation mismatch %.9g' % max(errors))
            y = np.column_stack([m.predict_proba(a)[:, 1]
                                 for m, a in zip(models, track.inputs(z))])
            passes.append(compare(tag, y.reshape(4000, 2, 2, 3)))
    print('positive lower bound on both panels', all(passes))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=2)
    args = parser.parse_args()
    main(args.work, args.jobs)
