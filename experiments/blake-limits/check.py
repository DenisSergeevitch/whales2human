"""Audit the finite comparator counts and support links of T-3170."""
from collections import Counter, defaultdict
from csv import DictReader
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import combinations
from math import acos, comb, cos, degrees, isclose, radians, sin
from pathlib import Path

from scipy.stats import hypergeom

FOLDER = Path(__file__).resolve().parents[1] / "coda-makers"
PINS = {
    "results/blake.csv": "84c15fc47fb3ce08d68977e5d4256215ce0b764264955c9f3ed7fef8a72b9cf5",
    "results/sets.csv": "8941e85c8c61ee745e42850161cd90532929e5e66e1bed6d0f72f4ae5dc84375",
    "before.csv": "9cd1b78933aa4973312a3b83bf50f590e83d3fb88d785bd31f6105c61510654e",
}


def read(name):
    buf = (FOLDER / name).read_bytes().replace(b"\r\n", b"\n")
    assert sha256(buf).hexdigest() == PINS[name]
    return list(DictReader(StringIO(buf.decode())))


def rec(r):
    return r["recorder"], r["recording"]


def key(r):
    return *rec(r), r["second"]


def dated_site(r):
    return r["recorder"][:3], datetime.strptime(r["recording"][:8], "%Y%m%d").date()


def encounters(rows):
    groups = {}
    site, day, group = None, None, 0
    for p, d in sorted(set(map(dated_site, rows))):
        if p != site or (d-day).days > 2:
            group += 1
        site, day = p, d
        groups[p, d] = group
    return groups


def counts(title, rows):
    x, n = sum(int(r["clear"]) for r in rows), len(rows)
    print(title, x, "/", n, "recordings", len(set(map(rec, rows))),
          "encounters", len(set(encounters(rows).values())))
    return x, n


def split():
    every, before = read("results/sets.csv"), read("before.csv")
    group = encounters(every+before)
    seen = {group[dated_site(r)] for r in every+before if r.get("split") != "test"}
    runs = [r for r in every if r["kind"] == "run"]
    kept = [r for r in runs if group[dated_site(r)] not in seen]
    far = [r for r in kept if r["group"] in ("none", "blake-far")]
    for g, check in (("blake-near", (15, 24)), ("near", (9, 29))):
        assert counts(g, [r for r in kept if r["group"] == g]) == check
    assert counts("far", far) == (4, 71)
    whole = [r for r in runs if r["recorder"].startswith("BLE")]
    assert counts("list", whole) == (111, 186)
    targets = set(map(key, whole))
    assert len(targets) == 186
    shared = [r for r in far if key(r) in targets]
    overlap = counts("shared far", shared)
    print("dates after split", min(dated_site(r)[1] for r in kept), max(dated_site(r)[1] for r in kept))
    other = [r for r in far if not r["recorder"].startswith("BLE")]
    assert len(shared)+len(other) == len(far)
    return whole, counts("non-BLE far", other), overlap


def angle(a, b):
    x, y = (radians(float(r["height"])) for r in (a, b))
    az = radians(float(a["bearing"]) - float(b["bearing"]))
    dot = sin(x)*sin(y) + cos(x)*cos(y)*cos(az)
    return degrees(acos(max(-1., min(1., dot))))


def links(rows):
    listed = {key(r): (i, r["shown_by"]) for i, r in enumerate(read("results/blake.csv"), 2)}
    assert set(listed) == set(map(key, rows))
    owners = [r for r in rows if int(r["clear"])]
    graph, groups = {}, defaultdict(list)
    for r in rows:
        i, status = listed[key(r)]
        if int(r["clear"]):
            assert status == "own pulses"
            continue
        same = [q for q in owners if rec(q) == rec(r) and angle(q, r) <= 8]
        exact = {listed[key(q)][0] for q in same if
                 abs(Decimal(q["second"])-Decimal(r["second"])) <= 120 and
                 abs(Decimal(q["spacing"])-Decimal(r["spacing"])) <= Decimal(".10")}
        matches = {listed[key(q)][0] for q in same if
                   abs(float(q["second"])-float(r["second"])) <= 120 and
                   abs(float(q["spacing"])-float(r["spacing"])) <= .10}
        assert bool(matches) == (status == "as its neighbour")
        assert exact == matches
        if matches:
            graph[i] = matches
            groups[rec(r)].append(matches)
    assert len(graph) == 15
    print("borrowers", len(graph), "recordings", len(groups), "degree counts",
          sorted(Counter(map(len, graph.values())).items()))
    print("line numbers, header 1", {i: sorted(g) for i, g in sorted(graph.items())})
    return graph, groups


def subsets(items):
    for n in range(len(items)+1):
        yield from combinations(items, n)


def by_borrowers(graph):
    # Any set of borrowed rows costs exactly the union of their witness sets.
    best = [0]*112
    for subset in subsets(sorted(graph)):
        cost = len(set().union(*(graph[i] for i in subset)))
        best[cost] = max(best[cost], len(subset))
    for k in range(1, len(best)):
        best[k] = max(best[k-1], best[k])
    return best


def by_recording(groups):
    # Independently delete actual witnesses in one file at a time.
    dp = [0]*112
    for filesets in groups.values():
        nodes = sorted(set().union(*filesets))
        local = [0]*(len(nodes)+1)
        for subset in subsets(nodes):
            killed = sum(s.issubset(subset) for s in filesets)
            local[len(subset)] = max(local[len(subset)], killed)
        dp = [max(dp[k-i]+local[i] for i in range(min(k, len(nodes))+1))
              for k in range(len(dp))]
    return dp


def exact(k, f, x, n):
    """Conditional probability of at most x clears among n controls."""
    successes, failures = k+x, f+n-x
    numerator = sum(comb(successes, i)*comb(failures, n-i) for i in range(x+1))
    return Fraction(numerator, comb(successes+failures, n))


def calibration(x, n, clear=111, weak=75):
    scenario = Fraction(weak*x, n-x)
    cap = scenario.numerator // scenario.denominator
    assert cap == max(k for k in range(clear+1) if k*n <= (k+weak)*x)
    worst = []
    for k in range(clear+1):
        tails = [exact(k, f, x, n) for f in range(weak+1)]
        check = hypergeom.cdf(x, [n+k+f for f in range(weak+1)], k+x, n)
        assert all(isclose(float(p), q, abs_tol=1e-13) for p, q in zip(tails, check))
        assert tails[-1] == max(tails)
        worst.append(tails[-1])
    upper = max(k for k, p in enumerate(worst) if p > Fraction(1, 20))
    print("controls", x, n, "scenario", scenario, float(scenario), "integer", cap,
          "hypothetical upper", upper)
    for k in sorted({cap+1, upper, upper+1}):
        if 0 <= k <= clear:
            print(k, "tail", round(float(worst[k]), 7))
    return cap, upper


def main():
    rows, other, (shared_clear, shared_n) = split()
    graph, groups = links(rows)
    best = by_borrowers(graph)
    assert best == by_recording(groups)
    all_gone = best.index(len(graph))
    print("worst losses of borrowed rows at budgets 0 through", all_gone, best[:all_gone+1])
    budgets = {1, all_gone}
    for x, n in [(11, 66), (4, 71), other]:
        budgets.update(calibration(x, n))
    print("Post hoc, treating shared far rows as known non-targets in the comparator only")
    weak = 75 - (shared_n - shared_clear)
    _, rest = calibration(4, 71, 111-shared_clear, weak)
    print("upper including shared", rest+shared_clear)
    budgets.add(rest+shared_clear)
    for k in sorted(budgets):
        print("removed", k, "borrowed losses", best[k],
              "supported at least", 126-k-best[k])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for data and calculation checks")
    main()
