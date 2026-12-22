"""T03. Score the next recorded click beyond the target area. Python 3.12."""
import csv
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import mean
from typing import NamedTuple

K = 12
DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


class Call(NamedTuple):
    row: int
    day: str
    group: str
    clan: str
    prefix: tuple
    target: bool


def library(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected S02 Pacific v2")
    blocks = defaultdict(list)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            if r["clan_name"] in ("", "#N/A"):
                counts["no clan"] += 1
                continue
            g = tuple(float(r[f"ICI{k}"] or 0) for k in range(1, 5))
            if int(r["nclicks"]) < 5 or min(g) <= 0:
                counts["short or invalid"] += 1
                continue
            nxt = float(r["ICI5"] or 0)
            assert (nxt > 0) == (int(r["nclicks"]) >= 6)
            blocks[r["loc"], int(r["year"])].append(
                Call(i, r["date"], r["grpvar"], r["clan_name"], tuple(map(log, g)), 0 < nxt <= .3))
            counts["prefix"] += 1
    print("input", dict(counts))
    return blocks


def donor(blocks, where, clan):
    area, year = where
    options = []
    for (place, when), sample in blocks.items():
        if place == area or when >= year:
            continue
        n = sum(x.clan == clan for x in sample)
        size = min(n, len(sample)-n)
        if size >= K:
            options.append((-when, -size, place))
    if options:
        y, _, a = min(options)
        return a, -y


def predict(x, sample):
    a, b, c, d = x.prefix
    ranked = []
    for r in sample:
        w, u, v, z = r.prefix
        ranked.append((abs(a-w)+abs(b-u)+abs(c-v)+abs(d-z), r.row, r))
    ranked.sort()
    arms = [[], []]
    for _, _, r in ranked:
        side = arms[int(x.clan == r.clan)]
        if len(side) < K:
            side.append(r.target)
        if len(arms[0]) == len(arms[1]) == K:
            break
    same, other = mean(arms[1]), mean(arms[0])
    return same, other, mean(r.target for _, _, r in ranked[:K]), (same+other)/2


def estimates(subset):
    return tuple(mean(values) for values in zip(*subset, strict=True))


def metrics(days):
    a, b, c, d = estimates(days)
    return (b-a, c-a, d-a)


def run(path):
    blocks = library(path)
    targets = defaultdict(list)
    for key, sample in blocks.items():
        for x in sample:
            targets[key, x.clan].append(x)
    days = defaultdict(list)
    strata = {s: defaultdict(lambda: defaultdict(list)) for s in ("area", "donor")}
    missed, omitted, positives = [0]*4, 0, 0
    for (place, clan), rows in sorted(targets.items()):
        ref = donor(blocks, place, clan)
        if ref is None:
            omitted += len(rows)
            continue
        train = blocks[ref]
        assert {r.day for r in train}.isdisjoint(r.day for r in rows)
        assert {r.group for r in train}.isdisjoint(r.group for r in rows)
        for x in rows:
            preds = predict(x, train)
            losses = tuple((p-x.target)**2 for p in preds)
            days[x.day].append(losses)
            strata["area"][place[0]][x.day].append(losses)
            strata["donor"][ref][x.day].append(losses)
            positives += x.target
            for j, p in enumerate(preds):
                missed[j] += (p >= .5) != x.target
            print("row", x.row, int(x.target), *preds, *ref)
    summary = {d: estimates(rows) for d, rows in days.items()}
    for day, row in sorted(summary.items()):
        print("day", day, len(days[day]), *row)
    print("support", sum(map(len, days.values())), positives, len(days), "no block", omitted)
    print("losses", *estimates(summary.values()), "misses", *missed)
    print("gains", *metrics(summary.values()))
    # A single date can span two areas. Drop the entire date on omission.
    for name, labels in strata.items():
        for label, sample in sorted(labels.items()):
            inside = [estimates(v) for v in sample.values()]
            outside = [v for d, v in summary.items() if d not in sample]
            print(name, label, len(inside), "within", *metrics(inside),
                  "without", metrics(outside) if outside else None)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
