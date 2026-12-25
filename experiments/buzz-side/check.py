"""Reconstruct the nominal forecast from the pinned inputs and check every CSV row."""

import csv
import runpy
import sys
from pathlib import Path

import numpy as np


TRAIN = {"199": ("199a", "199b"), "182": ("182a", "182b"), "186": ("186a", "186b")}
TEST = {"241": ("241a", "241b"), "245": ("244a", "245a"),
        "255": ("255b", "255c"), "259": ("259a", "259b")}


def window(tag, target):
    if target < 6 or not tag.base[target-6:target+1].all():
        return
    h = slice(target-6, target-1)
    z, strokes, marks = tag.z[target-6:target], tag.stroke[h], tag.mark[h]
    if z[-1] < 20 or not np.isfinite([*z, *strokes, *marks, tag.mark[target]]).all():
        return
    motion = [z[-1], z[-1]-z[-2], z[-1]-z[0], strokes[-1], sum(strokes)/5]
    return motion, list(marks), tag.mark[target]


def samples(tags, groups):
    keys, x, y, design = [], [], [], []
    for group, (a, b) in groups.items():
        left, right = tags[a], tags[b]
        j = 0
        # Walk forward through the two one-minute grids, consuming all matches
        # before checking eligibility. Two candidates imply a tie at +/-30 s.
        for i, t in enumerate(left.t):
            while j < len(right.t) and right.t[j] < t-300:
                j += 1
            if j == len(right.t) or right.t[j] > t+300:
                continue
            k = j
            j += 1
            l, r = window(left, i), window(right, k)
            if not l or not r:
                continue
            keys.append((group, int(left.row[i]), int(right.row[k])))
            dt = (left.t[i-1] - right.t[k-1])/10
            for (own, flags, outcome), (other, past, _), lag in ((l, r, dt), (r, l, -dt)):
                design.append(own + [flags[-1], flags[-2], sum(flags)] + other
                              + [sum(past[:-1]), past[-2], abs(own[0]-other[0]), lag])
                x.append(flags[-1])
                y.append(outcome)
    return keys, np.array(x).reshape(-1, 2), np.array(y).reshape(-1, 2), np.array(design)


def sigmoid(z):
    return np.exp(-np.logaddexp(0, -z))


def logits(train, labels, test):
    """Solve successive weighted least-squares problems with extra penalty rows."""
    mean, sd = train.mean(axis=0), train.std(axis=0)
    sd[sd < 1e-10] = 1
    a = np.column_stack(((train-mean)/sd, np.ones(len(train))))
    penalty = np.sqrt(10)*np.eye(a.shape[1])[:-1]
    beta = np.zeros(a.shape[1])
    for _ in range(50):
        p = sigmoid(a @ beta)
        w = np.sqrt(p*(1-p))
        matrix = np.vstack((a*w[:, None], penalty))
        residual = np.r_[(labels.ravel()-p)/w, -penalty @ beta]
        step = np.linalg.lstsq(matrix, residual, rcond=None)[0]
        beta += step
        if max(abs(step)) < 1e-10:
            return (((test-mean)/sd) @ beta[:-1] + beta[-1]).reshape(-1, 2)
    raise ArithmeticError("Least squares did not converge")


def forecast(training, testing):
    _, x, y, a = training
    _, observed, _, b = testing
    h = logits(a[:, :8], y, b[:, :8])
    c = logits(a, y, b)
    # Each row of the model for q predicts the other tag's most recent flag.
    contrast = observed[:, ::-1] - sigmoid(logits(a, x[:, ::-1], b))
    update = np.log(1.5)*contrast
    return sigmoid(np.stack([h, c, c+update, h+update], axis=1)), contrast


def compare(path, keys, x, y, probabilities):
    fields = ["xL", "xR", "yL", "yR"] + [f"{m}_{s}" for m in "HCFD" for s in "LR"]
    rows = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = row["group"], int(row["left"]), int(row["right"])
            if key in rows:
                raise ValueError(f"Repeated target {key}")
            rows[key] = [float(row[name]) for name in fields]
    if set(rows) != set(keys) or len(rows) != len(keys):
        raise ValueError(f"Target mismatch: {list(set(rows) ^ set(keys))[:5]}")
    actual = np.array([rows[k] for k in keys])
    np.testing.assert_array_equal(actual[:, :4], np.column_stack((x, y)))
    expected = probabilities.reshape(len(keys), 8)
    np.testing.assert_allclose(actual[:, 4:], expected, rtol=0, atol=1e-9)
    print("Matched targets", len(keys), "max probability error", abs(actual[:, 4:]-expected).max())


def scores(y, p, contrast):
    left, right = p[:, :, 0], p[:, :, 1]
    single = y.sum(axis=1) == 1
    joint = np.prod(np.where(y[:, None, :], p, 1-p), axis=2)
    one = left*(1-right) + right*(1-left)
    side = (left*(1-right)/one)[single]
    slope = ((side[:, 1]-y[single, 0])*(contrast[single, 0]-contrast[single, 1])).mean()
    loss = -np.log(np.where(y[single, :1], side, 1-side)).mean(axis=0)
    return np.r_[loss, -np.log(joint).mean(axis=0),
                 -np.log(np.where(single[:, None], one, joint)).mean(axis=0),
                 slope, slope*np.log(1.5)]


if __name__ == "__main__":
    reader = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-direction/score.py"))
    tags = reader["read"](Path(sys.argv[1]), dev=False)
    training, testing = samples(tags, TRAIN), samples(tags, TEST)
    p, contrast = forecast(training, testing)
    keys, x, y, _ = testing
    compare(Path(sys.argv[2]), keys, x, y, p)
    print("Fit pairs", len(training[0]), "test pairs / singles, H C F D (side, full, count), slopes per log odds and per update")
    results = []
    for group in TEST:
        mask = np.array([k[0] == group for k in keys])
        results.append(scores(y[mask], p[mask], contrast[mask]))
        print(group, mask.sum(), (y[mask].sum(axis=1) == 1).sum(), results[-1])
    print("Equal pairs", np.mean(results, axis=0))
