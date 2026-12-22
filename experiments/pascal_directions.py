"""Forecast the lag on one sonar path after a change on another."""
import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from statistics import median

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d

R = 96000
PILOT = {18, 20, 27}
US = 1e6/R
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


def select(pulses, end, counts):
    seq = list(tracks(pulses, counts))
    counts.update(clicks=len(seq), regular=sum(map(regular, seq)))
    for j, b in enumerate(seq):
        if not regular(b):
            continue
        z = b[-1]
        if z.i < 59*R or z.i+1.5*R+WAIT >= end:
            continue
        counts["anchor"] += 1
        future = seq[j+1:]
        link = next((h for h in future if abs(h[-1].lag-z.lag) <= 16
                    and h[-1].i-z.i <= 1.5*R), None)
        hit = link[-1] if link else None
        a = next((h for h in future if .05*R <= h[-1].i-z.i <= .30*R
                  and h[-1].i >= 60*R and regular(h) and separate(h, b)), None)
        if not a:
            counts["no cue"] += 1
        elif hit and hit.i <= a[-1].i+WAIT:
            counts["already"] += 1
        elif not hit:
            counts["missing"] += 1
        elif len(link) < 2 or link[-2] != z:
            counts["competing"] += 1
        elif hit.corr*z.corr <= 0:
            counts["polarity"] += 1
        else:
            counts["scored"] += 1
            yield a, b, hit


def inspect(x, y):
    n, pulses = detect(x, y)
    counts = Counter(peaks=n, verified=len(pulses))
    cases = list(select(pulses, len(x), counts))
    print(dict(counts), flush=True)
    return cases


def strict(a, b, hit):
    # Apply only after scoring the main rule. Same delay sign reduces
    # a direct vs surface ambiguity without establishing emitter identity.
    return (min(z.lag*b[-1].lag for z in a+b+(hit,)) > 0
            and min(np.sign(b[-1].corr)*z.corr for z in a+b+(hit,)) >= .85
            and min(abs(c.i-d.i) for c in a for d in b) <= .15*R)


def score(a, b, hit):
    change = np.diff([z.lag for z in b])
    step = (a[-1].lag-a[-2].lag)/4
    # Two local trends. The shared control uses B's previous increments
    # and those of A up to, but excluding, A's most recent pulse.
    trend = median(change)
    common = median([*change, *np.diff([z.lag for z in a[:-1]])])
    return US*np.array([hit.lag-b[-1].lag, 0, step, -step, change[-1]/4, trend, common])


def summary(cases, details=False):
    for i, (a, b, z) in enumerate(cases):
        if details:
            print("case", i, int(strict(a, b, z)), *(f"{v.i}:{v.lag:.7f}" for v in a+b+(z,)))
    if not cases:
        return
    m = np.stack([score(*case) for case in cases])
    loss = abs(m[:, :1]-m[:, 1:])
    better = loss[:, 0]-loss[:, 1]
    subset = np.array([strict(*c) for c in cases])
    print("loss", len(loss), *np.round(loss.mean(0), 5), "wins", sum(better > 0))
    if any(subset):
        print("strict", sum(subset), *np.round(loss[subset].mean(0), 5))
    return m, subset


def pool(results, mask_strict=False):
    labels = sorted(results)
    days = []
    rng = np.random.default_rng(285)
    for station, f in labels:
        m, mask = results[station, f]
        if mask_strict:
            m = m[mask]
        if not len(m):
            continue
        loss = abs(m[:, :1]-m[:, 1:])
        displaced = [abs(m[:, 0]-np.roll(m[:, 2], k)).mean() for k in range(1, len(m))]
        days.append((station, f, loss.mean(0), len(m),
                     rng.choice(displaced, size=999) if displaced else None))
    if not days:
        print("no eligible returns")
        return
    def report(group, name):
        if group:
            mean = np.mean([d[2] for d in group], axis=0)
            print(name, "dates", len(group), "scores", sum(d[3] for d in group),
                  "MAE", *np.round(mean, 6), "saving", round(mean[0]-mean[1], 6))
    report(days, "all" if not mask_strict else "strict")
    possible = [d for d in days if d[-1] is not None]
    if possible:
        actual = np.mean([d[2][1] for d in possible])
        shifted = np.mean([d[-1] for d in possible], 0)
        print("shift", len(possible), "dates", actual, shifted.mean(),
              (1+sum(shifted <= actual))/1000)
    if not mask_strict:
        for i in [0, 1]:
            for key in sorted({d[i] for d in days}):
                report([d for d in days if d[i] != key], f"omit {key}")


def planted(echo=False, drift=False):
    """Put shaped bipolar transients in independent noise. Seconds use channel 1."""
    rng = np.random.default_rng(171)
    fs = 192000
    raw = rng.normal(0, .002, (fs*90, 2))
    t = np.arange(-100, 100)/fs
    def plant(at, lag, shape):
        wave = np.sin(2*np.pi*shape*t)*np.exp(-(t/.00014)**2)
        for k, shift in enumerate((0, lag)):
            i = round(fs*at+shift*fs/R)
            raw[i-100:i+100, k] += .2*wave
    for at in np.arange(53, 89, .51):
        tilt = 8*np.sin(2*np.pi*at/6) if drift else 0
        plant(at, -340+tilt, 11500)
        if echo:
            plant(at+.08+.0004*np.sin(at), 360, 11500)
    if not echo:
        for at in np.arange(53.13, 89, .61):
            tilt = 8*np.sin(2*np.pi*at/6) if drift else 0
            plant(at, -155+tilt, 15000)
    return filtered(raw, fs)


def main(root, dev, details):
    for echo, drift in [(False, False), (True, False), (False, True)]:
        print("plant", echo, drift)
        cases = inspect(*planted(echo, drift))
        summary(cases)
    scores = {}
    manifest = Path(__file__).with_name("pascal-files.sha256")
    for line in manifest.read_text().splitlines():
        d, f, generation, size, digest = line.split()
        if (int(d) in PILOT) != dev:
            continue
        file = root/f
        with file.open("rb") as stream:
            if file.stat().st_size != int(size) or hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"Check {f}, generation {generation}")
        data, fs = sf.read(file)
        print("file", d, f, fs, len(data), flush=True)
        x, y = filtered(data, fs)
        del data
        cases = inspect(x, y)
        if cases:
            scores[d, f] = summary(cases, details)
        print("displaced", end=" ")
        inspect(x, np.roll(y, 9611))
        del x, y
    pool(scores)
    pool(scores, True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--dev", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root, args.dev, args.details)
