"""Second implementation for #1513. No imports from the forecast code."""

from collections import Counter, defaultdict
from heapq import nsmallest
from itertools import accumulate, pairwise
import json
from math import dist, log
from pathlib import Path
from statistics import median, mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yield_turn_check import raw  # independent decimal reader of the pinned CSVs

D = 10_000  # 100 ns units per millisecond
EARLY = {"sw106", "sw114", "sw119", "sw061", "sw078", "sw085", "sw090"}


def library(groups, gaps):
    library = defaultdict(list)
    for rec, rows in groups.items():
        if rec[:5] in EARLY:
            for _, _, i, good, _ in rows:
                if good:
                    for j in range(2, len(gaps[i])):
                        library[j].append(
                            (rec[:5], i, tuple(map(log, gaps[i][:j])), gaps[i][j])
                        )
    return library


def reconstruct(groups, gaps, ref):
    rows_out = []
    for rec, rows in sorted(groups.items()):
        g = sorted(rows, key=lambda r: r[0])
        counts = Counter(r[0] for r in g)
        times = {r[2]: list(accumulate(gaps[r[2]], initial=r[0])) for r in g}
        for (u, w, i, good, _), (v, z, h, ok, _) in pairwise(g):
            if w == z or not good or not ok or counts[u] != 1 or counts[v] != 1:
                continue
            a, b = times[i], times[h]
            for j in range(2, len(b) - 1):
                t = b[j]
                if not any(x > t for x in a) or any(v < r[0] <= t for r in g):
                    continue
                # Build features from streams cut at the forecast instant.
                visible = [x for x in a if x + 50 * D <= t]
                if len(visible) < 3 or visible[-1] <= v or visible[-1] < t - 350 * D:
                    continue
                seen = [x for x in b if x <= t]
                prefix = [log(q - p) for p, q in pairwise(seen)]
                assert len(prefix) == j
                k = len(visible) - 1
                cue = visible[-1] - visible[-2]
                older = visible[-2] - visible[-3]
                rank = [
                    (dist(prefix, other), line, nextgap)
                    for d, line, other, nextgap in ref[j]
                    if d != rec[:5]
                ]
                own = (
                    median([x[2] for x in nsmallest(21, rank)])
                    if rank
                    else gaps[h][j - 1]
                )
                extra = [
                    (dist(prefix, tuple(map(log, gaps[r[2]][:j]))), r[2], gaps[r[2]][j])
                    for r in g
                    if r[3]
                    and r[1] == z
                    and times[r[2]][-1] < u
                    and len(gaps[r[2]]) > j
                ]
                five = median([x[2] for x in nsmallest(5, rank)]) if rank else own
                local = (
                    median([x[2] for x in nsmallest(21, rank + extra)])
                    if rank or extra
                    else own
                )
                rows_out.append(
                    dict(
                        rec=rec,
                        lines=[i, h],
                        j=j,
                        k=k,
                        tick=2 * t,
                        cut=2 * visible[-1],
                        last=2 * gaps[h][j - 1],
                        cue=2 * cue,
                        old=2 * older,
                        base=2 * own,
                        target=2 * gaps[h][j],
                        roles=[w, z],
                        five=2 * five,
                        local=2 * local,
                    )
                )
    return rows_out


def average(rows, fn):
    by = defaultdict(lambda: defaultdict(list))
    for e in rows:
        by[e["rec"][:5]][tuple(e["lines"])].append(fn(e))
    return mean(mean(mean(pair) for pair in day.values()) for day in by.values())


def loss(e, method="base", source=None):
    forecast = e[method]
    if source:
        diff = e["cue"] - e["old"] if source == "change" else e[source] - forecast
        forecast += sorted((-20 * D, diff / 5, 20 * D))[1]
    return abs(forecast - e["target"]) / (2 * D)


def main(root, file):
    if not __debug__:
        raise RuntimeError("Run without -O")
    groups, gaps = raw(root)
    rows = reconstruct(groups, gaps, library(groups, gaps))
    observed = json.loads(file.read_text())["S19A"]
    assert len(rows) == len(observed) == 784
    keys = set(rows[0]) - {"five", "local"}
    for e, f in zip(rows, observed):
        for k in keys:
            assert e[k] == f[k], (e["lines"], k, e[k], f[k])
    print("verified forecasts", len(rows))
    for early, expected in [
        (True, [27.272739, 29.875653, 27.552073]),
        (False, [27.614138, 28.307325, 27.516522]),
    ]:
        group = [e for e in rows if (e["rec"][:5] in EARLY) == early]
        for method in ["base", "five", "local", "last"]:
            values = [
                round(average(group, lambda e: loss(e, method, k)), 6)
                for k in (None, "old", "cue", "change")
            ]
            print(
                "early" if early else "later",
                method,
                len(group),
                sum(e[method] != e["base"] for e in group),
                *values,
            )
            if method == "base":
                assert values[:3] == expected
        if not early:
            for sign in (-1, 1):
                q = max(group, key=lambda e: sign * (loss(e) - loss(e, source="cue")))
                print(
                    "case",
                    q["rec"],
                    q["lines"],
                    q["j"],
                    *[q[k] / (2 * D) for k in ("last", "base", "old", "cue", "target")],
                    loss(q),
                    loss(q, source="cue"),
                )
    april = [e for e in rows if e["rec"][:5] == "sw103"]
    print(
        "April 12 medians",
        *[
            median(e[k] for e in april) / (2 * D)
            for k in ("last", "base", "cue", "target")
        ],
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
