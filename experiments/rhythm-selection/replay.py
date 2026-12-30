"""Rebuild two fixed synthetic detectors and compare paired rhythm insertions."""
import os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import hashlib
from multiprocessing import Pool
import numpy as np
from scipy.signal import lfilter
from sklearn.ensemble import HistGradientBoostingClassifier

N = 4096
K = np.arange(4)
U = np.arange(-18, 19)
PATTERNS = np.array([[32]*4, [50]*4, [42, 48, 52, 58], [58, 52, 48, 42],
                     [35, 45, 55, 65], [65, 55, 45, 35]])
NAMES = ["32", "50", "P5+", "P5-", "W2+", "W2-"]


def train_pair(m, i):
    """Previous T training set, nine modes, absent then present."""
    g = np.random.default_rng([11291226, ord("T"), m, i])
    r = g.uniform
    sd = r(.85, 1.15)*(1.8 if m in (2, 8) else 1)
    noise = g.standard_normal((4, N), dtype=np.float32)
    a = r(.12, .45)
    noise = lfilter([np.sqrt(1-a*a)],[1., -a], noise, axis=1).astype("f")
    noise += r(.06, .27)*np.sin(r(.1, .45)*np.arange(N)+r(-3, 3,(4, 1)))
    x = noise*sd
    times = g.integers(620, 1451)+np.r_[0, np.cumsum(g.integers(506, 519, 4))]
    gain, freq, width = r(.78, 1.22, 4), r(2950, 3820), r(2.6, 4.4)
    lag = K*r(.65, 1.35)
    drift = r(-1, 1, 4)*4.5 if m in (7, 8) else np.zeros(4)
    slope = r(-1, 1)*.42 if m in (6, 8) else 0

    def pulse(y, time, level, shift, phase, pol=1):
        for k in K:
            off = round(shift[k])
            t = U+off-shift[k]
            y[k, time+off+U] += pol*level*gain[k]*np.exp(-.5*(t/width)**2)*np.cos(
                2*np.pi*freq*t/16000+phase+.012*t*t)

    if m in (2, 8):
        for _ in range(16):
            x[g.integers(4), g.integers(550, 4000)] += r(-13, 13)
    if m in (4, 8):
        dt = g.integers(-64, 65)
        for j, t in enumerate(times):
            pulse(x, t+dt+j*3, r(3.3, 5.3), -lag+drift*t/N, r(-1, 1))
    y = x.copy()
    amp = (r(1.7, 2.7) if i%2==0 else r(3.4, 5.0))*(.62 if m in (1, 8) else 1)
    loss = g.integers(5) if m in (5, 8) else -1
    echo = g.integers(62, 280)
    for j, t in enumerate(times):
        shift = lag+drift*t/N+slope*(j-2)*K
        phase, level = r(-.8, .8), amp*r(.85, 1.15)
        pulse(y, t, level, shift, phase)
        if m in (3, 8):
            pulse(y, t+echo, .78*level, -lag+drift*t/N, phase, -1)
    if loss >= 0:
        t = times[loss]
        y[:, t-30:t+31] = x[:, t-30:t+31] = 0
    return np.stack((x, y))


def test_scene(seed, m, i):
    """One common background, then six series with the same pulse parameters."""
    g = np.random.default_rng([seed, m, i])
    r = g.uniform
    sd = r(.85, 1.15)*(1.8 if m==2 else 1)
    a = r(.12, .45)
    noise = lfilter([np.sqrt(1-a*a)],[1., -a], g.standard_normal((4, N)), axis=1)
    noise += r(.06, .27)*np.sin(r(.1, .45)*np.arange(N)+r(-3, 3,(4, 1)))
    x = noise*sd
    if m==2:
        for _ in range(16):
            x[g.integers(4), g.integers(550, 4000)] += r(-13, 13)
    out = np.tile(x,(7, 1, 1))
    times = g.integers(620, 851)+np.column_stack([np.zeros(6, int), 16*PATTERNS.cumsum(1)])
    delay = K*r(.65, 1.35)
    echo = g.integers(62, 248) if m==3 else 0
    times -= max(0, int(times.max()+echo+24-4095))
    assert times.min()>=620 and times.max()+echo+23<N
    freq, width, gain = r(2950, 3820), r(2.6, 4.4), r(.78, 1.22, 4)
    scale = (r(1.7, 2.7) if i%2==0 else r(3.4, 5.0))*(.62 if m==1 else 1)
    for j in range(5):
        phase, amp = r(-.8, .8), scale*r(.85, 1.15)
        for k in K:
            for pol in ([1, -1] if echo else [1]):
                off = round(delay[k]*pol)
                z = U+off-delay[k]*pol
                pulse = pol*amp*gain[k]*np.exp(-.5*(z/width)**2)*np.cos(
                    2*np.pi*freq*z/16000+phase+.012*z*z)
                ix = times[:, j, None]+off+U+(echo if pol<0 else 0)
                out[np.arange(1, 7)[:, None], k, ix] += pulse
    assert np.array_equal(out[0], x) and np.all(out[:,:,:512]==x[:,:512])
    return out.astype("f"), g.random(2)


def comb(energy, clip):
    """Drop the weakest slot of a five-slot template spaced 31.5 to 32.5 ms."""
    v = energy.reshape(-1, 512, 8).sum(-1)
    v = np.minimum(clip, np.sqrt(v/v.mean(1, keepdims=True)))
    v = np.maximum.reduce([v[:, j:j+510] for j in range(3)])
    best = np.zeros(len(v), dtype=v.dtype if clip==2 else float)
    for pace in (63, 64, 65):
        seq = np.stack([v[:, 76+j*pace:181+j*pace] for j in range(5)])
        np.maximum(best,(seq.sum(0, dtype=float)-seq.min(0)).max(1), out=best)
    return best/4.


def features(x):
    """Spatial energy, two template scores and two noise controls."""
    beam = sum(x[:, k, k:k+4080] for k in K)/2
    en = (beam*beam).reshape(len(x), 255, 16).sum(2)
    space = np.partition(en, -4, axis=1)[:, -4:].mean(1)/en[:,:32].mean(1)
    pre = x[:,:,:512]
    power = np.mean(pre**2, axis=(1, 2))
    color = (pre[:,:,:-1]*pre[:,:, 1:]).mean((1, 2))/power
    rhythm = comb(np.einsum("bct,bct->bt", x, x), 2)
    steered = comb(np.pad(beam**2,((0, 0),(0, 16))), 3)
    return np.column_stack((space, rhythm, steered, power, color))


def training_batch(key):
    m, start = key
    return features(np.concatenate([train_pair(m, i) for i in range(start, start+25)]))


def test_batch(key):
    seed, m, start = key
    raw, lot = zip(*(test_scene(seed, m, i) for i in range(start, start+25)))
    return features(np.concatenate(raw)), np.concatenate(lot)


def count_pair(score):
    fwd, rev = (score[:, 5:7] >= .5).T
    return (int(sum(fwd & ~rev)), int(sum(~fwd & rev)),
            int(sum(fwd & rev)), int(sum(~fwd & ~rev)))


def paired_test(s, u):
    # Bits 0..3 mean S+, S-, U+, U-. Every background contributes exactly once.
    decisions = np.column_stack((s[:, 5:7], u[:, 5:7])) >= .5
    pattern = decisions @ np.array([1, 2, 4, 8])
    d = decisions @ np.array([1, -1, -1, 1])
    rng = np.random.default_rng(29122931)
    draws = np.zeros(5000, dtype=int)
    contrasts = np.array([((i >> 3) & 1) - ((i >> 2) & 1)
                          - ((i >> 1) & 1) + (i & 1) for i in range(16)])
    assert np.array_equal(d, contrasts[pattern])
    for m in range(4):
        for parity in (0, 1):
            part = pattern[m*1000+parity:(m+1)*1000:2]
            counts = np.bincount(part, minlength=16)
            assert counts.sum() == 500
            print("joint", m, parity, *counts)
            draws += rng.multinomial(500, counts/500, size=5000) @ contrasts
    q = np.quantile(draws/40, [.025, .05, .975], method="linear")
    print("extra reverse advantage pp", f"{d.mean()*100:.4f}",
          "bootstrap 2.5/5/97.5", *(f"{v:.4f}" for v in q))
    print("leave one mode out pp", *(f"{(d.sum()-a.sum())/30:.4f}" for a in d.reshape(4, 1000)))
    if np.ptp(draws) == 0:
        print("inconclusive")
    elif q[1] > 5:
        print("above five points")
    elif np.quantile(draws/40, .95) <= 5:
        print("at most five points")
    else:
        print("inconclusive")


def report(seed, x, lots, models):
    assert x.shape == (28000, 5) and np.isfinite(x).all()
    print("seed", seed)
    scores = []
    for name, cols, clf in models:
        p = clf.predict_proba(x[:, cols])[:, 1].reshape(4000, 7)
        scores.append(p)
        print(name, "W2 forward only, reverse only, both, neither", *count_pair(p))
        for j, form in enumerate(NAMES, 1):
            pair = p[:, [0, j]].ravel()
            err = (pair >= .5) != (np.arange(8000) % 2)
            sel = np.lexsort((lots, -abs(pair-.5)))[:6400]
            print(name, form, "FP FN errors/8000 errors/6400",
                  err[::2].sum(), err[1::2].sum(), err.sum(), err[sel].sum())
    if seed == 72061229:
        assert count_pair(scores[0]) == (102, 118, 3150, 630)
        assert count_pair(scores[1]) == (105, 453, 2412, 1030)
    paired_test(*scores)


def run():
    with Pool(4) as workers:
        train = np.concatenate(workers.map(training_batch,
            [(m, j) for m in range(9) for j in range(0, 1500, 25)]))
        assert train.shape == (27000, 5) and np.isfinite(train).all()
        digest = hashlib.sha256(train.astype("<f8").tobytes()).hexdigest()
        print("training features", digest, flush=True)
        assert digest == "2c76618ba94d8670a3f5055d10d703ff8b7ee4ec077345bf19093d2f68fb9a3d"
        models = []
        for model, cols in [("S", [0, 3, 4]), ("U", [0, 1, 2, 3, 4])]:
            clf = HistGradientBoostingClassifier(learning_rate=.08, max_iter=75,
                max_leaf_nodes=9, min_samples_leaf=65, l2_regularization=1.,
                early_stopping=False, random_state=20261229)
            clf.fit(train[:, cols], np.arange(len(train)) % 2)
            models.append((model, cols, clf))
        for seed in (72061229, 91341702):
            x, lots = zip(*workers.map(test_batch,
                [(seed, m, j) for m in range(4) for j in range(0, 1000, 25)]))
            report(seed, np.concatenate(x), np.concatenate(lots), models)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    run()
