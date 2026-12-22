"""T-408. Independent recount and refit against the --details output.

No imports from the forecast. Rebuild timing from CSV strings, solve joint
regressions at the actual anchor, and physically reverse pairs for each swap.
"""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import atan2, cos, log, pi, sin
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EARLY = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
                 [30625, 23360, 31590, 26800, 35570, 34230, 32455]))  # buffered
LATE = "091a 097a 100b 103a 115b 133a 134a".split()
S = 1_000_000_000


def verify_file(path):
    lists = ["inputs.sha256", "recipient-pace.sha256"]
    digest = sha256(path.read_bytes()).hexdigest()
    for name in lists:
        for line in (Path(__file__).resolve().parents[1] / name).read_text().splitlines():
            h, file = line.split()
            if h == digest and Path(file).name == path.name:
                return path
    raise ValueError(path.name)


def recount(root, tag, records):
    starts, clicks, calls = [], [], []
    for row, r in enumerate(records, 2):
        if r["Tag"] != "sw" + tag:
            continue
        t = round(S * Fraction(r["TsTo"]))
        starts.append(t)
        calls.append((t, row, r["Focal"]))
        clicks.append(t)
        for k in range(min(40, int(r["nClicks"]) - 1)):
            step = round(S * Fraction(r["ICI" + str(k + 1)] or "0"))
            if step < 1:
                break
            clicks.append(clicks[-1] + step)
    on, marks = np.sort(starts), np.sort(clicks)
    file, = (root / "S06").glob("sw*_" + tag + "prh*.mat")
    d = loadmat(verify_file(file), variable_names=["pitch", "p", "fs"])
    fs = d["fs"].item()
    stop = round(EARLY[tag] * fs) if tag in EARLY else None
    depth, pitch = d["p"].ravel()[:stop], d["pitch"].ravel()[:stop] * (180 / pi)
    clock = np.arange(len(pitch), dtype=np.int64) * int(S / fs)

    def wave(u, y, f):
        theta = u * (2 * pi * f)
        matrix = np.array([np.ones_like(u), u, np.cos(theta), np.sin(theta)]).T
        beta, error, *_ = np.linalg.lstsq(matrix, y, rcond=None)
        return error.item(), f, beta[2:]

    def before(t):
        left, mid, stop = clock.searchsorted([t - 12 * S, t - 5 * S, t])
        y = pitch[left:stop]
        if (len(y) != round(12 * fs) or t > clock[-1] + int(S / fs)
                or not np.isfinite(y).all() or not np.isfinite(depth[left:stop]).all()):
            return "coverage"
        u = (clock[left:stop] - t) / S
        raw = np.linalg.lstsq(np.stack([u, np.ones_like(u)], axis=1), y, rcond=None)[1].item()
        error, f, ab = min(wave(u, y, i / 100) for i in range(15, 41))
        amp = np.linalg.norm(ab)
        if amp < 1 or raw <= 1e-20 or error > raw / 2:
            return "rhythm"
        previous = on[(on >= t - 30 * S) & (on < t)]
        return np.array([*ab / amp, f, log(amp), 1 - error / raw, y.mean(), depth[stop - 1],
                         (depth[stop - 1] - depth[mid - 1]) / 5,
                         log(1 + len(previous)), (t - previous[-1]) / S if len(previous) else 30])

    def after(t, x):
        start = t + S // 2
        end = Fraction(start) + Fraction(S * 100, round(x[2] * 100))
        if end > int(clock[-1]) + int(S / fs):
            return None
        a, b = clock.searchsorted([start, -(-end.numerator // end.denominator)])
        y = pitch[a:b]
        if np.isfinite(y).all():
            ab = wave((clock[a:b] - t) / S, y, x[2])[2]
            return ab / max(1, np.linalg.norm(ab))

    reserved, kept, statuses = [], {}, {}
    for t, row, role in sorted(calls):
        if role != "0.0":
            statuses[row] = "focal" if role == "1.0" else "unknown"
        elif ((marks >= t - S // 500) & (marks <= t)).sum() > 1:
            statuses[row] = "conflict"
        elif np.any((on >= t - S) & (on < t)):
            statuses[row] = "recent"
        elif isinstance(x := before(t), str):
            statuses[row] = x
        elif any(abs(t - r) < 8 * S for r in reserved):
            statuses[row] = "spacing"
        else:
            reserved.append(t)
            options = []
            for step in range(40, 361):
                u = t - step * (S // 2)
                if (any(abs(u - r) < 8 * S for r in reserved)
                        or np.any((on >= u - S) & (on <= u))
                        or np.any((marks >= u - S // 500) & (marks <= u))):
                    continue
                z = before(u)
                if isinstance(z, str):
                    continue
                a = atan2(x[1], x[0]) - atan2(z[1], z[0])
                dist = abs(x - z)
                limits = [abs(atan2(sin(a), cos(a))) * 3 / pi, dist[2] * 20,
                          dist[3] / log(3), dist[6] / 40, dist[7] / .75]
                if max(limits) <= 1 + 1e-12:
                    options.append((sum(limits) + dist[4] + dist[5] / 20 + dist[8], step, z))
            if not options:
                statuses[row] = "unmatched"
                continue
            _, step, z = min(options)
            u = t - step * (S // 2)
            reserved.append(u)
            y = (after(t, x), after(u, z))
            if any(value is None for value in y):
                statuses[row] = "missing"
            else:
                kept[row] = (step / 2, np.stack((x, z)), np.stack(y))
    print("recount", tag, len(calls), len(clicks), len(kept), "pairs", flush=True)
    return kept, statuses


def refit(training, test):
    weights = np.concatenate([np.full(len(x) * 2, 1 / (2 * len(training) * len(x)))
                              for x, _ in training])
    x = np.concatenate([x for x, _ in training]).reshape(-1, 10)
    y = np.concatenate([y for _, y in training]).reshape(-1, 2)
    center = np.average(x, axis=0, weights=weights)
    scale = np.sqrt(np.average((x - center)**2, axis=0, weights=weights))
    scale[scale < 1e-12] = 1

    def design(x):
        return np.column_stack((np.ones(len(x)), (x - center) / scale))

    w = np.sqrt(weights[:, None])
    # Augmented least squares, intercept unpenalized.
    a = np.vstack([w * design(x), np.sqrt(.05) * np.eye(11)[1:]])
    b = np.vstack([w * y, np.zeros((10, 2))])
    coef = np.linalg.lstsq(a, b, rcond=None)[0]
    residual = ((y - design(x) @ coef) * weights[:, None]).reshape(-1, 2, 2)
    d = (residual[:, 0] - residual[:, 1]).sum(axis=0)
    tx, ty = test
    h = (design(tx.reshape(-1, 10)) @ coef).reshape(ty.shape)
    err = np.sum((ty - h)**2, axis=2)
    cue = np.sum((ty - h - [d, -d])**2, axis=2)
    fake = np.sum((ty[:, 1] - h[:, 1] - d)**2, axis=1)
    scores = np.column_stack([np.sum((ty[:, 0] - tx[:, 0, :2])**2, axis=1), err[:, 0],
                              cue[:, 0], err.mean(1), cue.mean(1), err[:, 0] - cue[:, 0],
                              (err - cue).mean(1), err[:, 1] - fake])
    return scores, h, d


def check(root, log, replay):
    lines = [line.split() for line in log.read_text(encoding="utf-8-sig").splitlines()]
    cases = {int(z[2]): z for z in lines if z[0] == "case"}
    vectors = {int(z[2]): z for z in lines if z[0] == "vectors"}
    skipped = {int(z[2]): z[3] for z in lines if z[0] == "skip"}
    path = root / "dswp-2014-2016-retagged-maor-2025.csv"
    with verify_file(path).open(encoding="utf-8-sig", newline="") as stream:
        calls = list(csv.DictReader(stream))
    data, locators, rejects = {}, {}, {}
    for tag in list(EARLY) + (LATE if replay else []):
        kept, reasons = recount(root, tag, calls)
        rejects.update(reasons)
        if kept:
            lag, x, y = zip(*kept.values())
            data[tag] = np.stack(x), np.stack(y)
            locators[tag] = list(kept)
            if tag in (LATE if replay else EARLY):
                for i, row in enumerate(kept):
                    np.testing.assert_equal(lag[i], float(cases[row][4]))
    tests = [k for k in data if k in (LATE if replay else EARLY)]
    np.testing.assert_equal(rejects, skipped)
    np.testing.assert_equal(set(cases), {r for tag in tests for r in locators[tag]})
    np.testing.assert_equal(set(vectors), set(cases))
    null = []
    biggest, wins = 0, 0
    for signs in product([1, -1], repeat=len(tests)):
        flipped = data.copy()
        for tag, step in zip(tests, signs):
            flipped[tag] = tuple(a[:, ::step] for a in data[tag])
        daily = []
        for tag in tests:
            train = [val for k, val in flipped.items() if k != tag and k in EARLY]
            scores, h, d = refit(train, flipped[tag])
            daily.append(scores.mean(axis=0))
            if not null:
                wins += np.sum(scores[:, 5] > 0)
                for i, row in enumerate(locators[tag]):
                    expected = list(map(float, cases[row][5:13]))
                    expected += [float(n) for n in vectors[row][4:] if n not in ("h", "d", "y")]
                    actual = np.r_[scores[i], data[tag][0][i].ravel(), data[tag][1][i].ravel(),
                                   h[i].ravel(), d]
                    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-8)
                    biggest = max(biggest, np.max(abs(actual - expected)))
        null.append(np.mean(daily, axis=0))
    ties = sum(a[6] >= null[0][6] - 1e-12 for a in null)
    stage = "replay" if replay else "development"
    item, = (z for z in lines if z[:2] == ["swaps", stage])
    np.testing.assert_equal([ties, len(null)], [int(item[2]), int(item[4])])
    print("verified", stage, len(rejects), "skipped", wins, "/", len(cases), "wins",
          "max_difference", f"{biggest:.2g}", "swaps", ties, "/", len(null))
    print("losses and gains", *(f"{v:.9f}" for v in null[0]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    check(args.root, args.log, args.replay)
