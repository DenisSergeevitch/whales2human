"""Independent primary recount after score.py verifies inputs. No study imports."""

import csv
import itertools
import math
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median, pstdev

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [
    ("sw14_119a", "sw14_119b", 187017),
    ("sw15_061b", "sw15_061c", 383384),
    ("sw15_078a", "sw15_078b", 122422),
    ("sw15_090a", "sw15_090b", 144972),
    ("sw15_091a", "sw15_091b", 201147),
]
NS = 10**9


def read_marks(path, pairs):
    tags = {tag: [] for a, b, _ in pairs for tag in (a, b)}
    with open(path) as f:
        next(f)
        for line in f:
            _, sec, tag, depth = line.split()
            tag = tag.strip('"')
            if tag in tags:
                t = round(Decimal(sec) * NS)
                tags[tag].append((t, math.isfinite(float(depth.replace("NA", "nan")))))
    return tags


def read_blocks(marks, pairs, phase):
    offsets = {a: 0 for a, _, _ in pairs}
    offsets.update({b: cs * 10**7 for _, b, cs in pairs})
    blocks = defaultdict(lambda: [[], [], []])
    for tag, rows in marks.items():
        for tick, finite in rows:
            t = tick + offsets[tag] - phase * NS
            block, part = divmod(t, 40 * NS)
            if block >= 0 and part < 30 * NS:
                blocks[tag, block][part // (10 * NS)].append(t if finite else None)
    return blocks


def valid(bins):
    for marks in bins:
        if len(marks) < 6 or None in marks:
            return False
        marks.sort()
        if marks[-1] - marks[0] < 6 * NS:
            return False
        if any(not NS // 4 <= v - u <= 3 * NS // 2 for u, v in itertools.pairwise(marks)):
            return False
    return True


def copied(x, y, strict=False):
    x, y = list(itertools.chain(*x)), list(itertools.chain(*y))
    minimum, divisor = (3, 10) if strict else (4, 5)
    n = max(minimum, math.ceil(min(len(x), len(y)) / divisor))
    dt = sorted(a - b for a in x for b in y if abs(a - b) <= 3 * NS)
    return any(b - a <= 4000000 for a, b in zip(dt, dt[n - 1 :]))


def pressure(tag, folder, wear, faults):
    sensor = loadmat(Path(folder) / (tag + "prh10.mat"), variable_names=["p", "fs"])
    assert sensor["fs"].item() == 10
    p = sensor["p"].ravel()
    for r in faults:
        if tag == r["tag"]:
            p[round(float(r["start_s"]) * 10) : round(float(r["end_s"]) * 10) + 1] = np.nan

    def trace(start, length):
        # Centiseconds in this implementation.
        if tag == "sw15_091a" and start + length >= 643200:
            if start <= 644323:
                return None
            start -= 1123
            if math.ceil(start / 10) - 5 < 64320:
                return None
        on, off = wear[tag]
        first = math.ceil(start / 10) - 5
        if first < (on + 30) * 10 or start + length > (off - 30) * 100:
            return None
        values = []
        for i in range(first, first + length // 10 + 1, 50):
            window = p[i : i + 5]
            if len(window) != 5 or not np.isfinite(window).all():
                return None
            values.append(float(sorted(window)[2]))
        return values

    return trace


def measurements(bins, z):
    out = []
    for k, clicks in enumerate(bins):
        gaps = [v - u for u, v in itertools.pairwise(clicks)]
        g = [gap / NS for gap in gaps]
        half = len(g) // 2
        out.extend(
            [
                z[k + 1],
                z[k + 1] - z[k],
                len(clicks),
                sum(g),
                math.log(median(g)),
                pstdev(map(math.log, g)),
                math.log(median(gaps[:half]) / median(gaps[-half:])),
            ]
        )
    return out


def rebuild(path, folder, shift=0, strict=False, *, phase=0, marks=None, ratios=None, deployments=PAIRS):
    pairs = [(a, b, cs + 100 * shift) for a, b, cs in deployments]
    bins = read_blocks(read_marks(path, pairs) if marks is None else marks, pairs, phase)
    with (ROOT / "behaviour-labels/deployments.csv").open() as f:
        wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(f)}
    with (ROOT / "pressure-faults/faults.csv").open() as f:
        faults = list(csv.DictReader(f))
    for day, (left, right, offset) in enumerate(pairs):
        readers = [pressure(tag, folder, wear, faults) for tag in (left, right)]
        for block in sorted(k for tag, k in bins if tag == left and (right, k) in bins):
            pair = [bins[tag, block] for tag in (left, right)]
            if not all(map(valid, pair)) or copied(*pair, strict=strict):
                continue
            starts = [block * 4000 + 100 * phase, block * 4000 + 100 * phase - offset]
            past = [r(u, 3000) for r, u in zip(readers, starts)]
            if None in past:
                continue
            z = [p[::2] for p in past]
            for j in (0, 1):
                later = readers[j](starts[j] + 3000, 1000)
                if later is None:
                    continue
                a = z[1 - j][-1]
                d = [abs(a - v) for v in z[j]]
                y = d[-1] - abs(a - later[-1])
                h = d[-1] - abs(a - 2 * z[j][-1] + z[j][-2])
                caller = measurements(pair[1 - j], z[1 - j])
                s = np.sign(caller[13])
                caller[13] = abs(caller[13])
                x = [d[-1], h, *[u - v for u, v in itertools.pairwise(d)]]
                x += measurements(pair[j], z[j]) + caller
                if ratios is not None:
                    gaps = [v - u for u, v in itertools.pairwise(pair[1 - j][1])]
                    half = len(gaps) // 2
                    ratios.append((median(gaps[:half]), median(gaps[-half:])))
                yield day, j, block, x, s, h, y


def weights_for(day, side):
    return np.array(
        [1 / (8 * (1 + (d >= 3)) * sum((day == d) & (side == j))) for d, j in zip(day, side)]
    )


def predict(day, x, h, y):
    f = h.copy()
    group = np.minimum(day, 3)
    for k in range(4):
        fit = group != k
        sd = x[fit].std(0)
        z = (x - x[fit].mean(0)) / np.where(sd > 0, sd, 1)
        # Solve the augmented least-squares problem, including the intercept.
        design = np.column_stack((np.ones(len(day)), z))
        penalty = math.sqrt(10) * np.eye(design.shape[1])[1:]
        beta = np.linalg.lstsq(
            np.vstack([design[fit], penalty]), np.r_[(y - h)[fit], np.zeros(len(sd))], rcond=None
        )[0]
        f[~fit] += design[~fit] @ beta
    return f


def capped(d, f, s, y, weights):
    """Minimize the clipped error between every pair of changes in active rows."""
    assert np.all(y <= d)

    def loss(step):
        return weights @ (np.minimum(d, f + step * s) - y) ** 2

    crossings = (d - f) * s  # signs are 0 or ±1
    edges = np.unique(np.r_[0, crossings[crossings > 0], np.inf])
    best = (loss(0), 0)
    for left, right in itertools.pairwise(edges):
        # Active immediately to the right of left, even at tied breakpoints.
        active = ((s > 0) & (crossings > left)) | ((s < 0) & (crossings <= left))
        if active.any():
            step = np.average((s * (y - f))[active], weights=weights[active])
            step = np.clip(step, left, right)
            best = min(best, (loss(step), step))
        best = min(best, (loss(left), left))
    print("above cap history, step", (f > d).sum(), (f + 0.5 * s > d).sum())
    print(
        "capped MSE history, step, best step size, best gain %",
        loss(0),
        loss(0.5),
        best[1],
        100 * (1 - best[0] / loss(0)),
    )


def timing(tag, rows):
    """Unadjusted approach contrasts, using A10 as the target before the cue."""
    side, sign, x, y = map(np.array, zip(*rows))
    b10, b0, a10 = x[:, 5], x[:, 5] - x[:, 6], x[:, 26]
    approach = np.column_stack((abs(a10 - b0) - abs(a10 - b10), x[:, 4], y))
    for label, keep in [("both", side >= 0), ("first", side == 0), ("second", side == 1)]:
        short, long = [approach[keep & (sign == s)] for s in (1, -1)]
        print("timing", tag, label, len(short), len(long),
              short.mean(0) - long.mean(0) if len(short) and len(long) else "unsupported")


def verify(rows, expected):
    day, side, block, x, s, h, y = map(np.array, zip(*rows))
    f = predict(day, x, h, y)
    weights = weights_for(day, side)
    assert np.isclose(weights.sum(), 1)
    moved = s.copy()
    for d, j in itertools.product(range(5), range(2)):
        q = (day == d) & (side == j)
        moved[q] = np.roll(s[q], 1)
    mse = [weights @ (p - y) ** 2 for p in (h, f, f + 0.5 * s, f - 0.5 * s, f + 0.5 * moved)]
    worst = np.argmax((f + 0.5 * s - y) ** 2 - (f - y) ** 2)
    print("counts", np.bincount(day), "tightening", int(sum(s > 0)))
    print("MSE", *(f"{v:.7f}" for v in mse))
    print("largest harm", day[worst], side[worst], block[worst] * 40, round(float(y[worst]), 6))
    capped(x[:, 0], f, s, y, weights)
    assert len(day) == expected[0]
    np.testing.assert_allclose(mse, expected[1:], atol=1e-7, rtol=0)
    if len(day) == 714:
        assert np.bincount(day).tolist() == [140, 174, 56, 206, 138]
        for d, (tag, _, _) in enumerate(PAIRS):
            m = day == d
            timing(tag, zip(side[m], s[m], x[m], y[m]))
        cross = weights @ (s * (y - f))
        assert np.isclose(cross**2 / (weights @ (s * s)), 0.0116165, rtol=0, atol=1e-7)
        assert np.sum(abs(y - f - 0.5 * s) < abs(y - f)) == 336

    return dict(zip(zip(day, side, block), zip(s, y - f)))


def sign_check(path, folder):
    nominal = verify(
        rebuild(path, folder), [714, 6.2556692, 5.9283951, 6.0706154, 6.2861749, 6.2374587]
    )
    early = verify(
        rebuild(path, folder, -2), [705, 7.0997842, 6.7557588, 7.1343737, 6.8771438, 7.0809966]
    )
    late = verify(
        rebuild(path, folder, 2), [712, 7.1103802, 6.6611920, 6.7720184, 7.0503656, 7.0087886]
    )
    verify(
        rebuild(path, folder, strict=True),
        [602, 6.3353140, 6.0118376, 6.1254459, 6.3982293, 6.3186094],
    )
    keys = sorted(nominal.keys() & early.keys() & late.keys())
    day, side, _ = np.array(keys).T
    weights = weights_for(day, side)
    matrix, errors = np.array([[run[k] for k in keys] for run in (nominal, early, late)]).transpose(
        2, 0, 1
    )
    signs, residual = matrix[0], errors[0]
    assert (matrix[:, side == 1] == signs[side == 1]).all() and (side == 1).sum() == 306
    np.testing.assert_allclose(
        (matrix * errors) @ weights, [0.12017555, -0.08330590, 0.15870614], atol=1e-7, rtol=0
    )
    changed = np.sum(matrix != signs, axis=1)
    product = matrix @ (weights * residual)
    print("common", len(keys), "changed", changed, "sign only", product)
    assert len(keys) == 612 and changed.tolist() == [0, 106, 93]
    np.testing.assert_allclose(product, [0.12017555, -0.04507475, 0.14413748], atol=1e-7, rtol=0)


if __name__ == "__main__":
    sign_check(*sys.argv[1:])
