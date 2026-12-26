"""Recheck clocks, greedy selection and signs in exact integer ticks."""
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import study
import check as alt  # integer #3207 reader and clock


def insist(condition, location):
    if not condition:
        raise ValueError(f"Disagreement at {location}")


def mask(rows, swap=False):
    output = {}
    for i, (sec, t, gaps) in rows.items():
        if len(gaps) == 4:
            a, b, c, d = gaps
            if swap:
                b, c = c, b
            middle, remainder = divmod(b+c, 2)
            insist(not remainder, "half tick")
            gaps = (a, middle, middle, d)
        output[i] = (sec, t, gaps)
    return output


def rebuild(rows, prefix):
    matched = alt.recount(rows, prefix)
    good = {i for i, (s, t, g) in rows.items() if not alt.crosses(s, t, t+sum(g))}
    return {s: {(x, y) for x, y in pairs if {x, y} <= good} for s, pairs in matched.items()}


def select(rows, pairs):
    # Repeatedly take the globally closest eligible edge. Separate sections
    # have no vertices in common, so interleaving them cannot change choices.
    edges = {}
    for a, b in pairs:
        for x, y in pairs:
            diffs = []
            for i, j in ((a, x), (b, y)):
                sec, t, g = rows[i]
                other, when, h = rows[j]
                if sec != other or when <= t + sum(g):
                    break
                diffs.extend((abs(g[0]-h[0]), abs(g[1]-h[1]), abs(g[3]-h[3])))
            else:
                if max(diffs) <= alt.TICKS // 100:
                    edges[a, x, b, y] = max(diffs)
    result = {}
    while edges:
        winner = min(edges, key=lambda e: (edges[e], e))
        result[winner] = edges[winner]
        edges = {e: d for e, d in edges.items() if set(e).isdisjoint(winner)}
    return result


def read_contrast(g, h):
    # Twice the change in the offset from the midpoint, via reconstructed times.
    def value(v):
        t2, t3, t4 = v[0], sum(v[:2]), sum(v[:3])
        return 2*t3 - t2 - t4
    shift = value(h) - value(g)
    trend = (h[0] - g[0]) - (h[3] - g[3])
    return shift, trend


def direction(x):
    return 0 if x == 0 else 1 if x > 0 else -1


def points(x, y):
    return Fraction(1, 2) if x == 0 or y == 0 else int(x == y)


def fixtures():
    unit = alt.TICKS // 1000
    test = {i: ("s", t*unit, (q*unit, unit, unit, unit))
            for i, t, q in ((1, 0, 1), (2, 4, 1), (3, 30, 11), (4, 80, 22),
                            (5, 0, 1), (6, 4, 1), (7, 30, 11), (8, 80, 22))}
    insist(select(test, {(1, 5), (2, 6), (3, 7), (4, 8)}) == {(1, 3, 5, 7): 10*unit},
            "strict end, inclusive distance and greedy tie")
    insist(read_contrast([1, 3, 5, 7], [4, 4, 4, 4]) == (2, 6), "linear tempo")
    insist([study.points(x, y) for x in range(-1, 2) for y in range(-1, 2)] ==
            [points(x, y) for x in range(-1, 2) for y in range(-1, 2)], "ties")


def check(path):
    fixtures()
    rosters, cases = study.build(path)
    raw = alt.load(path)
    hidden = mask(raw)
    insist(hidden == mask(raw, swap=True), "exchanged middle gaps")
    by_id = {c.ids: c for c in cases}
    insist(len(by_id) == len(cases), "unique cases")
    rotated = study.rotations(cases)
    blocks = defaultdict(list)
    for prefix, day, n in zip(alt.TAGS, study.DATES, (60, 137, 46)):
        insist(len(rebuild(raw, prefix)[0]) == n, (day, "old roster"))
        matches = rebuild(hidden, prefix)
        insist(matches == rosters[day], (day, "new roster and shifts"))
        selected = select(hidden, matches[0])
        insist(set(selected) == {c.ids for c in cases if c.date == day}, (day, "pairing"))
        checks = Counter()
        for ids, distance in selected.items():
            a, x, b, y = [raw[i][2] for i in ids]
            delta, slope = read_contrast(a, x)
            other, trend = read_contrast(b, y)
            c = by_id[ids]
            values = tuple(map(direction, (delta, other, slope, trend)))
            insist(values == (c.a, c.b, c.pace_a, c.pace_b), ids)
            insist((abs(delta) <= alt.TICKS//250, distance <= alt.TICKS//500, a == b or x == y)
                    == (c.small, c.close, c.identical), ids)
            u, v, p, q = values
            checks["agree"] += points(u, v)
            checks["pace_a"] += points(p, v)
            checks["pace_b"] += points(q, u)
            blocks[day, raw[ids[0]][0], raw[ids[2]][0]].append((c, u, v))
        print(day, len(matches[0]), "links", len(selected), "pairs", *checks.values(), "points")
        if selected:
            insist(tuple(v / Fraction(len(selected)) for v in checks.values()) ==
                    study.scores([c for c in cases if c.date == day]), day)
    for block in blocks.values():
        for case, x, _ in block:
            others = [points(x, y) for c, _, y in block if c != case]
            expected = sum(others, Fraction(0))/len(others) if others else None
            insist(rotated.get(case) == expected, ("rotations", case.ids))
    print("Integer clocks, both shifts, pairings, signs, baselines and controls agree")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
