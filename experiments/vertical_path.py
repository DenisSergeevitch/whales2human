"""T-640. Necessary vertical path bound for a switch of credited wearers."""
import argparse
from collections import Counter
from itertools import pairwise, product
from math import isfinite
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_range as pr

PRIMARY = (1500, .5, .0005, .0001)
IDEAL = (1500, 0, 0, 0)
WIDE = (1536, 1, .001, .0002)


def required(first, second, sign, errors=PRIMARY):
    c, e, stamp, drift = errors
    a, b, h = first
    x, y, k = second
    u, v = x-a, y-b
    budget = c*(sign*(u-v)+4*stamp+drift*max(abs(u), abs(v)))
    z, w = max(h-2*e, 0), max(k-2*e, 0)
    # Expand max(-r,z-2r)+max(-r,w-2r) into four linear inequalities.
    return max(0, -budget/2, (max(z, w)-budget)/3, (z+w-budget)/4)


def clicks(link, rows, depth):
    a, b = rows[link["ra"]], rows[link["rb"]]
    for x, y in zip(a["clicks"], b["clicks"], strict=True):
        h = abs(pr.depth_at(depth[a["tag"]], x)-pr.depth_at(depth[b["tag"]], y))
        yield x, y, h


def stress(cases, rows):
    summary, groups = Counter(), []
    chain, previous = 0, None
    for day, p, q, first, second in cases:
        if previous != p["ra"]:
            chain += 1
        previous = q["ra"]
        rec = tuple(rows[p[k]]["rec"] for k in ("ra", "rb"))
        sign = p["s"]
        f, g = first[0], second[0]
        failure = required(f, g, -sign) > 1
        no_depth = required((*f[:2], 0), (*g[:2], 0), -sign) > 1
        summary["reverse"] += failure
        summary["requires depth"] += failure and not no_depth
        differences, robust, reverse = [], [], []
        for x, y in product(first, second):
            u, v = y[0]-x[0], y[1]-x[1]
            d = sign*(u-v)
            differences.append(d)
            robust.append(d > .002+.0001*max(abs(u), abs(v)))
            reverse.append(required(x, y, -sign) > 1)
            summary["choices"] += 1
            summary["positive"] += d > 1e-9
        summary["first positive"] += differences[0] > 1e-9
        summary["all positive"] += min(differences) > 1e-9
        summary["all robust"] += all(robust)
        summary["all reverse"] += all(reverse)
        groups.append((chain, rec, day, differences[0], required(f, g, sign) > 1, failure))
    print("reverse failures by record", Counter(g[1] for g in groups if g[-1]))
    print("stress", len(cases), summary)
    for j, label in enumerate(("chain", "record", "date")):
        keys = sorted({r[j] for r in groups})
        ties = passes = 0
        for bits in product((0, 1), repeat=len(keys)):
            flipped = {k for k, flag in zip(keys, bits) if flag}
            positives = sum(g[3]*(-1 if g[j] in flipped else 1) > 1e-9 for g in groups)
            ties += positives >= summary["first positive"]
            passes += not any(g[5] if g[j] in flipped else g[4] for g in groups)
        print(label, len(keys), "sign ties, compatible, total", ties, passes, 2**len(keys))


def selftest():
    # Unit speed, no timing or depth error. Exercise each active bound.
    for z, w, budget, expected in [(2, 2, 4, 0), (3, 3, 2, 1),
                                    (4, 0, 1, 1), (0, 0, -2, 1)]:
        first = (0, 0, z)
        second = (10+budget, 10, w)
        assert required(first, second, 1, (1, 0, 0, 0)) == expected


def run(root, details):
    data = pr.read(root)
    dates = pr.dates(root, data)
    rows = {r["row"]: r for r in data}
    candidates, report, marks = pr.link(data)
    links, screening = pr.direct(candidates, marks)
    depth = {tag: pr.load_depth(root, tag) for tag in pr.S06}
    print("input", len(data), report)
    all_days, cases, adjacent = {}, [], []
    for (a, b), seq in links.items():
        days = dates[a]+dates[b]
        days.pop("unmatched", None)
        day, = days
        print(a, b, day, "links", screening[a, b])
        counts, used, tests = Counter(), Counter(), Counter()
        for p, q in pairwise(seq):
            if not all(0 < q[t]-p[t] <= 8 for t in ("ta", "tb")):
                counts["wait"] += 1
                continue
            if any(rows[p[r]]["rec"] != rows[q[r]]["rec"] for r in ("ra", "rb")):
                counts["record"] += 1
                continue
            if p["s"] == q["s"]:
                counts["same"] += 1
                continue
            if a not in depth or b not in depth:
                counts["no sensor"] += 1
                continue
            first, second = (list(clicks(r, rows, depth)) for r in (p, q))
            f, g, s = first[0], second[0], p["s"]
            if not (isfinite(f[2]) and isfinite(g[2])):
                counts["depth"] += 1
                continue
            counts["used"] += 1
            cases.append((day, p, q, first, second))
            if not any(row["tag"] == tag and p[t] < row["t"] < q[t]
                       for tag, t in ((a, "ta"), (b, "tb")) for row in data):
                adjacent.append(cases[-1])
            used.update([p["ra"], q["ra"]])
            r = required(f, g, s)
            rev = required(f, g, -s)
            variants = [required(x, y, s) for x, y in product(first, second)
                        if isfinite(x[2]) and isfinite(y[2])]
            complete = len(variants) == len(first)*len(second)
            tests["choices"] += len(variants)
            tests["incomplete"] += int(not complete)
            tests["all"] += int(complete and min(variants) > 1)
            tests["any"] += int(max(variants) > 1)
            tests["ideal"] += int(required(f, g, s, IDEAL) > 0)
            tests["reverse"] += int(rev > 1)
            tests["wide"] += int(required(f, g, s, WIDE) > 5)
            for limit in (0, 1, 2, 5, 10):
                tests[limit] += int(r > limit)
            if details:
                print("switch", day, p["ra"], p["rb"], q["ra"], q["rb"], s,
                      s*(p["d"]-q["d"])*1000, f[2], g[2], r, rev,
                      len(variants), min(variants), max(variants))
        print("selection", counts, "distinct links", len(used), "reused", sum(v > 1 for v in used.values()))
        print("violations", tests)
        if counts["used"]:
            assert day not in all_days
            all_days[day] = (counts["used"], tests[1])
    n, failures = map(sum, zip(*all_days.values()))
    print("primary", failures, n)
    stress(cases, rows)
    stress(adjacent, rows)
    for day, (k, f) in all_days.items():
        print("omit", day, failures-f, n-k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    selftest()
    run(args.root, args.rows)
