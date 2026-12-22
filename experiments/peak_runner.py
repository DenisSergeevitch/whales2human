"""T-880. Condition five-click gap adjacency on both position margins."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from functools import lru_cache
from hashlib import sha256
from math import comb, factorial
from pathlib import Path
from statistics import fmean

import numpy as np


HASH = {"S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
        "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"}


def read(path, archive):
    if sha256(path.read_bytes()).hexdigest() != HASH[archive]:
        raise ValueError("Unexpected input for " + archive)
    counts, rows = Counter(), []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts["total"] += 1
            if r.get("nclicks", r.get("nClicks")) != "5":
                continue
            counts["five"] += 1
            if archive == "S02":
                day = date.fromisoformat(r["date"])
                clan, group, label = r["clan_name"], r["grpvar"], r["coda_type"]
            else:
                day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
                clan, group, label = r["Clan"], r["Unit"], r["CodaType"]
            if "#N/A" in (clan, label) or "NOISE" in label or group == "ZZZ":
                continue
            # The original precision never exceeds nine decimal places.
            g = [round(float(r[f"ICI{k}"]) * 1e9) for k in range(1, 5)]
            if min(g) <= 0:
                continue
            a, b = sorted(range(4), key=lambda k: -g[k])[:2]
            rows.append(((day, clan, group, label), i, a, b, len(set(g)) < 4))
    print(archive, dict(counts), "usable", len(rows))
    return rows


def eligible(rows):
    by_year = defaultdict(Counter)
    for (d, _, _, label), *_ in rows:
        by_year[d.year][label] += 1
    support = {}
    for y in by_year:
        other = [c for yr, c in by_year.items() if yr != y]
        combined = sum(other, Counter())
        support[y] = {k for k, n in combined.items() if n >= 20 and sum(k in c for c in other) >= 3}
    return [r for r in rows if len(support[r[0][0].year]) >= 2 and r[0][3] in support[r[0][0].year]]


@lru_cache(maxsize=2048)
def ways(a, b):
    """Labelled permutations avoiding four disjoint forbidden rectangles."""
    n = sum(a)
    if any(x+y > n for x, y in zip(a, b)):
        return 0
    poly = [1]
    for x, y in sorted(zip(a, b), key=lambda z: min(z)):
        block = [comb(x, k)*comb(y, k)*factorial(k) for k in range(min(x, y)+1)]
        new = [0] * (len(poly) + len(block) - 1)
        for j, p in enumerate(poly):
            for k, q in enumerate(block):
                new[j+k] += p*q
        poly = new
    return sum((-1)**k * p * factorial(n-k) for k, p in enumerate(poly))


def variable(pairs):
    """A nonzero-cost exchange cycle changes adjacency without changing margins."""
    # Moving one second rank from j to k retains its first rank i.
    edges = [(j, k, int(abs(i-k) == 1) - int(abs(i-j) == 1))
             for i, j in set(pairs) for k in range(4) if k not in (i, j)]
    for sign in (-1, 1):
        costs = [0]*4
        for _ in range(4):
            new = costs.copy()
            for j, k, delta in edges:
                new[k] = min(new[k], costs[j] + sign*delta)
            if new == costs:
                break
            costs = new
        else:
            return True
    return False


def expected(pairs):
    a, b = (tuple(v.count(k) for k in range(4)) for v in zip(*pairs))
    n = len(pairs)
    denom = n * ways(a, b)
    numer = 0
    for i in range(4):
        for j in range(4):
            if abs(i-j) == 1 and a[i] and b[j]:
                left = tuple(x - (k == i) for k, x in enumerate(a))
                right = tuple(x - (k == j) for k, x in enumerate(b))
                numer += a[i]*b[j]*ways(left, right)
    return numer / denom


def evaluate(rows, archive, strict, writer):
    cells = defaultdict(list)
    for key, row, i, j, tied in rows:
        if not strict or not tied:
            cells[key].append((row, i, j))
    scores = []
    for (day, _, _, label), entries in sorted(cells.items()):
        n = len(entries)
        if n < 5:
            continue
        pairs = [(i, j) for row, i, j in entries]
        obs = sum(abs(i-j) == 1 for i, j in pairs)
        change = variable(pairs)
        exp = expected(pairs) if change else obs / n
        scores.append((day, label, n, obs, exp, change))
        if writer:
            writer.writerow((archive, int(strict), entries[0][0], n, obs, exp, int(change)))
    return scores


def annual(scores):
    days = defaultdict(lambda: np.zeros(3))
    for day, _, n, obs, exp, _ in scores:
        days[day] += [obs, exp*n, n]
    years, counts = defaultdict(list), Counter()
    for day in sorted(days):
        a, b, n = days[day]
        years[day.year].append((a/n, b/n))
        counts[day.year] += int(n)
    return years, counts, np.array([np.mean(v, axis=0) for v in years.values()])


def report(scores, label):
    years, counts, values = annual(scores)
    a, b = values.mean(axis=0)
    delta = values[:, 0] - values[:, 1]
    draws = np.random.default_rng(3801).choice(delta, size=(9999, len(delta)))
    low, high = np.quantile(draws.mean(axis=1), [.025, .975])
    print(label, "cells, adjacent, calls, dates, years", len(scores), sum(r[3] for r in scores),
          sum(counts.values()), sum(map(len, years.values())), len(years))
    print(f"observed {a:.9f} expected {b:.9f} gain {a-b:+.9f} [{low:+.9f}, {high:+.9f}]",
          "positive years", sum(delta > 1e-14))
    if label == "all":
        sizes = Counter()
        for _, code, n, *_ in scores:
            sizes[code] += n
        top = sizes.most_common(1)[0][0]
        subset = annual([r for r in scores if r[1] != top])[2]
        print("omit", top, sizes[top], "gain", f"{fmean(subset[:, 0]-subset[:, 1]):+.9f}")
        print("year calls dates gain omit")
        for year, d in zip(years, delta):
            print(year, counts[year], len(years[year]), f"{d:+.9f}", f"{(sum(delta)-d)/(len(delta)-1):+.9f}")


def run(args, out):
    writer = csv.writer(out, delimiter="\t", lineterminator="\n") if out else None
    if writer:
        writer.writerow(("source", "no_ties", "first_row", "calls", "adjacent", "expected", "variable"))
    for archive, path in (("S02", args.pacific), ("S01", args.dominica)):
        rows = eligible(read(path, archive))
        print("supported", len(rows), "with ties", sum(r[-1] for r in rows))
        for strict in (False, True):
            scores = evaluate(rows, archive, strict, writer)
            report(scores, "no-ties" if strict else "all")
            report([r for r in scores if r[-1]], "no-ties-variable" if strict else "variable")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pacific", type=Path)
    p.add_argument("dominica", type=Path)
    p.add_argument("--details", type=Path)
    args = p.parse_args()
    if args.details:
        with args.details.open("x", encoding="utf-8", newline="") as f:
            run(args, f)
    else:
        run(args, None)
