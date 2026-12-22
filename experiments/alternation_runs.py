"""T-872. Six alternating marks after preserving the order of run roles."""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from itertools import groupby
from math import comb
from pathlib import Path
from statistics import mean

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DAYS = dict(zip("106 114 119 061 078 085 090".split(),
                "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))


def selected(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S01 dialogue CSV")
    tags = defaultdict(Counter)
    data = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row["REC"]
            if rec[2:5] not in DAYS:
                continue
            tags[DAYS[rec[2:5]]][rec[:6]] += 1
            data[rec].append((Decimal(row["TsTo"]), line, row["Whale"],
                              Decimal(row["Duration"]), int(row["nClicks"])))
    for day, counts in sorted(tags.items()):
        tag = min(counts, key=lambda t: (-counts[t], t))
        for rec in sorted(data):
            if rec.startswith(tag):
                yield day, rec, sorted(data[rec])


def parts(rows, split):
    j = 0
    for i in range(1, len(rows)):
        dt = rows[i][0]-rows[i-1][0]
        if dt > 8 or (split and dt < rows[i-1][3]):
            yield rows[j:i]
            j = i
    yield rows[j:]


def panel(part, neighbors):
    runs = [(x, len(list(rows))) for x, rows in groupby(r[2] for r in part)]
    roles, lengths = zip(*runs)
    keys, strata = {}, defaultdict(list)
    for i in range(1, len(runs)-1):
        key = roles[i-1:i+2] if neighbors else roles[i]
        keys[i] = key
        strata[key].append(i)
    windows, chances = [], []
    for i in range(len(runs)-5):
        if roles[i:i+6] != roles[i:i+2]*3:
            continue
        ix = range(i+1, i+5)
        p = F(1)
        for key, needed in Counter(keys[j] for j in ix).items():
            pool = strata[key]
            ones = sum(lengths[k] == 1 for k in pool)
            p *= F(comb(ones, needed), comb(len(pool), needed))
        windows.append(ix)
        chances.append(p)
    return lengths, strata, windows, chances


def count(lengths, windows):
    return sum(all(lengths[j] == 1 for j in ix) for ix in windows)


def randomize(data, days):
    rng = random.Random(669)
    scores = [0.] * 9999
    for day, lengths, strata, windows, chances in data:
        if not any(0 < p < 1 for p in chances):
            continue
        observed = count(lengths, windows)
        candidate = list(lengths)
        pools = [ix for ix in strata.values() if len({lengths[j] == 1 for j in ix}) > 1]
        for k in range(len(scores)):
            for ix in pools:
                vals = [lengths[j] for j in ix]
                rng.shuffle(vals)
                for j, v in zip(ix, vals):
                    candidate[j] = v
            scores[k] += (count(candidate, windows)-observed)/days[day][0]
    print("upper count + corrected tail", sum(v >= -1e-10 for v in scores),
          (1+sum(v >= -1e-10 for v in scores))/10000)


def run(files, mode):
    days, tests = defaultdict(Counter), []
    audit = Counter()
    for day, rec, rows in files:
        if mode == "ties first":
            # Extra check: do not rescue even a fragment of a tied segment.
            chunks = (p for block in parts(rows, False)
                      if len({r[0] for r in block}) == len(block)
                      for p in parts(block, True))
        else:
            chunks = parts(rows, mode == "no overlap")
        for part in chunks:
            audit["segments"] += 1
            if len({r[0] for r in part}) < len(part):
                audit["tie"] += 1
                continue
            if len(part) < 6:
                audit["short"] += 1
                continue
            if mode == "binary" and len({r[2] for r in part}) != 2:
                audit["other"] += 1
                continue
            lengths, strata, windows, chances = panel(part, mode == "flanks")
            if not windows:
                audit["no candidates"] += 1
                continue
            audit.update({"used": 1, "codas": len(part), "clicks": sum(r[4] for r in part),
                          "runs": len(lengths)})
            tests.append((day, lengths, strata, windows, chances))
            hits = count(lengths, windows)
            for j, v in enumerate([len(windows), hits, sum(chances),
                                   sum(0 < p < 1 for p in chances)]):
                days[day][j] += v
            if "--details" in sys.argv:
                print("segment", day, part[0][1], part[-1][1], hits, len(windows),
                      float(sum(chances)))
    print(mode, audit)
    for d, row in days.items():
        n, h, e, v = [row[i] for i in range(4)]
        print(d, n, h, float(e), v, float((h-e)/n))
    if not days:
        return
    obs = [F(v[1], v[0]) for v in days.values()]
    exp = [v[2]/v[0] for v in days.values()]
    print("totals", [float(sum(v[j] for v in days.values())) for j in range(4)])
    print("equal date", float(mean(obs)), float(mean(exp)), float(mean(obs)-mean(exp)))
    if len(days) > 1:
        print("omissions", [float(mean(obs[:i]+obs[i+1:])-mean(exp[:i]+exp[i+1:]))
                            for i in range(len(days))])
    if mode == "primary":
        randomize(tests, days)


if __name__ == "__main__":
    sample = list(selected(Path(sys.argv[1])))
    print("files, calls", len(sample), sum(len(z) for _, _, z in sample))
    for rule in ("primary", "binary", "flanks", "no overlap", "ties first"):
        run(sample, rule)
