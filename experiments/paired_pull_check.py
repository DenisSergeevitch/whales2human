"""Independent worksheet, time-domain and direct Fourier audit for #538."""
from cmath import exp
from hashlib import sha256
from itertools import pairwise
from math import cos, log10, pi
from pathlib import Path
from statistics import mean, median
import sys

import soundfile
import xlrd


def read(root):
    calls, sounds = {}, {}
    for line in Path(__file__).with_name("sensor-shape.sha256").read_text().splitlines():
        digest, name = line.split()
        file = root / name
        assert sha256(file.read_bytes()).hexdigest() == digest
        clip = file.stem.split("_")[-1]
        if file.suffix == ".flac":
            sounds[clip], rate = soundfile.read(file)
            assert rate == 60000
        else:
            sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                row = sheet.row_values(i)
                t = [round(v*60000) for v in row[4:] if v != ""]
                calls[clip, i+1] = (int(row[1]), t)
    return calls, sounds


def match(calls):
    candidates = []
    for a, (_, x) in calls.items():
        for b, (_, y) in calls.items():
            if a[0] not in ("2", "3", "15", "16") or b[0] not in ("19", "21", "26"):
                continue
            if len(x) == len(y) >= 4 and all(abs((q-p)-(s-r)) <= 120
                                              for (p, q), (r, s) in zip(pairwise(x), pairwise(y))):
                candidates.append((a, b, y[0]-x[0]))
    assert len({a for a, _, _ in candidates}) == len({b for _, b, _ in candidates}) == len(candidates)
    for a, b, offset in candidates:
        others = [t for i, j, t in candidates if i[0] == a[0] and j[0] == b[0] and i != a]
        if len(others) >= 3 and abs(offset-median(others)) <= 900:
            yield a, b


def ratio(x, times):
    def energy(bins):
        return sum(abs(sum(float(x[t-120+j])*(1-cos(2*pi*j/239))/2 *
                           exp(-2j*pi*j*k/240) for j in range(240)))**2
                   for t in times[:2] for k in bins)
    return 10*log10(energy(range(2, 8))/energy(range(20, 60)))


def check(calls, sounds):
    links = {}
    correct, control = [], []
    for a, b in match(calls):
        links[a], links[b] = b, a
        ra, x = calls[a]
        rb, y = calls[b]
        d = ratio(sounds[a[0]], x) - ratio(sounds[b[0]], y)
        print(a, b, ra, rb, round(d, 3))
        if ra != rb:
            correct.append((d > 0) == bool(ra))
        else:
            control.append(abs(d))
    print("credit", sum(correct), len(correct), "ambiguous n/min/max", len(control),
          min(control), max(control))

    def opening(key, n):
        samples = sounds[key[0]]
        margins = []
        for t in calls[key][1][:n]:
            assert sum(abs(u-t) <= 120 for k, (_, marks) in calls.items()
                       if k[0] == key[0] for u in marks) == 1
            sig = max(float(v)**2 for v in samples[t-120:t+120])
            noise = mean(float(v)**2 for v in samples[t-1320:t-120])
            margins.append((sig/noise)**.5)
        return min(margins)

    triples = []
    for clip, i, j in [("15", 13, 14), ("16", 22, 21), ("19", 8, 9),
                       ("21", 15, 16), ("21", 17, 19)]:
        a, b = (clip, i), (clip, j)
        x, y = calls[a][1], calls[b][1]
        assert 0 < y[0]-x[1] <= 600000
        levels = opening(a, 2), opening(links[a], 2), opening(b, 3)
        print(a, b, "peak/RMS", levels, "lead ms", (y[0]-x[1])/60)
        if min(levels) >= 4:
            assert b in links and calls[links[b]][0] == 0
            triples.append((x[1]-x[0], y[1]-y[0], y[2]-y[1]))
    assert len(triples) == 2
    # |10y - 9v - u| / 600 gives ms when intervals are in samples.
    centers = [10*y-9*v for _, v, y in triples]
    cues = [u for u, _, _ in triples]
    print("base actual swapped", mean(abs(y-v) for _, v, y in triples)/60,
          *(mean(abs(t-u) for t, u in zip(centers, order))/600
            for order in (cues, cues[::-1])))
    own = [abs(20*y - (22 if v < 12000 else 19)*v)/1200 for _, v, y in triples]
    print("post hoc B only", own, mean(own), "cutoff (lower, upper]",
          sorted(v/60 for _, v, _ in triples))
    print("best fixed interval ms", sorted(t/60 for t in centers),
          "minimum loss", abs(centers[1]-centers[0])/1200)


if __name__ == "__main__":
    check(*read(Path(sys.argv[1])))
