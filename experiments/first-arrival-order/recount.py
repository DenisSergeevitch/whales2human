"""Recount from source with integer arithmetic and an exhaustive proximity test."""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "echo-ears"


def ticks(s):
    head, _, tail = s.lstrip("-").partition(".")
    return (-1 if s.startswith("-") else 1) * (int(head) * 10000 + int(tail.ljust(4, "0")))


def records(kind, view):
    with (ROOT / f"{kind}_{view}.csv").open() as f:
        return list(csv.DictReader(f))


def calibrate(history, other):
    diffs = sorted(b - a for b in other for a in history if -85000 <= b - a <= 85000)
    best = right = 0
    lag = None
    for i, d in enumerate(diffs):
        while right < len(diffs) and diffs[right] < d + 300:
            right += 1
        if right - i > best:
            lag, best = d + 150, right - i
    return lag if best >= 6 else None


def audit(rows, view, day, begin, end, totals):
    arrivals = defaultdict(list)
    for r in records("arrivals", view):
        arrivals[r["microphone"]].append(ticks(r["s"]))
    lines = records("lines", view)
    for m, stream in arrivals.items():
        marks = defaultdict(set)
        direct, reflected = set(), set()
        # One unit here is a 0.1 ms tick divided by 10^7.
        scale = 10**7
        bins = defaultdict(list)
        for x in stream:
            bins[x // 100].append(x)

        def near(y, bins=bins, scale=scale):
            k = y // (100 * scale)
            return [
                x for j in (k - 1, k, k + 1) for x in bins[j] if abs(x * scale - y) <= 40 * scale
            ]

        for line in lines:
            if line["microphone"] != m:
                continue
            for t in map(ticks, line["clicks"].split()):
                u = t * scale
                v = (
                    u
                    + ticks(line["echo"]) * 10000
                    + ticks(line["drift"]) * (t - ticks(line["middle"]))
                )
                before, after = near(u), near(v)
                direct.update(before)
                reflected.update(after)
                for q in after:
                    marks[q].update(x for x in before if 500 <= q - x <= 15000)

        for start in range(begin * 10000, end * 10000, 600000):
            history = {s: [x for x in xs if 0 <= x - start < 280000] for s, xs in arrivals.items()}
            peers = {}
            for s in arrivals.keys() - {m}:
                lag = calibrate(history[m], history[s])
                if lag is not None:
                    peers[s] = [x - lag for x in arrivals[s] if 300000 <= x - start < 600000]
            gaps = Counter(b - a for b in history[m] for a in history[m] if 350 <= b - a <= 15150)
            for q in stream:
                if not 400000 <= q - start < 500000:
                    continue
                r = rows.pop((day, m, q))
                options = [x for x in stream if 500 <= q - x <= 15000]
                assert len(options) == int(r["candidates"]) and len(peers) == int(r["peers"])
                kind = (
                    "empty"
                    if not options
                    else "unmarked"
                    if not marks[q]
                    else "conflict"
                    if len(marks[q]) > 1
                    else "single"
                    if len(options) == 1
                    else "scored"
                )
                assert r["status"] == kind
                if kind != "scored":
                    continue
                (ref,) = marks[q]
                assert ref == int(r["ref"])
                support = {
                    x: sum(n for gap, n in gaps.items() if abs(q - x - gap) <= 150) for x in options
                }
                votes = {
                    x: sum(any(abs(y - x) <= 150 for y in xs) for xs in peers.values())
                    for x in options
                }

                # Invert the rotations, splitting intervals across the wrap.
                for field in [f"rotate{i}" for i in range(1, 30)] + ["plus10", "minus10"]:
                    delta = {"plus10": 100, "minus10": -100}.get(field)

                    def hits(x, delta=delta, field=field, peers=peers):
                        if delta is not None:
                            return sum(
                                any(abs(y - x - delta) <= 150 for y in xs) for xs in peers.values()
                            )
                        shift = 10000 * int(field[6:])
                        return sum(
                            any((y - x + shift + 150) % 300000 <= 300 for y in xs)
                            for xs in peers.values()
                        )

                    # All calibrated centres lie at least 15 ms from each edge.
                    assert max(options) - start <= 499500
                    assert min(options) - start >= 385000
                    winner = max(options, key=lambda x: (hits(x), support[x], -x))
                    assert winner == int(r[field])

                def crosses(a, b, options=options):
                    return min((x for x in options if (a - x) * (b - x) < 0), default="")

                picks = {}
                for rule in ("local", "joint"):

                    def key(x, votes=votes, rule=rule, support=support):
                        return (votes[x] if rule == "joint" else 0, support[x], -x)

                    d = picks[rule] = max(options, key=key)
                    alt = max((x for x in options if x != ref), key=key)
                    assert d == int(r[rule]) and alt == int(r[rule + "_removed"])
                    assert str(crosses(ref, d)) == r[rule + "_cross"]
                    assert str(crosses(ref, alt)) == r[rule + "_forced_cross"]
                    if d != ref:
                        category = (
                            "both"
                            if d in direct and d in reflected
                            else "direct"
                            if d in direct
                            else "reflection"
                            if d in reflected
                            else "neither"
                        )
                        totals[day, rule][category] += 1
                a, b = picks.values()
                assert str(crosses(a, b)) == r["between"]
                totals[day, "all"]["checked"] += 1
                if a != b:
                    group = "local" if a == ref else "joint" if b == ref else "neither"
                    totals[day, "changed"][group] += 1
                    if crosses(a, b):
                        totals[day, "crossed"][group] += 1


with open(sys.argv[1]) as f:
    data = list(csv.DictReader(f))
rows = {(int(r["day"]), r["mic"], int(r["q"])): r for r in data}
assert len(rows) == len(data)
totals = defaultdict(Counter)
audit(rows, "several", 25, 0, 1200, totals)
audit(rows, "practice", 30, 0, 600, totals)
audit(rows, "test", 30, 600, 1380, totals)
assert not rows
print(len(data), "queries checked")
for k, counts in sorted(totals.items()):
    print(*k, *sorted(counts.items()))
