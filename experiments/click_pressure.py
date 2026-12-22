"""Within-tag pressure alignment on search-click minutes, see click-pressure-plan.md."""
import argparse
import hashlib
from collections import defaultdict
from decimal import Decimal, ROUND_FLOOR
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.io import loadmat

clock = run_path(str(Path(__file__).with_name("coda_clock.py")))
parent = clock["PARENT"]
SHIFT = (0, -1127, 1127, -100, 100)  # centiseconds


def read(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != clock["SHA"]:
            raise ValueError("Expected S429C")
    names = {f'"sw{year}_{tag}"': tag for tag, year in clock["TAGS"].items()}
    series = {tag: defaultdict(list) for tag in names.values()}
    counts = dict.fromkeys(series, 0)
    with path.open() as f:
        if next(f).split() != ['"sss"', '"tag"', '"z"']:
            raise ValueError("Unexpected heading")
        for line in f:
            _, s, key, z = line.split()
            if key in names:
                tag = names[key]
                counts[tag] += 1
                if "NA" in (s, z):
                    continue
                t, depth = Decimal(s), float(z)
                if t.is_finite() and np.isfinite(depth):
                    series[tag][t].append(depth)
    return series, counts


def errors(e):
    return np.median(abs(e), axis=0) if len(e) else np.full(len(SHIFT), np.nan)


def compare(tag, times, first, ticks, p, z, long_change):
    """Choose time shifts on early minutes and freeze every fitted parameter."""
    grid = np.arange(-20, 21)
    idx = ticks[first, None]//10+grid
    support = (idx[:, 0] >= 0) & (idx[:, -1] < len(p))
    samples = p[idx.clip(0, len(p)-1)]
    support &= np.isfinite(samples).all(axis=1)
    ranks, depth, obs = first[support], samples[support], z[first[support]]
    split = len(ranks)//2
    if split < 60:
        print("conversion abstains")
        return
    end = times[ranks[split-1]]+120
    later = np.array([times[i] > end for i in ranks])
    trend = long_change[support]
    masks = (later, later & (trend >= 10), later & (trend <= -10))
    counts = [int(m.sum()) for m in masks]
    print("conversion supported, early, skipped, later, rising, falling",
          len(obs), split, len(obs)-split-counts[0], *counts)
    if counts[0] < 60:
        print("conversion abstains")
        return
    for mode in ("raw", "bias", "affine"):
        models = []
        for shift, x in zip(grid, depth.T):
            a, b = 0., 1.
            if mode == "bias":
                a = np.median(obs[:split]-x[:split])
            if mode == "affine":
                X = np.column_stack((np.ones(split), x[:split]))
                (a, b), _, rank, _ = np.linalg.lstsq(X, obs[:split], rcond=None)
                if rank != 2:
                    raise ValueError("Cannot fit a depth scale")
            loss = abs(a+b*x-obs)
            errors = [np.median(loss[m]) if m.any() else np.nan for m in masks]
            models.append((np.median(loss[:split]), abs(shift), shift, a, b, errors))
        best = min(models)
        for name, v in [("zero", models[20]), ("+1", models[30]), ("fit", best)]:
            print(mode, name, "shift, a, b, early, later, rising, falling",
                  v[2]/10, *np.round([v[3], v[4], v[0], *v[-1]], 8))
        gains = np.subtract(models[20][-1], best[-1])
        print(mode, "later gains", gains.round(8))
    if tag != "119b":
        return
    result = "passes" if gains[0] >= .10 and min(gains[1:]) > 0 else "fails"
    print("affine comparison", result if min(counts[1:]) >= 10 else "abstain")


def check(tag, events, count, root, details):
    name = f'S06/{parent["S06"][tag]}prh10.mat'
    m = loadmat(parent["checked"](root, name), variable_names=["p", "fs"], squeeze_me=True)
    p = m["p"].astype(float)
    if p.ndim != 1 or m["fs"] != 10:
        raise ValueError("Expected 10 Hz pressure")
    times = sorted(events)
    print(tag, "rows, finite, unique", count, sum(map(len, events.values())), len(times))
    # floor((floor(100*t)+shift)/10) is exact for integer centisecond shifts.
    cs = np.array([int((100*t).to_integral_value(rounding=ROUND_FLOOR)) for t in times])
    z = np.array([v[0] if len(v) == 1 else np.median(v) for v in map(events.get, times)])
    idx = (cs[:, None]+SHIFT)//10
    valid = (idx >= 0) & (idx < len(p))
    e = np.where(valid, p[idx.clip(0, len(p)-1)], np.nan)-z[:, None]
    keep = np.isfinite(e).all(axis=1)
    print("coverage per shift, common", np.isfinite(e).sum(axis=0), keep.sum())
    ix = np.flatnonzero(keep)
    bins, start, n = np.unique(cs[ix]//6000, return_index=True, return_counts=True)
    first, last = ix[start], ix[start+n-1]
    hour = bins//60
    if len(first) < 60 or len(set(hour)) < 4:
        print("abstain")
        return None
    a = e[first]
    print("primary minutes, hours, errors", len(first), len(set(hour)), errors(a))
    for j in (1, 2):
        delta = abs(a[:, j])-abs(a[:, 0])
        print("shift, wins, ties, losses against zero",
              SHIFT[j], sum(delta < 0), sum(delta == 0), sum(delta > 0))
    k = np.argmax(abs(a[:, 0]))
    print("largest zero residual, unique click rank, minute", a[k, 0], first[k]+1, bins[k])
    if details:
        for minute, rank, row in zip(bins, first+1, a):
            print("minute, rank, signed errors", minute, rank, *row.round(6))
    omissions = np.array([errors(a[hour != h]) for h in np.unique(hour)])
    print("deleting an hour, min", omissions.min(axis=0), "max", omissions.max(axis=0))
    all_scores = np.vstack((errors(a), omissions))
    margins = all_scores[:, 1:3]-all_scores[:, :1]
    print("minimum long-shift margins", margins.min(axis=0))
    moving = abs(a[:, 1]-a[:, 2]) >= 10
    for label, v in [("all", e[ix]), ("last", e[last]),
                     ("centered", a-np.median(a, axis=0)),
                     ("10 m or more", a[moving]), ("under 10 m", a[~moving])]:
        print(label, len(v), errors(v))
    if tag in parent["STOP"]:
        print("selected lookups reaching parent tag release cutoff",
              sum(idx[first].max(axis=1) >= 10*parent["STOP"][tag]))
    passed = bool(all_scores[:, 0].max() <= 2 and margins.min() >= 1)
    print(tag, "passes" if passed else "fails")
    compare(tag, times, first, cs, p, z, a[:, 2]-a[:, 1])
    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    series, totals = read(args.root/"S429C/clall.txt")
    print("shift order (centiseconds)", SHIFT)
    results = [check(k, series[k], totals[k], args.root, args.details)
               for k in ("119a", "119b", "090a", "090b", "091a", "091b")]
    print("long shifts", "abstain" if None in results else "all pass" if all(results) else "rule fails")
