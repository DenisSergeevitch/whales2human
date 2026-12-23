"""T02 #382. Paired pulse-spacing screen for the 2011 Bleik recording."""
import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
import soundfile as sf

RATE = 44100
FPS = 2100  # 21 samples per RMS frame
PIN = "f05fe09a0aaa4d04685f986d94d3483f4cf9e1aa6ed902e1d59ae6ff5fa7f8c4"
IPI = np.array([5., 6.6, 9.75])


def verify(path):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != PIN:
        raise ValueError("Check Whalesafari v2 WAV")


def block(path, start, length):
    x, rate = sf.read(path, start=start*RATE, frames=length*RATE)
    assert rate == RATE and x.shape == (length*RATE, 2)
    return x


@dataclass(frozen=True)
class Pulse:
    i: int
    level: float
    lag: float
    corr: float
    band: int
    clip: bool
    half: float


def peaks(x):
    sos = signal.butter(4, [1000, 12000], fs=RATE, btype="bandpass", output="sos")
    rms = np.sqrt(np.mean(signal.sosfilt(sos, x).reshape(-1, 21)**2, axis=1))
    loc = np.flatnonzero(rms == ndimage.maximum_filter1d(rms, 169))
    pulses = []
    for i in loc[(loc >= FPS) & (loc < len(rms)-126)]:
        bg = np.median(rms[i-FPS:i])
        if bg <= 0 or rms[i] < 5*bg:
            continue
        w = x[21*i-100:21*i+2000]
        ac = signal.correlate(w, w, method="fft")[2099:]
        if ac[0] <= 0:
            continue
        ac /= ac[0]
        j = np.argmax(ac[177:496])+177
        lag = j*1000/RATE
        band = np.argmin(abs(IPI-lag))
        if abs(IPI[band]-lag) > .65:
            band = -1
        half = ac[j//2-8:j//2+9].max()
        pulses.append(Pulse(int(i), rms[i]/bg, lag, ac[j], int(band),
                            np.max(abs(w)) >= .999, half))
    return pulses


def match(left, right, seconds=0):
    idx = np.array([p.i for p in right])+seconds*FPS
    for p in left:
        k = idx.searchsorted(p.i-15)
        if k == len(idx) or idx[k] > p.i+15:
            continue
        q = right[k]
        if p.clip or q.clip:
            reason = "clip"
        elif min(p.corr, q.corr) <= .12:
            reason = "weak"
        elif min(p.band, q.band) < 0:
            reason = "outside"
        elif p.band != q.band:
            reason = "different"
        elif abs(p.lag-q.lag) > .35:
            reason = "disagree"
        else:
            reason = "pass"
        yield p, q, reason


def detect(x, start, details=False):
    left, right = map(peaks, x.T)
    pairs = list(match(left, right))
    print("seconds, channel peaks, paired", start, len(left), len(right), len(pairs),
          dict(Counter(why for p, q, why in pairs)))
    found = []
    for p, q, why in pairs:
        t = max(p.i, q.i)+126  # observable 60 ms from the later peak frame
        if details:
            print("pair", round(start+t/FPS, 6), p.i, q.i, why, p.band, q.band,
                  *np.round([p.level, q.level, p.lag, q.lag, p.corr, q.corr,
                             p.half, q.half], 4))
        if why == "pass":
            suspect = max(p.half/p.corr, q.half/q.corr) > .75
            found.append((t, p.band, np.sqrt(p.level*q.level), suspect))
    counts = np.bincount([v[1] for v in found], minlength=3)
    shifted = np.array([np.bincount([p.band for p, q, why in match(left, right, s)
                                     if why == "pass"], minlength=3)
                        for s in range(-10, 11) if s])
    print("counts, shift total, max, half-lag rivals", counts, shifted.sum(0), shifted.max(0),
          sum(v[-1] for v in found))
    return found, pairs, counts > shifted.max(0)


def other(t, b, events, delay=0, slide=0, span=1):
    return any(t-delay-2310 < (s+slide) % span <= t-delay-210
               for s, band, *_ in events if band != b)


def investigate(x, start, details, pilot):
    events, pairs, supported = detect(x, start, details)
    span = len(x)//21
    broad = [(max(p.i, q.i)+126, p.band, min(p.level, q.level), why)
             for p, q, why in pairs if p.band >= 0 and p.band == q.band]
    # Superset of possible decision prefixes with any subsequence of these marks.
    possible = []
    for t, b, *_ in broad:
        for u, j, *_ in broad:
            due = 2*t-u
            issue = due-FPS//2
            if (j == b and 2*FPS <= t-u <= 4*FPS and t >= 10*FPS+FPS+126
                    and due+1575 < span):
                possible.append(other(issue, b, broad, span=span))
    print("relaxed same-band marks, possible prefixes, possibly flagged",
          np.bincount([v[1] for v in broad], minlength=3), len(possible), sum(possible))
    rows, flow = [], Counter()
    for i, (t, b, level, half) in enumerate(events):
        prev = [s for s, j, *_ in events[:i] if j == b]
        if not prev or not 2*FPS <= t-prev[-1] <= 4*FPS:
            flow["no pace"] += 1
            continue
        period = t-prev[-1]
        due = t+period
        issue, end = due-FPS//2, due+1575
        if t < 11*FPS+126 or end >= span:
            flow["coverage"] += 1
            continue
        if any(t < s <= issue and b == j for s, j, *_ in events):
            flow["early"] += 1
            continue
        y = int(not any(issue < s <= end and j == b for s, j, *_ in events))
        rival = [((s-due)/FPS, why) for s, j, sn, why in broad
                 if y and j == b and sn >= 10 and abs(s-due) <= 315 and why != "pass"]
        recent = [j for s, j, *_ in events if issue-10*FPS < s <= issue]
        nb = recent.count(b)
        x0 = np.array([period/(.5*FPS), nb/2, (len(recent)-nb)/2, np.log(level)])
        earlier = pilot if pilot is not None else [v for v in rows if v[0] <= issue]
        near = sorted(earlier, key=lambda v: np.sum((v[1]-x0)**2))[:10]
        prob = (1+sum(v[2] for v in near))/(2+len(near))
        cue = other(issue, b, events, span=span)
        moved = other(issue, b, events, delay=2625, span=span)
        print("decision", start, b, t, issue, end, y, int(cue), round(prob, 6), rival)
        rows.append((end, x0, y, prob, cue, moved, issue, b))
    print("excluded", dict(flow), "scored", len(rows), "supported bands", supported)
    if rows:
        _, _, y, p, a, moved, issues, bands = map(np.array, zip(*rows))
        def loss(v):
            return ((np.clip(v, 0, 1)-y)**2).mean()
        scores = [loss(v) for v in (p, p+.15*a, 0., p+.15, p+.15*moved, p-.15*a)]
        shifts = [loss(p+.15*np.array([other(t, b, events, slide=h, span=span)
                                       for t, b in zip(issues, bands)]))
                  for h in range(0, span, FPS)]
        print("empty/cued, empty/other", y[a].sum(), a.sum(), y[~a].sum(), (~a).sum(),
              "scores", np.round(scores, 6), "tail", np.mean(np.array(shifts) <= scores[1]))
    return rows


def planted(x, start):
    times = np.arange(2, len(x)//RATE)
    shape = np.arange(-44, 45)/RATE
    pulse = np.cos(2*np.pi*3000*shape)*np.exp(-.5*(shape/.00016)**2)
    for count in (1, 2, 3):
        data = x.copy()
        for i, t in enumerate(times):
            spacing = round(IPI[i % 3]*RATE/1000)
            for k in range(count):
                for ch in range(2):
                    center = t*RATE+spacing*k+20*ch
                    data[center-44:center+45, ch] += .3*(.5**ch)*(.6**k)*pulse
        events, _, _ = detect(np.clip(data, -1, 1), start)
        table = np.zeros((3, 3), int)
        for i, t in enumerate(times):
            for s, band, *_ in events:
                if abs(t*FPS+126-s) <= .015*FPS:
                    table[i % 3, band] += 1
        print("pulse count, planted per band, classified rows", count,
              np.bincount(np.arange(len(times)) % 3), table.tolist())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("wav", type=Path)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--later", action="store_true")
    args = ap.parse_args()
    verify(args.wav)
    x = block(args.wav, 4320, 180)
    pilot = investigate(x, 4320, args.details, None)
    planted(x, 4320)
    if args.later:
        x = block(args.wav, 4500, 300)
        investigate(x, 4500, args.details, pilot)
        planted(x, 4500)
