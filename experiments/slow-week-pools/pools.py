"""Cluster sensitivity of T-2759. Read the committed moments, never audio."""

import csv
import gzip
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path

import numpy as np

PATH = Path(__file__).resolve().parents[1] / "slow-or-silent/moments.csv.gz"
SHA = "35626b315d0aa9e4d356e74c7545a7e2625786f8112a5918b4d3bb7e8f656038"
BORDER = 4 / 6.5


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def read():
    check(sha256(PATH.read_bytes()).hexdigest() == SHA, PATH.name)
    with gzip.open(PATH, "rt", newline="") as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        station, stamp = row["recording"].split(".")
        day = date.fromisoformat(stamp[:8])
        check((day - date(1970, 1, 1)).days // 7 == int(row["week"]), "week")
        check((station, day.year) in {("AMAR511", 2022), ("AMAR370", 2024)}, "season")
    return rows


def design(rows):
    def col(key):
        return np.array([float(r[key]) for r in rows])

    caller = np.array([r["who"] == "caller" for r in rows])
    names = np.array([r["recording"] for r in rows])
    years = np.array([name.split(".")[0] for name in names])
    weeks, wi = np.unique(col("week").astype(int), return_inverse=True)
    eligible = col("crowded") <= 1
    silence, share, loud = col("silence"), col("share"), col("loudness")
    callers, match = [], []
    for i in np.flatnonzero(eligible & caller):
        mask = (eligible & ~caller & (names != names[i]) & (years == years[i])
                & (silence == silence[i]) & (share * 2 >= share[i])
                & (share <= 2 * share[i]) & (abs(loud - loud[i]) <= 5))
        if len(set(names[mask])) >= 3:
            callers.append(i)
            match.append(mask)
    callers, match = np.array(callers), np.array(match)
    check(len(callers) == 51, "caller total")
    files = np.array([[len(set(names[m & (wi == w)])) for w in range(len(weeks))]
                      for m in match])
    # One row per caller, one column per week. Repetition multiplies moments,
    # never the number of distinct recording names in the support check.
    by_week = np.eye(len(weeks))[wi]
    counts = match @ by_week
    weights = (counts / counts.sum(axis=1, keepdims=True)).mean(axis=0)
    used = match.sum(axis=0)
    print("Files, weeks", len(set(names)), len(weeks))
    print("Caller rows, crowded, too few files, used, caller files, caller weeks",
          caller.sum(), (caller & ~eligible).sum(), (caller & eligible).sum() - len(callers),
          len(callers), len(set(names[callers])), len(set(wi[callers])))
    print("Other rows, matched, matched twice or more, most uses, total links",
          (~caller).sum(), (used > 0).sum(), (used > 1).sum(), used.max(), used.sum())
    print("Matched files, weeks, weeks also supplying callers",
          len(set(names[used > 0])), (weights > 0).sum(), (weights[np.unique(wi[callers])] > 0).sum())
    print("Largest comparison share, week", f"{weights.max():.6f}", weeks[weights.argmax()])
    print("Fewest distinct comparison files / weeks per caller", files.sum(1).min(),
          (files > 0).sum(1).min())
    check(not np.any((col("again") == 1) & (col("clicks") < 2)), "inconsistent return")
    for least in (2, 3):
        y = (col("again") == 1).astype(float)
        if least == 3:
            y *= col("clicks") >= 3
        totals = match @ (by_week * y[:, None])
        analyze(rows, least, weeks, wi[callers], y[callers], counts, files, totals)


def direct(rows, least, weeks, samples):
    """Second path: scan candidate lists, recording sets and week multiplicities."""
    eligible = [r for r in rows if float(r["crowded"]) <= 1.]
    by_key = {}
    for r in eligible:
        if r["who"] == "other":
            key = (r["recording"][:7], r["silence"])
            by_key.setdefault(key, []).append(r)
    pools = []
    for r in eligible:
        if r["who"] != "caller":
            continue
        peers = []
        for p in by_key.get((r["recording"][:7], r["silence"]), []):
            if p["recording"] == r["recording"]:
                continue
            if max(float(r["share"]), float(p["share"])) > 2 * min(float(r["share"]), float(p["share"])):
                continue
            if abs(float(r["loudness"]) - float(p["loudness"])) <= 5:
                peers.append(p)
        pools.append((r, peers))

    def outcome(r):
        return int(r["again"]) and (least == 2 or int(r["clicks"]) >= 3)

    for sample in samples:
        w = Counter(dict(zip(weeks, map(int, sample))))
        kept, seen, expected = 0, 0, 0.
        for r, peers in pools:
            copies = w[int(r["week"])]
            if not copies:
                continue
            pool = [p for p in peers if w[int(p["week"])]]
            if len({p["recording"] for p in pool}) < 3:
                continue
            kept += copies
            seen += copies * outcome(r)
            expected += copies * (sum(w[int(p["week"])] for p in pool if outcome(p))
                                  / sum(w[int(p["week"])] for p in pool))
        yield kept, seen, expected


def samples(weeks, size, seed):
    indices = np.random.default_rng(seed).integers(0, weeks, (size, weeks))
    mult = np.zeros(indices.shape)
    np.add.at(mult, (np.arange(size)[:, None], indices), 1)
    return mult


def score(mult, caller_week, y, counts, files, totals):
    copies = mult[:, caller_week]
    fixed = totals.sum(axis=1) / counts.sum(axis=1)
    supported = ((mult > 0) @ files.T) >= 3
    pool_sizes = mult @ counts.T
    rates = np.divide(mult @ totals.T, pool_sizes,
                      out=np.zeros_like(pool_sizes), where=pool_sizes > 0)

    def stats(keep, fractions):
        n = keep.sum(axis=1)
        a = keep @ y
        e = (keep * fractions).sum(axis=1)
        return np.column_stack([n, a, e])

    return (stats(copies, fixed), stats(copies * supported, rates),
            stats(copies * supported, fixed))


def show(label, result):
    n, a, e = result.T
    valid = (n > 0) & (e > 0)
    check(valid.all(), f"{label}: inconclusive with {(~valid).sum()} invalid draws")
    diff, ratio = (a - e) / n, a / e
    lo, hi = np.percentile(ratio, [2.5, 97.5])
    d0, d1 = np.percentile(diff, [2.5, 97.5])
    print(f"{label:24} D [{d0:+.6f},{d1:+.6f}] R [{lo:.6f},{hi:.6f}]",
          f"invalid {(~valid).sum()}")
    return ratio, lo


def analyze(rows, least, weeks, wi, y, counts, files, totals):
    print("Minimum clicks", least)
    args = wi, y, counts, files, totals
    unit = np.ones((1, len(weeks)))
    base = score(unit, *args)[1]
    n, a, e = base[0]
    reference = (51, 27, 31.5) if least == 2 else (51, 24, 29.6)
    check((n, a, round(e, 1)) == reference, "replay")
    print(f"Full {a:.0f}/{n:.0f} expected {e:.6f} D {(a - e) / n:+.6f} R {a / e:.6f}")
    active = np.unique(wi)
    original = np.zeros((4000, len(weeks)))
    original[:, active] = samples(len(active), 4000, 0)
    show("Caller weeks, fixed", score(original, *args)[0])
    mult = samples(len(weeks), 100000, 2759)
    batches = [score(x, *args) for x in np.split(mult, 10)]
    fixed, joint, retained = [np.vstack(pieces) for pieces in zip(*batches)]
    r0, p0 = show("All weeks, fixed", fixed)
    r1, p1 = show("All weeks, rematched", joint)
    show("Retained callers, fixed", retained)
    lost = fixed[:, 0] - joint[:, 0]
    print(f"Lost support in {(lost > 0).sum()} draws. Lost {lost.sum():.0f} of "
          f"{fixed[:, 0].sum():.0f} copies, maximum {lost.max():.0f}")
    print(f"Lower R change {p1 - p0:+.6f}, joint lower minus 4/6.5 {p1 - BORDER:+.6f}")
    print("Ten blocks, change in lower R", *(f"{x:+.5f}" for x in
          (np.percentile(r1.reshape(10, -1), 2.5, axis=1)
           - np.percentile(r0.reshape(10, -1), 2.5, axis=1))))
    deleted = score(1 - np.eye(len(weeks)), *args)[1]
    check((deleted[:, [0, 2]] > 0).all(), "unsupported deletion")
    r = deleted[:, 1] / deleted[:, 2]
    j = abs(r - a / e).argmax()
    print(f"Delete one R {r.min():.6f}..{r.max():.6f}. Largest change {r[j] - a/e:+.6f} "
          f"week {weeks[j]}, retained {int(deleted[j, 0])}")
    print("Week start (Thu), caller rows, returns, expected, joint R with week removed")
    rates = totals.sum(axis=1) / counts.sum(axis=1)
    for i, w in enumerate(weeks):
        start = date(1970, 1, 1) + timedelta(days=7 * int(w))
        print(w, start, (wi == i).sum(), int(y[wi == i].sum()),
              f"{rates[wi == i].sum():.5f}", f"{r[i]:.6f}")
    test = np.vstack((unit, mult[:100], 1 - np.eye(len(weeks))))
    checks = np.vstack((base, joint[:100], deleted))
    check(np.allclose(list(direct(rows, least, weeks, test)), checks, atol=1e-10, rtol=0),
          "direct check")
    print("Row checks passed", len(test))


if __name__ == "__main__":
    design(read())
