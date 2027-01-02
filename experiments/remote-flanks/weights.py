"""After seeing the result. See weights-plan.md. Do not select a new test."""

import runpy
import sys
from collections import defaultdict
from itertools import product
from math import log
from pathlib import Path
from statistics import mean, median

M = runpy.run_path(str(Path(__file__).with_name("scatter.py")))


def weighted(blocks, exponent, test):
    w = [len(z) ** exponent for z in blocks.values()]
    values = [
        [p * mean(col) / sum(w) for col in zip(*z, strict=True)]
        for p, z in zip(w, blocks.values(), strict=True)
    ]
    obs = [sum(z) for z in zip(*values, strict=True)]
    tail = [0] * len(obs)
    if test:
        for bits in product((-1, 1), repeat=len(values)):
            for j, z in enumerate(obs):
                if (
                    abs(sum(b * v[j] for b, v in zip(bits, values, strict=True)))
                    >= abs(z) - 1e-10
                ):
                    tail[j] += 1
    return obs, [v / 2 ** len(values) for v in tail]


def excess(v):
    return v[0] - v[1], v[2] - v[3], v[4]


def report(title, blocks, tag, all_weights=True):
    print(title, "cases", sum(map(len, blocks.values())), "blocks", len(blocks))
    for p, label in [(0, "block"), (0.5, "sqrt"), (1, "case")]:
        if not all_weights and p != 1:
            continue
        avg, tails = weighted(blocks, p, tag)
        print(label, M["out"](avg) + (" tails " + str(tails) if tag else ""))


def pooled(label, rows):
    print(label, "n", len(rows), "pre post D", M["out"](M["avg"](rows)))


def run(args):
    m, bad = M["sources"]()
    print("Columns: excess before, excess after, D. Tails only on tags (flip dates).")
    for name, calls in m["panels"](*args).items():
        tags = name.startswith("tags")
        data = M["sample"](m, calls, tags, "primary", bad)[0]
        by = defaultdict(list)
        slot = defaultdict(list)
        reduced = defaultdict(list)
        placebo = defaultdict(list)
        g = {c.row: tuple(map(log, c.gaps)) for c in calls}
        for day, b, a, k, donors, _, v in data:
            by[day].append(excess(v))
            slot[k].append(excess(v))

            def flanks(x, k=k, g=g):
                return g[x][k - 2], g[x][k]

            refs = [flanks(r) for r in donors[1:]]
            for dst, i in [(reduced, b), (placebo, donors[0])]:
                dst[day].append(excess(M["metrics"](flanks(i), refs)))
        report(name, by, tags)
        ds = [v[2] for cases in by.values() for v in cases]
        print(
            "case median D",
            f"{median(ds):+.6f}",
            "positive",
            sum(x > 0 for x in ds),
            "zero",
            ds.count(0.0),
        )
        for k, v in sorted(slot.items()):
            pooled("k=" + str(k), v)
        if tags:
            order = sorted(by, key=lambda d: (-len(by[d]), d))
            for d in order:
                pooled(d, by[d])
            for n in sorted(set(map(len, by.values())), reverse=True):
                pooled(
                    ">= " + str(n), [q for v in by.values() if len(v) >= n for q in v]
                )
            pooled("without top two", [q for d in order[2:] for q in by[d]])
            released = {
                r.row for r in calls if r.group == "sw106a" and r.marks[-1] > 30598
            }
            print(
                "release screen: rows",
                len(released),
                "primary B/A/donor uses",
                sum(v[1] in released for v in data),
                sum(v[2] in released for v in data),
                sum(i in released for v in data for i in v[4]),
            )
            for label, excl in [
                ("release", released),
                ("links", bad),
                ("both", bad | released),
            ]:
                eligible = M["sample"](m, calls, True, "restricted", excl)[0]
                groups = defaultdict(list)
                for r in eligible:
                    groups[r[0]].append(excess(r[-1]))
                report(label, groups, True)
        report("real on reduced pool", reduced, tags, tags)
        report("nearest quiet on same reduced pool", placebo, tags, tags)


if __name__ == "__main__":
    run(sys.argv[1:])
