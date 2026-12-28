"""Independent recount from buzz-distance plan b9659b0b1 and #3156 plan.
S429C, Marques f35af43 and multi-site teams including DSWP. Local use only.
"""
from argparse import ArgumentParser
from hashlib import file_digest
from itertools import permutations
from pathlib import Path

import numpy as np

DATES = [{"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91},
         {"sw18_140a": 0, "sw18_140b": 2093.46}]
EXPECTED = [63, 32, 51, 27, 40, 41, 93, 93]


def read(path):
    rows = {tag: [] for date in DATES for tag in date}
    with path.open("rb") as source:
        digest = file_digest(source, "sha256").hexdigest()
        if digest != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
            raise ValueError("Unexpected S429C input")
        source.seek(0)
        next(source)
        for line in source:
            _, time, name, depth = line.split()
            tag = name.strip(b'"').decode()
            if tag in rows:
                rows[tag].append((float(time), float(depth)))
    return rows


class Track:
    def __init__(self, rows, offset):
        self.t, self.z = np.array(sorted(rows)).T
        self.t += offset
        gaps = np.diff(self.t)
        edges = np.flatnonzero(np.diff(np.r_[False, gaps < .1, False]))
        bursts = []
        for i, j in edges.reshape(-1, 2):
            if j - i >= 10:
                if bursts and self.t[i] <= bursts[-1][1] + 1:
                    bursts[-1][1] = self.t[j]
                else:
                    bursts.append([self.t[i], self.t[j]])
        self.starts, self.ends = np.array(bursts).T
        hunts = []
        for group in np.split(np.arange(len(self.t)), np.flatnonzero(gaps >= 480) + 1):
            start, end = self.t[group[[0, -1]]]
            if end - start >= 600 and np.median(self.z[group]) >= 200:
                hunts.append((start, end))
        self.begin, self.end = np.array(hunts).T
        self.center = np.median(self.z[self.z >= 200])
        grid = np.concatenate([np.arange(a + 60, b - 60, 5) for a, b in hunts])
        x, y = self.design(grid)
        use = (self.depth(grid) >= 200) & np.isfinite(x).all(axis=1) & np.isfinite(y)
        self.beta = np.linalg.lstsq(x[use], y[use], rcond=None)[0]

    def depth(self, g):
        nearest = np.searchsorted(self.t, g)
        before = self.t[np.maximum(0, nearest - 1)]
        after = self.t[np.minimum(nearest, len(self.t) - 1)]
        close = np.minimum(abs(before - g), abs(after - g)) <= 10
        return np.where(close, np.interp(g, self.t, self.z), np.nan)

    def hunt(self, g):
        index = np.searchsorted(self.end, g)
        valid = (index < len(self.end)) & (g >= self.begin[index.clip(max=len(self.end)-1)])
        return np.where(valid, index, -1)

    def design(self, g):
        z = self.depth(g)
        scale = (z - self.center) / 100
        age = np.log((g - self.begin[self.hunt(g)]) / 60)
        x = np.column_stack([np.ones(len(g)), z - self.depth(g-60), z - self.depth(g-20),
                             scale, scale**2, age, age**2])
        return x, self.depth(g+60) - z


def recount(a, b, expected):
    g = np.arange(max(a.t[0], b.t[0]) + 70, min(a.t[-1], b.t[-1]) - 130, 5)
    ha, hb = a.hunt(g-5), b.hunt(g)
    za, zb = a.depth(g-5), b.depth(g)
    age = g - b.begin[hb]
    keep = ((ha >= 0) & (hb >= 0) & (age >= 60) & (g+60 <= b.end[hb]) &
            (za >= 200) & (zb >= 200) & (abs(za-zb) >= 30))
    ix = np.flatnonzero(keep)
    x, m = b.design(g[ix])
    f = x @ b.beta
    finite = np.isfinite(f) & np.isfinite(m)
    ix, f, m = ix[finite], f[finite], m[finite]
    g, ha, hb, age = g[ix], ha[ix], hb[ix], age[ix]
    n = len(g)
    multiplicity = np.searchsorted(a.ends, g-5, 'right') - np.searchsorted(a.ends, g-10, 'right')
    cases = np.repeat(np.arange(n), multiplicity)
    if n <= 96 or len(cases) != expected:
        raise ValueError((n, len(cases), expected))
    d = za[ix] - zb[ix]
    side = np.sign(d)
    signed = side * (m-f)
    distance = abs(d-f) - abs(d-m)
    closure = abs(d) - abs(d-m)
    om = np.maximum(0, side*m - abs(d))
    of = np.maximum(0, side*f - abs(d))
    np.testing.assert_allclose(distance-signed, 2*(of-om), atol=1e-10, rtol=0)
    scores = np.column_stack([signed, distance, closure, of > 0, om > 0, of, om])
    print("ticks, cases, unique, closer, D+ C<=0, overshoot f/m", n, len(cases),
          len(set(cases)), sum(closure[cases] > 0),
          sum((distance[cases] > 0) & (closure[cases] <= 0)),
          sum(of[cases] > 0), sum(om[cases] > 0))
    print("means S D C fraction_f fraction_m O_f O_m", scores[cases].mean(axis=0))
    shifted = np.array([scores[(i + np.arange(24, n-24)) % n].mean(axis=0) for i in cases])
    shift = (scores[cases] - shifted).mean(axis=0)
    print("shift excess", shift, "reference", shifted.mean(axis=0))
    flag = np.searchsorted(b.starts, g) > np.searchsorted(b.starts, g-60)
    print("listed B starts in prior minute", sum(flag[cases]))
    for name, fields in [('all', []), ('hunts', [ha, hb]), ('side', [ha, hb, side]),
                         ('phase', [ha, hb, side, np.floor(age/300)]),
                         ('split', [ha, hb, side, np.floor(age/300), flag])]:
        controls = []
        singleton = near = 0
        for i in cases:
            same = np.ones(n, dtype=bool)
            for field in fields:
                same &= field == field[i]
            controls.append(scores[same].mean(axis=0))
            singleton += int(same.sum() == 1)
            near += int(np.all(abs(g[same] - g[i]) < 60))
        delta = scores[cases] - controls
        print(name, "singleton, no distant", singleton, near, "S D C", delta.mean(axis=0)[:3])
        if name == "split" and (~flag[cases]).any():
            print("unflagged", delta[~flag[cases], :3].mean(axis=0))
        if name != "side":
            continue
        print("side controls", np.mean(controls, axis=0))
        deleted = []
        for h in np.unique(hb[cases]):
            omit = hb[cases] == h
            if not omit.all():
                deleted.append(delta[~omit, 1].mean())
                print("removed, D", omit.sum(), deleted[-1])
        margin = delta[:, 1].mean() - shift[:2]/2
        print("margin vs S,D", margin)
        if deleted:
            print("deletion range", min(deleted), max(deleted),
                  "retained", bool(shift[1] > 0 and margin[1] > 0 and min(deleted) > 0))
        else:
            print("deletion unresolved")


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("clall", type=Path)
    data = read(parser.parse_args().clall)
    np.set_printoptions(precision=12, linewidth=150)
    counts = iter(EXPECTED)
    for group in DATES:
        tracks = {tag: Track(data[tag], offset) for tag, offset in group.items()}
        for sender, recipient in permutations(tracks, 2):
            print(sender, recipient)
            recount(tracks[sender], tracks[recipient], next(counts))
