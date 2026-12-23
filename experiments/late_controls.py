"""Use the local artificial stereo view in #410 to test the moving echo guard."""
from collections import Counter
import numpy as np
from .drift_stereo import R, detect, filtered, Pulse
from .late_clicks import trials


def artificial(other, drifting, irregular):
    fs = 288000
    rng = np.random.default_rng(4110)
    raw = rng.normal(0, .002, (fs*24, 2))
    t = np.arange(-180, 180)/fs
    def add(at, lag, shape):
        wave = np.sin(2*np.pi*shape*t)*np.exp(-(t/.00014)**2)
        for k, shift in enumerate((0, lag)):
            i = round(fs*at+shift*fs/R)
            raw[i-180:i+180, k] += .2*wave
    jitter = np.random.default_rng(4113).uniform(-.043, .043, (31, 2))
    for j in range(31):
        u = 1+.66*j+.04*np.sin(1.3*j)
        if irregular:
            u += jitter[j, 0]
        add(u, -310, 11500)
        if other:
            v = 1.17+.615*j+.021*np.sin(1.81*j)
            if irregular:
                v += jitter[j, 1]
            add(v, -147, 15000)
        else:
            delay = .08+.0004*np.sin(u) if not drifting else .08+.009*j
            add(u+delay, 330, 11500)
    x, y = filtered(raw, fs)
    _, pulses = detect(x, y)
    return [Pulse(p.i+60*R, p.lag, p.corr, p.witness) for p in pulses]


if __name__ == '__main__':
    for other, drift, extra in ((True, False, False), (False, False, False),
                                (False, True, False), (True, False, True)):
        pulses = artificial(other, drift, extra)
        for strict in (0, 1):
            c = Counter()
            rows = list(trials(84*R, pulses, strict, c))
            warned = sum(r.forecast()[0] for r in rows if r.state == 'scored')
            print("two", other, "drift", drift, "jitter", extra, strict, dict(c), "warn", warned)
