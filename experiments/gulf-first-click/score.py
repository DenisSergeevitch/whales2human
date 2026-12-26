"""T-1362 / #3518. Compare Gulf train starts with last shallow samples."""
import argparse
import hashlib
from bisect import bisect_left
from collections import Counter
from functools import cache
from itertools import combinations, pairwise, permutations, product
from math import isfinite
from typing import NamedTuple

import numpy as np
from pypdf import PdfReader

CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
LATTE = "764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963"
CLOCK = dict(a=40164, b=37731, c=38055)
LEVELS = (5, 10, 25)


class Start(NamedTuple):
    first: float
    tag: str
    tenth: float
    depth: float


def verify(path, digest):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Expected SHA-256 {digest}")


def trains(path):
    rows = {key: {} for key in CLOCK}
    tags = {f'"sw02_254{key}"'.encode(): key for key in CLOCK}
    with open(path, "rb") as f:
        next(f)
        for line in f:
            if b'"sw02_254' not in line:
                continue
            _, s, tag, z = line.split()
            if tag in tags:
                rows[tags[tag]].setdefault(float(s), float(z) if z != b"NA" else np.nan)

    times, starts = {}, {}
    for key, data in rows.items():
        stamp = sorted(t for t in data if t + CLOCK[key] >= 55200)
        ts = times[key] = [t + CLOCK[key] for t in stamp]
        starts[key] = [Start(t, key, ts[i + 9], data[stamp[i]])
                       for i, t in enumerate(ts[:-9])
                       if (not i or t - ts[i - 1] > 300) and ts[i + 9] - t < 60]
        print(key, "unique, retained, trains", len(data), len(ts), len(starts[key]))
    return times, starts


def tracks(path):
    raw = PdfReader(path).pages[378]["/Resources"]["/XObject"]["/Fm0"].get_data()
    # Figure 1 plots rectangles in three contiguous runs, then the ranges.
    runs = []
    current = {}
    for line in raw.splitlines():
        if line.endswith(b" re"):
            x, y, _, h = map(float, line.split()[:4])
            if x in current:
                raise ValueError("Duplicate trace column")
            current[x] = (1829.88 - (y + h / 2)) * 800 / (1829.88 - 1029.55)
        elif line != b"f" and current:
            runs.append(current)
            current = {}
            if len(runs) == 3:
                break
    if list(map(len, runs)) != [13739, 13749, 13743]:
        raise ValueError("Unexpected Figure 1 depth series")
    grid = {x: 40182 + 3 * i for i, x in enumerate(sorted(runs[1]))}
    return {k: {grid[x]: z for x, z in run.items()} for k, run in zip(CLOCK, runs)}


def sample(t):
    return 40182 + 3 * int((t - 40182) // 3)


def departure(curve, t, level):
    """Return L, with D = L + 3. A missing dot breaks the run."""
    s = sample(t)
    if s not in curve or curve[s] < level:
        return None
    while s in curve and curve[s] >= level:
        s -= 3
    return s if s in curve else None


def order(last, cue, band=0):
    if last is None:
        return "unknown"
    if last > cue + band:
        return "after"
    if last + 3 < cue - band:
        return "before"
    return "overlap"


def match(times, starts, shifts, drops=None):
    for x, y in combinations(CLOCK, 2):
        edge = max(times[k][0] + shifts[k] for k in (x, y))
        events = sorted((s.first + shifts[k], s) for k in (x, y) for s in starts[k])
        used = set()
        for (t, a), (u, b) in pairwise(events):
            btime = t - shifts[b.tag]
            ts = times[b.tag]
            if a.tag == b.tag:
                reason = "same"
            elif u - t > 600:
                reason = "far"
            elif a in used or b in used:
                reason = "used"
            elif t - 300 < edge:
                reason = "edge"
            elif bisect_left(ts, btime - 300) != bisect_left(ts, btime - 3):
                reason = "prior"
            else:
                used.update([a, b])
                if isfinite(b.depth):
                    yield a, b, btime, u - t >= b.depth / 2
                    continue
                reason = "missing"
            if drops is not None:
                drops[reason] += 1


def distinct(links, omit=None):
    first = {}
    for a, b, cue, possible in links:
        if possible and omit not in (a.tag, b.tag) and (b not in first or cue < first[b][1]):
            first[b] = a, cue
    return first


def substitute(starts, curves, cases, last):
    """Hold departures fixed and assign other dives' delays on the same tag."""
    targets = sorted({a for a, _ in cases.values()})
    print("distinct initiating trains", len(targets))
    options = []
    missing = 0

    def hit(b, t):
        nonlocal missing
        z = curves[b.tag].get(sample(t))
        missing += z is None
        return int(z is not None and z < 10 and order(last(b), t) == "after")

    for tag, events in starts.items():
        pool = {}
        for s in events:
            if last(s) is None:
                print(tag, "unresolved crossing")
            elif last(s) < 55200:
                print(tag, "crossing before cutoff")
            elif last(s) in pool:
                print(tag, "later train of same dive")
            else:
                pool[last(s)] = s
        group = [s for s in targets if s.tag == tag]
        print(tag, "starts, donors, targets", len(events), len(pool), len(group))
        if any(a not in pool.values() for a in group):
            print("Ineligible target, no joint score")
            return
        scores = Counter()
        for a in group:
            for b, (source, _) in sorted(cases.items()):
                if source != a:
                    continue
                wins = []
                for donor in pool.values():
                    if donor == a:
                        continue
                    delay = donor.first - last(donor)
                    t = last(a) + delay
                    wins.append(hit(b, t))
                    scores[a, donor] += wins[-1]
                    if not wins[-1]:
                        print(tag + ">" + b.tag, "miss: delay, cue minus B last shallow (s)",
                              f"{delay:.1f}", f"{t - last(b):+.1f}")
                print("initiator", targets.index(a) + 1, tag + ">" + b.tag,
                      "true, D, other dives in time order", hit(b, a.first),
                      hit(b, last(a) + 3), wins)
        totals = [sum(scores[a, d] for a, d in zip(group, donors))
                  for donors in permutations(pool.values(), len(group))
                  if all(a != d for a, d in zip(group, donors))]
        print("assignments", len(totals))
        options.append(totals)
    print("missing samples", missing)
    if all(options):
        print("hits: assignments", dict(sorted(Counter(map(sum, product(*options))).items())))
    else:
        print("No joint assignment")


def main(clicks, pdf, delays):
    verify(clicks, CLICKS)
    verify(pdf, LATTE)
    times, starts = trains(clicks)
    drops = Counter()
    links = list(match(times, starts, dict.fromkeys(CLOCK, 0), drops))
    cases = distinct(links)
    print("excluded adjacent pairs", dict(drops))
    if (len(links), sum(p for *_, p in links), len(cases)) != (10, 9, 7):
        raise ValueError("Failed #3150 Gulf replay")
    curves = tracks(pdf)

    @cache
    def last(s, level=10):
        return departure(curves[s.tag], s.first, level)

    if delays:
        substitute(starts, curves, cases, last)
        return

    def gap(s, t):
        return "-" if s is None or t is None else f"{s - t:+.1f}"

    def counts(rows):
        return len(rows), sum(order(last(b), cue) == "after" for b, (_, cue) in rows.items())

    print("B_id A>B status shallow_at_A L_B-minus-first(s) at 5/10/25m",
          "L_B-minus-tenth(s) L_B-minus-L_A(s) order10 stable")
    ids = {b: i for i, b in enumerate(sorted({b for _, b, _, _ in links}), 1)}
    for a, b, cue, possible in sorted(links, key=lambda row: (row[1], row[2])):
        status = "early" if not possible else "keep" if cases[b][0] == a else "extra"
        depth = curves[b.tag].get(sample(cue))
        stress = {order(last(b, h), cue, 30) for h in LEVELS}
        stable = stress.pop() if stress in ({"after"}, {"before"}) else "-"
        print(ids[b], a.tag + ">" + b.tag, status, "-" if depth is None else depth < 10,
              *(gap(last(b, h), cue) for h in LEVELS), gap(last(b), a.tenth),
              gap(last(b), last(a)), order(last(b), cue), stable)
    for level in LEVELS:
        for band in (0, 30):
            print("level, band", level, band,
                  dict(Counter(order(last(b, level), cue, band) for b, (_, cue) in cases.items())))
    for omit in CLOCK:
        print("omit", omit, "possible, after", *counts(distinct(links, omit)))

    rng = np.random.default_rng(20261222)
    shifted = []
    for _ in range(999):
        draws = [rng.choice([-1, 1]) * rng.uniform(1200, 5400) for _ in range(12)]
        offsets = dict(a=0, b=draws[9], c=draws[10])
        shifted.append(counts(distinct(match(times, starts, offsets))))
    print("observed shift_total mean central95 at_least_observed")
    for label, n, sims in zip(("possible", "after"), counts(cases), np.array(shifted).T):
        print(label, n, sims.sum(), f"{sims.mean():.4f}", np.quantile(sims, [.025, .975]),
              np.count_nonzero(sims >= n))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks")
    parser.add_argument("pdf")
    parser.add_argument("--delays", action="store_true")
    main(**vars(parser.parse_args()))
