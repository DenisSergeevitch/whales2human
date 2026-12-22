"""Test whether run length adds to two supplied S03 spectral codes."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import argparse
import csv
import itertools

import numpy as np


def read(path):
    if sha256(path.read_bytes()).hexdigest() != "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d":
        raise ValueError("unexpected S03")
    seen = set()
    dates = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            day = date.fromisoformat(row["date"])
            key = day, row["codanum"]
            if key in seen:
                raise ValueError(f"duplicate on line {line}")
            seen.add(key)
            dates[day].append((line, row["autovpkcodastr"]))
    return dates


def cases(dates, days):
    count = Counter()
    result = []
    for d in days:
        for line, codes in dates[d]:
            count["total"] += 1
            if len(codes) < 4 or set(codes[:4]) - set("ai"):
                count["no four"] += 1
                continue
            count["issued"] += 1
            run = len(list(itertools.takewhile(lambda x: x == codes[3], codes[3::-1])))
            if len(codes) < 5 or codes[4] not in "ai":
                count["no fifth"] += 1
                continue
            count["scored"] += 1
            count["switch"] += codes[3] != codes[4]
            result.append((d, line, codes[2:4], run, int(codes[3] != codes[4])))
    print(days[0], days[-1], dict(count))
    return result


def fit(train):
    counts = defaultdict(Counter)
    for d, line, pair, run, y in train:
        for group in ("pooled", pair, (pair, run)):
            counts[group][y] += 1

    def rate(group, prior=0.5, strength=2):
        c = counts[group]
        return (c[1]+prior*strength)/(sum(c.values())+strength)

    pred = {}
    for pair in ("aa", "ii", "ai", "ia"):
        for run in ((2, 3, 4) if pair[0] == pair[1] else (1,)):
            base = rate(pair)
            refined = rate((pair, run), base, 8) if run > 1 else base
            pred[pair, run] = rate("pooled"), base, refined
            print("fit", pair, run, dict(counts[pair, run]), base, refined)
    return pred


def evaluate(test, estimates, repeats):
    groups = defaultdict(list)
    for day, line, pair, run, y in test:
        if not repeats or run > 1:
            groups[day].append((y, *estimates[pair, run]))
    values = []
    for day, rows in sorted(groups.items()):
        m = np.array(rows)
        values.append(np.mean((m[:, [0]] - m[:, 1:])**2, axis=0))
        print(day, len(rows), int(m[:, 0].sum()), *np.round(values[-1], 6))
    score = np.array(values)
    gain = score[:, 1]-score[:, 2]
    n = len(gain)
    left = (sum(gain)-gain)/(n-1)
    draws = np.random.default_rng(3214).choice(gain, size=(10000, n))
    print("repeats" if repeats else "all", "call/dates", sum(map(len, groups.values())), n,
          "pooled,pair,run", score.mean(axis=0))
    print("gain, ratio", gain.mean(), gain.mean()/score[:, 1].mean(), "95%",
          np.quantile(draws.mean(axis=1), [.025, .975]), "omit", min(left), max(left))
    print("date win/tie/loss", sum(gain > 1e-12), sum(abs(gain) <= 1e-12), sum(gain < -1e-12))
    return score[:, 2].mean()


def shuffle(test, estimates, observed):
    groups = defaultdict(list)
    counts = Counter(d for d, *_ in test)
    for day, line, pair, run, y in test:
        groups[day, pair].append((y, run))
    rng = np.random.default_rng(32140)
    simulated = np.zeros(999)
    movable = 0
    for (day, pair), rows in sorted(groups.items()):
        y, run = np.array(rows).T
        if len(set(run)) > 1:
            movable += len(run)
        pred = [estimates[pair, r][2] for r in run]
        random_pred = rng.permuted(np.tile(pred, (999, 1)), axis=1)
        simulated += ((random_pred-y)**2).sum(axis=1)/counts[day]/len(counts)
    print("shuffle movable, mean, at least as good, tail", movable, simulated.mean(),
          sum(simulated <= observed+1e-12), (1+sum(simulated <= observed+1e-12))/1000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--details", type=Path, required=True)
    args = parser.parse_args()
    data = read(args.input)
    days = sorted(data)
    train = cases(data, days[:12])
    test = cases(data, days[12:])
    estimates = fit(train)
    observed = evaluate(test, estimates, False)
    evaluate(test, estimates, True)
    shuffle(test, estimates, observed)
    shifts = []
    with args.details.open("x", newline="") as out:
        writer = csv.writer(out, delimiter="\t")
        writer.writerow("date line pair run switch pooled baseline refined".split())
        counts = Counter()
        for d, line, pair, run, y in test:
            p, b, r = estimates[pair, run]
            counts[run, y] += 1
            writer.writerow([d, line, pair, run, y, p, b, r])
            shifts.append(((b-y)**2-(r-y)**2, line, pair, run, y, b, r))
    print("test (run, switch)", dict(sorted(counts.items())))
    print("worst", min(shifts), "best", max(shifts))


if __name__ == "__main__":
    main()
