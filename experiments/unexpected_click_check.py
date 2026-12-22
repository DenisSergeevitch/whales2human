"""Independent S19A calculation for #1534 from the two pinned CSVs."""

from collections import Counter, defaultdict
from fractions import Fraction
from heapq import nsmallest
from itertools import accumulate, product
import json
from math import dist, log
from pathlib import Path
from statistics import median, mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yield_turn_check import (
    raw,
)  # independent decimal reader with the section crosswalk

EARLY = {"sw106", "sw114", "sw119", "sw061", "sw078", "sw085", "sw090"}
MS = 10_000  # 100 ns units


def library(groups, gaps):
    out = defaultdict(list)
    for rec, rows in groups.items():
        if rec[:5] in EARLY:
            for t, w, i, ok, duration in rows:
                if ok:
                    for j in range(2, len(gaps[i]) + 1):
                        out[j].append(
                            (
                                rec[:5],
                                i,
                                tuple(map(log, gaps[i][:j])),
                                gaps[i][j] if j < len(gaps[i]) else 0,
                            )
                        )
    return out


def reconstruct(groups, gaps, ref):
    events = {}
    double = holes = 0
    for rec, rows in sorted(groups.items()):
        g = sorted(rows, key=lambda r: r[0])
        times = {r[2]: list(accumulate(gaps[r[2]], initial=r[0])) for r in g}
        counts = Counter(r[0] for r in g)
        limit = max(s[-1] for s in times.values())
        for n, (u, w, i, valid, duration) in enumerate(g):
            if not valid:
                continue
            a = times[i]
            for j, p in enumerate(a[2:], 2):
                prefix = tuple(map(log, gaps[i][:j]))
                allrows = [
                    (dist(prefix, x), line, v)
                    for day, line, x, v in ref[j]
                    if day != rec[:5]
                ]
                bank = nsmallest(21, (r for r in allrows if r[2]))
                pred = median([r[2] for r in bank]) if bank else gaps[i][j - 1]
                period = Fraction(pred)
                if j + 1 < len(a) and 9 * period <= 5 * (a[j + 1] - p) <= 11 * period:
                    double += 1
                    if (
                        j + 2 < len(a)
                        and max(abs(gaps[i][x] - period) for x in (j - 2, j - 1, j + 1))
                        <= period / 5
                    ):
                        holes += 1
                if n + 1 == len(g):
                    continue
                v, z, h, ok, _ = g[n + 1]
                if (
                    not ok
                    or z == w
                    or counts[u] != 1
                    or counts[v] != 1
                    or not u < v < p
                ):
                    continue
                if any(r[0] <= p for r in g[n + 2 :]):
                    continue
                b = times[h]
                history = [x for x in b if x <= p]
                if len(history) < 2 or p - history[-1] > 350 * MS:
                    continue
                key = (rec, i, h, j)
                cutoff = p + 8 * period / 5
                available = [x - p for x in a if p < x < cutoff]
                G = gaps[i][j - 1]
                kind = "overdue"
                if available:
                    q = min(available)
                    if 5 * q <= 4 * G and 5 * q <= 4 * period:
                        kind = "fast"
                    elif 5 * q >= 6 * G and 5 * q >= 6 * period:
                        kind = "slow"
                    elif 10 * abs(q - period) <= period:
                        kind = "normal"
                    else:
                        kind = "other"
                full = nsmallest(21, allrows)
                chance = (
                    Fraction(sum(0 < 5 * r[2] < 8 * period for r in full), len(full))
                    if len(full) >= 10
                    else None
                )
                events[key] = dict(
                    p=p * 2,
                    P=2 * period,
                    G=2 * G,
                    prev=2 * (history[-1] - history[-2]),
                    k=len(history),
                    age=2 * (p - history[-1]),
                    kind=kind,
                    before=sum(p - x < 350 * MS for x in history),
                    after=sum(50 * MS <= x - cutoff < 400 * MS for x in b),
                    covered=limit >= cutoff + 400 * MS,
                    chance=chance,
                )
    print("double and recovered", double, holes)
    assert (double, holes) == (246, 0)
    return events


def select(events, kind):
    pairs = []
    for a, z in events.items():
        if z["kind"] != kind or not z["covered"]:
            continue

        def options():
            for b, x in events.items():
                if x["kind"] != "normal" or not x["covered"] or a[0][:6] != b[0][:6]:
                    continue
                if (
                    z["k"] != x["k"]
                    or abs(a[-1] - b[-1]) > 1
                    or set(a[1:3]) & set(b[1:3])
                ):
                    continue
                dt = abs(z["age"] - x["age"]) / (200 * MS)
                if dt > 1 or any(
                    max(x[k], z[k]) * 2 > 3 * min(x[k], z[k]) for k in ("P", "prev")
                ):
                    continue
                yield (
                    sum(abs(log(z[k] / x[k])) for k in ("P", "G", "prev"))
                    + dt
                    + abs(a[-1] - b[-1]),
                    b,
                )

        best = min(options(), default=None)
        if best:
            pairs.append((a, best[1]))
    return pairs


def check(log, events):
    assert len(log["events"]) == len(events) == 1830
    for r in log["events"]:
        event = events[(r["rec"], *r["lines"], r["j"])]
        for k, v in event.items():
            if k != "chance":
                assert r[k] == v, (k, v, r)
    for kind in ("fast", "slow", "overdue"):
        pairs = select(events, kind)
        assert pairs == [(tuple(a), tuple(b)) for a, b in log["pairs"][kind]]
        days = defaultdict(list)
        counts = Counter(a[:-1] for a, b in pairs)
        for a, b in pairs:
            days[a[0][:5]].append((a, b))

        def val(group, i, key):
            weights = [Fraction(1, counts[z[0][:-1]]) for z in group]
            return sum(w * events[z[i]][key] for w, z in zip(weights, group)) / sum(
                weights
            )

        d = [val(group, 0, "after") - val(group, 1, "after") for group in days.values()]
        signed = [v if kind == "fast" else -v for v in d]
        tail = sum(
            sum(v * s for v, s in zip(signed, sign)) >= sum(signed)
            for sign in product((-1, 1), repeat=len(days))
        )
        print(
            "verified",
            kind,
            len(pairs),
            len(counts),
            len(days),
            *[float(mean(val(g, i, "after") for g in days.values())) for i in [0, 1]],
            float(mean(d)),
            tail,
            2 ** len(days),
        )
        if kind == "overdue":
            assert tail == 55 and len(pairs) == 461
            print(
                "continuation",
                *[
                    float(mean(val(g, i, "chance") for g in days.values()))
                    for i in [0, 1]
                ],
            )
            high = [(a, b) for a, b in pairs if events[a]["chance"] >= Fraction(4, 5)]
            print("high", len(high), len({a[:-1] for a, b in high}))
            for label, group in [
                ("high", high),
                ("other", [z for z in pairs if z not in high]),
            ]:
                a, b = next(
                    (a, b) for a, b in group if events[a]["after"] != events[b]["after"]
                )
                print(
                    label,
                    a,
                    b,
                    *[
                        [float(events[k][v]) for v in ("p", "P", "chance", "after")]
                        for k in (a, b)
                    ],
                )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    root, path = map(Path, sys.argv[1:])
    groups, gaps = raw(root)
    check(
        json.loads(path.read_text())["S19A"],
        reconstruct(groups, gaps, library(groups, gaps)),
    )
