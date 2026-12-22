"""Rebuild S04 links, margins and signed gain limits independently for #684."""
import hashlib
import sys
from collections import Counter
from itertools import product, pairwise
from math import inf, log10
from pathlib import Path
from statistics import median

import numpy as np
import soundfile as sf
import xlrd


def inputs(root):
    audio, rows, flags = {}, {}, {}
    for entry in Path(__file__).with_name("sensor-shape.sha256").read_text().splitlines():
        sha, file = entry.split()
        path = root / file
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
        tag = file[5]
        file_id = int(path.stem.split("_")[-1])
        if path.suffix == ".flac":
            data, fs = sf.read(path, dtype="int16")
            assert fs == 60000 and data.ndim == 1
            audio[tag, file_id] = data.astype(np.int32)  # abs(-32768) must be positive
        else:
            book = xlrd.open_workbook(filename=str(path))
            tab = book.sheets()[0]
            for i in range(1, tab.nrows):
                k = tag, file_id, i+1
                n = int(tab.cell_value(i, 0))
                rows[k] = [round(60000*tab.cell_value(i, j)) for j in range(4, 4+n)]
                flags[k] = int(tab.cell_value(i, 1))
    return audio, rows, flags


def relink(rows):
    # Compare successive differences in the inter-receiver clock shift.
    edges = []
    for x, y in product(rows, repeat=2):
        if x[0] != "a" or y[0] != "b" or len(rows[x]) != len(rows[y]) or len(rows[x]) < 4:
            continue
        shifts = [b-a for a, b in zip(rows[x], rows[y])]
        if all(abs(t-u) <= 120 for t, u in pairwise(shifts)):
            edges.append((x, y))
    degree = Counter(k for pair in edges for k in pair)
    unique = [(x, y) for x, y in edges if degree[x] == degree[y] == 1]
    for x, y in unique:
        others = [rows[v][0]-rows[u][0] for u, v in unique
                  if (x[1], y[1]) == (u[1], v[1]) and x != u]
        assert abs(rows[y][0]-rows[x][0]-median(others)) <= 900
    return sorted(unique)


def peak(wave, t):
    return max(range(t-60, t+61), key=lambda k: abs(wave[k]))


def verify_shape(audio, rows, pairs):
    # The eight target series passed every primary signal check.
    target = [(x, y) for x, y in pairs if x[1] == 16 and 17 <= x[2] <= 20]
    assert [y[2] for x, y in target] == [13, 14, 15, 16]
    for side in range(2):
        comparisons = []
        same = 0
        for projected in (False, True):
            series = []
            for p in target:
                c, d = p[side], p[1-side]
                signal = audio[c[:2]]
                shifts = [a-b for a, b in zip(rows[c], rows[d])]
                clicks = []
                for i, t in enumerate(rows[c]):
                    actual = peak(signal, t)
                    if projected:
                        t = round(rows[d][i]+median(shifts[:i]+shifts[i+1:]))
                    k = peak(signal, t)
                    if projected and k == actual:
                        same += 1
                    x = signal[k-60:k+300].astype(float)
                    x -= x.mean()
                    clicks.append(x/np.sqrt(x @ x))
                series.append(clicks)

            def similarity(left, right):
                # Dot products of explicit overlapping slices for all 61 lags.
                def best(x, y):
                    return max(max(x[j:] @ y[:360-j], y[j:] @ x[:360-j]) for j in range(31))
                return median(float(best(x, y)) for x, y in product(left, right))

            h1, h2, q, r = series
            comparisons.append([round(similarity(h, r)-similarity(h, q), 5) for h in (h1, h2)])
        print("ab"[side], "original / projected", comparisons, "same peak", same, "/ 18")


def fit(train, levels, flags):
    values = sorted({levels[c] for c in train})
    cuts = [-inf] + [(x+y)/2 for x, y in pairwise(values)] + [inf]
    return min(cuts, key=lambda t: sum((levels[c] > t) != flags[c] for c in train))


def audit(audio, rows, flags, pairs):
    peaks = {c: [abs(int(audio[c[:2]][peak(audio[c[:2]], t)])) for t in rows[c]]
             for p in pairs for c in p}
    levels = {c: median(seq) for c, seq in peaks.items()}
    offsets, clean, states = {}, {}, {}
    pred = {}
    for p in pairs:
        x, y = p
        states[p] = ("-", "b", "a", "+")[2*flags[x]+flags[y]]
        offsets[p] = 20*log10(levels[y]/levels[x])  # gain on a that makes a tie
        kept = [(u, v) for u, v in zip(peaks[x], peaks[y]) if max(u, v) < .99*32768]
        if len(kept) >= 3:
            u, v = map(median, zip(*kept))
            clean[p] = 20*log10(v/u)
    for tag, file in sorted({c[:2] for p in pairs for c in p}):
        test = [c for c in levels if c[:2] == (tag, file)]
        train = [c for c in levels if c[0] == tag and c[1] != file]
        cut = fit(train, levels, flags)
        pred.update({c: int(levels[c] > cut) for c in test})
        print(tag, file, "cut", cut, "right", sum(pred[c] == flags[c] for c in test),
              "/", len(test), "always focal", sum(flags[c] for c in test))
    low = max(offsets[p] for p in pairs if states[p] == "a")
    high = min(offsets[p] for p in pairs if states[p] == "b")
    print("open interval dB", low, high)
    print("clips rows proxy gain-to-tie can-flip clean-gain-to-tie predicted-flags")
    for p in pairs:
        x, y = p
        print(f"{x[1]}/{y[1]} {x[2]}/{y[2]} {states[p]} {offsets[p]:+.4f}",
              low < offsets[p] < high, f"{clean[p]:+.4f}" if p in clean else "skip",
              ("-", "b", "a", "+")[2*pred[x]+pred[y]])
    # Concrete counterexamples selected AFTER computing the interval.
    for z, gain in [(offsets, 0), (offsets, -1.35), (offsets, -2),
                    (offsets, -6), (offsets, 6), (clean, 0)]:
        votes = {p: ("a" if t < gain else "b" if t > gain else "?") for p, t in z.items()}
        print("gain", gain, "clean" if z is clean else "all",
              "".join(votes.get(p, "?") for p in pairs), "H1 H2 Q R",
              "".join(votes.get(p, "?") for p in pairs if p[0][1] == 16 and 17 <= p[0][2] <= 20),
              "correct singles",
              sum(votes.get(p) == states[p] for p in pairs if states[p] in "ab"),
              "of", sum(states[p] in "ab" and votes[p] != "?" for p in votes))


def pulse_audit(audio, rows, pairs, clean):
    """Lag in samples, with 60 samples per millisecond. Keep the original denominator."""
    stats, stable = Counter(), {}
    for c in (c for p in pairs for c in p):
        trace = audio[c[:2]]
        others = [t for d in rows if d[:2] == c[:2] and d != c for t in rows[d]]
        lags = []
        for t in rows[c]:
            if t < 120 or t+600 > len(trace) or any(abs(u-t) <= 720 for u in others):
                stats["edge/competing"] += 1
                continue
            x = trace[t-120:t+600].astype(float)
            if clean and np.max(np.abs(x)) >= .99*32768:
                stats["near_limit"] += 1
                continue
            x -= x.mean()
            ac = np.abs(np.correlate(x, x, "full")[719:])
            k = 60+int(ac[60:421].argmax())
            if ac[0] and ac[k] >= .10*ac[0]:
                lags.append(k)
                stats["kept"] += 1
            else:
                stats["weak"] += 1
        if len(lags) >= 3 and sum(abs(k-median(lags)) <= 6 for k in lags) >= .75*len(rows[c]):
            stable[c] = median(lags)
        if (c[1] == 16 and 17 <= c[2] <= 20) or (c[1] == 21 and 13 <= c[2] <= 16):
            print(c, "lag samples", lags, "stable", stable.get(c))
    print("pulse check", "clean" if clean else "all", dict(stats), len(stable), "stable views")

    def agree(a, b):
        return a in stable and b in stable and abs(stable[a]-stable[b]) <= 6

    for window in (15, 16):
        # Rotate complete series in row order. No mixing of the two windows.
        group = [p for p in pairs if p[0][1] == window]
        shifts = [sum(agree(p[0], group[i-s][1]) for i, p in enumerate(group))
                  for s in range(len(group))]
        print(window, "actual then rotations", shifts, "agreeing rows",
              [(x[2], y[2]) for x, y in group if agree(x, y)])
    h1, h2, q, r = [p for p in pairs if p[0][1] == 16 and 17 <= p[0][2] <= 20]
    for h in (h1, h2):
        result = "abstain"
        if all(agree(*p) for p in [h, q, r]):
            for name, match, other in [("Q", q, r), ("R", r, q)]:
                if all(abs(stable[i]-stable[j]) <= 6 and abs(stable[i]-stable[k]) >= 12
                       for i, j, k in zip(h, match, other)):
                    result = name
        print("history", h[0][2], result)


if __name__ == "__main__":
    audio, rows, flags = inputs(Path(sys.argv[1]))
    pairs = relink(rows)
    verify_shape(audio, rows, pairs)
    audit(audio, rows, flags, pairs)
    for clean in (False, True):
        pulse_audit(audio, rows, pairs, clean)
