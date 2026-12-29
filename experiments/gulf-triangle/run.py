"""Can early AB and AC delays predict late BC, and both rotations? See plan.md."""
import argparse
import hashlib
from collections import defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
US = 1_000_000
BLOCK = 20 * US
BAND = 3 * US
ORIGINS = {
    "field": (36840, 37680, 37980),
    "article": (36780, 37680, 38040),
    "later": (40140, 37680, 38040),
    "depth": (40164, 37731, 38055),
}
PAIRS = ("AB", "AC", "BC")
EARLY, LATE = (0, 18000), (21000, 36000)
SHIFTS = (-45, -15, 0, 15, 45)


def thin(values):
    times = np.unique(values)
    keep = []
    for t in times:
        if not keep or t - keep[-1] >= US // 5:
            keep.append(t)
    return np.array(keep, dtype=np.int64)


def read(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Expected the S429C clall.txt file")
    rows = {"sw02_254" + tag: [] for tag in "abc"}
    with path.open(encoding="utf8") as f:
        next(f)
        for line in f:
            _, t, tag, _ = line.split()
            tag = tag.strip('"')
            if tag in rows:
                value = Decimal(t)
                if not value.is_finite() or value < 0:
                    raise ValueError("Invalid mark")
                rows[tag].append(round(value * US))
    if list(map(len, rows.values())) != [48449, 35533, 44602]:
        raise ValueError("Unexpected row counts")
    streams = []
    for tag, values in rows.items():
        times = thin(values)
        print(tag, "raw/unique/kept", len(values), len(set(values)), len(times))
        streams.append(times)
    return streams


def plant(origins):
    rng = np.random.default_rng(2542002)
    train = rng.integers(500000, 900001, 60000).cumsum()
    i = np.arange(len(train))
    streams = []
    for j, delay in enumerate((0, 125000, -250000)):
        t = train - (origins[j] - min(origins)) * US + delay + rng.integers(-1000, 1001, len(i))
        use = (t >= 0) & (i % 4 != j)
        streams.append(thin(np.r_[t[use], t[use & (i % 5 == 0)] + 240000]))
    return streams


def eligible(x, y, portion, centres):
    """A fixed set of X blocks for every candidate and shifted band."""
    lo, hi = (t * US for t in portion)
    start = np.arange(lo, hi, BLOCK)
    inside = (start >= x[0]) & (start + BLOCK <= x[-1])
    inside &= start - max(centres) * US - BAND >= max(y[0], lo)
    inside &= start + BLOCK - min(centres) * US + BAND <= min(y[-1], hi)
    counts = np.searchsorted(x, start + BLOCK) - np.searchsorted(x, start)
    good = inside & (counts >= 10)
    kept = x[(x >= lo) & (x < hi)]
    coverage = int((~inside).sum()), int((inside & ~good).sum()), int(good.sum())
    return kept[good[(kept-lo)//BLOCK]], coverage


def ceiling(x, y, centre):
    """Post-score check only. Each hit needs ten distinct Y marks."""
    blocks = np.unique(x // BLOCK)
    starts = blocks * BLOCK - centre * US
    n = np.searchsorted(y, starts + BLOCK + BAND) - np.searchsorted(y, starts - BAND)
    return len(np.unique(blocks[n >= 10] // 30))


def hits(x, y, centre, width):
    """Return one (native block, median lag) per hit. Inputs in us except centre in s."""
    d = centre * US
    left = np.searchsorted(y, x - d - BAND)
    right = np.searchsorted(y, x - d + BAND, side="right")
    n = right - left
    i = np.repeat(np.arange(len(x)), n)
    if not len(i):
        return []
    j = np.arange(len(i)) + np.repeat(left + n - n.cumsum(), n)
    # Sort all blocks at once. The empty second between bands prevents
    # a short interval from taking differences from two adjacent blocks.
    stride = 2 * BAND + US
    key = np.sort((x[i] // BLOCK) * stride + (x[i] - y[j] - d + BAND))
    size = np.searchsorted(key, key + width, side="right") - np.arange(len(key))
    ids = np.flatnonzero(size >= 10)
    if not len(ids):
        return []
    blocks = key[ids] // stride
    out = []
    for group in np.split(ids, np.flatnonzero(np.diff(blocks)) + 1):
        k = group[size[group].argmax()]
        v = key[k:k+size[k]] % stride + d - BAND
        out.append((int(key[k] // stride), float(np.median(v)) / US))
    return out


class Score(NamedTuple):
    bins: int
    blocks: int
    lag: float | None
    first: int | None


def summarize(matches):
    by_bin = defaultdict(list)
    for block, lag in matches:
        by_bin[block // 30].append(lag)
    if not by_bin:
        return Score(0, 0, None, None)
    lag = median(median(v) for v in by_bin.values())
    return Score(len(by_bin), len(matches), lag, matches[0][0])


def winner(scores):
    ranked = sorted(scores, key=lambda c: -scores[c].bins)
    a, b = ranked[:2]
    return a if scores[a].bins >= 3 and scores[a].bins > scores[b].bins else None


class Fit(NamedTuple):
    names: set
    lag: float | None
    enough: bool


def portion_fits(streams, portion, width, verbose):
    fits = []
    for pair, (i, j) in zip(PAIRS, combinations(range(3), 2), strict=True):
        base = {name: a[j] - a[i] for name, a in ORIGINS.items()}
        centres = sorted({d + shift for d in base.values() for shift in SHIFTS})
        x, coverage = eligible(streams[i], streams[j], portion, centres)
        scores = {c: summarize(hits(x, streams[j], c, width)) for c in centres}
        best = winner(scores)
        names = {name for name, d in base.items() if d == best}
        estimate = scores[best].lag if best is not None else None
        fits.append(Fit(names, estimate, coverage[2] >= 30))
        if verbose:
            print(pair, "outside/sparse/eligible", *coverage, "winner", best)
            print("  centre bins blocks median_s first_block bins_minus_one")
            for c, s in scores.items():
                if s.blocks or c in base.values():
                    print(" ", c, *s, max(0, s.bins-1))
            shifted = [c for c in centres if c not in base.values()]
            print("  best shifted bins", max(scores[c].bins for c in shifted),
                  "(unlisted centres have zero hits)")
            limits = {c: ceiling(x, streams[j], c) for c in centres}
            if any(scores[c].bins > limits[c] for c in centres):
                raise ValueError("Hits exceed the number of possible bins")
            print("  ceiling field/article/later/depth", *(limits[c] for c in base.values()),
                  "shift range", min(limits[c] for c in shifted), max(limits[c] for c in shifted))
    return fits


def predict(early):
    # AB + BC = AC. Neither the early nor the late target lag enters a prediction.
    signs = (1, -1, 1)
    for target in range(3):
        i, j = [k for k in range(3) if k != target]
        shared = early[i].names & early[j].names
        if not shared:
            yield None, None
        else:
            lag = -(signs[i]*early[i].lag + signs[j]*early[j].lag) / signs[target]
            yield next(iter(shared)), lag


def check(streams, width, verbose=True):
    print("width us", width, "early")
    early = portion_fits(streams, EARLY, width, verbose)
    predictions = list(predict(early))
    print("predicted AB AC BC", predictions, flush=True)
    print("late")
    late = portion_fits(streams, LATE, width, verbose)
    errors = [None if t is None or fit.lag is None else abs(t-fit.lag)
              for (_, t), fit in zip(predictions, late, strict=True)]
    print("absolute errors s", errors)
    fits = early + late
    if not all(f.enough for f in fits):
        return "insufficient blocks"
    if any(f.lag is not None and not f.names for f in fits):
        return "shift won"
    supported = set(ORIGINS).intersection(*(f.names for f in fits if f.lag is not None))
    if not supported or any(e is not None and e > 1 for e in errors):
        return "incompatible"
    if any(f.lag is None for f in fits):
        return "insufficient anchors"
    return next(iter(supported))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--control", action="store_true")
    mode.add_argument("table", nargs="?", type=Path)
    args = cli.parse_args()
    if args.control:
        for name, origins in ORIGINS.items():
            result = check(plant(origins), 10000, verbose=False)
            print("planted", name, "recovered", result, flush=True)
            if result != name:
                raise ValueError("Inconclusive: failed artificial data check")
    else:
        streams = read(args.table)
        print("Decision", check(streams, 10000))
        print("Sensitivity", check(streams, 30000))


if __name__ == "__main__":
    main()
