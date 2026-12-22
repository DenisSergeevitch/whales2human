"""T-612. At the same opening, which tag gains more from the midpoint?"""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
import hashlib
from itertools import product
from math import floor, isfinite
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import paired_descent as pd

EPS = 1e-12
SOURCE = "dswp-2014-2016-retagged-maor-2025.csv"


def annotation(root):
    by_tag = defaultdict(list)
    path = root / "S19A" / SOURCE
    if hashlib.sha256(path.read_bytes()).hexdigest() != pd.HASHES["retagged/"+SOURCE]:
        raise ValueError("Check S19A release")
    with path.open(newline="") as stream:
        for r in csv.DictReader(stream):
            by_tag[r["Tag"][2:]].append(r)
    return by_tag


def focal(c, marks):
    rows = [r for r in marks[c.tag] if abs(float(r["TsTo"])-c.times[0]) <= 1e-6]
    if len(rows) != 1:
        return "missing" if not rows else "multiple"
    r = rows[0]
    if float(r["nClicks"]) < 5 or any(abs(float(r[f"ICI{i}"])-gap) > .002
                                      for i, gap in enumerate(c.gaps, 1)):
        return "gaps"
    return r["Focal"] or "blank"


def windows(c, trace, shift):
    i = floor(c.times[0]*10)-10+shift
    j = floor(c.times[4]*10)+shift
    if i < 54 or j+55 >= trace.shape[1]:
        return None
    prior, later, depth = map(float, (trace[1, i], trace[1, j+55], trace[0, j]))
    if all(map(isfinite, (prior, later, depth))):
        return prior, later, max(0., depth)/5


@dataclass(frozen=True)
class Case:
    day: str
    pair: str
    ids: tuple
    fast: bool
    labels: tuple
    contrast: float
    capped: float
    closing: float
    parallel: float
    b_gain: float


def compare(trial, traces, marks, shift, details):
    a, b = trial.caller, trial.listener
    va, vb = [windows(c, traces[c.tag], shift) for c in (a, b)]
    if va is None or vb is None:
        print("skip", shift, *trial.ids)
        return None
    x, u, ca = va
    y, v, cb = vb
    mid = (x+y)/2
    ea, ma, eb, mb = abs(u-x), abs(u-mid), abs(v-y), abs(v-mid)
    contrast = (eb-mb)-(ea-ma)
    shared = (x-y)*((u-x)+(v-y))
    assert abs((eb**2-mb**2)-(ea**2-ma**2)-shared) < EPS
    assert contrast*shared >= -EPS
    drift = ((u-x)+(v-y))/2
    parallel = abs(x+drift-mid)-abs(y+drift-mid)
    centered = (abs(v-drift-y)-abs(v-drift-mid))-(abs(u-drift-x)-abs(u-drift-mid))
    assert abs(centered) < EPS

    def cap_gain(p, q, cap):
        return abs(q-max(-cap, p))-abs(q-max(-cap, mid))

    capped = cap_gain(y, v, cb)-cap_gain(x, u, ca)
    closing = abs(x-y)-abs(u-v)
    labels = focal(a, marks), focal(b, marks)
    if details:
        print("case", shift, *trial.ids, a.tag, b.tag, int(b.fast), *labels,
              ea, ma, eb, mb, contrast, capped, shared, closing, parallel)
    return Case(a.tag[:3], a.tag+"-"+b.tag, trial.ids, b.fast, labels, contrast,
                capped, closing, parallel, eb-mb)


def groups(rows, attr):
    blocks = defaultdict(list)
    for c in rows:
        blocks[getattr(c, attr)].append(c)
    return blocks


def swaps(values):
    total = sum(values)
    for i, v in enumerate(sorted(values, reverse=True)):
        if total <= EPS:
            return i
        total -= 2*v
    return len(values)


def report(name, rows):
    diffs, rotations = [], []
    for day, block in sorted(groups(rows, "day").items()):
        fast = [c.contrast for c in block if c.fast]
        slow = [c.contrast for c in block if not c.fast]
        print(name, day, len(fast), len(slow), mean(fast) if fast else None,
              mean(slow) if slow else None, "swaps", swaps(fast) if fast else None)
        if not fast or not slow:
            continue
        diffs.append(mean(fast)-mean(slow))
        # All other positions in the same direction occur once at each mark.
        mass = 0.
        for seq in groups(block, "pair").values():
            n = sum(c.fast for c in seq)
            for c in seq:
                p = (n-c.fast)/(len(seq)-1) if len(seq) > 1 else n
                mass += p*c.contrast
        rotations.append(mass/len(fast)-(sum(fast)+sum(slow)-mass)/len(slow))
        print(name, day, "difference rotated", diffs[-1], rotations[-1])
    if diffs:
        print(name, "dates difference rotated", len(diffs), mean(diffs), mean(rotations))
        return mean(diffs), mean(rotations)


def enumerate_shifts(rows, observed):
    # Equal weight for each date containing both tempos. Cases arrive in B order.
    blocks = []
    dates = 0
    for day in groups(rows, "day").values():
        n = sum(c.fast for c in day)
        if n == 0 or n == len(day):
            continue
        dates += 1
        for seq in groups(day, "pair").values():
            shifts = range(1, len(seq)) if len({c.fast for c in seq}) > 1 else [0]
            blocks.append([sum(c.contrast*(1/n if seq[i-j].fast else -1/(len(day)-n))
                               for i, c in enumerate(seq)) for j in shifts])
    values = [sum(parts)/dates for parts in product(*blocks)]
    assert abs(mean(values)-observed[1]) < EPS
    print("at least observed", sum(v >= observed[0]-EPS for v in values), "of", len(values))
    print("rotation median sd p95", np.median(values), np.std(values),
          np.quantile(values, .95))


def review(rows, trials, trace):
    visits = np.flatnonzero(np.convolve(trace[0] <= 10, np.ones(50, int), "valid") == 50)+49
    episodes = defaultdict(list)
    keys = {}
    for trial in trials:
        for mark in (trial.caller, trial.listener):
            if mark.tag == "090a":
                keys[trial.ids] = visits.searchsorted(floor(mark.times[4]*10), side="right")
    march = [c for c in rows if c.day == "090"]
    for c in march:
        episodes[keys[c.ids]].append(c)
    fast = [c for c in march if c.fast]
    print("episodes", len(episodes), "fast sizes",
          [sum(c.fast for c in g) for g in episodes.values() if any(c.fast for c in g)])
    print("top four fast distinct episodes",
          len({keys[c.ids] for c in sorted(fast, key=lambda c: -c.contrast)[:4]}))
    print("narrow fast slow", *(sum(c.closing > EPS for c in march if c.fast == flag)
                                 for flag in (True, False)))
    means = np.full((len(episodes), 2), np.nan)
    for i, group in enumerate(episodes.values()):
        for j, flag in enumerate((True, False)):
            values = [c.contrast for c in group if c.fast == flag]
            if values:
                means[i, j] = mean(values)
    rng = np.random.default_rng(612)
    boot = means[rng.integers(0, len(means), (10000, len(means)))]
    ok = np.isfinite(boot).any(1).all(1)
    draws = np.nanmean(boot[ok], axis=1)
    print("episode means", np.nanmean(means, axis=0), "draws", ok.sum(),
          "percentiles", np.quantile(draws[:, 0]-draws[:, 1], [.025, .975]))


def run(root, details):
    marks = annotation(root)
    links, _ = pd.link(*pd.read_calls(root), .002)
    tags = sorted({c.tag for link in links for c in link})
    traces = {tag: pd.movement(root, tag) for tag in tags}
    _, broad = pd.select(links, traces)
    samples = {}
    for shift in (0, -150):
        cases = [compare(t, traces, marks, shift, details) for t in broad]
        samples[shift] = [c for c in cases if c is not None]
    rows = samples[0]
    print("T-599 midpoint gain vs D", len(rows),
          np.corrcoef([c.b_gain for c in rows], [c.contrast for c in rows])[0, 1])
    print("labels", Counter(c.labels for c in rows))
    for pair, block in sorted(groups(rows, "pair").items()):
        for flag in (True, False):
            sub = [c for c in block if c.fast == flag]
            if sub:
                print(pair, flag, len(sub), mean(c.contrast for c in sub),
                      "B wins ties", sum(c.contrast > EPS for c in sub),
                      sum(abs(c.contrast) <= EPS for c in sub))
    print("signs", Counter((c.fast, c.contrast > EPS, c.closing > EPS)
                            for c in rows if abs(c.contrast) > EPS))
    enumerate_shifts(rows, report("primary", rows))
    common = {c.ids for c in rows} & {c.ids for c in samples[-150]}
    for shift, subset in samples.items():
        report("common"+str(shift), [c for c in subset if c.ids in common])
    matched = [c for c in rows if c.labels == ("1.0", "0.0")]
    enumerate_shifts(matched, report("matched", matched))
    report("surface", [replace(c, contrast=c.capped) for c in rows])
    report("omit-1350", [c for c in rows if c.ids != (1350, 1501)])
    report("parallel", [replace(c, contrast=c.parallel) for c in rows])
    print("parallel sign counts", Counter((c.fast, abs(c.contrast) > EPS,
          abs(c.parallel) > EPS, c.contrast*c.parallel > 0) for c in rows))
    fast = [c for c in rows if c.day == "090" and c.fast]
    deletions = [mean(c.contrast for c in fast if c != drop) for drop in fast]
    print("March 31 fast single deletion", min(deletions), max(deletions))
    slow = mean(c.contrast for c in rows if c.day == "090" and not c.fast)
    other = [c for c in rows if c.day == "078"]
    diff = mean(c.contrast for c in other if c.fast)-mean(c.contrast for c in other if not c.fast)
    for v in (min(deletions), max(deletions)):
        print("deleted contrast March 31, equal dates", v-slow, (v-slow+diff)/2)
    review(rows, broad, traces["090a"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    run(args.data, args.rows)
