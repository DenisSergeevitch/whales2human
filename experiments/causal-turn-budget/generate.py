"""Generate scene-level directional observations; no field data or outside code."""
import numpy as np

T = np.arange(-90, 121)
VARIANTS = ((0, 0), (15, -1), (15, 1), (30, -1), (30, 1), (60, -1), (60, 1))
PATHS = ('TF', 'TS', 'MF', 'MS')
METHODS = ('A', 'B', 'C')


def rng(split, regime, i, stream):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(
        [20270102, 4566, split, regime, i, stream])))


def triangle(t, onset, duration):
    return np.maximum(0., 1. - np.abs(2. * (t - onset) / duration - 1.))


def paths(truth, err, keep):
    measured = truth + err
    return np.stack((truth, np.where(keep, truth, np.nan),
                     measured, np.where(keep, measured, np.nan)), axis=1)


def scene(split, regime, i):
    u = rng(split, regime, i, 0).random(8)
    base = .012 * (2*u[0] - 1)*T + .45*np.sin(2*np.pi*T/96 + 2*np.pi*u[1])
    natural = (1 if u[2] < .5 else -1)*1.5*(u[3] < .15)
    base += natural * triangle(T, -25 + int(96*u[4]), 36)
    s = 2 + int(13*u[5])
    z = rng(split, regime, i, 1).standard_normal(len(T))
    e = rng(split, regime, i, 2).standard_normal(len(T))
    for k in range(1, len(T)):
        e[k] = .8*e[k-1] + .6*e[k]
    err = (.35*z + .15*e) if regime == 0 else (z + .5*e)
    keep = rng(split, regime, i, 3).random(len(T)) < (
        (.9 if regime == 0 else .7) - .25*(np.abs(z) > 1.5))
    if regime == 1:
        start = int(60*rng(split, regime, i, 4).random()) - 15
        keep &= (T < start) | (T >= start + 18)
    truth = np.stack([base if d == 0 else base + 2*sign*triangle(T, s, d)
                      for d, sign in (VARIANTS if split == 1 else VARIANTS[:1])])
    return s, (int(3*u[6]), int(30*u[7])), paths(truth, err, keep)


def contrast(x, window, ticks):
    def median(a, need):
        # np.nanmedian issues a warning on fully absent windows; they abstain below.
        import warnings
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore', 'All-NaN slice encountered', RuntimeWarning)
            med = np.nanmedian(a, axis=-1)
        return np.where(np.sum(np.isfinite(a), axis=-1) >= need, med, np.nan)
    pre = median(x[..., (-48 <= T) & (T < 0)], 24)
    indices = ticks[:, None] + np.arange(1-window, 1) - T[0]
    return median(x[..., indices], window // 2) - pre[..., None]


def grids(phases):
    a = np.arange(phases[0], 91, 3)
    return ((12, a), (60, a), (60, np.arange(phases[1], 91, 30)))


def scan(score, tick, cutoff, onset, duration, direction):
    """Classify first crossing only, in issue time; no target truth enters alarm."""
    mask = np.isfinite(score)
    crossed = np.where(mask & (np.abs(score) > cutoff))[0]
    if not len(crossed):
        return (-1, 0, 'miss' if np.any(mask) else 'abstain')
    j = crossed[0]
    a, sign = int(tick[j]), int(np.sign(score[j]))
    if not duration:
        label = 'false'
    elif a < onset:
        label = 'early'
    elif a > onset + duration:
        label = 'late'
    else:
        label = 'hit' if direction == sign else 'wrong'
    return a, sign, label


def controls():
    tick = grids((0, 0))[0][1]
    flat = np.zeros((1, 1, len(T)))
    assert scan(contrast(flat, 12, tick)[0, 0], tick, 0, 0, 0, 0)[2] == 'miss'
    for sign in (-1, 1):
        x = flat + 2*sign*triangle(T, 6, 30)
        for w, expect in ((12, 'hit'), (60, 'miss')):
            v = contrast(x, w, tick)
            assert scan(v[0, 0], tick, .8, 6, 30, sign)[2] == expect
            assert np.max(np.abs(v-contrast(x+25, w, tick))) < 1e-10
            # For each possible issue time, replace the entire future, not the past.
            for j, t in enumerate(tick):
                poisoned = x.copy()
                poisoned[..., T > t] = 123456.
                assert np.array_equal(v[..., :j+1], contrast(poisoned, w, tick[:j+1]))
    missing = flat + np.nan
    assert scan(contrast(missing, 12, tick)[0, 0], tick, 0, 0, 0, 0)[2] == 'abstain'
    p = paths(flat[0], np.zeros(len(T)), np.ones(len(T), bool))
    assert np.array_equal(p, np.repeat(p[:, :1], 4, axis=1))
    v = np.array([-.9, 1., 1.]); ts = np.array([3, 6, 9])
    for s, d, label in ((4, 5, 'early'), (2, 5, 'wrong'), (0, 2, 'late')):
        assert scan(v, ts, .8, s, d, 1)[2] == label
    assert np.all(rng(1, 0, 0, 0).random(8) != rng(0, 0, 0, 0).random(8))
    assert len({(sp, r, i) for sp,n in ((0,600),(1,900)) for r in (0,1)
                for i in range(n)}) == 3000
    return 'PASS: flat, planted +/- known answer, all missing, causal prefixes, shift invariance, paths, first crossing, split keys'


if __name__ == '__main__':
    print(controls())
