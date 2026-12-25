"""Independently reconstruct T-337 decisions, predictions and monotone bounds."""
import argparse
from bisect import bisect_left
import csv
from decimal import Decimal
from itertools import accumulate, product
from math import dist, fsum, log
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.optimize import nnls

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage_inputs import checked  # share only file verification


def records(path, tag):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            if row["REC"].startswith("sw"+tag):
                v = [Decimal(row["TsTo"])]
                for j in range(1, min(4 if "Tag" in row else 99, int(row["nClicks"]))):
                    v.append(Decimal(row[f"ICI{j}"]))
                yield i, row, v


def select(files, tag):
    calls = list(records(files["S01"], tag))
    labels = list(records(files["S19A"], tag))
    starts = [(v[0], r["Whale"] == "1") for _, r, v in calls]
    clicks = [(time, i) for i, _, seq in calls for time in accumulate(seq)]
    possible = sorted((sum(v[:4]), i, v[:4]) for i, r, v in calls if
                      r["Whale"] != "1" and len(v) >= 4 and
                      min(v[1:4]) >= Decimal(".015") and sum(v[1:4]) <= 2)
    prev = -100
    for t, i, v in possible:
        if t-prev < Decimal("2.6"):
            continue
        pairs = [(j, r) for j, r, u in labels if len(u) == 4 and abs(u[0]-v[0]) <= Decimal(".00001") and
                 max(map(abs, (a-b for a, b in zip(u, v)))) <= Decimal(".00001")]
        if len(pairs) != 1:
            continue
        j, r = pairs[0]
        if int(r["Whale"]) < 2 or int(r["IDN"]) or float(r["Focal"] or int(tag != "133b")):
            continue
        near = [u for u, idx in clicks if i != idx and v[0]-Decimal(".002") <= u <= t]
        if any(abs(a-b) <= Decimal(".002") for a in accumulate(v) for b in near):
            continue
        if any(v[0]-1 <= q[0] < v[0] and end <= t and
               max(abs(v[z]-q[z]) for z in range(1, 4)) <= Decimal(".002")
               for end, _, q in possible):
            continue
        prev = t
        recent = [b for u, b in starts if v[0]-10 <= u < v[0]]
        yield i, j, t, [recent.count(True), recent.count(False)], v[1:]


def rebuild(files, tag):
    # Check that the spacing-only selection needed no coverage exclusions.
    mat = loadmat(files[tag], variable_names=["p", "A", "fs", "pitch"], squeeze_me=True)
    hz = Decimal(str(mat["fs"]))
    n = int(2*hz)
    xyz, p, pitch = mat["A"], mat["p"], mat["pitch"]
    stop = {"114b": 23360, "119b": 31590, "061b": 26800, "085a": 34230, "133b": 16309}

    def motion(end):
        power = fsum(dist(xyz[k], xyz[k-1])**2 for k in range(end-n+1, end+1))
        return .5*log(max(power/n, 1e-12))

    keys, features, target = [], [], []
    for i, j, t, prior, (a, b, c) in select(files, tag):
        k = int(t*hz)
        last = k + round(hz/2) + n
        if (k-3*n < (2343 if tag == "133b" else 0)*hz or
                last >= min(len(p), stop.get(tag, len(p))*hz)):
            raise ValueError(f"Coverage at {i}")
        now = motion(k)
        x = max(0., 1 - float(2*c/(a+b)))
        keys.append((i, j, int(t//300)))
        vector = [now, motion(k-n), motion(k-2*n), p[k], pitch[k]]
        for delta in (n, 3*n):
            vector.extend([s[k]-s[k-delta] for s in (p, pitch)])
        features.append([*vector, *prior, log(float(a)), log(float(b)), x])
        target.append(motion(last)-now)
    return keys, np.array(features), np.array(target)


def predict(training, test, width):
    x = np.concatenate([v[:, :width] for _, v, _ in training])
    y = np.concatenate([v for _, _, v in training])
    weights = np.concatenate([np.ones(len(v))/len(v) for _, _, v in training])
    center = np.average(x, axis=0, weights=weights)
    sd = np.sqrt(np.average((x-center)**2, axis=0, weights=weights))
    sd[sd < 1e-12] = 1
    root = np.sqrt(weights/weights.sum())
    design = np.column_stack([np.ones(len(y)), (x-center)/sd])
    penalty = np.eye(width+1)[1:] * np.sqrt(.1)
    matrix = np.vstack((design*root[:, None], penalty))
    coef = np.linalg.lstsq(matrix, np.r_[y*root, np.zeros(width)], rcond=None)[0]
    return coef[0] + ((test[:, :width]-center)/sd) @ coef[1:]

def read(path):
    cases = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith("case ") or line.startswith("case tag "):
            continue
        _, tag, i, j, block, *numbers = line.split()
        key = tag, int(i), int(j), int(block)
        if key in cases:
            raise ValueError(f"Repeated case {key}")
        cases[key] = list(map(float, numbers))
    return cases


def count_shifts(keys, x, residual):
    # Enumerate alternating blocks in separate lists. Squared adjustments
    # cancel, so only the inner product with the residual matters.
    ids = [k[2] for k in keys]
    options = []
    for block in sorted(set(ids)):
        indices = [i for i, b in enumerate(ids) if b == block]
        options.append([fsum(residual[i]*x[j] for i, j in
                             zip(indices, indices[s:]+indices[:s]))
                        for s in range(len(indices))])
    target = fsum(g[0] for g in options)-len(x)*1e-12/(2*log(1.25))
    right = sorted(map(fsum, product(*options[1::2])))
    left = list(map(fsum, product(*options[::2])))
    total = sum(len(right)-bisect_left(right, target-a) for a in left)
    return total, len(left)*len(right)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("cases", type=Path)
    parser.add_argument("--calf", action="store_true")
    args = parser.parse_args()
    adults = "114b 119b 061b 085a 090a".split()
    young = "133b" if args.calf else "078c"
    tags = adults + [young]
    files = checked(args.directory, tags)
    data = {t: rebuild(files, t) for t in tags}
    cases = read(args.cases)
    for tag, (keys, z, y) in data.items():
        train = [data[d] for d in adults if d != tag]
        history = predict(train, z, 13)
        common = predict(train, z, 14)
        x = z[:, -1]
        extra = common - x*log(1.25)
        gain = (common-y)**2 - (extra-y)**2
        results = np.column_stack((x, y, history, common, extra, gain))
        for key, expected in zip(keys, results):
            actual = cases.pop((tag, *key))
            np.testing.assert_allclose(actual, expected, atol=6e-9, rtol=0, err_msg=str(key))
        print(tag, len(keys), "gain %.9f" % gain.mean())
        if tag == young:
            # Independently refit without the three histories flagged by credit_audit.
            audited = []
            for rows, features, outcomes in train:
                keep = [i not in (2095, 2097, 2262) for i, _, _ in rows]
                audited.append((None, features[keep], outcomes[keep]))
            residual = predict(audited, z, 14)-y
            print("credit audit MSEs %.9f %.9f" %
                  (np.mean(residual**2), np.mean((residual-x*log(1.25))**2)))
            # Every nondecreasing reduction is a nonnegative sum of upward steps.
            design = (x[:, None] >= np.unique(x[x > 0])).astype(float)
            steps, remaining = nnls(design, common-y)
            bound = np.mean((common-y)**2) - remaining**2/len(y)
            print("best monotone gain %.9f, positive steps" % bound, sum(steps > 1e-10))
            for residual in (common-y, -y):
                print("exact rotations (hits, total)", count_shifts(keys, x, residual))
            for b in sorted({k[2] for k in keys}):
                keep = np.array([k[2] != b for k in keys])
                remaining_keys = [k for k in keys if k[2] != b]
                hits, total = count_shifts(remaining_keys, x[keep], -y[keep])
                print("persistence without block", b, hits, "/", total, "%.6f" % (hits/total))
    if cases:
        raise ValueError(f"Unexpected rows: {list(cases)[:5]}")


if __name__ == "__main__":
    main()
