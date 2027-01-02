"""Does a fainter copy erase more recording dates than expected from the losses at each level?"""
import csv
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
from itertools import combinations
from math import comb, sqrt
from random import Random
from statistics import mean, pstdev

FILES = {
    "experiments/louder-sea/singles.csv":
        "efa31ac1d9d9e0692a5933a9a0614a8d7bdc5bfc5596e986ec93b7cd32d13476",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1,  = map(load, FILES)


def distribution(rows, stratified=True):
    days = sorted({d for d, _, _ in rows})
    counts = defaultdict(Counter)
    hits = Counter()
    for day, db, kept in rows:
        key = db if stratified else 0
        counts[key][day] += 1
        hits[key] += kept

    def lose(group):
        prob = 1
        for s, by_date in counts.items():
            n, k = sum(by_date.values()), hits[s]
            m = sum(by_date[d] for d in group)
            prob *= comb(n - m, k) / comb(n, k)
        return prob

    probs = {d: lose([d]) for d in days}
    mu = sum(probs.values())
    pairs = sum(lose(pair) for pair in combinations(days, 2))
    sd = sqrt(max(0, mu + 2 * pairs - mu ** 2))
    observed = len(days) - len({d for d, _, k in rows if k})
    return observed, mu, sd, probs


def random_check(rows):
    levels = defaultdict(list)
    days = set()
    for d, db, recovered in rows:
        levels[db].append((d, recovered))
        days.add(d)
    rng = Random(4105)
    losses = []
    bins = [list(zip(*levels[level])) for level in sorted(levels)]
    for _ in range(4000):
        remaining = days.copy()
        for dates, status in bins:
            sample = list(status)
            rng.shuffle(sample)
            remaining.difference_update(d for d, hit in zip(dates, sample) if hit)
        losses.append(len(remaining))
    return mean(losses), pstdev(losses)


for place in sorted({r["place"] for r in table1}):
    raw = [r for r in table1 if r["place"] == place]
    rows = [(r["date"], float(r["db_over_noise"]), r["again_3"] == "yes")
            for r in raw if r["again_3"] in {"yes", "no"} and r["db_over_noise"]]
    obs, mu, sd, probs = distribution(rows)
    print(place, len(rows), "singles, omitted", len(raw) - len(rows),
          "recovered", sum(v for _, _, v in rows), "dates", len(probs))
    print(f"lost {obs}, level null {mu:.4f} SD {sd:.4f}")
    print("unstratified %.4f SD %.4f" % distribution(rows, False)[1:3])
    print("shuffle %.4f SD %.4f" % random_check(rows))
    contrasts = []
    print("day singles hits lost expected-loss")
    for day, p in sorted(probs.items()):
        subset = [v for d, _, v in rows if d == day]
        print(day, len(subset), sum(subset), int(not any(subset)), f"{p:.4f}")
        n, m, _, _ = distribution([row for row in rows if row[0] != day])
        contrasts.append((n - m, day))
    print("omitting a date, observed minus expected: %.4f (%s) to %.4f (%s)"
          % (*min(contrasts), *max(contrasts)))
