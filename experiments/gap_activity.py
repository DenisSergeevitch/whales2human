"""T-801. Match marked long gaps to regular histories. Grid from T-784."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
import hashlib
from itertools import product
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pair_range import S06, STOP, checked

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Centiseconds added to second tag, #429 second estimates.
OFF = {"119": 187017, "078": 246684, "090": 144972, "091": 201147}
S = 10**9


class Case(NamedTuple):
    t: int
    row: int
    gap: float
    state: np.ndarray
    growth: np.ndarray


def read(path):
    selected = {f'"{v}"'.encode(): k for k, v in S06.items()}
    rows = defaultdict(list)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("Check S429C version")
    with path.open("rb") as stream:
        next(stream)
        for line in stream:
            loc, t, name, _ = line.split()
            if name in selected:
                rows[selected[name]].append((round(Decimal(t.decode())*S), int(loc[1:-1])))
    return {k: tuple(map(np.array, zip(*sorted(v)))) for k, v in rows.items()}


def sensors(root, tag):
    m = loadmat(checked(root, f"S06/{S06[tag]}prh10.mat"), squeeze_me=True,
                variable_names=["fs", "p", "A"])
    if m["fs"] != 10 or m["A"].shape != (len(m["p"]), 3):
        raise ValueError(tag)
    n = STOP[tag]*10 if tag in STOP else len(m["p"])
    return m["p"][:n], np.linalg.norm(m["A"][:n], axis=1)


def history(track, start):
    times, ids = track
    ix = times.searchsorted(start+np.arange(4)*10*S)
    for j, (lo, hi) in enumerate(zip(ix, ix[1:])):
        g = np.diff(times[lo:hi])
        if len(g) < 5 or min(g) < S//4 or (j < 2 and max(g) > 3*S//2):
            return None
    return times[ix[0]:hi]-start, max(g)/S, np.median(g)/S, ids[hi-1]


def shared(x, y):
    lag = (x[:, None]-y).ravel()
    lag = np.sort(lag[abs(lag) <= 3*S])
    counts = lag.searchsorted(lag+4_000_000, side="right")-np.arange(len(lag))
    return counts.max(initial=0) >= max(4, min(len(x), len(y))/5)


def sample(data, root, shift=0, sensor_index=None):
    groups = defaultdict(list)
    for day, offset in OFF.items():
        tags = sorted(k for k in S06 if k.startswith(day))
        tracks = [data[k] for k in tags]
        print(day, "clicks", *(len(x[0]) for x in tracks))
        sensor = [sensors(root, k) for k in tags]
        off = np.array([0, offset*(S//100)+shift*S])
        counts = Counter()
        first = max(c[0][0]+o for c, o in zip(tracks, off))
        stop = min(c[0][-1]+o for c, o in zip(tracks, off))
        for t in range(int(first//(40*S))*40, int(stop//S)+1, 40):
            local = t*S-off
            h = [history(c, u) for c, u in zip(tracks, local)]
            ix = local//(S//10)+300
            if sensor_index is not None:
                ix = [sensor_index(tag, u // (S//100) + 3000)
                      for tag, u in zip(tags, local)]
                if None in ix:
                    counts["clock"] += 2
                    continue
            for a, b in ((0, 1), (1, 0)):
                if any(v is None for v in h) or h[b][1] > 1.5:
                    counts["history"] += 1
                    continue
                if shared(h[0][0], h[1][0]):
                    counts["shared"] += 1
                    continue
                if any(i < 199 or i >= len(p) for i, (p, _) in zip(ix, sensor)):
                    counts["edge"] += 1
                    continue
                z = np.array([sensor[j][0][[ix[j]-100, ix[j]]] for j in (a, b)])
                if not np.isfinite(z).all() or z[1, 1] < 20:
                    counts["depth"] += 1
                    continue
                k = ix[b]
                v = sensor[b][1][k-199:k+101]
                if len(v) != 300 or not np.isfinite(v).all():
                    counts["activity"] += 1
                    continue
                rms = np.sqrt(np.mean(np.diff(v.reshape(3, 100), axis=1)**2, axis=1))
                if min(rms) <= 0:
                    counts["zero"] += 1
                    continue
                state = np.r_[z[:, 1], z[:, 1]-z[:, 0], np.log(rms[1]), h[b][2]]
                groups[tags[b]].append(Case(t, h[a][3], h[a][1], state, np.diff(np.log(rms))))
                counts["long" if h[a][1] > 1.5 else "regular"] += 1
        print(day, dict(counts))
    return groups


def match(groups, prior=False, details=False, trend=False):
    pairs = {}
    differences = []
    days = defaultdict(list)
    for tag, cases in sorted(groups.items()):
        controls = {r.t: r for r in cases if r.gap <= 1.5}
        scores = []
        for r in cases:
            if r.gap <= 1.5:
                continue
            options = [(sum(abs(r.state-c.state)/[100, 100, 5, 5, .5, .1])
                        + (abs(r.growth[0]-c.growth[0])/.5 if trend else 0), t)
                       for t, c in controls.items() if abs(t-r.t) <= 600 and (not prior or t < r.t)]
            if not options:
                continue
            dist, t = min(options)
            c = controls.pop(t)
            pairs[tag, r.t] = r, c
            differences.append(np.r_[abs(t-r.t), abs(r.state-c.state)])
            delta = r.growth-c.growth
            scores.append(.5+.5*np.sign(delta))
            if details:
                print("case", tag, r.t, t, r.row, c.row, r.gap, c.gap, dist,
                      *r.growth, *c.growth, *abs(r.state-c.state))
        print("recipient", tag, sum(r.gap > 1.5 for r in cases), len(scores),
              *(np.sum(scores, axis=0) if scores else [0, 0]))
        days[tag[:3]].extend(scores)
    if differences:
        print("median differences", *np.median(differences, axis=0))
    results = []
    for d, rows in days.items():
        if rows:
            results.append(np.mean(rows, axis=0))
            print("date", d, len(rows), *np.sum(rows, axis=0), *results[-1])
    if len(results) > 1:
        print("mean", *np.mean(results, axis=0))
        v = np.array(results)[:, 1]
        print("omit", (v.sum()-v)/(len(v)-1))
        flips = [np.mean(np.where(mask, v, 1-v)) for mask in product((0, 1), repeat=len(v))]
        print("flips as high", sum(f >= v.mean() for f in flips), len(flips))
    return pairs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    tracks = read(args.table)
    groups = sample(tracks, args.root)
    match(groups, details=args.rows)
    print("earlier controls")
    match(groups, prior=True)
    print("match prior growth")
    match(groups, trend=True)
    for shift in (-2, 2):
        print("shift", shift)
        match(sample(tracks, args.root, shift))
