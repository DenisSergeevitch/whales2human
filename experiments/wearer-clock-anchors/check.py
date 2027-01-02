"""Audit timing coverage only. No waveform or caller decision. Python 3.11+."""
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
import hashlib
import math
from pathlib import Path
import sys


def verified(path, digest):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"input changed: {path}")
    return path


def rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def prepare(row):
    try:
        start, duration = float(row["TsTo"]), float(row["Duration"])
        gaps = tuple(float(row["ICI" + str(i)]) for i in range(1, 4))
        if not (float(row["nClicks"]) >= 4 and duration >= 0
                and all(math.isfinite(x) for x in (start, duration, *gaps)) and min(gaps) > 0):
            return None
    except (ValueError, TypeError):
        return None
    return (start, start + max(duration, sum(gaps)), gaps, row["REC"], int(float(row["Focal"])))


def inside(coda, bounds, offset=0, pad=0):
    return bounds[0] + pad <= coda[0] + offset and coda[1] + offset <= bounds[1] - pad


def matches(coda, times, shift, tol):
    left = coda[0] + shift - 5
    i = bisect_left(times, left)
    j = min(len(times) - 3, bisect_right(times, left + 10))
    return sum(all(abs(times[p+k+1] - times[p+k] - g) <= tol + 1e-10
                   for k, g in enumerate(coda[2])) for p in range(i, j))


def describe(group):
    roles = Counter(r[4] for r in group)
    recs = [{r[3] for r in group if r[4] == flag} for flag in (0, 1)]
    return (f"{len(group)} rows, {roles[1]} Focal=1, {roles[0]} Focal=0, "
            f"{len(recs[0] | recs[1])} REC, {len(recs[0] & recs[1])} mixed")


def score(group, times, shift, tol=.003):
    if not times or not group:
        return None
    counts = [matches(c, times, shift, tol) for c in group]
    blocks = {c[3] for n, c in zip(counts, group) if n == 1}
    return sum(n > 0 for n in counts), counts.count(1), len(blocks)


def main(source, clicks, positions):
    calls = rows(verified(source, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"))
    dep = rows(verified(positions, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"))
    bounds = {r["tag"][-4:]: (float(r["on_whale_s"]) + 60, float(r["off_whale_s"]) - 60)
              for r in dep if r["tag"].startswith("sw15_") and r["tag"][5:8] in ("061", "090")}
    cases = [("061b", "061a", 4986), ("061b", "061c", -3832),
             ("090a", "090c", -4789), ("090b", "090c", -3340)]
    streams = {t: set() for a, b, _ in cases for t in (a, b)}
    lookup = {f'"sw15_{key}"'.encode(): key for key in streams}
    with open(verified(clicks, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"), "rb") as f:
        next(f)
        for line in f:
            if b'"sw15_0' in line:
                _, ts, tag, _ = line.split()
                if tag in lookup:
                    streams[lookup[tag]].add(float(ts))
    times = {key: sorted(t) for key, t in streams.items()}
    print("S429C unique times", {k: len(times[k]) for k in sorted(times)})
    print("Scores = rows with any hit, exactly one hit, REC with a unique hit")
    print("Controls ordered -300 to +300 s in 60 s steps, excluding 0")
    for a, b, delta in cases:
        listed = [r for r in calls if r["Tag"] == "sw"+a]
        valid = [c for r in listed if (c := prepare(r)) is not None]
        src = [c for c in valid if inside(c, bounds[a])]
        nominal = [c for c in src if inside(c, bounds[b], delta)]
        safe = [c for c in src if inside(c, bounds[b], delta, 5)]
        common = [c for c in safe if inside(c, bounds[b], delta, 305)]
        print(f"\n{a} -> {b} ({delta:+d} s) listed {len(listed)}, valid {len(valid)}")
        print("  source ", describe(src))
        print("  nominal", describe(nominal))
        print("  safe   ", describe(safe))
        print("  common ", describe(common))
        print("  own source", score(src, times[a], 0), "own safe", score(safe, times[a], 0),
              "target safe", score(safe, times[b], delta))
        if not common or not times[b]:
            print("  inconclusive, no common denominator or no target stream")
            continue
        for tol in (.003, .010):
            aligned = score(common, times[b], delta, tol)
            control = [score(common, times[b], delta+d, tol)[1] for d in range(-300, 301, 60) if d]
            passed = aligned[1] >= 5 and aligned[2] >= 2 and aligned[1] > max(control)
            print(f"  {tol*1000:.0f} ms own", score(common, times[a], 0, tol),
                  "aligned", aligned, "shift unique", control, "pass", passed)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
