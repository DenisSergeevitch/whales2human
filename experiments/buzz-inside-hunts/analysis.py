"""Exact independent circular rotations, one per clipped A hunt and pair."""
import csv
import gzip
import hashlib
import math
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
REFERENCE = ROOT / "tag-pair-worlds/pairs.txt"
GROUPS = [
    "sw05_199a sw05_199b sw05_199c", "sw17_182a sw17_182b", "sw17_186a sw17_186b",
    "sw19_241a sw19_241b", "sw19_244a sw19_245a", "sw19_254a sw19_255b sw19_255c sw19_255d",
    "sw19_259a sw19_259b",
]


def load():
    for path, pin in [
        (TABLE, "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"),
        (REFERENCE, "a36dcc1e21a6eab6360ef89651786c50011ca759ca2458da71227dc10d4039cc"),
    ]:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pin
    tags = {t: [] for group in GROUPS for t in group.split()}
    with gzip.open(TABLE, "rt", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["ind"] in tags:
                t, width = float(row["GMTtime"]), float(row["duration"])
                assert width >= 0
                tags[row["ind"]].append((t, t+width, row["label"]))
    parent = {}
    for line in REFERENCE.read_text().split("clock=-300")[0].splitlines():
        if line.startswith("ordered "):
            _, a, _, b, n, rate, *_ = line.split()
            parent[a, b] = int(n.split("=")[1]), float(rate.split("=")[1])
    return tags, parent


def sec(x):
    return math.floor(x+.5)


def span(rows):
    return min(x[0] for x in rows), max(x[1] for x in rows)


def hunts(rows, rc=False):
    # Directly joining overlapping intervals and gaps has the same effect as two passes.
    joined = []
    for t, u, kind in sorted(rows):
        if rc and kind != "RC":
            continue
        if not joined or t-joined[-1][1] > 480:
            joined.append([t, u])
        else:
            joined[-1][1] = max(joined[-1][1], u)
    return [(sec(t), sec(u)) for t, u in joined if u-t >= 600]


def included(t, spans):
    return any(a <= t <= b for a, b in spans)


def overlap(first, last, targets):
    return sum(max(0, min(last, b)-max(first, a)+1) for a, b in targets)


def distribution(first, last, starts, targets):
    """Histogram of simultaneous hits over all offsets. Also check via interval lengths."""
    n = last-first+1
    mask = np.zeros(n, dtype=np.int64)
    for a, b in targets:
        if b >= first and a <= last:
            mask[max(a-first, 0):b-first+1] = 1
    counts = sum(np.roll(mask, first-t) for t in starts)
    observed = sum(included(t, targets) for t in starts)
    assert int(counts[0]) == observed
    hist = {i: int(k) for i, k in enumerate(np.bincount(counts)) if k}
    expected = F(overlap(first, last, targets)*len(starts), n)
    assert sum(k*i for i, k in hist.items()) == expected*n
    return observed, expected, hist


def combine(left, right):
    both = Counter()
    for upper, a in left.items():
        for lower, b in right.items():
            both[upper+lower] += a*b
    return both


def detail(label, starts, first, last, source, target):
    places = [t for t in starts if included(t, source)]
    n = len(places)
    if n < 20:
        print(label, n, "abstain")
        return None
    observed = 0
    expected = F(0)
    ways = {0: 1}
    used = 0
    for a, b in source:
        within = [t for t in places if a <= t <= b]
        if within:
            hits, chance, hist = distribution(max(a, first), min(b, last), within, target)
            observed += hits
            expected += chance
            ways = combine(ways, hist)
            used += 1
    mass = sum(ways.values())
    assert sum(k*v for k, v in ways.items()) == expected*mass
    assert observed == sum(included(t, target) for t in places)

    def quantile(i):
        amount = 0
        for k in sorted(ways):
            amount += ways[k]
            if 40*amount >= i*mass:
                return k
        raise AssertionError

    tail = F(sum(v for k, v in ways.items() if k >= observed), mass)
    full = F(overlap(first, last, target), last-first+1)
    values = full, expected/n, F(observed, n), F(observed, n)-expected/n
    print(label, len(starts), n, used, observed, *fmt(values), quantile(1), quantile(39), *fmt([tail]))
    return values


def fmt(values):
    return [f"{float(v):+.6f}" for v in values]


def pair(a, b, tags, parent, mode, shift):
    start, end = span(tags[a])
    left, right = span(tags[b])
    lo, hi = max(start, left+shift), min(end, right+shift)
    label = a+"->"+b
    if hi-lo < 3600:
        print(label, "short")
        return None
    first, last = sec(lo)+120, sec(hi)-120
    starts = [sec(t) for t, _, kind in tags[a] if kind == "BUZZ" and first <= sec(t) <= last]
    source = hunts(tags[a], mode == "RC")
    target = [(t+shift, u+shift) for t, u in hunts(tags[b], mode == "RC")]
    if mode == "matched":
        rc = hunts(tags[a], True)
        starts = [t for t in starts if included(t, rc)]
    if mode == "all" and shift == 0:
        n, rate = parent[a, b]
        assert len(starts) == n and abs(sum(included(t, target) for t in starts)/n-rate) <= 1e-6
    return detail(label, starts, first, last, source, target)


def audit(tags, parent, mode, shift=0):
    print("\nMODE", mode, shift)
    print("pair eligible retained hunts hits / whole rotation actual difference / central counts / upper fraction")
    means = {}
    samples = []
    for group in GROUPS:
        values = []
        for a, b in permutations(group.split(), 2):
            row = pair(a, b, tags, parent, mode, shift)
            if row is not None:
                values.append(row)
                samples.append((a, b))
        if values:
            means[group.split()[0]] = list(map(mean, zip(*values)))
    assert len(means) >= 2
    print("summary: group by first tag / whole rotation actual difference / difference without group")
    for key, row in means.items():
        omission = mean(v[-1] for k, v in means.items() if k != key)
        print(key, *fmt([*row, omission]))
    print("equal groups", len(means), "directions", len(samples), *fmt(map(mean, zip(*means.values()))))
    return samples


if __name__ == "__main__":
    tags, parent = load()
    audit(tags, parent, "all")
    rc_pairs = audit(tags, parent, "RC")
    same_pairs = audit(tags, parent, "matched")
    assert rc_pairs == same_pairs
    for delta in [-300, 300]:
        audit(tags, parent, "all", delta)
