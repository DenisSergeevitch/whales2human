"""Independent recount of the primary test. No imports from the main calculation.

Use rational numbers for depths, interpolation weights and time, then solve
the two equations for the intercept and common drift. See plan.md.
"""
import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from itertools import combinations, product
from math import fsum, isfinite, log
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "whale-minutes"


def rows(name):
    with (gzip.open if name.endswith(".gz") else open)(SOURCE / name, "rt", newline="") as f:
        yield from csv.DictReader(f)


def load(sperm_only=False):
    lines = (HERE / "inputs.sha256").read_text().splitlines()
    checked = set()
    for line in lines:
        digest, name = line.split()
        if hashlib.sha256((SOURCE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input changed: {name}")
        checked.add(name)
    recorders = sorted(r["recorder"] for r in rows("recorders.csv"))
    expected = {f"{kind}/{r}.csv.gz" for r in recorders for kind in ("recordings", "whales", "minutes")}
    if len(recorders) != 32 or checked != expected | {"days.csv", "recorders.csv"}:
        raise ValueError("Wrong manifest")
    # Blank kind is a published, unclassified entry. A missing day fails.
    labels = {"sperm"} if sperm_only else {"", "sperm"}
    good = {(r["recorder"], r["day"]) for r in rows("days.csv") if r["kind"] in labels}
    tracks = {}
    for rec in recorders:
        files = {r["recording"] for r in rows(f"recordings/{rec}.csv.gz")
                 if (rec, r["recording"][:8]) in good and float(r["fit"] or "nan") >= 70}
        for r in rows(f"whales/{rec}.csv.gz"):
            if (r["recording"] in files and .5 <= float(r["uneven"] or "nan") < 10
                    and float(r["steady"] or "nan") >= 60):
                key = rec, r["recording"], int(r["whale"])
                if key in tracks:
                    raise ValueError(f"Duplicate track {key}")
                tracks[key] = {}
        for r in rows(f"minutes/{rec}.csv.gz"):
            key = rec, r["recording"], int(r["whale"])
            if key in tracks and all(0 < float(r[t] or "nan") < float("inf") for t in ("depth", "interval")):
                m = int(r["minute"])
                if m in tracks[key]:
                    raise ValueError(f"Duplicate minute {key} {m}")
                tracks[key][m] = Fraction(r["depth"]), log(float(r["interval"]))
    return tracks


def choose(data, step=18, overlap=10):
    """Enumerate edge pairs. Missing interior minutes disqualify a candidate."""
    z = {m: v[0] for m, v in data.items()}
    edges = [m for m in sorted(z) if m+1 in z and abs(z[m+1]-z[m]) >= step]
    options = []
    for i, j in combinations(edges, 2):
        if j-i < 2 or not z.keys() >= set(range(i, j+2)):
            continue
        if (z[i+1] > z[i]) == (z[j+1] > z[j]):
            continue
        # Endpoints of two oppositely directed steps, shallow and deep.
        up, down = (i, j) if z[i] > z[i+1] else (j, i)
        lower = max(z[up+1], z[down])
        upper = min(z[up], z[down+1])
        if upper-lower >= overlap:
            options.append((lower-upper, j-i, i, up, down, (lower+upper)/2))
    if not options:
        return
    _, gap, first, up, down, at = min(options)
    times, estimates = [], []
    for m in (up, down):
        w = (at-z[m]) / (z[m+1]-z[m])
        times.append(m+w)
        estimates.append(float(1-w)*data[m][1] + float(w)*data[m+1][1])
    return first, first+gap, times[0]-times[1], estimates[0]-estimates[1]


def block(day):
    return (date.fromisoformat(day) - date(1970, 1, 1)).days // 7


def mean(x):
    return fsum(x)/len(x)


def summarize(selected):
    by_date = defaultdict(list)
    for (_, name, _), (_, _, t, y) in selected.items():
        by_date[name[:8]].append((t, y))
    days = sorted(by_date)
    print(f"{len(selected)} pairs, {len(days)} dates, equal-date raw mean "
          f"{mean([mean([y for t, y in by_date[d]]) for d in days]):+.10f}")
    groups = sorted({block(d) for d in days})
    # Two columns of equations per seven-day block. A date can contribute
    # to both orders. A missing order has zero weight on that date.
    tab = np.zeros((len(groups), 2, 3))
    signatures = defaultdict(Counter)
    for d in days:
        for order in (0, 1):
            a = [(t, y) for t, y in by_date[d] if (t < 0) == order]
            if a:
                n = len(a)
                tab[groups.index(block(d)), order] += [1, float(sum(t for t, y in a)/n), mean([y for t, y in a])]
                signatures[d][order] = n
    print("Counts by UTC date as YYYYMMDD:down-first/up-first")
    print(" ".join(f"{d}:{signatures[d][0]}/{signatures[d][1]}" for d in days))
    blocks = (tab[:, :, 0] > 0).sum(axis=0)
    for j, label in enumerate(["down first", "up first"]):
        count, t, y = tab[:, j].sum(axis=0)
        print(f"{label}: {sum(a[j] for a in signatures.values())} tracks, {count:.0f} dates, "
              f"{blocks[j]} blocks, mean T {t/count:+.10f} Y {y/count:+.10f}")

    def solve(q):
        # First column is order-specific number of dates, second total
        # time. The RHS is total log contrast. This is the same system as
        # using means, with rows multiplied by their own counts.
        if np.any(q[:, 0] == 0):
            return np.nan, np.nan
        return np.linalg.solve(q[:, :2], q[:, 2])

    n = len(groups)
    full = tab.sum(axis=0)
    D, G = solve(full)
    print(f"All {n} blocks D {D:+.10f} G {G:+.10f}")
    deleted = [solve(full-a)[0] for a in tab]
    valid = [x for x in deleted if isfinite(x)]
    print(f"After deleting a block: {len(valid)} defined, {sum(v > 0 for v in valid)} positive, "
          f"{sum(v < 0 for v in valid)} negative")
    if valid:
        print(f"  range {min(valid):+.10f} to {max(valid):+.10f}")
    rng = np.random.default_rng(37781)
    draws = rng.integers(0, n, size=(10000, n))
    scores = np.array([solve(tab[k].sum(axis=0)) for k in draws])
    keep = np.isfinite(scores).all(axis=1)
    print(f"Bootstrap undefined {len(keep)-keep.sum()}")
    if keep.any():
        low, high = np.percentile(scores[keep], [2.5, 97.5], axis=0, method="linear")
        print(f"D ({low[0]:+.10f}, {high[0]:+.10f}) G ({low[1]:+.10f}, {high[1]:+.10f})")
    if min(blocks) < 8 or len(valid) < n or (~keep).sum() > 100:
        decision = "inconclusive"
    elif D >= .05 and min(full[:, 2]) > 0 and low[0] > 0 and min(valid) > 0:
        decision = "slower upward"
    elif D <= -.05 and max(full[:, 2]) < 0 and high[0] < 0 and max(valid) < 0:
        decision = "faster upward"
    else:
        decision = "neither direction passes"
    print("Plan:", decision)


def check_choices(tracks, result):
    # At fixed endpoints intermediate minutes are still usable. The
    # original pair need only qualify, not beat the competing pairs.
    robust = 0
    for k, (i, j, *_rest) in result.items():
        z = [tracks[k][m][0] for m in (i, i+1, j, j+1)]
        for noise in product((-5, 5), repeat=4):
            a, b, c, d = (v+e for v, e in zip(z, noise))
            if (min(a, b, c, d) <= 0 or (b-a)*(d-c) >= 0
                    or min(abs(a-b), abs(c-d)) < 18
                    or min(max(a, b), max(c, d))-max(min(a, b), min(c, d)) < 10):
                break
        else:
            robust += 1
    print(f"Still eligible under all 16 endpoint stresses: {robust} of {len(result)}")
    # The tests below use tiny artificial depth sequences only.
    sample = {i: (Fraction(z), 0.) for i, z in enumerate([100, 118, 110, 92, 100, 118])}
    if choose(sample)[:2] != (0, 2) or choose(sample, overlap=11) is not None:
        raise AssertionError("Edge, threshold or tie selection")
    gap = {m: sample[m] for m in (0, 1, 3, 4)}
    gap[3], gap[4] = sample[1], sample[0]
    if choose(gap) is not None:
        raise AssertionError("Crossing an unusable minute")


def main():
    tracks = load(sperm_only="--sperm" in sys.argv)
    result = {key: pick for key, data in tracks.items() if (pick := choose(data)) is not None}
    if "--pairs" in sys.argv:
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow("recorder recording whale i j T Y".split())
        for key, (i, j, t, y) in sorted(result.items()):
            w.writerow([*key, i, j, f"{float(t):.12f}", f"{y:.12f}"])
        return
    if sys.argv[1:] not in ([], ["--sperm"]):
        raise SystemExit("usage: check.py [--pairs] [--sperm]")
    print(f"{len(tracks)} passing tracks, {sum(map(len, tracks.values()))} usable minutes")
    print("Selected by recorder:", sorted(Counter(k[0] for k in result).items()))
    summarize(result)
    check_choices(tracks, result)


if __name__ == "__main__":
    main()
