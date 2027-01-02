"""Local phase controls for the two-list experiment. Run from the repo root."""
import csv
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
from collections import Counter
from math import floor, fsum
from pathlib import Path
import sys

import numpy as np


def parent(root):
    path = root / "experiments/tag-motion-clicks/check.py"
    sha = hashlib.sha256(path.read_text(encoding="utf8").encode()).hexdigest()
    if sha != "9f7dd6c38ec93996bcbbac4228db73c619d9dae0cc0de7792dab3600dc1f926e":
        raise ValueError("parent changed")
    spec = spec_from_file_location("tag_motion", path)
    p = module_from_spec(spec)
    spec.loader.exec_module(p)
    return p


def verify(scores, other):
    # Tolerances check arithmetic only. Choices and acceptance must match exactly.
    np.testing.assert_allclose(scores, other, rtol=0, atol=2e-8)
    np.testing.assert_array_equal(np.sign(scores), np.sign(other))
    np.testing.assert_array_equal(abs(scores) >= 1, abs(other) >= 1)


def real(p, fast, train, test):
    delay, weight = p.fit(fast, train, p.DELAYS)
    grid = np.arange(len(fast))
    # Refit by scalar interpolation per axis, with lag in samples.
    fit = {}
    for k in range(-5, 6):
        values = np.array([np.interp(train*10+k, grid, axis) for axis in fast.T])
        fit[k] = (values[:, :, 0].mean(2) - values[:, :, 1].mean(2)).T
    lag = min(fit, key=lambda k: (-np.linalg.norm(fit[k].mean(0)), abs(k), k))
    if delay != lag/10:
        raise ValueError("independent lag check")
    mean = fit[lag].mean(0)
    projected = fast @ (mean / (fit[lag] @ mean).std())
    base = test + delay
    whole = [-5, -4, -3, -2, 2, 3, 4, 5]
    half = [k + delta for k in whole for delta in (-.05, .05)]
    groups = []
    for offsets in ([0], whole, half):
        scores = []
        for offset in offsets:
            moved = base + offset
            # All 32 marks translate by the specified whole or half sample count.
            np.testing.assert_allclose(10*moved - 10*base, 10*offset, rtol=0, atol=2e-10)
            v = p.contrasts(fast, moved) @ weight
            a, b = np.interp(10*base + 10*offset, grid, projected).transpose(1, 0, 2)
            verify(v, a.mean(1) - b.mean(1))
            scores.extend(v)
        groups.append(np.array(scores))
    return delay, groups


def synthetic(times):
    # Only the first axis is nonzero. Its normalized second difference is its sign.
    ticks = times*10
    start = np.floor(ticks.min(axis=(1, 2))).astype(int) - 20
    x = ticks - start[:, None, None]
    pulses = np.zeros((len(x), 342), int)
    rows = np.arange(len(x))[:, None, None]
    np.add.at(pulses, (rows, np.floor(x+.5).astype(int)), 1)
    signal = np.zeros_like(pulses)
    signal[:, 1:-1] = np.sign(np.diff(pulses, n=2))
    low = np.floor(x).astype(int)
    f = x-low
    out = {}
    for lag in range(-5, 6):
        i = low + lag
        values = signal[rows, i]*(1-f) + signal[rows, i+1]*f
        out[lag] = (values[:, 0] - values[:, 1]).mean(axis=1)
    return out


def recount(pair, lag):
    # Rebuild a sparse signal from both lists without any panel padding.
    ticks = pair*10
    impulses = Counter(floor(t + .5) for side in ticks for t in side)

    def scalar(i):
        v = impulses[i-1] + impulses[i+1] - 2*impulses[i]
        return (v > 0) - (v < 0)

    def sample(t):
        j = floor(t)
        frac = t-j
        return scalar(j+lag)*(1-frac) + scalar(j+lag+1)*frac

    return fsum(sample(a)-sample(b) for a, b in zip(*ticks)) / 16


def impulses(train, test):
    fit = synthetic(train)
    lag = min(fit, key=lambda k: (-abs(fit[k].mean()), abs(k), k))
    centre, scale = fit[lag].mean(), fit[lag].std()
    if not (np.isfinite(centre) and abs(centre) > 0 and np.isfinite(scale) and scale > 0):
        raise ValueError("undefined synthetic fit")
    weight = np.sign(centre)/scale
    scores = synthetic(test)[lag]*weight
    ref = {k: np.array([recount(pair, k) for pair in train]) for k in range(-5, 6)}
    other = min(ref, key=lambda k: (-abs(ref[k].mean()), abs(k), k))
    if lag != other:
        raise ValueError("independent synthetic lag check")
    sign = np.sign(ref[other].mean())
    verify(scores, np.array([recount(pair, other) for pair in test])*sign/ref[other].std())
    return lag, scores


def summarize(scores):
    hit = (scores > 0) + .5*(scores == 0)
    keep = abs(scores) >= 1
    err = (1-hit)[keep].sum()
    n = keep.sum()
    return [hit.mean(), keep.mean(), err/n if n else np.nan], [
        len(scores), int((scores > 0).sum()), int((scores == 0).sum()), n, float(err)]


def show(label, stats):
    print(label, "accuracy, coverage, conditional error by method",
          " | ".join(" ".join(f"{x:.6f}" for x in row) for row in stats))
    a, b, c, d = stats[:, 0]
    print(label, "real minus local / real minus impulse / local minus half",
          *(f"{x:.6f}" for x in (a-b, a-d, b-c)))


def main(clicks, data, root):
    p = parent(root)
    meta = root / "experiments/behaviour-labels"
    pins = {r.split()[-1]: r.split()[0] for r in p.lines(meta/"inputs.sha256", p.PINS)}
    wear = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
            for r in csv.DictReader(p.lines(meta/"deployments.csv", p.WEAR))}
    times = p.times(clicks)
    dates, rows = [], []
    total = correct = 0
    names = ("real", "local", "half", "impulse")
    print("methods", *names, "counts: trials correct ties accepted wrong-among-accepted")
    for date, a, b, shift in p.DATES:
        parts = p.blocks(a, b, shift, wear, times)
        bins = [np.array([x for copy, x in part if not copy]) for part in parts]
        streams = [p.sensors(data/file, pins[file])[0]
                   for file in (a+"prh10.mat", b+"prh10.mat")]
        print(date, "early late", *map(len, bins))
        if min(map(len, bins)) < 10:
            print("abstain")
            continue
        total += len(bins[1])
        devices = []
        for side, fast in enumerate(streams):
            if side:
                native = [x[:, ::-1] - shift for x in bins]
            elif a == "sw15_091a":
                native = [x - 11.23*(x > 6443.23) for x in bins]
            else:
                native = bins
            delay, groups = real(p, fast, *native)
            slag, impulse = impulses(*native)
            groups.append(impulse)
            correct += int((groups[0] > 0).sum())
            tag = (a, b)[side]
            print(tag, "fitted lag in samples real impulse", round(10*delay), slag)
            stats = []
            for method, v in zip(names, groups):
                estimates, raw = summarize(v)
                print(method, *raw)
                stats.append(estimates)
            show(tag, np.array(stats))
            devices.append(stats)
        dates.append(date)
        rows.append(np.mean(devices, axis=0))
        show(date, rows[-1])
    if (len(rows), total, correct) != (4, 541, 605):
        raise ValueError("panel or parent score changed")
    print("verified", total, "windows", correct, "correct, scalar recount and phase checks passed")
    rows = np.array(rows)
    show("equal dates", rows.mean(0))
    for i, date in enumerate(dates):
        show("omit "+date, np.delete(rows, i, axis=0).mean(0))
    if dates[-2:] != ["2015-03-31", "2015-04-01"]:
        raise ValueError(dates)
    show("adjacent dates grouped", np.mean([*rows[:-2], rows[-2:].mean(0)], axis=0))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
