"""Recompute T-883 forecasts using decimal gap sums and ordered samples."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from math import dist, log
from pathlib import Path
from statistics import fmean, median, quantiles


def read(source, path):
    digest = {"S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
              "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"}
    if sha256(path.read_bytes()).hexdigest() != digest[source]:
        raise ValueError("Unexpected data")
    blocks = defaultdict(list)
    with path.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if source == "S01":
                if r["nClicks"] != "5" or "NOISE" in r["CodaType"]:
                    continue
                d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
                label, area = r["CodaType"], None
            else:
                if r["nclicks"] != "5" or r["clan_name"] == "#N/A":
                    continue
                y, m, d = map(int, r["date"].split("-"))
                label, area = r["coda_type"], r["loc"]
            gaps = tuple(Decimal(r[f"ICI{k}"]) for k in range(1, 5))
            if min(gaps) > 0:
                blocks[y, area].append((i, (y, m, d), label, log(sum(gaps)), log(gaps[0]), log(gaps[1])))
    return blocks


def p90(v):
    return quantiles(v, n=10, method="inclusive")[8]


def library(blocks, test):
    y, a = test
    train = defaultdict(list)
    for (year, area), rows in blocks.items():
        if year == y or a and (a == area or year in (y-1, y+1)):
            continue
        for r in rows:
            train[r[2]].append(r)
    stats, standardized, plain = {}, [], []
    for label, group in train.items():
        if len(group) < 20 or len({r[1][0] for r in group}) < 3:
            continue
        _, _, _, times, x, z = zip(*group)
        q1, center, q3 = quantiles(times, method="inclusive")
        if q1 >= q3:
            continue
        width = q3 - q1
        plain.extend(t-center for t in times)
        standardized.extend((t-center)/width for t in times)
        stats[label] = ((median(x), median(z)), p90(times), center, width)
    if len(stats) < 2:
        return {}
    p, u = p90(standardized), p90(plain)
    return {k: (point, (q, c+w*p, c+u)) for k, (point, q, c, w) in stats.items()}


def check(source, path, reference):
    blocks = read(source, path)
    scores = defaultdict(list)
    maxdiff = 0
    for test, rows in blocks.items():
        lib = library(blocks, test)
        for i, day, label, actual, x, z in rows:
            if label not in lib:
                continue
            early = min(lib, key=lambda k: (dist(lib[k][0], (x, z)), k))
            known, prefix = lib[label][1], lib[early][1]
            record = reference.pop((source, i))
            if (label, early) != tuple(record[2:4]):
                raise AssertionError((source, i, label, early))
            values = actual, *known, *prefix
            maxdiff = max(maxdiff, max(abs(float(a)-b) for a, b in zip(record[4:], values)))
            loss = [abs(t-actual)*(.1 if t >= actual else .9) for t in values[1:]]
            exceeds = [actual > t+1e-12 for t in values[1:]]
            scores[day].append((*loss, *exceeds, early == label))
    if maxdiff > 1e-12:
        raise AssertionError(maxdiff)
    years = defaultdict(list)
    for day, rows in scores.items():
        years[day[0]].append(tuple(map(fmean, zip(*rows))))
    means = [tuple(map(fmean, zip(*v))) for v in years.values()]
    print(source, sum(map(len, scores.values())), "rows, max discrepancy", maxdiff)
    print("losses, exceedances, label agreement", *(f"{fmean(x):.9f}" for x in zip(*means)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for item in ("pacific", "dominica", "details"):
        parser.add_argument(item, type=Path)
    args = parser.parse_args()
    with args.details.open(encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))[1:]
    reference = {(v[0], int(v[1])): v for v in rows}
    assert len(reference) == len(rows)
    check("S02", args.pacific, reference)
    check("S01", args.dominica, reference)
    assert not reference
