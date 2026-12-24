"""Forecast the next return from the arrival phase of a separate train."""
from collections import Counter
from dataclasses import dataclass
import hashlib
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy import signal
import soundfile as sf

from .drift_stereo import R, WAIT, detect, filtered, regular, separate, tracks


def stereo(raw, fs):
    if fs != 256000:
        return filtered(raw, fs)
    data = signal.resample_poly(raw, 3, 8, axis=0)
    filt = signal.butter(4, [3500, 24000], fs=R, btype="bandpass", output="sos")
    return signal.sosfilt(filt, data, axis=0).T.copy()


def day(n):
    if n.startswith('SM3'):
        return int(n[10:18])
    return int(n[13:15] if n.startswith('DASBR') else n[15:17])


def catalog(later):
    filename = 'late-cces.sha256' if later == 2 else 'late-arrivals.sha256'
    for line in Path(__file__).with_name(filename).read_text().splitlines():
        d, n, _, size, sha = line.split()
        if later == 2 or (day(n) in (4, 5, 9, 23)) != later:
            yield int(d), n, int(size), sha


def candidates(folder, name, size, sha, cache):
    path = folder/name
    with path.open('rb') as f:
        assert path.stat().st_size == size and hashlib.file_digest(f, 'sha256').hexdigest() == sha
    raw, fs = sf.read(path)
    assert raw.ndim == 2 and raw.shape[1] == 2
    x, y = stereo(raw, fs)
    del raw
    n, pulses = detect(x, y)
    if name.startswith('SM3'):
        assert fs == 256000
        pulses = [p for p in pulses if abs(p.lag) <= 9.1*R/1450]
    print("audio", name, fs, len(x)/R, n, len(pulses), flush=True)
    with (cache/(name+'.txt')).open('w') as stream:
        print(len(x), file=stream)
        for p in pulses:
            print(p.i, p.lag, p.corr, p.witness, file=stream)
    return len(x), pulses


def moving_copy(a, b):
    # For every triple require all three pairwise spacings compatible
    # with a single stretch of A. A free translation cancels in the gaps.
    for x in combinations(a, 3):
        for y in combinations(b, 3):
            lower, upper = .98, 1.02
            for i, j in ((0, 1), (1, 2), (0, 2)):
                dt, du = x[j].i-x[i].i, y[j].i-y[i].i
                lower = max(lower, (du-288)/dt)
                upper = min(upper, (du+288)/dt)
            if lower <= upper:
                return True
    return False


@dataclass
class Case:
    a: tuple
    b: tuple
    hit: object
    state: str

    def forecast(self):
        gaps = np.diff([p.i for p in self.b])
        h = int(np.median(gaps))
        age = self.b[-1].i+round(.8*h)-self.a[-1].i
        warn = int(4*age < h)
        own = (h+gaps[-1])/2
        shared = own+(self.a[2].i-2*self.a[1].i+self.a[0].i)/8
        values = np.array([h, gaps[-1], own, shared, shared+WAIT*warn, shared-WAIT*warn,
                           shared+WAIT, shared+WAIT*int(4*age >= 3*h)])
        if self.state == 'scored':
            return warn, np.abs(values+self.b[-1].i-self.hit.i)*1000/R
        return warn, None


def trials(length, pulses, strict, counts):
    seq = list(tracks(pulses, counts))
    histories = [p for p in seq if regular(p)]
    counts['regular'] = len(histories)
    for i, b in enumerate(seq):
        if not regular(b):
            continue
        z = b[-1]
        if z.i < R*60 or z.i+145920 > length:
            counts['edge'] += 1
            continue
        period = int(np.median(np.diff([p.i for p in b])))
        cut = z.i+round(.8*period)
        link = next((h for h in seq[i+1:] if h[-1].i-z.i <= 144000 and
                     abs(h[-1].lag-z.lag) <= 16), None)
        hit = link[-1] if link else None
        if hit and hit.i <= cut:
            counts['returned'] += 1
            continue
        pool = [a for a in histories if cut-period < a[-1].i <= cut and separate(a, b)]
        if not pool:
            counts['no A'] += 1
            continue
        a = next((h for h in reversed(pool) if not strict or not moving_copy(h, b)), None)
        if not a:
            counts['moving'] += 1
            continue
        if a != pool[-1]:
            counts['changed A'] += 1
        if not hit:
            state = 'missing'
        elif hit.i <= cut+WAIT:
            state = 'underway'
        elif len(link) < 2 or link[-2] != z:
            state = 'competing'
        elif hit.corr*z.corr <= 0:
            state = 'polarity'
        else:
            state = 'scored'
        counts[state] += 1
        yield Case(a, b, hit, state)


def report(rows, strict):
    rng = np.random.default_rng(415)
    dates = sorted({d for d, *_ in rows})
    loss, rotated, bounds = [], [], []
    for d in dates:
        group = [r for r in rows if r[0] == d]
        ok = [r for r in group if r[-1] is not None]
        out = [r for r in group if r[-1] is None]
        total = sum(r[-1][3]-r[-1][4] for r in ok)
        span = np.array([-20, 20])*sum(r[-2] for r in out)
        bounds.append((total+span)/len(group))
        if not ok:
            print('empty', strict, d, len(out), bounds[-1])
            continue
        m = np.stack([r[-1] for r in ok]).mean(0)
        loss.append((d, m))
        shifts = np.zeros(999)
        for n in sorted({r[2] for r in ok}):
            f = [r for r in ok if r[2] == n]
            w = np.array([r[-2] for r in f])
            s = np.array([r[-1][3]-r[-1][6] for r in f])
            for i, k in enumerate(rng.integers(len(f), size=999)):
                shifts[i] += np.roll(w, k)@s
        rotated.append(shifts/len(ok))
        print("date", strict, d, len(ok), sum(r[-2] for r in ok), len(out),
              sum(r[-2] for r in out), *m.round(5), "bounds", *bounds[-1].round(5))
    if not loss:
        return
    m = np.mean([q for _, q in loss], axis=0)
    tail = (1+sum(np.mean(rotated, axis=0) >= m[3]-m[4]-1e-10))/1000
    print("average", strict, len(loss), *m.round(6), "tail", tail,
          "including missing", *np.mean(bounds, axis=0).round(6))
    for ix in [0, 1]:
        for key in sorted({r[ix] for r in rows}):
            gains = []
            for d in dates:
                v = [r[-1][3]-r[-1][4] for r in rows if r[0] == d and r[ix] != key
                     and r[-1] is not None]
                if v:
                    gains.append(np.mean(v))
            print("omit", strict, ("day", "station")[ix], key,
                  round(np.mean(gains), 6) if gains else '-')


def run(folder, cache, later):
    rows = {1: [], 0: []}
    for d, n, size, sha in catalog(later):
        length, pulses = candidates(folder, n, size, sha, cache)
        for strict in rows:
            counts = Counter()
            for row in trials(length, pulses, strict, counts):
                w, loss = row.forecast()
                print("trial", strict, n, row.state, w, *(q.i for q in row.a+row.b),
                      row.hit.i if row.hit else -1, *(loss if loss is not None else ()))
                if row.state != 'underway':
                    rows[strict].append((day(n), d, n, w, loss))
            print("file", strict, n, dict(counts), flush=True)
    for strict, group in rows.items():
        report(group, strict)


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]), 2 if '--cces' in sys.argv else '--later' in sys.argv)
