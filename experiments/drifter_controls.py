"""Known two-train and one-train control with two artificial stereo views."""
from collections import Counter
import numpy as np
from .drift_stereo import R, detect, filtered, tracks, regular
from .paired_drifters import trials, report


def artificial(second, other, drifting, irregular):
    fs = 288000
    rng = np.random.default_rng(4110+int(second))
    raw = rng.normal(0, .002, (fs*24, 2))
    t = np.arange(-180, 180)/fs
    def add(at, lag, shape):
        wave = np.sin(2*np.pi*shape*t)*np.exp(-(t/.00014)**2)
        for k, shift in enumerate((0, lag)):
            i = round(fs*at+shift*fs/R)
            raw[i-180:i+180, k] += .2*wave
    # Regular but individually distinctive spacings. Shift the views independently.
    jitter = np.random.default_rng(4113).uniform(-.043, .043, (31, 2))
    for j in range(31):
        u = 1+.66*j+.04*np.sin(1.3*j)
        if irregular:
            u += jitter[j, 0]
        add(u+(.41 if second else 0), -270 if second else -310, 11500)
        if other:
            v = 1.17+.615*j+.021*np.sin(1.81*j)
            if irregular:
                v += jitter[j, 1]
            add(v+(.33 if second else 0), -95 if second else -147, 15000)
        else:
            delay = .08+.0004*np.sin(u) if not drifting else .08+.009*j
            add(u+(.41 if second else 0)+delay, 330, 11500)
    x, y = filtered(raw, fs)
    _, pulses = detect(x, y)
    seq = list(tracks(pulses, Counter()))
    return len(x), seq, [h for h in seq if regular(h)]


if __name__ == "__main__":
    # Add a less repetitive positive control after seeing non-unique
    # matches for the two repeating patterns. Keep the original result.
    for other, drift, extra in ((True, False, False), (False, False, False),
                                (False, True, False), (True, False, True)):
        names = ['local.160925000000.flac', 'other.160925000000.flac']
        data = {n: artificial(i, other, drift, extra) for i, n in enumerate(names)}
        counts = Counter()
        print("two sources", other, "fast echo drift", drift, "added jitter", extra)
        rows = list(trials(names[0], data, [(names[1], 0, 24*R)], counts))
        print("control", dict(counts))
        report(rows, True)
