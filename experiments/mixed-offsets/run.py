"""T-2648: estimate two clock offsets from three unlabelled lists. See plan.md."""
import argparse
import csv
import hashlib
import sys
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "click-imprint"))
from score import reversed_gaps, source, template, unit, vector

# Reproduce #4287 without depending on its branch.
# A, B, hidden C. Seconds to add to each list to obtain A time.
DATES = [
    ("061", "bca", (0, 3833.84, -4986), (37, 52, 35)),
    ("078", "abc", (0, 1224.22, 2466.84), (66, 74, 65)),
    ("090", "abc", (0, 1449.72, 4789), (131, 142, 135)),
]
# Integers in 50 ms units. Search order resolves tied maxima.
CORRECTIONS = np.array(sorted(range(-100, 101, 2), key=lambda x: (abs(x), x)))
ERRORS = {
    "main": [(8, -50), (-8, 50), (92, 16), (-92, -16)],
    "half-sample": [(25, -75), (-25, 75)],
    "original": [(0, 0)],
}
METHODS = ("raw", "exact", "mixed", "reversed", "without-C")


def inputs(table):
    with table.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == source.edge.SHA256
    path = source.LABELS / "deployments.csv"
    assert hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == source.WEAR
    with path.open(encoding="utf8") as f:
        wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                for r in csv.DictReader(f)}
    tags = ["sw15_" + day + j for day, order, _, _ in DATES for j in order]
    marks = source.next_click.read(table, tags)
    cut = source.next_click.SKIP
    c = "sw15_078c"
    wear[c] = (wear[c][0], cut)
    marks[c] = marks[c][marks[c] <= cut]
    return wear, marks


def split(stream, left, right, spans):
    halves = [[], []]
    mid = (left + right) / 2
    gaps = np.diff(stream)
    for run in np.split(stream, np.flatnonzero((gaps < .25) | (gaps > 1.5)) + 1):
        for t in run[:len(run)//48*48].reshape(-1, 48):
            if t[0] < left + 53 or t[-1] > right - 53:
                continue
            if any(t[0] <= hi and t[-1] >= lo for lo, hi in spans):
                continue
            if t[-1] < mid - 65:
                halves[0].append(t)
            elif t[0] > mid + 65:
                halves[1].append(t)
    return [np.asarray(part) for part in halves]


def match(rows):
    """Greedy eligibility from #4268. Each member keeps its own timing."""
    parts = np.diff(rows[:, [0, 16, 32, 47]], axis=1)
    full = rows[:, -1] - rows[:, 0]
    free = np.ones(len(rows), bool)
    pairs = []
    for i, t in enumerate(rows):
        if not free[i]:
            continue
        js = np.flatnonzero(free & (rows[:, 0] - t[-1] >= 36))
        if not len(js):
            continue
        worst = (np.maximum(parts[js], parts[i]) / np.minimum(parts[js], parts[i])).max(axis=1)
        total = np.maximum(full[js], full[i]) / np.minimum(full[js], full[i])
        valid = (worst <= 1.10) & (total <= 1.05)
        if valid.any():
            j = js[np.argmin(np.where(valid, worst, np.inf))]
            free[[i, j]] = False
            pairs.append((i, j))
    return np.asarray(pairs, dtype=int).ravel()


def panel(tags, offsets, expected, wear, marks):
    streams = [marks[t] + x for t, x in zip(tags, offsets)]
    left = max(max(u[0], wear[t][0] + x) for u, t, x in zip(streams, tags, offsets))
    right = min(min(u[-1], wear[t][1] + x) for u, t, x in zip(streams, tags, offsets))
    chains = [source.edge.bouts(u, v) for u, v in combinations(streams, 2)]
    spans = [(q[0, 0] - 60, q[-1, 0] + 60) for group in chains for q in group]
    print(tags[0][5:8], "overlap seconds", round(right-left, 2), "chains AB AC BC", *map(len, chains))
    blocks = [split(u, left, right, spans) for u in streams]
    ids = [[match(r) for r in halves] for halves in blocks]
    for tag, halves, kept, count in zip(tags, blocks, ids, expected):
        assert min(map(len, halves)) >= 20 and sum(map(len, kept)) == count*2 and count >= 20
        print(tag, "eligible", *map(len, halves), "matched", *map(len, kept))
    return blocks, ids


def acceleration(folder, tag):
    pins = (source.LABELS / "inputs.sha256").read_text().splitlines()
    hashes = {name: h for h, name in map(str.split, pins)}
    path = folder / (tag + "prh10.mat")
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == hashes[path.name]
    data = loadmat(path, variable_names=["A", "fs"], squeeze_me=True)
    assert data["fs"] == 10 and data["A"].shape[1] == 3
    return data["A"].astype(float)


def synthetic(seed, end, halves, offset, pulse):
    raw = np.random.default_rng(seed).standard_normal(((end+50)*10, 3))
    if pulse:
        t = np.concatenate(halves).ravel() - offset
        np.add.at(raw[:, 0], np.floor(t*10 + .5).astype(int), .5)
    return raw


def project(d, t, w, ticks):
    """Batch vector(d, t + tick/20)[0] @ w across the search grid."""
    at = 10*t[None, :] + ticks[:, None]/2
    i = np.floor(at).astype(int)
    f = (at-i)[:, :, None]
    assert i.min() >= 3 and i.max()+2 < len(d)
    windows = np.lib.stride_tricks.sliding_window_view(d, (5, 3))[:, 0].reshape(-1, 15)
    v = windows[i-3]*(1-f) + windows[i-2]*f
    assert np.isfinite(v).all()
    return unit(v).mean(axis=1) @ w


def sides(rows):
    cut = np.median(rows[:, [0, -1]].mean(axis=1))
    return rows[:, -1] < cut-12, rows[:, 0] > cut+12


def fit(mean_scores, error):
    """Simulate d, choose c by observed score alone, return residual d+c."""
    observed = mean_scores[len(mean_scores)//2 + CORRECTIONS[:, None] + error, [0, 1]]
    correction = CORRECTIONS[np.argmax(observed, axis=0)]
    return error + correction


def metrics(scores, labels, residual):
    selected = scores[:, scores.shape[1]//2 + residual, [0, 1]]
    peak = selected.max(axis=1)
    correct, auc = [], []
    for j in (0, 1):
        own = labels == j
        correct.append((selected[own, j] > selected[own, 1-j]).mean())
        diff = peak[own, None] - peak[labels == 2]
        auc.append((diff > 0).mean() + .5*(diff == 0).mean())
    error = np.abs(residual)
    return (error <= 2).mean(), error.mean()/20, np.mean(correct), np.mean(auc)


def evaluate(day, blocks, ids, offsets, sensors, control):
    # Index 0.05 s residuals from -10 to +10 s. Controls need only even ticks.
    grid = np.arange(-200, 201, 2 if control else 1)
    groups = ["main"] if control else list(ERRORS)
    results = {g: [] for g in groups}
    for h in (0, 1):
        lists = [b[h][i[h]] for b, i in zip(blocks, ids)]
        labels = np.repeat(np.arange(3), list(map(len, lists)))
        rows = np.concatenate(lists)
        parts = sides(rows)
        counts = [np.bincount(labels[s], minlength=3) for s in parts]
        assert np.min(counts) >= 5
        print(day, "half", h, "early/late ABC", *counts, "dropped", len(rows)-np.sum(counts))

        values = np.zeros((len(rows), 401, 2))
        reverse = np.zeros_like(values)
        for j, raw in enumerate(sensors):
            d = np.ascontiguousarray(np.diff(raw, 2, axis=0))
            train = blocks[j][1-h] - offsets[j]
            w = template(np.stack([vector(d, t) for t in train]))
            for k in np.flatnonzero(parts[0] | parts[1]):
                t = rows[k] - offsets[j]
                values[k, grid+200, j] = project(d, t, w, grid)
                if not control:
                    reverse[k, grid+200, j] = project(d, reversed_gaps(t), w, grid)

        for side, test in enumerate(parts):
            calibration = parts[1-side]
            means = [values[calibration].mean(axis=0)]
            if not control:
                means += [reverse[calibration].mean(axis=0),
                          values[calibration & (labels != 2)].mean(axis=0)]
            held = values[test]
            for group in groups:
                for pair in ERRORS[group]:
                    error = np.array(pair)
                    residuals = [error, np.zeros(2, int)] + [fit(m, error) for m in means]
                    results[group].append([metrics(held, labels[test], r) for r in residuals])
                    if not control:
                        print(day, "half", h, "test", side, "d", error/20,
                              "residual mixed/reversed/without-C", *(r/20 for r in residuals[2:]))
    return {g: np.mean(v, axis=0) for g, v in results.items()}


def report(label, dates):
    print(label, "method: hit %, MAE s, balanced accuracy %, inside vs C AUC %")
    for group in dates[0]:
        rows = np.array([date[group] for date in dates])
        for name, data in zip([d[0] for d in DATES]+["mean"], [*rows, rows.mean(axis=0)]):
            methods = METHODS if label == "S06" else METHODS[:3]
            for method, row in zip(methods, data, strict=True):
                print(group, name, method, "%.3f %.5f %.3f %.3f" % tuple(row*[100, 1, 100, 100]))
    return np.array([date["main"] for date in dates])


def verdict(observed):
    rows = report("S06", observed)
    gain = rows[:, 2, 2] - rows[:, 0, 2]
    for j, (day, *_) in enumerate(DATES):
        print("omit", day, "gain pp %.3f" % (100*np.delete(gain, j).mean()))
    flips = np.array(list(product((-1, 1), repeat=len(gain))))
    print("date flips", ((flips*gain).sum(axis=1) >= gain.sum()).sum(), "of", len(flips))
    raw, _, mixed, reversed_fit, _ = rows.mean(axis=0)
    original = np.mean([date["original"] for date in observed], axis=0)
    passed = (mixed[0] >= .75 and mixed[0]-reversed_fit[0] >= .25
              and mixed[2]-raw[2] >= .05 and gain.min() > 0
              and original[0, 2]-original[2, 2] <= .02)
    print("Observed checks", passed)


def main(table, folder):
    if not __debug__:
        raise RuntimeError("Enable assertions to verify inputs")
    wear, marks = inputs(table)
    results = {"A": []} if folder else {"noise": [], "pulse": []}
    for i, (day, order, offsets, counts) in enumerate(DATES):
        tags = ["sw15_"+day+j for j in order]
        blocks, ids = panel(tags, offsets, counts, wear, marks)
        for label, rows in results.items():
            if folder:
                sensors = [acceleration(folder, tag) for tag in tags[:2]]
            else:
                sensors = [synthetic(28122040+2*i+j, wear[tag][1], blocks[j], offsets[j],
                                     label == "pulse") for j, tag in enumerate(tags[:2])]
            rows.append(evaluate(day, blocks, ids, offsets, sensors, not folder))
    if folder:
        verdict(results["A"])
    else:
        noise, pulse = [report(k, v).mean(axis=0) for k, v in results.items()]
        passed = (noise[2, 0] <= .20 and abs(noise[2, 2]-.5) <= .10
                  and pulse[2, 0] >= .75 and pulse[2, 2]-pulse[0, 2] >= .10)
        print("Control checks", passed)
        if not passed:
            raise SystemExit("Inconclusive controls. Stop before the sensor test.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("table", type=Path)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--control", action="store_true")
    mode.add_argument("folder", nargs="?", type=Path)
    args = cli.parse_args()
    main(args.table, args.folder)
