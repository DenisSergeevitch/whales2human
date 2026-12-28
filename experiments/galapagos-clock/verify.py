"""Second implementation for plan.md and diagnostic for spans-plan.md."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.stats import binom


def table(path, digest):
    with open(path, "rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != digest:
            raise ValueError("Check input version")
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def acoustic(rows):
    # Greedily consume an available opposite label in the same stratum.
    spare, paired = Counter(), Counter()
    for row in rows:
        date, v = row["date"], row["autovbycoda"]
        paired[date] += 0
        if v in ("a", "i"):
            size = 1 + sum(bool(x) for name, x in row.items() if name.startswith("ICI"))
            other = date, size, "i" if v == "a" else "a"
            if spare[other] > 0:
                spare[other] -= 1
                paired[date] += 1
            else:
                spare[date, size, v] += 1
    return paired


def solve(resources):
    """Each element lists bins and optionally record IDs used by one possible pair."""
    if not resources:
        return 0
    keys = sorted(set.union(*resources), key=str)
    a = np.array([[int(k in s) for s in resources] for k in keys])
    problem = milp(-np.ones(len(resources)), integrality=1, bounds=Bounds(0, 1),
                   constraints=LinearConstraint(a, 0, 1), options={"mip_rel_gap": 0.0})
    assert problem.success and np.all(a @ np.rint(problem.x) <= 1)
    n = int(np.rint(problem.x).sum())
    assert abs(problem.fun + n) < 1e-7

    # A separate exhaustive check of the small daily problems, with no solver tolerance.
    for k in range(len(resources), -1, -1):
        if any(sum(map(len, subset)) == len(set().union(*subset))
               for subset in combinations(resources, k)):
            assert k == n
            return k


def spans(rows):
    by_id = defaultdict(list)
    for r in rows:
        by_id[r["Date"], r["row_id"]].append(r)
    tally = Counter(records=len(by_id))
    for record in by_id.values():
        latest = max(r["interval_start"] for r in record)
        minutes = sorted(60*int(r["interval_start"][11:13]) + int(r["interval_start"][14:16])
                         for r in record)
        if minutes != list(range(minutes[0], minutes[-1]+1, 5)):
            tally["nonconsecutive"] += 1
        for col in ("Date.time.began.f", "Date.time.ended.f", "Ad", "Behaviour.state"):
            if len({r[col] for r in record}) != 1:
                tally["varies_" + col] += 1
        for r in record:
            last = r["interval_start"] == latest
            if last and latest <= r["Date.time.ended.f"] <= r["interval_end"]:
                tally["last_contains_end"] += 1
            key = "single" if len(record) == 1 else "last" if last else "earlier"
            tally[key] += 1
            if float(r["fluke_ups"]) > 0:
                tally[key+"_positive"] += 1
    return tally


def solve_day(rows, counts):
    table = defaultdict(list)
    for r in rows:
        h, m, sec = map(int, r["interval_start"][-8:].split(":"))
        assert m % 5 == sec == 0
        table[60*h+m].append(r)
    plus, minus = [], []
    for t, a in table.items():
        b = table.get(t+5)
        if not b or max(float(r["fluke_ups"]) for r in a) > 0:
            continue
        states = {r["Behaviour.state"] for r in a} - {"NA"}
        if not states:
            continue
        history = max(float(r["Ad"]) for r in a), any("Soc" in v for v in states)
        before, after = ({r["row_id"] for r in group} for group in (a, b))
        marked = {r["row_id"] for r in b if float(r["fluke_ups"]) > 0}
        key = "positive" if marked else "zero"
        counts[key] += 1
        counts[key + "_shared"] += bool(before & after)
        counts[key + "_shared_positive"] += bool(before & marked)
        boundary = b[0]["interval_start"]
        counts[key + "_guard"] += (max(r["Date.time.ended.f"] for r in a)
                                   <= boundary <= min(r["Date.time.began.f"] for r in b))
        (plus if marked else minus).append((t, history, before | after))
    ordinary, unique = [], []
    for x, hx, rx in plus:
        for y, hy, ry in minus:
            if hx == hy and 10 <= abs(x-y) <= 60:
                bins = {x, x+5, y, y+5}
                ordinary.append(bins)
                if not rx & ry:
                    unique.append(bins | rx | ry)  # integer minutes vs string IDs
    counts["pairs"] += len(ordinary)
    counts["pairs_unique"] += len(unique)
    return solve(ordinary), solve(unique)


def benchmark(n, p):
    cut = int(binom.ppf(.95, n, .5))
    fractional = (.05 - binom.sf(cut, n, .5)) / binom.pmf(cut, n, .5)
    return binom.sf(cut, n, p) + fractional*binom.pmf(cut, n, p)


def main():
    codas = acoustic(table(sys.argv[1], "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"))
    data = table(sys.argv[2], "1c17b2209f71e93c7dde938efbfdc4c54fa8c6fc98ccc492d0d3bcfc3c398a18")
    rows = [r for r in data if r["Date"].replace("-", "") in codas]
    print("Shared-day rows", len(rows), "record audit", dict(spans(rows)))
    counts, window_total, caps, strict = Counter(), 0, [], []
    print("day       supply  disjoint    cap   ID-disjoint    cap")
    for d, supply in sorted(codas.items()):
        w, u = solve_day([r for r in rows if r["Date"].replace("-", "") == d], counts)
        window_total += w
        caps.append(min(w, supply))
        strict.append(min(u, supply))
        print(f"{d} {supply:6} {w:9} {caps[-1]:6} {u:13} {strict[-1]:6}")
    n = sum(caps)
    print("Window audit", dict(counts))
    print("Totals: supply, disjoint, cap, ID cap", sum(codas.values()), window_total, n, sum(strict))
    for p in (.6, .65, .75):
        k = next(k for k in range(1000) if benchmark(k, p) >= .8)
        print(f"{p} needs {k}, power at {n} = {benchmark(n,p):.6f},"
              f" at {sum(strict)} = {benchmark(sum(strict),p):.6f}")


if __name__ == "__main__":
    main()
