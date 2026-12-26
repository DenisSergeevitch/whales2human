"""Independent scalar replay from S429C. No imports from either scorer."""
import hashlib
import math
import sys
from bisect import bisect_left
from collections import Counter
from itertools import combinations
from statistics import mean, median, pstdev

import numpy as np


class Track:
    def __init__(self, data, offset):
        self.t, self.z = zip(*sorted((t+offset, z) for t, z in data))
        self.buzz = []
        self.hunts = []
        run = first = 0
        for i, t in enumerate(self.t):
            gap = self.t[i+1]-t if i+1 < len(self.t) else math.inf
            if gap >= 0.1:
                if i-run >= 10:
                    begin = self.t[run]
                    if self.buzz and begin-self.buzz[-1][1] <= 1:
                        begin = self.buzz.pop()[0]
                    self.buzz.append((begin, t))
                run = i+1
            if gap >= 480:
                if t-self.t[first] >= 600 and median(self.z[first:i+1]) >= 200:
                    self.hunts.append((self.t[first], t))
                first = i+1

    def at(self, t):
        i = max(1, min(len(self.t)-1, bisect_left(self.t, t)))
        l, r = self.t[i-1:i+1]
        if min(abs(t-l), abs(r-t)) > 10:
            return math.nan
        if t <= l:
            return self.z[i-1]
        if t >= r:
            return self.z[i]
        return self.z[i-1] + (self.z[i]-self.z[i-1])*(t-l)/(r-l)

    def hunt(self, t):
        return next((s for s, end in self.hunts if s <= t <= end), None)


def forecast(a):
    center = median(z for z in a.z if z >= 200)

    def sample(t):
        start = a.hunt(t)
        if start is None or t-start < 60 or a.hunt(t+60) != start:
            return None
        z = a.at(t)
        age, d = math.log((t-start)/60), (z-center)/100
        row = [1, z-a.at(t-60), z-a.at(t-20), d, d*d, age, age*age, a.at(t+60)-z]
        return row if all(map(math.isfinite, row)) else None

    rows = []
    for start, end in a.hunts:
        t = start+60
        while t < end-60:
            row = sample(t)
            if row and a.at(t) >= 200:
                rows.append(row)
            t += 5
    matrix = np.array(rows)
    coef = np.linalg.pinv(matrix[:, :-1]) @ matrix[:, -1]

    def residual(t):
        row = sample(t)
        if row:
            return float(row[-1] - sum(x*w for x, w in zip(row, coef)))
    return residual


def replay(a, b, c, name, residual):
    def side(track, t):
        z = track.at(t-5)
        if track.hunt(t-5) is None or not z >= 200 or not abs(z-a.at(t)) >= 30:
            return 0
        return 1 if z > a.at(t) else -1

    grid = []
    t0 = max(a.t[0], b.t[0])+70
    stop = min(a.t[-1], b.t[-1])-130
    for i in range(math.ceil((stop-t0)/5)):
        t = t0+5*i
        s = side(b, t)
        r = residual(t)
        if s and a.at(t) >= 200 and r is not None:
            grid.append((t, s, side(c, t), s*r))
    print(name, len(grid), "ticks, opposite up/down",
          [sum(s == k and alt == -k for _, s, alt, _ in grid) for k in (-1, 1)])
    counts = Counter()
    focus = []
    indices = []
    for j, (start, end) in enumerate(b.buzz, 1):
        i = next((i for i, (t, *_) in enumerate(grid) if 5 <= t-end < 10), None)
        if i is None:
            continue
        indices.append(i)
        t, s, alt, value = grid[i]
        counts["missing" if not alt else "same" if alt == s else "opposite"] += 1
        if alt != -s or any(x <= t and y >= start-5 for w in [a, c] for x, y in w.buzz):
            continue
        controls = [v for u, d, e, v in grid if (d, e) == (s, alt)
                    and abs(u-t) >= 120 and a.hunt(t) == a.hunt(u)]
        pre = residual(start-60)
        focus.append((name+str(j), t, s, a.at(t+60)-a.at(t), value,
                      s*pre if pre is not None else None, mean(controls) if controls else None))
    n = len(grid)
    rotations = [mean(grid[(i+k) % n][3] for i in indices) for k in range(24, n-24)]
    excess = mean(grid[i][3] for i in indices)-mean(rotations)
    print(dict(counts), "excess %.3f m, MC SE %.3f m" % (excess, pstdev(rotations)/math.sqrt(999)))
    return focus


def main(path):
    tags = ['sw03_253'+letter for letter in 'abc']
    rows = {tag: [] for tag in tags}
    with open(path, 'rb') as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
        if digest != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
            raise ValueError("unexpected clall.txt")
    with open(path) as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            if tag.strip('"') in rows:
                rows[tag.strip('"')].append((float(t), float(z)))
    a, b, c = [Track(rows[k], offset) for k, offset in zip(tags, [0, 582.55, 2363.91])]
    r = forecast(a)
    cases = replay(a, b, c, 'b', r) + replay(a, c, b, 'c', r)
    print("case sign actual residual pre control (m)")
    for key, _, s, *values in cases:
        print(key, s, *['NA' if x is None else f'{x:.3f}' for x in values])
    print("overlapping pairs", [(x[0], y[0]) for x, y in combinations(cases, 2)
                                if abs(x[1]-y[1]) < 60])
    print("same choice as deeper", sum(x[2] == 1 for x in cases), "of", len(cases))
    print("omit  advantage  beyond-pre  beyond-matched (m)")
    for omit in ['none'] + [x[0] for x in cases]:
        sub = [x for x in cases if x[0] != omit]
        print(omit, "%.3f %.3f %.3f" % (
            2*mean(x[4] for x in sub),
            2*mean(x[4]-x[5] for x in sub if x[5] is not None),
            mean(x[4]-x[6] for x in sub if x[6] is not None)))


if __name__ == '__main__':
    main(sys.argv[1])
