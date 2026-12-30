"""Independent check of corner deployment and the original versus displaced tasks."""

import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path


def data(src):
    with src.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def units(x):
    return int(Decimal(x) * 10**12)


def means(t):
    return sum(t, F(0)) / len(t)


def weighted(rows, k):
    blocks = defaultdict(list)
    for r in rows:
        blocks[r["day"], r["file"]].append(r[k])
    dates = defaultdict(list)
    for (day, _), p in blocks.items():
        dates[day].append(means(p))
    return means([means(q) for q in dates.values()])


def compare(a, b):
    if abs(F(a) - F(b)) > F(1, 10**11):
        raise AssertionError((a, b))


def check(v, d):
    output = data(v / "references.tsv")
    rr = {q["row"]: q for q in output if q["reader"] == "W"}
    assert len(rr) == 520
    by_key = defaultdict(list)
    for fname in ("blind", "both_m", "both_p", "pool_m", "pool_p"):
        for values in data(d / (fname + ".tsv")):
            key = values.pop("row")
            r = rr[key]
            truth = r["truth"]
            scores = {s[1:]: units(x) for s, x in values.items()}
            assert len(scores) == 120
            ranked = sorted(scores, key=scores.get, reverse=True)
            correct_set = set(truth)
            right = [scores[k] for k in scores if set(k) == correct_set]
            rivals = [scores[k] for k in scores if set(k) != correct_set]
            by_key[fname, r["label"], r["link"]].append(
                {
                    **r,
                    "exact": int(
                        scores[truth]
                        > max(scores[q] for q in ranked if q != truth) + 10000
                    ),
                    "set": int(max(right) > max(rivals) + 10000),
                }
            )
    den = Counter()
    for expected in data(d / "displaced.tsv"):
        rows = by_key[expected["reader"], expected["label"], expected["link"]]
        part = expected["sample"]
        if part == "adjacent":
            rows = [r for r in rows if int(r["adjacent"])]
        elif part.startswith("-"):
            rows = [r for r in rows if r["day"] != part[1:]]
        assert len(rows) == int(expected["refs"])
        for m in ("exact", "set"):
            assert sum(r[m] for r in rows) == int(expected[m + "_n"])
            compare(weighted(rows, m), expected[m])
        den["acoustic"] += 1
    rules = defaultdict(list)
    for t in data(d / "learned.tsv"):
        rules[t["hold"], t["rule"]].append((int(t["score"]), int(t["margin"])))
    test = defaultdict(list)
    for r in data(v / "omissions.tsv"):
        if (r["reader"], r["label"], r["link"]) != ("W", "E", "AC"):
            continue
        a, b = round(float(r["best"]) * 10**12), round(float(r["margin"]) * 10**12)
        for (day, method), coords in rules.items():
            take = b > 10000 and any(a >= x and b >= y for x, y in coords)
            yes = bool(int(r["complete"]))
            correct = bool(int(r["exact"]))
            new = {
                **r,
                "correct": int(take and correct),
                "false": int(take and not yes),
                "bad": int(take and yes and not correct),
            }
            test[day, method, day == r["day"]].append(new)

    def verify(z, rows, held):
        for k in ("correct", "false", "bad"):
            group = [q for q in rows if int(q["complete"]) == int(k != "false")]
            compare(weighted(group, k), z[k])
            if held:
                assert len(group) == int(z["opportunities"])
                assert sum(r[k] for r in group) == int(z[k + "_n"])

    for row in data(d / "training.tsv"):
        a, b = row["hold"], row["rule"]
        assert int(row["corners"]) == len(rules[a, b])
        verify(row, test[a, b, False], False)
        den["train"] += 1
    for row in data(d / "held.tsv"):
        part = row["part"]
        combined = [
            r
            for (h, m, held), q in test.items()
            if m == row["rule"]
            and held
            and (h == part or part == "all" or part.startswith("-") and h != part[1:])
            for r in q
        ]
        verify(row, combined, True)
        den["deploy"] += 1
    assert den == {"acoustic": 115, "train": 14, "deploy": 30}
    print("Exact raw counts and matching date-balanced rates", dict(den))


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
