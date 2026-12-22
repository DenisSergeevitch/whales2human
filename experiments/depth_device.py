"""T-863. Same-whale feeding flags and next-minute signed depth changes."""
import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
from pathlib import Path

import numpy as np
import rdata

PIN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
TRAIN = ("241a", "241b", "244a", "245a")
PAIRS = ("248a", "248b", "250a", "250b")
STEP = 60000


@dataclass
class Tag:
    time: np.ndarray
    row: np.ndarray
    depth: np.ndarray
    buzz: np.ndarray
    mask: np.ndarray


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Check S160W release")
    src = rdata.read_rda(path)
    m = src["mtab"].copy()
    m["row"] = np.arange(1, len(m)+1)
    m["mask"] = src["fitBool_exposures"] | src["fitBool_baseline"]
    data = {}
    for key in TRAIN + PAIRS:
        g = m[m.ind == "sw19_"+key].sort_values("datetime")
        t = np.rint(g.datetime.to_numpy()*1000).astype(np.int64)
        assert len(t) > 4 and np.all(np.diff(t) == STEP)
        d, y = g[["depth_first", "BUZZ_pres"]].to_numpy(float, na_value=np.nan).T
        data[key] = Tag(t, g.row.to_numpy(), d, y, g["mask"].to_numpy(bool))
        print("tag", key, "rows", len(t), "study mask", int(g["mask"].sum()))
    assert max(data[k].time[-1] for k in TRAIN) < min(data[k].time[0] for k in PAIRS)
    return data


def samples(b):
    # The target is never needed to build the design.
    i = np.arange(4, len(b.time)-1)
    good = np.isin(b.buzz[i[:, None]-np.arange(1, 5)], [0, 1]).all(axis=1)
    finite = np.isfinite(b.depth[i[:, None]+np.arange(-3, 2)]).all(axis=1)
    print(" B rows, first four, no follow-up, bad depths, bad flags, kept",
          len(b.time), 4, 1, sum(~finite), sum(finite & ~good), sum(good & finite))
    return i[finite & good]


def features(b, i):
    d = b.depth
    v, u, w = [(d[i-j]-d[i-j-1])/100 for j in range(3)]
    z = d[i]/1000
    return np.column_stack((np.ones(len(i)), z, z*z, v, u, w, abs(v), v*abs(v), v*z,
                            d[i] <= 10, d[i] <= 100, b.buzz[i-2], b.buzz[i-3], b.buzz[i-4]))


def add(x, y):
    return np.column_stack((x, y, y*x[:, 3], y*abs(x[:, 3])))


def ridge(x, y):
    reg = np.eye(x.shape[1])
    reg[0, 0] = 0
    return np.linalg.solve(x.T @ x + reg, x.T @ y)


def fit(data):
    examples = []
    for key in TRAIN:
        b = data[key]
        i = samples(b)
        examples.append((features(b, i), b.buzz[i-1], b.depth[i+1]-b.depth[i]))
    x, flag, y = map(np.concatenate, zip(*examples))
    base, full = ridge(x, y), ridge(add(x, flag), y)
    print("train", len(y), "latest slopes", full[-3:])
    return base, full


def evaluate(a, b, ix, weights, shift=0, guard=0, label="main", details=False,
             rejoin=False, stale=False):
    # Latest completed A interval. The second latest is needed for the guard.
    ends = a.time + STEP + shift + (STEP if rejoin else 0)
    j = np.searchsorted(ends, b.time[ix], side="right")-1
    in_range = (j >= 1) & (stale | (b.time[ix]-ends[-1] < STEP))
    i, j = ix[in_range], j[in_range]
    valid = np.isin(a.buzz[j], [0, 1]) & np.isin(a.buzz[j-1], [0, 1])
    i, j = i[valid], j[valid]
    elapsed = b.time[i]-ends[j]
    assert ((elapsed >= 0) & (stale | (elapsed < STEP))).all()
    age = elapsed + (STEP if guard and not rejoin else 0)
    print(label, "A coverage drop", sum(~in_range), "bad A flags", sum(~valid),
          "age ms", (int(age.min()), int(age.max())) if stale
          else dict(Counter(age.tolist())))
    x = features(b, i)
    base, full = weights
    y = b.depth[i+1]-b.depth[i]
    own, other = b.buzz[i-1-guard], a.buzz[j if rejoin else j-guard]
    old = b.buzz[i-2-guard]
    same = own == other
    p, q, r = [add(x, f) @ full for f in (own, other, old)]
    np.testing.assert_array_equal(p[same], q[same])
    mix = p + (r-p)*np.minimum(elapsed, STEP)/STEP
    pred = np.column_stack((np.zeros(len(i)), x[:, 3]*100, x @ base, p, q, r, mix))
    errors = abs(pred-y[:, None])

    def summary(key, which):
        if not which.any():
            print(label, key, "empty")
            return
        mae = errors[which].mean(axis=0)
        print(label, key, len(i[which]), "flag disagreements", sum(~same[which]),
              "MAE", *[f"{v:.6f}" for v in mae], "own and other gain",
              *[f"{v:.6f}" for v in (mae[2]-mae[3:5])])

    summary("all", np.ones(len(i), dtype=bool))
    if label != "main":
        return
    summary("disagree", ~same)
    summary("mask", b.mask[i])
    summary("thin", i % 5 == 0)
    block = (b.time[i]-b.time[0])//(120*STEP)
    for k in np.unique(block):
        summary("omit-"+str(k), block != k)
    worst = {int(np.argmax(errors[:, 4]-errors[:, k])) for k in (2, 3)}
    for n, (bi, aj) in enumerate(zip(i, j)):
        if details or n in worst:
            print("case", b.row[bi], b.row[bi+1], b.row[bi-1], a.row[aj],
                  int(own[n]), int(other[n]), f"{y[n]:.6f}",
                  *[f"{v:.6f}" for v in pred[n]], "excess vs base and own",
                  *[f"{v:.6f}" for v in (errors[n, 4]-errors[n, 2:4])])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = read(args.path)
    weights = fit(data)
    print("MAE order zero last base own other old mix")
    for src, dst in zip(PAIRS, ("248b", "248a", "250b", "250a")):
        print("cue", src, "depth", dst)
        a, b = data[src], data[dst]
        ix = samples(b)
        evaluate(a, b, ix, weights, details=args.details)
        evaluate(a, b, ix, weights, guard=1, label="guard")
        # Post-score checks of two alternative coverage conventions.
        evaluate(a, b, ix, weights, guard=1, label="guard-rejoin", rejoin=True)
        evaluate(a, b, ix, weights, label="carry-past-end", stale=True)
        for delta in (-1000, 1000):
            evaluate(a, b, ix, weights, shift=delta, label=f"delta{delta}")


if __name__ == "__main__":
    main()
