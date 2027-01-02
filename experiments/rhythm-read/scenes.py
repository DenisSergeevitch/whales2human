"""Synthetic test generator adapted from T-4936, commit 3965c3f. No recording inputs."""
import numpy as np
from scipy.signal import lfilter

N = 4096
K = np.arange(4)
U = np.arange(-18, 19)
PATTERNS = np.array([[32]*4, [50]*4, [42, 48, 52, 58], [58, 52, 48, 42],
                     [35, 45, 55, 65], [65, 55, 45, 35]])


# First W2+, W2-, P5+, P5-. All slots relative to the first pulse.
SLOTS = 16 * PATTERNS[[4, 5, 2, 3]].cumsum(axis=1)[:, :3]


def placements():
    rows = list(SLOTS)
    for left, right in (SLOTS[:2], SLOTS[2:]):
        for mask in range(1, 7):
            rows.append(np.where(mask & np.array([4, 2, 1]), right, left))
    for delta in (4, 16):
        rows.extend(SLOTS + np.array([delta, -delta, delta]))
    return np.column_stack([np.zeros(24, int), rows, np.full(24, 3200)])


BANK = placements()
assert len(np.unique(BANK, axis=0)) == 24 and (np.diff(BANK) > 0).all()


def test_scene(seed, m, i, calibration=False):
    """One common background, then up to 24 series with the same pulse parameters."""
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
    patterns = BANK[:1] if calibration else BANK
    out = np.tile(x, (len(patterns)+1, 1, 1))
    times = g.integers(620, 851)+patterns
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
                out[np.arange(1, len(patterns)+1)[:, None], k, ix] += pulse
    assert np.array_equal(out[0], x) and np.all(out[:,:,:512]==x[:,:512])
    return out.astype("f")
