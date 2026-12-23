"""T-867. Delete each click of a six, preserving time between survivors."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from itertools import combinations, permutations
from pathlib import Path

import numpy as np

DOM = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
MED = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
ORDERS = np.array(list(permutations(range(4))))  # identity first
PAIRS = np.array(list(combinations(range(1, 5), 2)))


def read(path, area):
    dom = area == "DOM"
    if hashlib.sha256(path.read_bytes()).hexdigest() != (DOM if dom else MED):
        raise ValueError("Use pinned S01 and S782M")
    groups = defaultdict(lambda: defaultdict(list))
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            if dom:
                if not 1 <= int(r["codaNUM2018"]) <= 4930:
                    continue
                d = datetime.strptime(r["Date"], "%d/%m/%Y").date()
                key, n = r["Unit"], int(r["nClicks"])
            else:
                if r["loc"] != area:
                    continue
                d = date(*(int(r[k]) for k in ("year", "month", "day")))
                key, n = area, int(r["nclicks"])
            if n not in (5, 6):
                counts["other"] += 1
                continue
            gaps = [float(r[f"ICI{i}"] or 0) for i in range(1, n)]
            if not all(x > 0 for x in gaps):
                counts["invalid"] += 1
                continue
            groups[key, d][n].append((line, gaps))
            counts[n] += 1
    print(area, counts)
    return groups


def unit(x):
    return x / x.sum(axis=-1, keepdims=True)


def score(gaps, bank, scale):
    times = np.cumsum([0]+gaps)
    candidates = np.array([np.diff(np.delete(times, i)) for i in range(6)])
    if scale:
        candidates = unit(candidates)
    # candidate x reference x order x gap
    distances = abs(candidates[:, None, None, :] - bank[None, :, :, :]).sum(axis=-1)
    best = distances.min(axis=1)
    edge = best[[0, 5]].min(axis=0)

    def wins(other):
        diff = other - edge
        return np.where(abs(diff) <= 1e-12, 0.5, (diff > 0).astype(float))

    all_four = wins(best[1:5].min(axis=0))
    balanced = wins(best[PAIRS].min(axis=1)).mean(axis=0)
    return np.stack((all_four, balanced)), best[:, 0]


def summarize(records):
    by_day = defaultdict(list)
    for d, _, scores in records:
        by_day[d].append(scores)
    return np.mean([np.mean(v, axis=0) for v in by_day.values()], axis=0)


def run(groups):
    prior, records = {}, []
    skipped = 0
    challenges = defaultdict(list)
    for (key, day), calls in sorted(groups.items()):
        for line, gaps in calls[6]:
            if key not in prior:
                skipped += 1
                continue
            origin, bank = prior[key]
            scores, distances = score(gaps, unit(bank), True)
            for scale, first in [(False, False), (True, True), (False, True)]:
                refs = bank[:1] if first else bank
                other = score(gaps, unit(refs) if scale else refs, scale)[0]
                challenges[scale, first].append((day, origin, other))
            records.append((day, origin, scores))
            if "--details" in sys.argv:
                print("case", line, day, origin, *scores[:, 0], *scores.mean(axis=1),
                      "distances", *distances)
        if calls[5]:
            prior[key] = day, np.array([g for _, g in calls[5]])[:, ORDERS]
    print("issued, skipped, dates, donor dates, outcomes", len(records), skipped,
          len({d for d, _, _ in records}), len({a for _, a, _ in records}),
          Counter(float(s[0, 0]) for _, _, s in records))
    for name, values in zip(("all", "balanced"), summarize(records)):
        print(name, "edge, null, excess, orders >= real", values[0], values.mean(),
              values[0]-values.mean(), int((values >= values[0]-1e-12).sum()))
    for (scaled, first), subset in [((True, False), records), *challenges.items()]:
        rates = summarize(subset)[0]
        print('challenge scaled, first only, original, reverse, mean',
              scaled, first, rates[0], rates[-1], rates.mean())
    for d in sorted({d for d, _, _ in records}):
        sub = [v for v in records if v[0] == d]
        values = summarize(sub)[0]
        print("day", d, len(sub), values[0], values.mean())
    for y in sorted({d.year for target, bank, _ in records for d in (target, bank)}):
        keep = [v for v in records if y not in (v[0].year, v[1].year)]
        if not keep:
            print("omit", y, "no rows")
            continue
        values = summarize(keep)
        print("omit", y, len(keep), *(values[:, 0]-values.mean(axis=1)))


if __name__ == "__main__":
    run(read(Path(sys.argv[1]), "DOM"))
    for region in ("HEL", "BAL"):
        run(read(Path(sys.argv[2]), region))
