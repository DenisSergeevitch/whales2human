"""Rebuild the four-date T-429 braking audit. See plan.md for the decision rule."""
import csv
import hashlib
import sys
from collections import Counter
from decimal import Decimal
from math import ceil
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
TAGS = ("sw14_106a", "sw15_085a", "sw15_097a", "sw15_100b")
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
SHIFTS = (0, -5, 5)


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong release: {path.name}")
    return path


def schedule(rows, counts):
    starts, clicks = [], []
    for line, row in rows:
        t = Decimal(row["TsTo"])
        if not t.is_finite():
            raise ValueError(f"Nonfinite onset at {line}")
        starts.append((t, line, int(row["Whale"])))
        clicks.append((t, line))
        for i in range(1, min(29, int(row["nClicks"]))):
            gap = Decimal(row[f"ICI{i}"] or "NaN")
            if not gap.is_finite() or gap <= 0:
                break
            t += gap
            clicks.append((t, line))
    counts.update(rows=len(starts), clicks=len(clicks))
    kept = []
    for t, line, role in sorted(starts):
        if role <= 1:
            counts["role"] += 1
        elif any(j != line and t - Decimal(".10") <= s <= t for s, j in clicks):
            counts["collision"] += 1
        elif kept and t - kept[-1][0] < 5:
            counts["spacing"] += 1
        else:
            kept.append((t, line))
    counts["scheduled"] = len(kept)
    return starts, kept


def features(window, activity):
    # Window runs from k-50 through k+40. Only the diagnostic Z reads k+10.
    pose = Rotation.from_euler("ZYX", window[::10, 1:] * [1, -1, 1])

    def rate(a, b):
        angle = (pose[5 + a].inv() * pose[5 + b]).magnitude()
        return np.log1p(np.degrees(angle) / (b - a))

    prior = [rate(i, i + 1) for i in range(-5, 0)]
    depth = window[:, 0]
    return np.array([1., rate(-2, 0), np.mean(prior), np.log1p(depth[50]),
                     (depth[50] - depth[0]) / 5, *activity,
                     prior[-1] - prior[-2], rate(0, 1) - prior[-1], rate(2, 4) - rate(-2, 0)])


def observation(x, k, starts, samples, changes):
    window = samples[k - 50:k + 41]
    roles = [r for s, _, r in starts if x - 5 <= s < x]
    activity = (roles.count(1), sum(r > 1 for r in roles))
    original = features(window, activity)
    frozen = window.copy()
    frozen[51:] = window[50]
    altered = np.abs(features(frozen, activity) - original) > 1e-10
    changes += [altered[:7].any(), altered[7], altered[8]]
    return original


def pairs(samples, limits, starts, scheduled, shift):
    lo, hi = limits
    counts, changes, out = Counter(), np.zeros(3, int), []
    for t, line in scheduled:
        k = ceil(10 * t) - 1 + shift
        ticks = [k, k - 120]
        failed = None
        for kind, j in zip(("mark", "sham"), ticks):
            if (j - 50 < lo or j >= hi or not np.isfinite(samples[j - 50:j + 1]).all()
                    or samples[j, 0] < 2):
                failed = kind + "_history"
                break
        if not failed:
            for kind, j in zip(("mark", "sham"), ticks):
                if j + 40 >= hi or not np.isfinite(samples[j + 1:j + 41, 1:]).all():
                    failed = kind + "_future"
                    break
        if failed:
            counts[failed] += 1
            continue
        for real, j in zip((1, 0), ticks):
            f = observation(t if real else t - 12, j, starts, samples, changes)
            out.append([*f[:9], real, f[9], line])
    if changes[:2].any():
        raise ValueError("Future leaked into pre-mark features")
    print(" shift", shift, dict(counts), "pairs", len(out) // 2, "changed B/C/Z", *changes)
    return np.array(out).reshape(-1, 12)


def collect(root):
    pins = {n: h for h, n in map(str.split, (HERE / "inputs.sha256").read_text().splitlines())}
    path = verify(HERE / "behaviour-labels/deployments.csv", WEAR)
    with path.open() as f:
        wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(f)}
    name = "S01/sperm-whale-dialogues.csv"
    with verify(root / name, pins[name]).open(newline="") as f:
        data = list(enumerate(csv.DictReader(f), 2))
    panels = {s: {} for s in SHIFTS}
    for tag in TAGS:
        name = f"S06/{tag}prh10.mat"
        fields = ["p", "head", "pitch", "roll"]
        mat = loadmat(verify(root / name, pins[name]), variable_names=fields + ["fs"], squeeze_me=True)
        if mat["fs"] != 10:
            raise ValueError("Expected 10 Hz")
        samples = np.column_stack([mat[key] for key in fields])
        on, off = wear[tag]
        limits = max(120, on + 30) * 10, min((off - 30) * 10, len(samples))
        counts = Counter()
        starts, scheduled = schedule(((i, r) for i, r in data if r["REC"][:6] == "sw" + tag[-4:]), counts)
        print(tag, dict(counts))
        for shift in SHIFTS:
            panels[shift][tag] = pairs(samples, limits, starts, scheduled, shift)
    return panels


# The four models are base, backward derivative, centred derivative, backward + mark.
BASE = list(range(7))
MODELS = [BASE, BASE + [7], BASE + [8], BASE + [7, 9]]


def score(panel, verbose):
    if any(len(x) < 10 for x in panel.values()):
        print("insufficient coverage")
        return
    losses, coefficients = [], []
    for tag, test in panel.items():
        train = np.vstack([rows for other, rows in panel.items() if other != tag])
        predictions, slopes = [], []
        for cols in MODELS:
            beta, _, rank, _ = np.linalg.lstsq(train[:, cols], train[:, 10], rcond=None)
            if rank < len(cols):
                print("rank failure", tag, cols)
                return
            predictions.append(test[:, cols] @ beta)
            slopes.append(beta[-1])
        coefficients.append(slopes[1:])
        err = (np.column_stack(predictions) - test[:, 10, None]) ** 2
        losses.append([err[::2].mean(axis=0), err[1::2].mean(axis=0)])
        if verbose:
            print(tag, "coeff C/Z/mark", np.array(slopes[1:]))
            for origin, yes in (("mark", 1), ("sham", 0)):
                mask = test[:, 9] == yes
                braking = mask & (test[:, 7] < 0)
                print(origin, "MSE", losses[-1][1 - yes], "C<0", braking.sum(),
                      err[braking].mean(axis=0) if braking.any() else "-")
            diff = err[::2, 1] - err[::2, 0]
            print("misses", (diff >= 0).sum(), "worst line", int(test[2 * diff.argmax(), 11]),
                  "excess", diff.max())
    loss = np.array(losses)
    gains = loss[:, :, [0, 0, 1]] - loss[:, :, [1, 2, 3]]
    for i, label in enumerate(("mark", "sham")):
        mean = loss[:, i].mean(axis=0)
        delta = gains[:, i].mean(axis=0)
        loo = (gains[:, i].sum(axis=0) - gains[:, i]) / (len(panel) - 1)
        print(label, "MSE", mean, "gain C/Z/mark", delta,
              "percent", 100 * delta / mean[[0, 0, 1]], "wins", (gains[:, i] > 0).sum(axis=0))
        print("omit one", loo.min(axis=0), loo.max(axis=0))
    return np.array(coefficients), gains


def main(root):
    np.set_printoptions(precision=7, suppress=True)
    for shift, panel in collect(root).items():
        print("shift", shift, "full")
        full = score(panel, True)
        largest = max(panel, key=lambda t: len(panel[t]))
        print("refit without", largest)
        reduced = score({t: x for t, x in panel.items() if t != largest}, False)
        if full is None or reduced is None:
            print("inconclusive")
            continue
        slopes, gains = full
        real, sham = gains.mean(axis=0)
        braking = ((slopes[:, 0] > 0).all() and (gains[:, 0, 0] > 0).sum() >= 3
                   and real[0] > max(0, sham[0]) and reduced[1][:, 0, 0].mean() > 0)
        cue = (slopes[:, 2] < 0).all() and min(real[2], sham[2]) > 0
        print("braking passed", braking, "mark passed", cue)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
