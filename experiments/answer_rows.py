"""Tally shared row identities in an all-direction first-gap example."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SAVED = (1508, 1191, 937, 756, 608, 493, 397, 319, 268, 227)
PAIRS = ("non_overlap_pair", "overlap_pair",
         "reverse_overlap_pair", "reverse_non_overlap_pair")


def vectors(rows, forward):
    for i, row in enumerate(rows):
        k = row["pair_category"]
        if k not in PAIRS or (forward and k != "non_overlap_pair"):
            continue
        j = int(float(row[k]))
        h = json.loads(row["past_codas"])
        assert j == i + 1 and rows[j]["Tag"] == row["Tag"]
        assert all(0 <= q < i and rows[q]["Tag"] == row["Tag"] for q in h)
        assert {rows[j]["Focal"], row["Focal"]} == {"0.0", "1.0"}
        assert all(rows[q]["Focal"] == row["Focal"] for q in h)
        yield (*reversed(h), i, j)


def permutation(size):
    # Each shuffle starts with its own legacy NumPy state.
    return np.random.RandomState(42).permutation(size)


def folds(n):
    all_ids = np.arange(n)
    for outer in np.array_split(permutation(n), 5):
        test = np.sort(outer)
        train = np.setdiff1d(all_ids, test)
        a = train[permutation(len(train))]
        b = test[permutation(len(test))]
        first, second = int(.7*len(a)), int(.85*len(a))
        yield train, test, a[:first], a[first:second], b[int(.85*len(b)):]


def slots(data, ids):
    index = defaultdict(list)
    for i in ids:
        for lag, q in enumerate(reversed(data[i][:-1])):
            index[q].append((data[i][-2], lag))
    return index


def check_vectors(rows, exported):
    # Independent reconstruction from ordered marks, ignoring pair and history fields.
    rebuilt = []
    chains = defaultdict(list)
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        if not a["Focal"]:
            continue
        tag, start = a["Tag"], float(a["TsTo"])
        chain = chains[tag, a["Focal"]]
        if chain and start - float(rows[chain[-1]]["TsTo"]) > 7:
            chain.clear()
        chain.append(i)
        if (b["Tag"] != tag or float(b["TsTo"]) - start > 7 or
                not b["Focal"] or b["Focal"] == a["Focal"]):
            continue
        forward = a["Focal"] == "1.0" and float(b["TsTo"]) >= start + float(a["Duration"])
        rebuilt.append(((*chain[-11:], i + 1), forward))
    assert [v for v, _ in rebuilt] == exported
    assert [v for v, ok in rebuilt if ok] == list(vectors(rows, True))


def check_split(data, fold, ids, hits):
    from sklearn.model_selection import KFold

    def shuffled(seq):
        np.random.seed(42)
        copy = list(seq)
        np.random.shuffle(copy)
        return copy

    outer = list(KFold(5, shuffle=True, random_state=42).split(data))[fold-1]
    a, b = map(shuffled, outer)
    lo, hi = int(.7*len(a)), int(.85*len(a))
    test = b[int(.85*len(b)):]
    fit = a[:lo]
    for left, right in zip(ids, (*outer, fit, a[lo:hi], test)):
        np.testing.assert_array_equal(left, right)
    # Search a dense matrix directly, including every occurrence at each lag.
    x = np.asarray(data)[fit, :-1]
    for i in test:
        target = data[i][-1]
        expected = [(x[j, -1], x.shape[1]-slot-1)
                    for j, slot in zip(*np.where(x == target))]
        assert expected == hits.get(target, [])


def audit(rows, data, details, check):
    """Count distinct test targets in fit inputs. A target can have several hits."""
    day = [r["Tag"][:5] for r in rows]
    totals, by_day = Counter(), defaultdict(Counter)
    scored = set()
    for fold, (train, test, fit, valid, seen) in enumerate(folds(len(data)), 1):
        outer = slots(data, train)
        inner = slots(data, fit)
        if check:
            check_split(data, fold, (train, test, fit, valid, seen), inner)
        validation = slots(data, valid)
        totals["outer"] += sum(data[i][-1] in outer for i in test)
        for i in seen:
            cue, target = data[i][-2:]
            assert target not in scored
            scored.add(target)
            d = day[target]
            hits = sorted(inner.get(target, []))
            current = any(lag == 0 for _, lag in hits)
            prior = any(lag > 0 for _, lag in hits)
            counts = dict(scored=1, exposed=int(bool(hits)), current=current, past=prior,
                          both=current and prior, validation=target in validation,
                          purged=any(day[c] != d for c, _ in hits))
            totals.update(counts)
            by_day[d].update(counts)
            if details:
                print("test", fold, d, cue + 2, target + 2, "train cue:lag",
                      *(f"{c+2}:{lag}" for c, lag in hits))
    # Hold out every tag from one date together, using all eligible vectors.
    for d in set(day):
        train = [i for i, v in enumerate(data) if day[v[-1]] != d]
        index = slots(data, train)
        totals["date"] += sum(v[-1] in index for v in data if day[v[-1]] == d)
    if details:
        for d in sorted({day[v[-1]] for v in data}):
            b = by_day[d]
            print("date", d, "eligible", sum(day[v[-1]] == d for v in data),
                  "scored", b["scored"], "exposed", b["exposed"],
                  "omit", totals["exposed"]-b["exposed"], totals["scored"]-b["scored"])
    return totals


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--details", action="store_true", help="trace length 11 by CSV line and date")
    p.add_argument("--check", action="store_true", help="also verify with scikit-learn")
    args = p.parse_args()
    if sha256(args.csv.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S19A release")
    with args.csv.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    order = [(r["Tag"], float(r["TsTo"])) for r in rows]
    assert order == sorted(order) and all(int(r["nClicks"]) > 2 for r in rows)
    dates = {r["Tag"][:5] for r in rows}
    assert len(dates) == len({(r["Tag"][:5], r["Date"][-4:]) for r in rows})
    print("marks", len(rows), "tags", len({r["Tag"] for r in rows}), "dates", len(dates))
    if args.check:
        check_vectors(rows, list(vectors(rows, False)))
    print("direction size eligible scored exposed current past both validation outer purged date")
    for forward in (False, True):
        full = list(vectors(rows, forward))
        for size in range(2, 12):
            data = [v[-size:] for v in full if len(v) >= size]
            if args.details and not forward and size in (2, 11):
                inputs = {v[-2] for v in data}
                print("size", size, "tags", len({rows[q]["Tag"] for q in inputs}),
                      "categories", sorted(Counter(rows[q]["pair_category"] for q in inputs).items()))
            if not forward and len(data) != SAVED[size-2]:
                print("saved sample differs", size, SAVED[size-2])
            trace = args.details and size == 11 and not forward
            c = audit(rows, data, trace, args.check)
            print("forward" if forward else "both", size, len(data),
                  *(c[k] for k in ("scored", "exposed", "current", "past", "both",
                                  "validation", "outer", "purged", "date")))


if __name__ == "__main__":
    main()
