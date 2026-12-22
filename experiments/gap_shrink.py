"""T-617. Can a unilateral buzz flag forecast a smaller vertical rate gap?"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from math import isfinite
from pathlib import Path

import numpy as np
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S160W Supplementary_data.Rdata")
    d = rdata.read_rda(path)
    tags = defaultdict(dict)
    for k, r in enumerate(d["mtab"].itertuples(), 1):
        tag = r.ind.removeprefix("sw19_")
        t = round(10*r.datetime)
        assert abs(t-10*r.datetime) < .001 and t not in tags[tag]
        tags[tag][t] = (k, r.depth_first, r.fluken, r.BUZZ_pres,
                        d["fitBool_baseline"][k-1])
    print("archive", len(d["mtab"]))
    return tags


def sample(tags):
    positive_first = 0
    for e, (left, right) in PAIRS.items():
        a, b = tags[left], tags[right]
        counts, used, lag = Counter(), set(), Counter()
        grid = np.array(sorted(b))
        for t in sorted(a):
            u = int(grid[np.argmin(abs(grid-t))])
            if abs(t-u) > 300:
                counts["unpaired"] += 1
                continue
            assert u not in used
            used.add(u)
            windows = [[s.get(i+j*600) for j in range(-2, 3)]
                       for s, i in [(a, t), (b, u)]]
            if not all(r and r[4] and isfinite(r[1]) for w in windows for r in w):
                counts["coverage"] += 1
                continue
            if not all(isfinite(f) and f >= 0 and q in (0, 1)
                       for w in windows for _, _, f, q, _ in w[:2]):
                counts["history"] += 1
                continue
            # Order by cue only for attribution. Model features are symmetric.
            p, r = sorted(windows, key=lambda w: -w[1][3])
            if r[1][3]:
                counts["both"] += 1
                continue
            cue = int(p[1][3])
            positive_first += int(cue and p is windows[0])
            counts[cue] += 1
            lag[u-t] += 1
            def rates(w):
                return w[2][1], w[2][1]-w[1][1], w[1][1]-w[0][1], w[1][2], w[0][3]
            x, y = rates(p), rates(r)
            features = [v for i, j in zip(x, y) for v in ((i+j)/2, abs(i-j))]
            X, Y = (w[4][1]-w[3][1] for w in (p, r))
            g, h = features[3], abs(X-Y)
            share = (g-abs(x[1]-Y)+abs(X-y[1])-h)/2
            other = (g-abs(X-y[1])+abs(x[1]-Y)-h)/2
            yield [e, p[2][0], r[2][0], share, h, *features, cue, other]
        print(e, len(a), len(b), "unused right", len(b)-len(used), counts, lag)
    print("positives on first listed tag", positive_first)


def contributions(data, other):
    share, target, gap, cue = data[:, 3], data[:, 4], data[:, 8], data[:, -1]
    for flag in (1, 0):
        keep = cue == flag
        print("flag", flag, "n, narrowed, mean gaps", keep.sum(),
              (target[keep] < gap[keep]).sum(), gap[keep].mean(), target[keep].mean())
        if not flag:
            remainder = gap[keep]-target[keep]-share[keep]
            print("first by subtraction, positive, above tolerance",
                  (remainder > 0).sum(), (remainder > 1e-9).sum())
        for role, values in (("A" if flag else "first", other[keep]),
                             ("B" if flag else "second", share[keep])):
            print(role, "positive, near zero, above tolerance, mean",
                  (values > 0).sum(), (abs(values) <= 1e-9).sum(),
                  (values > 1e-9).sum(), values.mean())


def score(data, cue):
    err = np.empty(len(data))
    slopes = []
    for e in PAIRS:
        test = data[:, 0] == e
        x = data[:, 5:-1]
        if cue is not None:
            x = np.column_stack((x, cue))
        train = x[~test]
        sd = train.std(0)
        z = (x-train.mean(0))/np.where(sd > 0, sd, 1)
        y = data[~test, 4]
        a = z[~test]
        beta = np.linalg.solve(a.T@a + np.eye(a.shape[1]), a.T@(y-y.mean()))
        slopes.append(beta[-1])
        err[test] = abs(data[test, 4]-y.mean()-z[test]@beta)
    return err, np.array(slopes)


def run(data, rows):
    group, first, second, share, target = data.T[:5]
    gap, older, cue = data[:, 8], data[:, 10], data[:, -1]
    base, _ = score(data, None)
    full, slopes = score(data, cue)
    persist = abs(target-gap)
    bands = np.digitize(gap, [10, 30])
    blocks = []
    def means(v):
        return np.array([v[group == e].mean() for e in PAIRS])
    for e in PAIRS:
        for b in range(3):
            blocks.append(np.flatnonzero((group == e) & (bands == b)))
        pos = (group == e) & (cue == 1)
        stable = (group == e) & (gap >= older)
        print(e, "positive, narrower, B+, B+ without narrowing", pos.sum(),
              sum(pos & (target < gap)), sum(pos & (share > 0)),
              sum(pos & (share > 0) & (target >= gap)),
              "stable n/gain", stable.sum(), (base-full)[stable].mean())
    print("persistence baseline cue slopes", means(persist), means(base),
          means(full), slopes)
    gain = means(base-full)
    print("gain", gain, gain.mean(), gain.mean()/means(base).mean(),
          "drop one score", (gain.sum()-gain)/3)
    rng = np.random.default_rng(612)
    null = []
    for _ in range(499):
        fake = cue.copy()
        for idx in blocks:
            if len(idx) > 1:
                fake[idx] = np.roll(cue[idx], rng.integers(1, len(idx)))
        null.append(means(base-score(data, fake)[0]).mean())
    print("null median p95 >=observed", np.quantile(null, [.5, .95]),
          sum(null >= gain.mean()))
    if rows:
        for row in zip(group, first, second, cue, older, gap, target, share, base, full):
            print("case", *map(float, row))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    records = np.array(list(sample(read(args.file))), dtype=float)
    data = records[:, :-1].copy()
    contributions(data, records[:, -1])
    run(data, args.rows)
