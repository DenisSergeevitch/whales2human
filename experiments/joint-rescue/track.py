"""T-4992 P3.3. Can four strong peaks serve as templates for weaker repeats?"""
import argparse
from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # Pinned thread counts before NumPy import.
import numpy as np
from scipy.fft import rfft, ifft
from scipy.ndimage import maximum_filter1d
from scipy.stats import beta, binom
from sklearn.base import clone
from beam import band, detector, local
from checks import REFERENCE
from instrument import synth
from model import specialist


P = 118
NEAR = np.arange(-P-6, P+7)
GRID = (np.arange(-87, 88)[None, :, None] +
        np.arange(-7, 8)[:, None, None] * np.arange(4)[None, None, :] + P).reshape(-1, 4)
NAMES = ['M', 'Track', 'Local']
CUT = np.array([0.9054079778996575, 0.9075137961301347, 0.9203194417531696])
assert GRID.shape == (2625, 4) and GRID.min() >= 0 and GRID.max() <= 2*P


def correlations(x, tau):
    """Four time-ordered peaks, each supplying its own four-channel template."""
    z = ifft(rfft(x, axis=2) * band, n=4096, axis=2)
    power = np.linalg.norm(z, axis=1)
    scale = np.sqrt(np.median((power**2).reshape(len(x), 64, 64).mean(axis=-1), axis=1))
    z /= np.maximum(scale[:, None, None], 1e-8)
    peaks = power * (power == maximum_filter1d(power, 355, axis=1))
    k = np.sort(np.argsort(-peaks, axis=1)[:, :4], axis=1)
    ii = (k[:, :, None] + NEAR).clip(0, 4095)
    w = z[np.arange(len(x))[:, None, None], :, ii]
    anchor = w[:, :, P:P+13]
    nu = np.angle(np.sum(anchor[:, :, 1:] * anchor[:, :, :-1].conj(),
                         axis=(2, 3))).clip(.95, 1.8)
    freq = np.median(nu, axis=1)
    rot = np.exp(2j * freq[:, None] * tau).astype('complex64')

    def corr(t):
        t = t / np.maximum(np.linalg.norm(t, axis=(2, 3))[:, :, None, None], 1e-6)
        c = sum(np.einsum('bjc,bjtc->bjt', t[:, :, i, :], w[:, :, i:i+2*P+1])
                for i in range(13))
        c[:, :, P-11:P+12] = 0
        return c

    return corr(anchor.conj() * rot[:, None, None, :]), corr(anchor.conj())


def extra(x, tau):
    c, d = correlations(x, tau)
    track, separate = [], []
    for a in (c.real, abs(c), abs(c) - .65*abs(d), abs(d)):
        s = np.sort(a.max(2), axis=1)
        separate.extend([s[:, j] for j in range(4)])
        separate.append(a.max(2).mean(1))
        t = a[:, np.arange(4), GRID]
        b = t.sum(2)
        track.extend([b.max(1), (b-t.max(2)).max(1), (b-t.min(2)).max(1)])
    return np.column_stack(track + separate)


def batch(job):
    tag, start, angle, training = job
    x, tau, _ = zip(*(synth(tag, 8, i, angle) for i in range(start, start+10)))
    x, tau = np.concatenate(x), np.repeat(tau, 2, axis=0)
    z = extra(x, tau)
    if training:
        return z  # The 194 existing training features are supplied by run.py.
    return np.column_stack((detector(x, tau)[0], local(x, tau), z))


def build(pool, jobs):
    arr = np.concatenate(pool.map(batch, jobs, chunksize=1))
    assert len(arr) == 20*len(jobs) and np.isfinite(arr).all()
    return arr


def inputs(z):
    assert z.shape[1] == 226
    return z[:, :194], z[:, :206], np.column_stack((z[:, :194], z[:, 206:]))


def fit(pool, work):
    for name in ['fit_local.npy', 'strict_N.npy', 'strict_V.npy']:
        if sha256((work / name).read_bytes()).hexdigest() != REFERENCE[name]:
            raise ValueError(f'{name} differs from Linux reference')
    m = specialist(work)
    base = np.load(work / 'fit_local.npy', allow_pickle=False)[:, 12:]
    jobs = [(tag, i, None, True) for tag in 'NV'
            for i in [*range(0, 1250, 10), *range(5000, 8000, 10)]]
    z = np.column_stack((base, build(pool, jobs)))
    assert z.shape == (17000, 226)
    _, t, a = inputs(z)
    y = np.arange(len(z)) % 2
    return m, clone(m).fit(t, y), clone(m).fit(a, y)


def scores(pool, models, tag, start, n, angle=None):
    jobs = [(tag, i, angle, False) for i in range(start, start+n, 10)]
    z = build(pool, jobs)
    s = np.column_stack([m.predict_proba(a)[:, 1] for m, a in zip(models, inputs(z))])
    assert s.shape == (2*n, 3) and np.isfinite(s).all()
    return s


def counts(y):
    f, h, g, k = map(int, y.reshape(-1, 4).sum(axis=0))
    assert f+g == y[::2].sum() and h == y[1::4].sum() and k == y[3::4].sum()
    return f+g, f, h, k


def calibrate(pool, models, work):
    boundaries = []
    for tag in 'NV':
        y = scores(pool, models, tag, 30000, 4000)
        ref = np.load(work / f'strict_{tag}.npy', allow_pickle=False)
        np.testing.assert_allclose(y[:, 0], ref[:, 2], rtol=0, atol=1e-10)
        boundaries.append(np.sort(y[::2], axis=0)[-21])
        for name, flag in zip(NAMES, (y > CUT).T):
            print(tag, 'calibration', name, *counts(flag))
            assert counts(flag)[0] <= 20
    limits = np.max(boundaries, axis=0)
    print('strict boundaries', *limits, flush=True)
    np.testing.assert_allclose(limits, CUT, rtol=0, atol=1e-10)


def compare(y):
    m, t = (y[1::4] > CUT)[:, :2].T
    n = len(t)
    g, l = int((t & ~m).sum()), int((m & ~t).sum())
    assert g-l == t.sum()-m.sum() and n == 6000
    q = .05/4
    lo = beta.ppf(q, g, n-g+1) if g else 0
    hi = beta.isf(q, l+1, n-l) if l < n else 1
    assert (not g or abs(binom.sf(g-1, n, lo)-q) < 1e-10)
    assert (l == n or abs(binom.cdf(l, n, hi)-q) < 1e-10)
    print('weak gains losses gain_pp lower_pp', g, l, '%.5f %.5f' % (100*(g-l)/n, 100*(lo-hi)))
    return lo-hi


def frontier(y, budget):
    # With strict >, stop at the (budget+1)-th highest negative, including its ties below.
    bg, weak = y[::2, 0], y[1::4, 0]
    cut = np.sort(bg)[-budget-1] if budget < len(bg) else -np.inf
    h, f = int((weak > cut).sum()), int((bg > cut).sum())
    # Independently enumerate affordable boundaries, with tied scores kept together.
    v = np.unique(np.r_[-np.inf, bg, weak])
    alarms = len(bg) - np.searchsorted(np.sort(bg), v, side='right')
    hits = len(weak) - np.searchsorted(np.sort(weak), v, side='right')
    assert h == hits[alarms <= budget].max() and f <= budget
    print('M retrospective FP weak_hits', f, h)


def panel(label, y):
    print(label, 'pairs', len(y)//2, 'FP weak_FP weak_hits strong_hits')
    for name, flag in zip(NAMES, (y > CUT).T):
        c = counts(flag)
        print(name, *c)
        if name == 'Track':
            fp, wf, wh, _ = c
    ok = 200*fp <= len(y) and 400*wf <= len(y)
    print('Track alarm caps met', ok)
    return fp, wh, ok


def main(work, jobs):
    with Pool(jobs) as pool:
        models = fit(pool, work)
        calibrate(pool, models, work)
        status = []
        for tag in 'NV':
            y = scores(pool, models, tag, 150000, 12000)
            fp, h, ok = panel(tag, y)
            lo = compare(y)
            status.append(bool(ok and lo > .02))
            print('original absolute target', fp <= 120 and h >= 3000)
            frontier(y, fp)
            panel(tag + ' matched original', y[:4000])
            for angle in [90, 45]:
                panel(tag + ' matched ' + str(angle), scores(pool, models, tag, 150000, 2000, angle))
    print('primary success', all(status))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=2)
    args = parser.parse_args()
    main(args.work, args.jobs)
