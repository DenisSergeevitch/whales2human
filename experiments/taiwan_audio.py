"""Audit all WAV inputs. Detect only the requested panel and use channel one."""
import argparse
import hashlib
import wave
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d

FS = 192000
MANIFEST = Path(__file__).with_name("taiwan.sha256")


def read(root, name, sha):
    p = root / name
    assert hashlib.sha256(p.read_bytes()).hexdigest() == sha
    with wave.open(str(p)) as w:
        assert w.getframerate() == FS
        n, width = w.getnchannels(), w.getsampwidth()
        assert (n, width) in ((1, 2), (2, 4))
        x = np.frombuffer(w.readframes(w.getnframes()), f"<i{width}")
        return x.reshape(-1, n)


def channels(x):
    if x.shape[1] == 1:
        return "mono", 0, 0
    a, b = x.astype(float).T
    if np.array_equal(a, b):
        return "copy", 0, 0
    # In the two exceptions both signs can map to the most negative code.
    floor = b == -(2**31)
    expected = a * 19.44779
    error = np.max(np.abs(b[~floor] - expected[~floor]))
    assert error <= 1024 and np.array_equal(floor, abs(expected) >= 2**31)
    return "scaled", floor.sum(), round(error, 2)


def anchors(x):
    # Fingerprint 250 ms about isolated high samples, independent of file start.
    a = x[:, 0].astype("<i4")
    if x.dtype.itemsize == 2:
        a *= 65536
    r = FS // 8
    mag = abs(a.astype(np.int64))
    tops = np.flatnonzero(mag == maximum_filter1d(mag, 2*r + 1))
    for k in tops[(tops >= r) & (tops + r <= len(a))]:
        if mag[k] and (mag[k-r:k] < mag[k]).all():
            yield hashlib.sha256(a[k-r:k+r].tobytes()).digest(), k



def similar(trace, previous):
    # All whole-millisecond shifts with at least two seconds overlapping.
    for name, old in previous.items():
        dots = signal.correlate(trace, old)
        lag = np.arange(2000-len(old), len(trace)-1999)
        a, b = np.maximum(0, lag), np.maximum(0, -lag)
        n = np.minimum(len(trace)-a, len(old)-b)

        def sums(y, k):
            cs = np.cumsum(np.r_[0., y])
            sq = np.cumsum(np.r_[0., y*y])
            m = cs[k+n] - cs[k]
            return m, sq[k+n] - sq[k] - m*m/n

        x, vx = sums(trace, a)
        y, vy = sums(old, b)
        corr = (dots[lag+len(old)-1] - x*y/n) / np.sqrt(vx*vy)
        i = corr.argmax()
        if corr[i] >= .95:
            yield name, lag[i], n[i], round(corr[i], 6)


def delay(y):
    f = np.fft.rfft(y, n=2048, axis=1)
    ac = np.fft.irfft(abs(f)**2, axis=1)
    q = abs(ac[:, 96:433]) / ac[:, :1]
    return 96 + q.argmax(axis=1), q.max(axis=1)


def detect(x):
    sos = signal.butter(4, [3500, 20000], btype="bandpass", fs=FS, output="sos")
    y = signal.sosfilt(sos, x[:, 0])[::4]
    env = np.sqrt(np.convolve(y*y, np.ones(10)/10, mode="same"))
    base = np.median(env.reshape(-1, 24000), axis=1)
    t = np.flatnonzero(env == maximum_filter1d(env, 1441))
    t = t[(t > 24000) & (t < len(y)-1920)]
    t = t[env[t] > 8 * base[t//24000 - 1]]
    ix = t[:, None] + np.arange(-480, 961)
    lag, strength = delay(y[ix])
    check, _ = delay(env[ix] - np.median(env[ix], axis=1)[:, None])
    ok = (strength >= .20) & (abs(check-lag) <= 5) & (lag > 101) & (lag < 427)
    return len(t), t[ok], lag[ok]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("panel", choices=("audit", "early", "later"))
    args = parser.parse_args()
    previous = {}
    seen, pairs, coverage = defaultdict(list), Counter(), Counter()
    for line in MANIFEST.read_text().splitlines():
        sha, name, _, _, date, kind = line.split()
        if args.panel != "audit" and (date < "2025") != (args.panel == "early"):
            continue
        x = read(args.root, name, sha)
        if args.panel == "audit":
            status, floor, error = channels(x)
            coverage[status] += len(x)
            print("audio", name, date, kind, len(x), status, floor, error)
            y = np.diff(x[:, 0].astype(float), prepend=0).reshape(-1, 192)
            trace = np.log1p(np.mean(abs(y), axis=1))
            for match in similar(trace, previous):
                print("similar", name, *match)
            previous[name] = trace
            for key, k in anchors(x):
                for prev, j in seen[key]:
                    pairs[prev, name, k-j] += 1
                seen[key].append((name, k))
        else:
            n, t, lag = detect(x)
            print("clip", name, date, kind, len(x)//4, n, len(t))
            for i, d in zip(t, lag):
                print("mark", name, i, d)
    for pair, n in pairs.items():
        print("overlap", *pair, n)
    if coverage:
        print("frames", *sorted(coverage.items()))


if __name__ == "__main__":
    main()
