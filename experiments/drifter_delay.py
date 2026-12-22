"""Descriptive cross-check of the three overlapping matches between 24 and 25."""
import csv
import math
from pathlib import Path
import sys
import numpy as np

from .drifter_energy import ranks
from .drifter_pairs import markers, start


def distance(rows):
    a, b = [next((float(r['Latitude']), float(r['Longitude'])) for r in rows
                 if r['DriftName'] == d and r['species'] == 'Pm'
                 and '2016-09-25 17:45:59' <= r['UTC'] < '2016-09-25 17:47:40')
            for d in ('PASCAL_024', 'PASCAL_025')]
    x, y = map(math.radians, a)
    v, w = map(math.radians, b)
    h = math.sin((x-v)/2)**2+math.cos(x)*math.cos(v)*math.sin((y-w)/2)**2
    return 12742017.6*math.asin(math.sqrt(h))


def collapse(t):
    out = []
    for v in t:
        if not out or v-out[-1] >= 20:
            out.append(v)
    return np.array(out)


def count(a, b):
    # Times relative to 17:45 UTC in ms. Linear interpolation and extrapolation.
    corrected = a+3145-(a-90820)*3/(35661+59000-90820)
    for shift in (0, -500, -250, 250, 500):
        pairs = []
        j = 0
        for t, u in zip(a, corrected):
            while j < len(b) and b[j] < u+shift-12:
                j += 1
            if j < len(b) and b[j] <= u+shift+12:
                pairs.append((int(t), int(b[j]-t)))
                j += 1
        print("matched", shift, len(pairs), pairs if not shift else "")


def check(folder):
    table = folder/'AllDetections_wGPS.csv'
    m = markers(table)
    with table.open() as fp:
        rows = [r for r in csv.DictReader(fp) if r['UTC'].startswith('2016-09-25 17:')]
    km = distance(rows)/1000
    print("km", round(km, 4), "seconds at 1450,1500", round(km/1.45, 4), round(km/1.5, 4))
    names = {24: "1678016538.160925174559.flac", 25: "1544081436.160925174540.flac"}
    origin = start(names[25])-40
    a, b = [np.array([round(1000*(t-origin)) for t in m[d] if 59 <= t-origin < 160])
            for d in names]
    for x, y in [(a, b), (collapse(a), collapse(b))]:
        print("input", len(x), len(y))
        count(x, y)
    for site, n in names.items():
        rank = ranks(folder/n, 5)
        for group, ticks in [(24, a), (25, b)]:
            use = ticks-1000*(start(n)-origin)
            use = use[(use >= 11000) & (use < len(rank)-11000)]
            fit, test = np.split(use, [len(use)//2])
            for j in (0, 1):
                grid = np.arange(-10000, 10001)
                scores = np.median(rank[fit[:, None]+grid, j], axis=0)
                offset = min(grid[scores == max(scores)], key=lambda d: (abs(d), d))
                def value(d):
                    return np.median(rank[test+d, j])
                print("energy", site, group, j+1, len(fit), len(test), offset,
                      np.round([max(scores), value(0), value(offset),
                                max(value(offset+d) for d in (-500, -250, 250, 500))], 4))


if __name__ == '__main__':
    check(Path(sys.argv[1]))
