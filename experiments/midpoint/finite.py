"""Finite resampling checks on fixed days and files. Use integer ticks and exact multiplicities."""

import argparse
import csv
import math
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement, pairwise, product
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).parent
TESTS = {
    "H": ("test-array", 500),
    "B": ("test-buoy-40", 100),
    "C": ("test-second-40", 100),
    "X": ("extension-buoy-40", 100),
}
SCALE = 10000  # bins per ms


def resample(values):
    """Exact inverse CDF of the n^n day draws and exact sign tail. All values are rational."""
    n = len(values)
    weight = math.factorial(n)
    counts = Counter()
    for sample in combinations_with_replacement(range(n), n):
        ways = weight // math.prod(math.factorial(c) for c in Counter(sample).values())
        counts[sum(values[i] for i in sample) / n] += ways
    assert counts.total() == n**n
    ranked = sorted(counts.items())

    def quantile(k):
        mass = 0
        for x, w in ranked:
            mass += w
            if mass * 40 >= k * n**n:
                return x

    flips = sum(sum(s * x for s, x in zip(sign, values)) >= sum(values) for sign in product((-1, 1), repeat=n))
    return quantile(1), quantile(39), flips, 2**n


def rotated(shifts):
    """Convolve integer lower bounds. Each nontrivial file can lose less than one unit."""
    dist = {0: 1}
    slack = 0
    for row in sorted(shifts, key=len, reverse=True):
        assert row[0] == 0
        if len(row) == 1:
            continue
        slack += 1
        new = defaultdict(int)
        for offset, times in Counter(row).items():
            for base, count in dist.items():
                new[base + offset] += times * count
        dist = new
    total = math.prod(map(len, shifts))
    assert sum(dist.values()) == total
    lo = sum(count for x, count in dist.items() if x >= 0)
    hi = sum(count for x, count in dist.items() if x >= -slack)
    return lo, hi, total


def summarize(rows, rate):
    days = defaultdict(list)
    for day, err, adjust in rows:
        days[day].append(Fraction(abs(err) - abs(err - adjust), 20 * rate))
    return [mean(day) for day in days.values()]


def extract(path, rate, expected):
    files = defaultdict(list)
    rows = []
    with path.open() as f:
        for r in csv.DictReader(f):
            if r["status"] != "scored":
                continue
            b = list(map(int, r["b"].split()))
            p = median([v - u for u, v in pairwise(b)])
            a = int(r["a"].split()[-1]) - b[-1]
            d = 2 * a - p
            e = 20 * (int(r["next"]) - b[-1] - p)
            rows.append((r["day"], e, d))
            files[r["day"], r["file"]].append((p, e, d))
    assert Counter(rows) == Counter(expected)
    days = Counter(day for day, _, _ in rows)
    for (day, _), group in sorted(files.items()):
        # The observed loss is measured in twentieths of a sample.
        observed = sum(abs(e - d) for _, e, d in group)
        factor = Fraction(SCALE, 20 * rate * len(days) * days[day])
        fraction = [Fraction(d, p) for p, _, d in group]
        result = []
        for k in range(len(group)):
            alt = sum(abs(e - p * fraction[i - k]) for i, (p, e, _) in enumerate(group))
            result.append(math.floor(factor * (observed - alt)))
        yield result


def run(folder, emit):
    scores = defaultdict(list)
    with (HERE / "scores.csv").open() as f:
        for r in csv.DictReader(f):
            if r["status"] == "scored":
                scores[r["set"]].append((r["day"], 20 * int(r["return_minus_P"]), int(r["twenty_d"])))
    if set(scores) != TESTS.keys():
        raise ValueError("Unexpected test sets")
    computed = []
    if folder:
        for key, (name, rate) in TESTS.items():
            for row in extract(folder / (name + "-cases.csv"), rate, scores[key]):
                computed.append(" ".join([key, *map(str, row)]))
        if emit:
            print(*computed, sep="\n")
            return
    saved = (HERE / "rotation-floors.txt").read_text().splitlines()
    if folder:
        assert saved == computed
    files = defaultdict(list)
    for line in saved:
        key, *offsets = line.split()
        files[key].append([int(x) for x in offsets])
    for key, (_, rate) in TESTS.items():
        gains = summarize(scores[key], rate)
        assert sum(map(len, files[key])) == len(scores[key])
        n = len(gains)
        print(key, "scored, days, gain ms", len(scores[key]), n, f"{float(mean(gains)):+.6f}")
        if n > 1:
            a, b, flips, size = resample(gains)
            print(f"  {n**n} resamples, 95% [{float(a):+.6f}, {float(b):+.6f}], sign {flips}/{size}")
        lo, hi, total = rotated(files[key])
        lower = lo * 1_000_000 // total
        upper = -(-hi * 1_000_000 // total)
        print(f"  rotation [{lo}, {hi}] / {total} or [{lower / 1e6:.6f}, {upper / 1e6:.6f}]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, help="full replay folder to verify the file shifts")
    parser.add_argument("--emit", action="store_true", help="write regenerated rotation floors to stdout")
    args = parser.parse_args()
    if args.emit and not args.folder:
        parser.error("--emit requires the full replay folder")
    run(args.folder, args.emit)
