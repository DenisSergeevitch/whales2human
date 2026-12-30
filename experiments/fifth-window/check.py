"""Rebuild risk sets and certify endpoints. Also run challenge.md, after scoring."""

import runpy
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import combinations, pairwise
from pathlib import Path

r = runpy.run_path(str(Path(__file__).with_name("run.py")))


def matching(edges):
    """Maximum matching by alternating paths, no costs or assignment solver."""
    adj = defaultdict(list)
    for i, j in edges:
        adj[i].append(j)
    owner = {}

    def take(i, tried):
        for j in adj[i]:
            if j in tried:
                continue
            tried.add(j)
            if j not in owner or take(owner[j], tried):
                owner[j] = i
                return True
        return False

    for i in adj:
        take(i, set())
    return {(i, j) for j, i in owner.items()}


def rank(edges):
    return len(matching(edges))


def fill(edges, y):
    wins = matching(sorted((i, j) for i, j in edges if y[i] and not y[j]))
    used = {i for edge in wins for i in edge}
    ties = matching(
        sorted(
            (i, j) for i, j in edges if y[i] == y[j] and i not in used and j not in used
        )
    )
    pairs = wins | ties
    assert pairs <= edges and len({i for edge in pairs for i in edge}) == 2 * len(pairs)
    return len(wins), len(ties)


def label(b, other, stop):
    if len(b) < 5:
        return "under5"
    if any(y - x < 15000 for x, y in pairwise(b)):
        return "tiny"
    visible = {j: a[: bisect_right(a, stop)] for j, a in other.items() if a[0] <= stop}
    if any(b[0] - 3000 <= a[0] <= b[0] + 3000 for a in visible.values()):
        return "start"
    marks = sorted(t for a in visible.values() for t in a)

    def close(t, width):
        return bisect_left(marks, t - width) < bisect_right(marks, t + width)

    if close(b[0], 150000):
        return "busy"
    if any(close(t, 2999) for t in b):
        return "collision"
    incoming = sorted((v[0], j) for j, v in visible.items() if v[0] > b[0] + 150000)
    if not incoming:
        return "U"
    t, j = incoming[0]
    a = visible[j]
    if stop - t < 150000:
        return "late"
    if len(a) == 1 or any(y - x < 15000 for x, y in pairwise(a)):
        return "short"
    if any(t - 19999 <= u <= t + 19999 for u in b):
        return "margin"
    lags = [(x - u, x) for x in a for u in b]
    if any(
        len({x for d, x in lags if abs(d - z) <= 4999}) >= 3 for z, _ in lags if z > 0
    ):
        return "echo"
    return "E"


def reconstruct(rows):
    arms = {}
    c = Counter()
    ambiguous = set()
    for i, t in rows.items():
        others = {j: v for j, v in rows.items() if j != i}
        b = t[:5]
        side = label(b, others, b[-1])
        assert side == r["screen"](t, list(others.values())), i
        if side not in ("E", "U"):
            continue
        arms[i] = side
        c[side] += 1
        c[side + "6"] += len(t) > 5
        if len(t) > 5 and any(
            t[5] - 2999 <= m <= t[5] + 2999 for a in others.values() for m in a
        ):
            ambiguous.add(i)
        if side == "U":
            first = min((a[0] for a in others.values() if a[0] > b[4]), default=None)
            if first is not None and first <= t[-1]:
                assert len(t) > 5
                c["move"] += 1
                c["before" if first < t[5] else "at" if first == t[5] else "after"] += 1
                c["strict"] += label(b, others, t[-1]) == "E"
    return arms, ambiguous, c


def links(rows, arms):
    starts = sorted(t[0] for t in rows.values())

    def activity(t):
        return min(2, bisect_left(starts, t) - bisect_left(starts, t - 10000000))

    active = {i: activity(rows[i][0]) for i in arms}
    gap = {i: [y - x for x, y in pairwise(rows[i][:5])] for i in arms}
    for i, j in combinations(arms, 2):
        if arms[i] == arms[j] or active[i] != active[j]:
            continue
        b, a = rows[i], rows[j]
        if not (b[4] < a[0] or a[4] < b[0]) or not 2 <= abs(a[0] - b[0]) / 1e6 <= 120:
            continue
        if all(
            x / y <= 1.20 and y / x <= 1.20 for x, y in zip(gap[i], gap[j], strict=True)
        ):
            yield (i, j) if arms[i] == "E" else (j, i)


def verify(rows, mode, arms):
    assert r["arms"](rows, mode)[0] == arms
    edges = set(links(rows, arms))
    a, b, cost = r["graph"](rows, arms)
    assert edges == {(a[i], b[j]) for i, j in cost}
    y = {i: int(len(rows[i]) > 5) for i in arms}
    k = rank(edges)
    lo = (
        k
        - rank((i, j) for i, j in edges if not y[i])
        - rank((i, j) for i, j in edges if y[j])
    )
    hi = (
        rank((i, j) for i, j in edges if y[i])
        + rank((i, j) for i, j in edges if not y[j])
        - k
    )
    wins, extra = fill(edges, y)
    c, picks = r["analyse"](rows, mode)
    for how, chosen in picks.items():
        assert (
            len({e[0] for e in chosen})
            == len({e[1] for e in chosen})
            == len(chosen)
            == k
        )
        assert all((i, j) in edges and (v, w) == (y[i], y[j]) for i, j, v, w in chosen)
        assert c[how] == sum(v - w for _, _, v, w in chosen)
    assert (lo, hi) == (c["lo"], c["hi"])
    return Counter(
        k=k,
        lo=lo,
        hi=hi,
        wins=wins,
        extra=extra,
        hi_ties=sum(i == j for _, _, i, j in picks["hi"]),
    )


def first_positive(x, n, z, m):
    return next(
        (d for d in range(min(z + 1, m)) if (x + d) * (m - d) > (z - d) * (n + d)), None
    )


def contrast(c, key):
    d = c[key]
    return 100 * ((c["E6"] + d) / (c["E"] + d) - (c["U6"] - d) / (c["U"] - d))


def audit(name, files):
    raw = Counter()
    part = []
    totals = defaultdict(Counter)
    for rows in files.values():
        assert all(t and all(x < y for x, y in pairwise(t)) for t in rows.values())
        arms, bad, c = reconstruct(rows)
        original = r["arms"](rows, "main")[1]
        assert all(original[key] == c[key] for key in ["move", "E", "E6", "U", "U6"])
        raw.update(c)
        part.append(c)
        order = sorted(arms, key=lambda i: (rows[i][0], i))
        shift = dict(zip(order[1:] + order[:1], (arms[i] for i in order), strict=True))
        for mode, group in [
            ("main", arms),
            ("six", {i: x for i, x in arms.items() if i not in bad}),
            ("shift", shift),
        ]:
            totals[mode].update(verify(rows, mode, group))
    if name == "S62R":
        for rows in r["dedup"](files).values():
            totals["w04"].update(verify(rows, "w04", reconstruct(rows)[0]))
    for mode, t in totals.items():
        print(
            name,
            mode,
            len(files),
            "files verified; K, min, max:",
            t["k"],
            t["lo"],
            t["hi"],
        )
    t = totals["main"]
    drop = max(0, t["k"] - 20 * t["wins"])
    print(
        "any-size wins",
        t["wins"],
        "must drop at least",
        drop,
        "attained by dropping ties:",
        drop <= t["hi_ties"] and 20 * t["hi"] >= t["k"] - drop and drop < t["k"],
    )
    print(
        "refill after taking all possible wins: ties available",
        t["extra"],
        "ties needed",
        t["k"] - drop - t["wins"],
    )
    print(
        "moves by first entry vs B6 (before, at, after); stricter moves:",
        raw["before"],
        raw["at"],
        raw["after"],
        raw["strict"],
    )
    print(
        "moves needed for positive:",
        first_positive(raw["E6"], raw["E"], raw["U6"], raw["U"]),
    )
    for key in ["none", "move", "strict", "after"]:
        omit = [contrast(raw - c, key) for c in part]
        print(
            key,
            "raw pp; omit-file min max:",
            *(f"{d:+.3f}" for d in (contrast(raw, key), min(omit), max(omit))),
            "min without",
            list(files)[omit.index(min(omit))],
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without -O")
    audit("S62R", r["remote"](sys.argv[1]))
    audit("S05", r["birth"](sys.argv[2]))
