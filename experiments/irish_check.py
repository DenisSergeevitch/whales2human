"""Independently reconstruct the colored series and scalar predictions from the PDF."""
from collections import defaultdict
from io import BytesIO
from math import atan2, degrees, radians, tan
from pathlib import Path
from statistics import median, mean
import sys

import numpy as np
from PIL import Image
from pypdf import PdfReader


def extrapolate(series, at):
    x, y = zip(*series)
    design = np.array([x, [1]*len(x)]).T
    rate, offset = np.linalg.lstsq(design, [1/tan(radians(z)) for z in y], rcond=None)[0]
    return degrees(atan2(1, rate*at+offset))


def extract(pdf):
    # Read Figure 3.14 rather than Figure 6.1.
    raw = PdfReader(pdf).pages[47]['/Resources']['/XObject']['/Image492'].get_data()
    panel = Image.open(BytesIO(raw)).convert('HSV')
    codes = {233:'pink', 0:'red', 118:'teal', 85:'green', 170:'navy',
             42:'yellow', 21:'orange', 138:'blue'}
    palette = {h % 256: name for k, name in codes.items() for h in range(k-8, k+9)}
    bins = defaultdict(list)
    for x in range(1262):
        columns = defaultdict(list)
        for y in range(367):
            h, s, v = panel.getpixel((x+69, y+61))
            if s >= 80 and v >= 75 and h in palette:
                columns[palette[h]].append(y)
        for name, ys in columns.items():
            if len(ys) >= 3 and ys[-1]-ys[0] <= 18:
                bins[name, 80*x//1262].append((x, median(ys)))
    measures = {}
    for key, pts in bins.items():
        xx, yy = zip(*pts)
        angle = median(yy)*180/366
        if len(pts) >= 4 and 10 <= angle <= 170:
            measures[key] = (median(xx)*1200/1262, angle)
    return measures


def reconstruct(obs):
    eligible = {}
    for (name, j), (t, a) in obs.items():
        if j < 8 or j > 77:
            continue
        if any(other != name and v == j and abs(b-a)<5 for (other, v), (_, b) in obs.items()):
            continue
        prior = [obs[name, m] for m in range(j-8, j) if (name, m) in obs]
        if len(prior) >= 4 and prior[-1][0]-prior[0][0] >= 45:
            dev = max(-4, min(4, a-extrapolate(prior, t)))
            eligible[name, j] = a, dev, extrapolate(prior, 15*j+37.5)
    for (b, j), (angle, change, expect) in eligible.items():
        options = [(abs(angle-x), c, shift) for (c, k), (x, shift, _) in eligible.items()
                   if k == j and abs(x-angle) >= 15]
        if options:
            _, a, delta = min(options)
            yield (b, a, str(j)), (expect, angle, change, delta/4,
                                   *obs.get((b, j+2), (np.nan, np.nan)))


obs = extract(Path(sys.argv[1])/'observe.pdf')
logs = dict((tuple(r[1:4]), np.array(r[4:10], float)) for r in
            (line.split() for line in Path(sys.argv[2]).read_text().splitlines()) if r[0] == 'issue')
replay = dict(reconstruct(obs))
assert logs.keys() == replay.keys()
own, both, missing = [], [], []
for k, trial in replay.items():
    np.testing.assert_allclose(logs[k], trial, atol=6e-7, rtol=0, equal_nan=True)
    g, last, shift, delta, t, y = trial
    if np.isfinite(y):
        own.append(abs(g+shift/2-y))
        both.append(abs(g+shift/2+delta-y))
    else:
        missing.append(abs(delta))
upper = (sum(own)-sum(both)+sum(missing))/len(replay)
print('recount', len(obs), len(replay), len(own), mean(own), mean(both), upper)
assert len(own) == 78 and upper < .05
