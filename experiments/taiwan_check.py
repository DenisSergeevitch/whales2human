"""Recount decisions from the WAVs using direct pulse correlations and integer costs."""
from collections import Counter, defaultdict
from pathlib import Path
import random
import statistics
import sys

import numpy as np
from scipy import signal
from scipy.io.wavfile import read


def raw(p):
    fs, x = read(p)
    assert fs == 192000
    if x.ndim == 1:
        return "mono", x
    a, b = x.T
    if np.array_equal(a, b):
        return "copy", a
    v = b > -2147483648
    assert np.corrcoef(a[v], b[v])[0, 1] > .99999999999
    assert np.max(abs(a[v])) < np.min(abs(a[~v]))
    return "scaled", a


def peaks(x):
    sos = signal.butter(4, [3500, 20000], btype="bandpass", fs=192000, output="sos")
    y = signal.sosfilt(sos, x)[::4]
    env = np.sqrt(np.convolve(y*y, np.ones(10), mode="same")/10)
    threshold = np.r_[np.inf, np.median(env.reshape(-1, 24000), axis=1)[:-1]]
    candidates, _ = signal.find_peaks(env, height=8*threshold.repeat(24000))

    def peak(a):
        s = abs(np.correlate(a, a, "full")[len(a)-1:])
        k = 96+np.argmax(s[96:433])
        return int(k), s[k]/s[0]

    for index in candidates:
        t = int(index)
        if not 24000 < t < len(y)-1920 or env[t] < max(env[t-720:t+721]):
            continue
        part = slice(t-480, t+961)
        k, q = peak(y[part])
        if q >= .20 and 102 <= k <= 426:
            h, _ = peak(env[part]-np.median(env[part]))
            if abs(h-k) <= 5:
                yield t, k


def events(ticks, lag, n):
    def prior(i):
        return next((k for k in range(i-1, -1, -1) if abs(lag[i]-lag[k]) <= 6), None)

    for i, t in enumerate(ticks):
        if n-t <= 73920:
            break
        b = prior(i)
        if b is None or not 12000 <= t-ticks[b] <= 57600:
            continue
        if any(abs(x-lag[i]) <= 11 for x in lag[b+1:i]):
            continue
        a = i-1
        u = prior(a)
        ok = (a > b and u is not None and 12000 <= ticks[a]-ticks[u] <= 57600
              and min(abs(lag[k]-lag[h]) for k in (a, u) for h in (i, b)) >= 18
              and min(abs(ticks[k]-ticks[h]) for k in (a, u) for h in (i, b)) >= 1920)
        targets = (q for q, x in zip(ticks[i+1:], lag[i+1:])
                   if 1920 < q-t <= 72000 and abs(x-lag[i]) <= 6)
        yield ticks[u] if ok else -1, ticks[a] if ok else -1, ticks[b], t, next(targets, -1)


def summarize(key, scores):
    gains = []
    for day, obs in sorted(scores.items()):
        valid = [(g, y) for g, y in obs if y is not None]
        if not valid:
            continue
        def error(mult):
            return sum(abs(y-g*mult) for g, y in valid)/(48*len(valid))
        # Piecewise linear loss, so only endpoints and kinks matter.
        best = min({1., 1.1} | {y/g for g, y in valid if g < y < 1.1*g},
                   key=lambda a: (error(a), a))
        gains.append(error(1)-error(1.1))
        wins = sum(2*10*y > 21*g for g, y in valid)
        print("check", key, day, len(obs), len(valid), wins, round(error(1), 6),
              round(error(1.1), 6), round(best, 6), round(error(1)-error(best), 6))
    if gains:
        print("saving", key, round(statistics.mean(gains), 6))


def verify(root, marks, output):
    signed = {}
    meta = {}
    for line in Path(marks).read_text().splitlines():
        key, name, *v = line.split()
        if key == "clip":
            meta[name] = v
            signed[name] = []
        else:
            signed[name].append(tuple(map(int, v)))
    logged = {}
    for line in Path(output).read_text().splitlines():
        if line.startswith("issue "):
            _, name, *v = line.split()
            logged[name, int(v[3])] = tuple(map(int, v[:5])), v[5:]
    rng = random.Random(71468)
    panel = defaultdict(lambda: defaultdict(list))
    counts = Counter()
    rotations = np.zeros(999, int)
    for name, (date, kind, n, _, _) in meta.items():
        status, wav = raw(root/name)
        assert len(wav) == int(n)*4
        counts[status] += 1
        if kind != "plain" or name == "30326683.wav":
            continue
        actual = list(peaks(wav))
        assert actual == signed[name], name
        counts["clips"] += 1
        counts["marks"] += len(actual)
        if not actual:
            continue
        ticks, lag = zip(*actual)
        seen = dict(actual)
        horizon = -1
        for row in events(ticks, lag, int(n)):
            u, a, b, t, j = row
            recorded, (flag, disjoint, x, y) = logged.pop((name, t))
            assert recorded == row
            counts["issues"] += 1
            g = t-b
            nxt = j-t if j > 0 else None
            if nxt is not None:
                assert float(x) == abs(nxt-g)/48 and float(y) == abs(10*nxt-11*g)/480
            else:
                assert x == y == "None"
            if u < 0:
                continue
            assert int(flag) == (abs(g-(a-u)) <= 240)
            assert int(disjoint) == (min(u, b) > horizon)
            if int(disjoint):
                horizon = t + 72000
            panel["all"][date].append((g, nxt))
            counts["issued"] += 1
            counts["scored"] += int(j > 0)
            if any(0 < q-t <= 1920 and abs(seen[t]-k) <= 6 for q, k in actual):
                counts["underway"] += 1
            else:
                panel["clear"][date].append((g, nxt))
            if 5*abs(a-u-g) <= g:
                panel["similar"][date].append((g, nxt))
        for r in range(len(rotations)):
            k = rng.randrange(len(lag))
            rotations[r] += sum(u > 0 and j > 0 for u, _, _, _, j in
                                events(ticks, lag[k:]+lag[:k], int(n)))
    assert not logged
    for label, obs in panel.items():
        summarize(label, obs)
    print("verified", dict(counts))
    print("rotated", counts["scored"], np.median(rotations), sorted(rotations)[949],
          (1+sum(rotations >= counts["scored"]))/1000)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for a, b, shift, length in [(24153738, 24053388, 0, 5), (24153744, 24053388, 15, 11),
                                (30326683, 30325948, 0, 11), (30335629, 30334588, 5.493, 3.507),
                                (30335629, 30335446, 6.472, 2.528)]:
        i, n = round(192000*shift), round(192000*length)
        x = raw(root/f"{a}.wav")[1][:n]
        y = raw(root/f"{b}.wav")[1][i:i+n]
        print("wave", a, b, n, round(np.corrcoef(x, y)[0, 1], 6))
    verify(root, *sys.argv[2:])
