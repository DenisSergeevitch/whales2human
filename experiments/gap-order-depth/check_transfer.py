"""Recount the two transfer dates from verified files using check.py's implementation."""

import sys
from collections import defaultdict
from decimal import Decimal
from math import isfinite
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import NS, copied, measurements, rebuild, valid

PAIRS = {"sw18_140": 209346, "sw21_215": 1357005}


def model(path, folder):
    _, _, _, x, _, h, y = map(np.array, zip(*rebuild(path, folder)))
    assert x.shape == (714, 47)
    mean, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    design = np.column_stack((np.ones(len(x)), (x - mean) / sd))
    penalty = np.eye(48)[1:] * np.sqrt(10)
    coef = np.linalg.lstsq(np.vstack([design, penalty]), np.r_[y - h, np.zeros(47)], rcond=None)[0]
    return lambda v: v[1] + np.r_[1, (v - mean) / sd] @ coef


def read(path):
    tags = {name + c: [] for name in PAIRS for c in "ab"}
    with open(path) as f:
        next(f)
        for line in f:
            _, seconds, k, z = line.split()
            tag = k.strip('"')
            if tag in tags:
                tags[tag].append((round(Decimal(seconds) * NS), float(z.replace("NA", "nan"))))
    return tags


def blocks(marks, offset):
    out = defaultdict(lambda: [[], [], [], []])
    z = {}
    for t, depth in sorted(marks):
        t += offset
        assert t not in z
        z[t] = depth
        block, part = divmod(t, 40 * NS)
        out[block][part // (10 * NS)].append(t)
    return out, z


def ends(bins, z, i):
    ticks = [bins[0][0]] + [c[-1] for c in bins]
    if max(abs(u - (40 * i + 10 * j) * NS) for j, u in enumerate(ticks)) <= 1.5 * NS:
        return [z[t] for t in ticks]


def recount(tags, name, shift, predict, *, distance=False):
    for a, b, sign in (("a", "b", 1), ("b", "a", -1)):
        first, za = blocks(tags[name + a], 0)
        second, zb = blocks(tags[name + b], sign * (PAIRS[name] + 100 * shift) * 10**7)
        for i in sorted(first.keys() & second.keys()):
            pair = first[i][:3], second[i][:3]
            if not all(map(valid, pair)) or copied(*pair):
                continue
            if any(
                not isfinite(z[t]) for bins, z in zip(pair, (za, zb)) for bin_ in bins for t in bin_
            ):
                continue

            left, right = ends(pair[0], za, i), ends(pair[1], zb, i)
            if not left or not right:
                continue
            caller = measurements(pair[0], left)
            cue = np.sign(caller[13])
            caller[13] = abs(caller[13])
            d = np.abs(left[-1] - np.array(right))
            h = d[-1] - abs(left[-1] - 2 * right[-1] + right[-2])
            x = np.r_[d[-1], h, -np.diff(d), measurements(pair[1], right), caller]
            f = predict(x)
            before = abs(left[1] - right[0]) - abs(left[1] - right[1])
            target = np.nan
            if second[i][3] and second[i][3][-1] >= (40 * i + 38.5) * NS:
                target = d[-1] - abs(left[-1] - zb[second[i][3][-1]])
            yield (a, i), (cue, d[-1] if distance else before, h, f, target)


def verify(tags, name, predict):
    runs = [dict(recount(tags, name, k, predict)) for k in (0, -2, 2)]
    keys = [{k for k, v in run.items() if isfinite(v[-1])} for run in runs]
    common = set.intersection(*keys)
    print(name, "issued, scored, common", len(runs[0]), len(keys[0]), len(common))
    for sample in (runs[0], keys[0]):
        s, pre, *_ = np.array([runs[0][k] for k in sample]).T
        print("pre-cue", pre[s > 0].mean() - pre[s < 0].mean())
    result = []
    for run, sample in [(runs[0], keys[0])] + [(r, common) for r in runs]:
        errors = []
        for a in "ab":
            s, _, h, f, y = np.array([run[k] for k in sorted(sample) if k[0] == a]).T
            errors.append(
                np.mean(
                    (np.array([h, f, f + s / 2, f - s / 2, f + np.roll(s, 1) / 2]) - y) ** 2, axis=1
                )
            )
        result.append(np.mean(errors, axis=0))
    print("nominal, common 0/-2/+2", np.array(result))
    return np.array(result)


if __name__ == "__main__":
    path, folder = sys.argv[1:]
    predict = model(path, folder)
    tags = read(path)
    expected = {
        "sw18_140": [
            [11.5125077, 11.6765157],
            [7.1354274, 7.3711038],
            [6.3519091, 6.5969036],
            [8.2374603, 8.2974885],
        ],
        "sw21_215": [
            [5.0183771, 5.1910455],
            [4.7201872, 4.9341620],
            [3.8570270, 4.0342421],
            [5.6500379, 5.9124836],
        ],
    }
    for name in PAIRS:
        errors = verify(tags, name, predict)
        np.testing.assert_allclose(errors[:, 1:3], expected[name], rtol=0, atol=1e-7)
