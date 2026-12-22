"""Original detector and regularity functions from #285 at 059e1dfc.

Included here so paired-drifters can be replayed independently of
the review order. Keep the 96 kHz sample clock throughout.
"""
from dataclasses import dataclass

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d

R = 96000
WAIT = 1920  # 20 ms


@dataclass(frozen=True)
class Pulse:
    i: int
    lag: float
    corr: float
    witness: float


def energy(x):
    power = uniform_filter1d(x*x, 19)
    size = R//4
    n = len(x)//size
    base = np.median(power[:n*size].reshape(n, size), axis=1)
    return power, np.maximum(np.r_[np.inf, base], 1e-14)


def detect(x, y):
    """Lag by signed waveform similarity. Check the two halves separately."""
    p, bp = energy(x)
    q, bq = energy(y)
    peaks = np.flatnonzero(p == maximum_filter1d(p, 385))
    peaks = peaks[(peaks > R//4+800) & (peaks < len(p)-800)]
    peaks = peaks[p[peaks] >= 18*bp[peaks//(R//4)]]
    result = []
    for i in peaks:
        ref, search = x[i-48:i+48], y[i-720:i+720]
        dots = np.correlate(search, ref)
        total = np.cumsum(np.r_[0, search**2])
        norm = np.sqrt(np.maximum((ref@ref)*(total[96:]-total[:-96]), 1e-30))
        corr = dots/norm
        j = int(np.argmax(abs(corr)))
        lag = j-672
        if abs(lag) > 662 or abs(corr[j]) < .78:
            continue
        if q[i+lag-19:i+lag+20].max() < 10*bq[(i+lag)//(R//4)]:
            continue
        if max(abs(corr[:max(j-19, 0)]).max(initial=0),
               abs(corr[j+20:]).max(initial=0)) > abs(corr[j])-.05:
            continue
        # A peak at the same lag in both halves is harder to obtain by chance.
        w = search[j:j+96]
        witness = min(np.sign(corr[j])*(a@b)/max(np.linalg.norm(a)*np.linalg.norm(b), 1e-18)
                      for a, b in zip(np.split(ref, 2), np.split(w, 2)))
        if witness < .55:
            continue
        a, b, c = abs(corr[j-1:j+2])
        frac = .5*(a-c)/(a-2*b+c) if a+c < 2*b else 0
        result.append(Pulse(int(i), float(lag+frac), float(corr[j]), float(witness)))
    return len(peaks), result


def filtered(raw, rate):
    if rate not in (192000, 288000):
        raise ValueError(f"Unexpected rate {rate}")
    data = signal.resample_poly(raw, 1, rate//R, axis=0)
    filt = signal.butter(4, [3500, 24000], fs=R, btype="bandpass", output="sos")
    return signal.sosfilt(filt, data, axis=0).T.copy()


def tracks(pulses, counts):
    """Keep distinct clicks. Never continue competing histories."""
    histories = []
    for c in pulses:
        histories = [h for h in histories if c.i-h[-1].i <= 1.5*R]
        if any(c.i-h[-1].i < WAIT and abs(c.lag-h[-1].lag) <= 16
               for h in histories):
            counts["subpulse"] += 1
            continue
        recent = [h for h in histories if abs(c.lag-h[-1].lag) <= 16]
        if len(recent) == 1:
            h, = recent
            h.append(c)
        else:
            if recent:
                counts["ambiguous"] += 1
                histories = [h for h in histories if h not in recent]
            h = [c]
            histories.append(h)
        # Expose an immutable snapshot. The same list can grow later.
        yield tuple(h[-4:])


def regular(h):
    if len(h) != 4:
        return False
    gaps = [b.i-a.i for a, b in zip(h, h[1:])]
    return (.30*R <= min(gaps) <= max(gaps) <= 1.30*R
            and max(gaps) <= 1.5*min(gaps)
            and all(c.corr*h[0].corr > 0 for c in h))


def separate(a, b):
    # Compare every pairing of prior marks. Reject direct reuse, then
    # a possible replica of three or more clicks at a common time shift.
    if min(abs(c.lag-d.lag) for c in a for d in b) < 60:
        return False
    delta = sorted(c.i-d.i for c in a for d in b)
    if min(abs(x) for x in delta) < WAIT:
        return False
    return all(y-x > .012*R for x, y in zip(delta, delta[2:]))
