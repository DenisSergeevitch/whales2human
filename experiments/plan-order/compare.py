#!/usr/bin/env python3
"""Compare open and retired listener pages in rows.csv. Standard library only.

python3 -I experiments/plan-order/compare.py [rows.csv]
"""
import collections, csv, math, pathlib, random, statistics, sys

HERE = pathlib.Path(__file__).resolve().parent


def wilson(k, n, z=1.959964):
    if not n:
        return 0, 1
    p, d = k / n, 1 + z * z / n
    m, w = (p + z * z / 2 / n) / d, z / d * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    return m - w, m + w


def gap(rows, good):
    """good rate of open pages less that of retired pages"""
    r = {f: [good(x) for x in rows if x["folder"] == f] for f in ("current", "failed")}
    return sum(r["current"]) / len(r["current"]) - sum(r["failed"]) / len(r["failed"])


def report(name, rows, good, seed=20261225, n=10000):
    print(f"\n{name}")
    for f in ("current", "failed"):
        x = [good(r) for r in rows if r["folder"] == f]
        lo, hi = wilson(sum(x), len(x))
        print(f"  {f:8} {sum(x):3}/{len(x):3} = {sum(x) / len(x):.3f}  ({lo:.3f} to {hi:.3f})")
    rng, by = random.Random(seed), collections.defaultdict(list)
    for r in rows:
        by[r["author"]].append(r)
    d = gap(rows, good)
    boot = []
    while len(boot) < n:                      # whole authors redrawn
        s = [r for a in rng.choices(list(by), k=len(by)) for r in by[a]]
        if len({r["folder"] for r in s}) == 2:
            boot.append(gap(s, good))
    boot.sort()
    hit = 0
    for _ in range(n):                        # folders shuffled inside each author
        s = []
        for g in by.values():
            f = [r["folder"] for r in g]
            rng.shuffle(f)
            s += [{**r, "folder": q} for r, q in zip(g, f)]
        hit += abs(gap(s, good)) >= abs(d) - 1e-12
    print(f"  difference {d:+.3f}  ({boot[int(.025 * n)]:+.3f} to {boot[int(.975 * n) - 1]:+.3f}, whole authors redrawn)"
          f"  p {(hit + 1) / (n + 1):.4f} (folders shuffled within author)")


if __name__ == "__main__":
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "rows.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    print(len(rows), "pages,", len({r["author"] for r in rows}), "authors")
    for f in ("current", "failed"):
        print(f, dict(collections.Counter(r["order"] for r in rows if r["folder"] == f)))
    known = [r for r in rows if r["order"] != "no history"]
    report("A. Plan visibly first (all pages with a history)", known, lambda r: r["order"] == "plan first")
    first = [r for r in known if r["order"] == "plan first"]
    report("B. No numbered plan line cut after the first outcome file (plan-first pages)", first,
           lambda r: int(r["cut_lines"]) == 0)
    m = sorted(float(r["minutes"]) for r in first)
    q = statistics.quantiles(m, n=4)
    print(f"\nC. Minutes from plan to first outcome file, author dates: quartiles {q[0]:.1f} {q[1]:.1f} {q[2]:.1f}; "
          f"under 5 minutes {sum(x < 5 for x in m)}/{len(m)}, negative {sum(x < 0 for x in m)}")
