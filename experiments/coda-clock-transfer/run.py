"""T-3278 follow-up. Fit once on early coda groups and check later arrival lags."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = ("sw090a", "sw090b")
COUNTS = [(131, 83), (66, 69), (13, 13), (74, 73), (49, 57)]
LATE = (3, 4, 5)
LIMIT = F("0.100")


class Coda(NamedTuple):
    line: int
    rec: str
    time: F
    gaps: tuple


def parse(row, line):
    try:
        n, time = F(row["nClicks"]), F(row["TsTo"])
        if not (4 <= n <= 41 and n.denominator == 1 and time >= 0):
            return None
        gaps = tuple(F(row[f"ICI{i}"]) for i in range(1, int(n)))
    except (ValueError, ZeroDivisionError):
        return None
    if min(gaps) < F("0.015"):
        return None
    return Coda(line, row["REC"], time, gaps)


def read(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Expected the pinned S19A CSV")
    counts, groups = Counter(), defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"]
            if tag not in TAGS:
                continue
            if row["Date"] not in ("31-03-2015", "31-מרץ-2015"):
                raise ValueError(f"Unexpected date at row {line}")
            prefix = row["REC"].split("_")[0]
            if not prefix.startswith(tag) or prefix[len(tag):] not in ("001", "002", "003", "004", "005"):
                raise ValueError(f"Unexpected recording at row {line}")
            key = int(prefix[-3:]), tag
            counts[key] += 1
            coda = parse(row, line)
            if coda is not None:
                groups[key].append(coda)
    if [tuple(counts[i, tag] for tag in TAGS) for i in range(1, 6)] != COUNTS:
        raise ValueError("Recording counts differ from the plan")
    return groups


def links(left, right, reverse=False):
    """No times in the linkage. Check uniqueness on the complete candidate graph."""
    candidates = []
    for a, b in product(left, right):
        gaps = b.gaps[::-1] if reverse else b.gaps
        if len(a.gaps) == len(gaps) and all(abs(x-y) <= F(2, 1000) for x, y in zip(a.gaps, gaps)):
            candidates.append((a, b))
    counts = Counter(row.line for pair in candidates for row in pair)
    keep = [(a, b) for a, b in candidates if counts[a.line] == counts[b.line] == 1]
    return keep, len(candidates)-len(keep)


def fit(pairs):
    """Return intercept and slope of A minus B on B time. Exact decimal inputs."""
    x = [b.time for _, b in pairs]
    y = [a.time-b.time for a, b in pairs]
    mx, my = mean(x), mean(y)
    slope = sum((t-mx)*(v-my) for t, v in zip(x, y)) / sum((t-mx)**2 for t in x)
    return my-slope*mx, slope


def errors(pairs, model):
    offset, slope = model
    return [abs(a.time-b.time-offset-slope*b.time) for a, b in pairs]


def score(pairs, model):
    values = errors(pairs, model)
    worst = max(values)
    row = min((a.line, b.line) for (a, b), v in zip(pairs, values) if v == worst)
    return median(values), worst, sum(v <= LIMIT for v in values), row


def ms(x):
    return f"{float(1000*x):.4f}"


def evaluate(groups):
    pairs, decoys = {}, {}
    for i, expected in enumerate(COUNTS, 1):
        a, b = (groups[i, tag] for tag in TAGS)
        pairs[i], ambiguous = links(a, b)
        decoys[i], _ = links(a, b, reverse=True)
        print(i, "raw", *expected, "eligible", len(a), len(b), "ambiguous edges", ambiguous,
              "linked", len(pairs[i]), "reversed", len(decoys[i]))
    if min(map(len, pairs.values())) < 3:
        return "inconclusive: too few links"
    early = pairs[1] + pairs[2]
    if len({b.time for _, b in early}) < 2:
        return "inconclusive: no time span"
    for tag in TAGS:
        if (max(r.time for i in (1, 2) for r in groups[i, tag])
                >= min(r.time for i in LATE for r in groups[i, tag])):
            return "inconclusive: groups overlap in time"

    line = fit(early)
    latest = median(a.time-b.time for a, b in pairs[2])
    pooled = median(a.time-b.time for a, b in early)
    print("intercept s %.7f rate ppm %+.6f latest s %.7f pooled s %.7f" %
          (line[0], line[1]*1000000, latest, pooled))
    models = {"line": line, "latest": (latest, 0), "pooled": (pooled, 0)}
    medians = {}
    for name, model in models.items():
        medians[name] = []
        for i in LATE:
            typical, worst, hits, rows = score(pairs[i], model)
            medians[name].append(typical)
            print(name, i, "median/max ms", ms(typical), ms(worst), "within 100 ms", hits,
                  "of", len(pairs[i]), "worst rows", *rows)
        print(name, "mean of medians ms", ms(mean(medians[name])))
    gain = [x-y for x, y in zip(medians["latest"], medians["line"])]
    for k, i in enumerate(LATE):
        print("omit test", i, "gain ms", ms(mean(gain[:k]+gain[k+1:])))

    late = [p for i in LATE for p in pairs[i]]
    omissions = []
    # Include eligible excerpts with no link. Removing one leaves the line unchanged.
    for rec in sorted({b.rec for i in (1, 2) for b in groups[i, TAGS[1]]}):
        remaining = [(a, b) for a, b in early if b.rec != rec]
        if len({b.time for _, b in remaining}) < 2:
            print("missing refit without", rec)
            continue
        omissions.append(max(errors(late, fit(remaining))))
    if omissions:
        print("early REC refits", len(omissions), "worst ms", ms(max(omissions)))

    reversed_count = sum(len(decoys[i]) for i in LATE)
    print("late links original/reversed", len(late), reversed_count)
    passed = max(errors(late, line)) <= LIMIT and min(gain) > 0 and len(late) >= 5*reversed_count
    return "pass" if passed else "retire"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("table", type=Path)
    print("Decision", evaluate(read(cli.parse_args().table)))
