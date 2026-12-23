"""Recover a masked third label. Compare outer order to outer composition."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from pathlib import Path

import numpy as np


def load(path):
    pin = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError("unexpected S03")
    seen, days = set(), defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            d = date.fromisoformat(row["date"])
            key = d, row["codanum"]
            if key in seen:
                raise ValueError(f"duplicate on {line}")
            seen.add(key)
            days[d].append((line, row["autovpkcodastr"][:5]))
    return days


def complete(days, subset):
    counts, rows = Counter(), []
    for d in subset:
        for line, word in days[d]:
            counts["total"] += 1
            if len(word) < 5 or set(word)-set("ai"):
                counts["missing"] += 1
                continue
            pair, outer = word[1]+word[3], word[0]+word[4]
            y = int(word[2] == "a")
            counts["complete"] += 1
            counts["third a"] += y
            counts["outer differ"] += outer[0] != outer[1]
            rows.append((d, line, pair, outer, y))
    print(subset[0], subset[-1], dict(counts))
    # Restore file order within the test-date shuffle used in the first screen.
    return sorted(rows, key=lambda row: row[1])


def fit(train):
    counts = defaultdict(Counter)
    for day, line, pair, outer, y in train:
        for key in (pair, (pair, outer.count("a")), (pair, outer)):
            counts[key][y] += 1

    def predict(pair, outer):
        close = counts[pair]
        p = (close[1]+1)/(close.total()+2)

        def extend(index):
            cell = counts[pair, index]
            return (cell[1]+8*p)/(cell.total()+8)

        return p, extend(outer.count("a")), extend(outer)

    return predict


def summarize(name, rows, cond):
    byday, misses = defaultdict(list), []
    for d, line, pair, outer, y, p, q, z in rows:
        if not cond(pair, outer):
            continue
        scores = (np.array([p, q, z])-y)**2
        byday[d].append(scores)
        misses.append((scores[1]-scores[2], line, d, pair, outer, y, p, q, z))
    a = []
    for d, v in sorted(byday.items()):
        a.append(np.mean(v, axis=0))
        print(name, d, len(v), *np.round(a[-1], 6))
    a = np.array(a)
    n = len(a)
    dif = a[:, :2]-a[:, [2]]
    omit = (dif.sum(axis=0)-dif)/(n-1)
    idx = np.random.default_rng(3300).integers(n, size=(10000, n))
    print(name, "calls days", len(misses), n, "pair count ordered", a.mean(axis=0))
    print("gain, relative", dif.mean(axis=0), dif.mean(axis=0)/a[:, :2].mean(axis=0))
    print("paired date bootstrap", np.quantile(dif[idx].mean(axis=1), [.025, .975], axis=0))
    print("omit min/max", omit.min(axis=0), omit.max(axis=0))
    print("date wins ties losses", (dif > 1e-12).sum(axis=0), (abs(dif) <= 1e-12).sum(axis=0),
          (dif < -1e-12).sum(axis=0))
    print("worst best order vs count", min(misses), max(misses))


def shuffle(rows, challenge):
    blocks = defaultdict(list)
    counts = Counter()
    for d, line, pair, outer, y, p, q, z in rows:
        if challenge and outer[0] == outer[1]:
            continue
        blocks[d, pair].append((y, outer, z))
        counts[d] += 1
    rng = np.random.default_rng(33745 if challenge else 3311)
    simulations = np.zeros(999)
    actual, movable, changed = 0, 0, 0
    for (d, pair), cases in sorted(blocks.items()):
        y, outer, z = zip(*cases)
        y, z = np.asarray(y), np.asarray(z)
        if len(set(outer)) > 1:
            movable += len(y)
        if np.ptp(z) > 1e-12:
            changed += len(y)
        # Pair and (on challenge) outer count stay fixed. Permuting the fitted
        # probabilities is equivalent to permuting the corresponding features.
        randomized = rng.permuted(np.tile(z, (999, 1)), axis=1)
        simulations += ((randomized-y)**2).sum(axis=1)/counts[d]/len(counts)
        actual += ((z-y)**2).sum()/counts[d]/len(counts)
    n = sum(simulations <= actual+1e-12)
    print("orientation" if challenge else "outer", "movable, variable scores, mean, as good, add-one tail",
          movable, changed, simulations.mean(), n, (1+n)/1000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--details", type=Path, required=True)
    args = parser.parse_args()
    days = load(args.source)
    dates = sorted(days)
    train = complete(days, dates[:12])
    test = complete(days, dates[12:])
    model = fit(train)
    results = [(*row, *model(row[2], row[3])) for row in test]
    with args.details.open("x", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow("day line pair outer target adjacent count ordered".split())
        out.writerows(results)
    summarize("all", results, lambda p, e: True)
    summarize("inner-disagree", results, lambda p, e: p[0] != p[1])
    summarize("outer-disagree", results, lambda p, e: e[0] != e[1])
    shuffle(results, False)
    shuffle(results, True)


if __name__ == "__main__":
    main()
