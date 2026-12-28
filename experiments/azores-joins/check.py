"""Find necessary pairs under minimum omissions. Run at the repository root."""
import runpy
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations, pairwise, product
from pathlib import Path

DEPTH = "Dive depth [m]"
MAXIMUM = "DMD [m]"
WIDTHS = (30, 60, 180, 300)
SPECS = ("column", "exact", "value", "all", "duration")


def half(x):
    return Decimal("0.5").scaleb(x.as_tuple().exponent)


def precision(events, field):
    return min(half(Decimal(r[field])) for e in events.values() for r in e["data"])


def require(ok):
    if not ok:
        raise ValueError("Check input or alignment invariant")


def prefix(left, right, edges, omit=None):
    # Prefix DP. Subtract the overlap between two optimal skip choices.
    size = [0] * (len(right) + 1)
    ways = [1] * len(size)
    for i in left:
        old, prev = size, ways
        size, ways = [0], [1]
        for h, j in enumerate(right):
            take = (i, j) != omit and (i, j) in edges
            k = max(size[h], old[h+1], old[h]+1 if take else 0)
            n = (ways[h] if size[h] == k else 0) + (prev[h+1] if old[h+1] == k else 0)
            if old[h] == k:
                n -= prev[h]
            if take and old[h]+1 == k:
                n += prev[h]
            size.append(k)
            ways.append(n)
    return size[-1], ways[-1]


def best(options):
    k, n = 0, 1
    for length, count in options:
        if length > k:
            k, n = length, count
        elif length == k:
            n += count
    return k, n


def chains(edges, sign):
    # Count optimal chains ending at each edge or starting there in reverse.
    out = {}
    for i, j in sorted(edges, reverse=sign < 0):
        k, n = best(v for (x, y), v in out.items() if (i-x)*sign > 0 and (j-y)*sign > 0)
        out[i, j] = k+1, n
    return out


def solve(left, right, edges):
    f, b = chains(edges, 1), chains(edges, -1)
    k, n = best(f.values())
    hits = {p: f[p][1]*b[p][1] if f[p][0]+b[p][0]-1 == k else 0 for p in edges}
    possible = {p for p in hits if hits[p]}
    forced = {p for p in hits if hits[p] == n}
    require((k, n) == prefix(left, right, edges))
    for p in edges:
        length, count = prefix(left, right, edges, p)
        require((length < k) == (p in forced))
        require((count if length == k else 0) == n - hits[p])
    return k, n, possible, forced


def duration(rows):
    coverage = [(w, w*len(v)) for w, v in rows.items()]
    full = range(max(c for w, c in coverage), min(c+w for w, c in coverage))
    partial = range(max(c-w for w, c in coverage)+1, min(c for w, c in coverage)+1)
    return full, partial


def clock(rows):
    times = [[r["Date/Time"] for r in widths[30]] for widths in rows.values()]
    first = [min(v) for v in times]
    print("30s first ties/reversals", sum(a == b for a, b in pairwise(first)),
          sum(a > b for a, b in pairwise(first)), "extra tied rows", sum(
              len(v)-len(set(v)) for v in times),
          "within-dive reversals", sum(a > b for v in times for a, b in pairwise(v)))


def ids(pairs):
    return " ".join(f"{i}/{j}" for i, j in sorted(pairs)) or "-"


def align(a, b, tol, totals):
    rows = {i: defaultdict(list) for i in sorted(a["dives"])}
    for r in a["data"]:
        rows[int(r["Dive no"])][int(r["DDU [s]"])].append(r)
    whole = {int(r["Dive no"]): r for r in b["data"]}
    require(len(whole) == len(b["data"]) and len(set(b["times"])) == 1)
    require(all(30 in d and set(d) <= set(WIDTHS) for d in rows.values()))
    left, right = list(rows), sorted(whole)
    n, m = len(left), len(right)
    print()
    print(a["day"], "n m", n, m)
    clock(rows)
    intervals = {i: duration(v) for i, v in rows.items()}
    counts = Counter("both" if f and p else "full" if f else "partial" if p else "neither"
                     for f, p in intervals.values())
    totals.update(counts)
    totals.update(n=n, m=m)
    print("duration full-only partial-only both neither", *(counts[x]
          for x in ("full", "partial", "both", "neither")))
    depth = {i: [(w, Decimal(r[DEPTH])) for w in d for r in d[w]] for i, d in rows.items()}
    mx = {j: Decimal(r[MAXIMUM]) for j, r in whole.items()}
    answers = {}
    equal = {(i, i) for i in left if i in whole}
    totals["equal"] += len(equal)
    for spec in SPECS:
        def radius(x, col):
            return 0 if spec == "exact" else half(x) if spec == "value" else tol[col]
        low = {i: max(x-radius(x, 0) for w, x in depths
                      if w == 30 or spec in ("all", "duration"))
               for i, depths in depth.items() if spec != "duration" or any(intervals[i])}
        high = {j: x+radius(x, 1) for j, x in mx.items()}
        edges = {(i, j) for i, j in product(low, high) if low[i] <= high[j]}
        if spec in ("column", "exact", "value"):
            totals["bad_"+spec] += len(equal-edges)
            print(spec, "equal failures/compared", len(equal-edges), len(equal))
        k, npaths, possible, forced = solve(left, right, edges)
        totals["k_"+spec] += k
        totals["f_"+spec] += len(forced)
        same = next((s for s in answers if answers[s][0] == edges), None)
        answers[spec] = edges, forced
        if same:
            print(spec, "same graph as", same)
        else:
            print(spec, "edges K gaps-left gaps-right chains possible forced",
                  len(edges), k, n-k, m-k, npaths, len(possible), len(forced))
            print("possible", ids(possible))
            print("forced", ids(forced))
    stable = set.intersection(*(f for edges, f in answers.values()))
    totals["stable"] += len(stable)
    print("forced across all", ids(stable))
    return a["day"], rows, whole, intervals, sorted(answers["column"][1])



def validate(frozen, tolerance):
    counts = Counter()
    print("\nHeld-out fields, half-unit per hour", tolerance)
    print("date pair totals_by_width equal_coverage_agree/tested rate_check")
    for day, rows, whole, intervals, forced in frozen:
        for i, j in forced:
            groups = rows[i]
            values = {w: sum(int(r["Dive no buzzes [#]"]) for r in groups[w])
                      for w in sorted(groups)}
            tests = [values[w] == values[u] for w, u in combinations(values, 2)
                     if w*len(groups[w]) == u*len(groups[u])]
            secs = set().union(*intervals[i])
            same = len(set(values.values())) == 1
            counts.update(pairs=1, comparable=int(bool(tests)), agree=sum(tests),
                          tested=len(tests), same=int(same), unsupported=int(not secs),
                          single=int(len(values) < 2))
            print("nominal seconds", *(w*len(groups[w]) for w in values),
                  "supported", f"{min(secs)}..{max(secs)}" if secs else "-")
            if len(values) < 2 or not same or not secs:
                outcome = "ineligible"
            else:
                rate = Decimal(whole[j]["Dive no buzzes [#/h]"])
                matches = sum((rate-tolerance)*d <= 3600*values[30] <= (rate+tolerance)*d
                              for d in secs)
                print("reported rate", rate, "matching durations", matches, "of", len(secs))
                outcome = "compatible" if matches else "incompatible"
            counts[outcome] += 1
            print(day, ids([(i, j)]), " ".join(f"{w}={x}" for w, x in values.items()),
                  f"{sum(tests)}/{len(tests)}", outcome + ("" if secs else " no-duration"))
    for name in ("pairs", "comparable", "agree", "tested", "same", "unsupported",
                 "single", "ineligible", "compatible", "incompatible"):
        print(name, counts[name])


def sensitivity():
    """Post hoc synthetic depths at the six observed deployment sizes."""
    import random
    rng = random.Random(3925)
    sizes = [(9, 3), (24, 17), (15, 5), (8, 5), (29, 19), (17, 8)]

    def count(a, b, cap):
        # Common pairs across all optimal prefixes. Tie means intersection.
        dp = [(0, set()) for _ in range(len(b)+1)]
        for i, x in enumerate(a):
            prev, dp = dp, [(0, set())]
            for j, y in enumerate(b):
                options = [prev[j+1], dp[j]]
                if 0 <= y-x <= cap:
                    k, forced = prev[j]
                    options.append((k+1, forced | {(i, j)}))
                best_k = max(k for k, _ in options)
                dp.append((best_k, set.intersection(*(f for k, f in options if k == best_k))))
        k, common = dp[-1]
        return k, len(common)

    print("synthetic relation cap_m mean_matched mean_forced (100 panels)")
    for mode in ("linked", "unrelated+150", "unrelated+300"):
        totals = {float("inf"): Counter(), 30: Counter()}
        for _ in range(100):
            for n, m in sizes:
                depths = [rng.gauss(900, 150) for _ in range(n)]
                a = [x-rng.uniform(0, 20) for x in depths]
                if mode == "linked":
                    b = [depths[i] for i in sorted(rng.sample(range(n), m))]
                else:
                    b = [rng.gauss(900+int(mode.split("+")[1]), 150) for _ in range(m)]
                for cap, sums in totals.items():
                    k, f = count(a, b, cap)
                    if _ == 0:
                        edges = {(i, j) for i, x in enumerate(a) for j, y in enumerate(b)
                                 if 0 <= y-x <= cap}
                        lengths, ways = chains(edges, 1), chains(edges, -1)
                        kk, nn = best(lengths.values())
                        ff = sum(lengths[e][0]+ways[e][0]-1 == kk and
                                 lengths[e][1]*ways[e][1] == nn for e in edges)
                        assert (k, f) == (kk, ff)
                    sums.update(matched=k, forced=f)
        for cap, sums in totals.items():
            print(mode, cap, sums["matched"]/100, sums["forced"]/100)


def main(folder):
    require(solve([], [], set()) == (0, 1, set(), set()))
    ties = {(1, 1), (2, 1), (3, 2)}
    require(solve([1, 2, 3], [1, 2], ties) == (2, 2, ties, {(3, 2)}))
    read_release = runpy.run_path("experiments/paired-records/audit.py")["read_release"]
    seg = read_release(folder / "964726.tab")
    dives = read_release(folder / "968456.tab")
    pairs = [(a, b) for a, b in product(seg.values(), dives.values())
             if (a["day"], a["site"]) == (b["day"], b["site"])]
    require(len(pairs) == len({a["day"] for a, b in pairs}) == 6)
    tol = precision(seg, DEPTH), precision(dives, MAXIMUM)
    print("segment, maximum half-units in m", *tol)
    totals = Counter()
    frozen = [align(a, b, tol, totals) for a, b in sorted(pairs, key=lambda t: t[0]["day"])]
    print("\nAll days", dict(sorted(totals.items())))
    k, forced = totals["k_column"], totals["f_column"]
    print("forced / K", forced, k, f"{forced/k:.6f}" if k else "undefined")
    validate(frozen, precision(dives, "Dive no buzzes [#/h]"))
    print("Prefix lengths, counts, every edge deletion and fixtures verified")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    p.add_argument("--simulate", action="store_true")
    args = p.parse_args()
    if args.simulate:
        sensitivity()
    elif args.folder is not None:
        main(args.folder)
    else:
        p.error("provide folder or --simulate")
