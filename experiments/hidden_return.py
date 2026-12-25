"""T-825. Full-rate receiver check on the Hawaii pace long gaps."""
import argparse
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hawaii_pace as hp


def best(x, t, i, j, center, span):
    ref = x[i, t-125:t+125].astype(float)
    ref -= ref.mean()
    y = x[j, t+center-span-125:t+center+span+125].astype(float)
    def sums(z):
        c = np.cumsum(np.r_[0., z])
        return c[250:]-c[:-250]
    power = sums(y*y)-sums(y)**2/250
    corr = np.correlate(y, ref)/np.sqrt(np.maximum(power*(ref@ref), 1e-40))
    k = int(corr.argmax())
    return center-span+k, corr[k]


def compatible(x, t, lag):
    for i, delay in [(0, lag[0]), (3, lag[1])]:
        if i == 3:
            d, strength = best(x, t, 0, 3, lag[2]*5, 250)
            if strength < .55:
                return False
            t += d
        for k, span in [(1, 425), (2, 825)]:
            d, strength = best(x, t, i, i+k, 0, span)
            if strength < .55 or abs(d-5*k*delay) > 25*k:
                return False
    return True


def peaks(path):
    x, rate = sf.read(path, dtype="float32")
    assert rate == 500000
    x = np.diff(x.T, axis=1, prepend=x[:1].T)
    power = np.abs(x[0].reshape(-1, 500))
    high = power.max(axis=1)
    floor = np.repeat(3*np.median(high.reshape(-1, 1000), axis=1), 1000)
    bins = np.flatnonzero(high[1000:] >= floor[:-1000])+1000
    return x, bins*500+power[bins].argmax(axis=1)


def minute(path, details):
    counts = Counter()
    rows = list(hp.pairs(hp.detect(path), counts))
    cases = []
    for a, b, target, pa, pb in rows:
        t = b[-1][0]
        gap = target[0]-t
        if gap <= 1.5*pb:
            continue
        counts["long"] += 1
        delays = [pb, .75*pb+.25*pa, pb-10000, pb+10000]
        if min(delays) < 8500 or max(delays)+5500 > gap:
            counts["guard"] += 1
            continue
        cases.append((t, t-a[-1][0], b[-1][1:], delays+[gap]))
    print("screen", path.name, dict(counts))
    if not cases:
        return
    x, stamps = peaks(path)
    candidates = 0
    for t, lead, lag, delays in cases:
        hits = []
        for delay, w in zip(delays, [12500]*4+[1000]):
            center = (t+delay)*5
            lo = stamps.searchsorted(center-w)
            hi = stamps.searchsorted(center+w, side="right")
            if w == 1000 and hi > lo:
                candidates += 1
            hits.append(next((int(s) for s in stamps[lo:hi] if compatible(x, s, lag)), -1))
        if details:
            print("test", path.name, t, lead, *lag, *delays, *hits)
        yield path.name, lead, abs(delays[0]-delays[1]) <= 5000, np.array(hits) >= 0
    print("return windows with a phone 1 candidate", path.name, candidates)


def score(label, rows):
    if not rows:
        print(label, 0)
        return
    h = np.array([r[3] for r in rows])
    b, a = h[:, 0], h[:, 1]
    print(label, len(rows), *h.sum(axis=0), "only", sum(b & ~a), sum(a & ~b),
          "overlap", sum(r[2] for r in rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    dates = defaultdict(list)
    for line in Path(__file__).with_name("hawaii-pace.sha256").read_text().splitlines():
        digest, name = line.split()
        path = args.root/name
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(name)
        rows = list(minute(path, args.rows))
        score(name, rows)
        dates[name[:13]].extend(rows)
    for date, rows in dates.items():
        score(date, rows)
        score("buffer", [r for r in rows if r[1] > 20000])
        for name in sorted({r[0] for r in rows}):
            score("omit "+name, [r for r in rows if r[0] != name])
