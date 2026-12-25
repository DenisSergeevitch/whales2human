"""T-751. Compare paired tag levels with subsequent relative delays."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sensor_shape import links, may_inputs


def measure(audio, call):
    x = audio[call.file]
    crossings, peaks, energies = [], [], []
    clipped = False
    for mark in call.marks[:3]:
        segment = abs(x[mark-120:mark+121])
        if len(segment) != 241 or segment.max() == 0:
            raise ValueError(call.key)
        clipped |= bool(segment.max() >= .999)
        crossings.append(int(mark-120+np.argmax(segment >= .2*segment.max())))
        peaks.append(int(mark-120+np.argmax(segment)))
        energies.append(float(segment @ segment))
    t = call.marks[2]
    early, center = x[t-360:t-239], x[t-60:t+61]
    assert len(early) == len(center) == 121
    return (sum(energies[:2]), np.array(crossings), peaks[2], clipped,
            bool(early @ early > center @ center))


def score(x, y):
    return 0.5 if not x or not y else int((x > 0) == (y > 0))


def compare(group, audio):
    ratios, lags, peaks, clean = [], [], [], []
    for a, b, _ in group:
        u, v = (measure(audio, c) for c in (a, b))
        ratios.append(u[0]/v[0])
        lags.append(v[1]-u[1])
        peaks.append(v[2]-u[2])
        clean.append(not (u[3] or v[3]))
        print("row", a.row, b.row, a.role, b.role, round(ratios[-1], 6),
              *lags[-1], peaks[-1], clean[-1], "precursor", int(u[4]), int(v[4]))
    pairs = list(combinations(range(len(group)), 2))
    flags = []
    for i, j in pairs:
        d = lags[i]-lags[j]
        x = ratios[i]-ratios[j]
        p, q = group[i][:2], group[j][:2]
        opposite = {tuple(c.role for c in r) for r in (p, q)} == {(0, 1), (1, 0)}
        prior = all(max(c.marks[1], e.marks[1])+120 < min(c.marks[2], e.marks[2])-120
                    for c, e in zip(p, q))
        flags.append((True, opposite, prior, clean[i] and clean[j], abs(d[2]) > 120))
        print("pair", p[0].row, q[0].row, int(d[2]), score(x, d[2]),
              score(sum(d[:2]), d[2]), score(x, peaks[i]-peaks[j]), *map(int, flags[-1]))

    def hit(i, j, shift=0):
        return score(ratios[i-shift]-ratios[j-shift], lags[i][2]-lags[j][2])

    def report(indices):
        return mean(hit(i, j) for i, j in indices)

    for k, name in enumerate(["all", "opposite", "prior", "clean", "robust"]):
        subset = [pair for pair, f in zip(pairs, flags) if f[k]]
        if subset:
            print(name, len(subset), Counter(hit(i, j) for i, j in subset),
                  "repeat", sum(score(sum(lags[i][:2]-lags[j][:2]),
                                      lags[i][2]-lags[j][2]) for i, j in subset),
                  "peak", sum(score(ratios[i]-ratios[j], peaks[i]-peaks[j])
                              for i, j in subset))
        else:
            print(name, 0)
    shifts = [mean(hit(i, j, s) for i, j in pairs) for s in range(1, len(group))]
    drops = [report([p for p in pairs if k not in p]) for k in range(len(group))]
    print("score", report(pairs), "shift mean/max", mean(shifts), max(shifts),
          "omit range", min(drops), max(drops))


if __name__ == "__main__":
    calls, audio = may_inputs(Path(sys.argv[1]))
    for files, group in links(calls, False):
        print("window", *files)
        compare(group, audio)
