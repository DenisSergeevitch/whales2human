"""Rebuild two Norway panels, testing whether any common weight beats six rivals."""

import itertools
import math
import runpy
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as Q
from pathlib import Path
from typing import NamedTuple

# Reuse @loglapa's digest-checked R reader and positive-exposure run finder.
parent = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-direction-bound/score.py"))
M = 600  # deciseconds
PAIRS = {"241": ("sw19_241a", "sw19_241b"), "244-245": ("sw19_244a", "sw19_245a")}
EXPECTED = {"241": (3, 77, 27, 3.768870, -5.517498), "244-245": (2, 49, 6, 1.345046, -2.212234)}
GAP = [
    round(datetime.fromisoformat("2019-09-02T" + h + "+00:00").timestamp() * 10)
    for h in ("15:51", "20:15")
]


class Case(NamedTuple):
    pas: int
    tag: str
    slot: int
    mark: int
    a: Q
    b: Q
    y: Q


def step(series, end):
    d = [series.get(t, (math.nan,))[0] for t in (end, end - M)]
    if all(map(math.isfinite, d)):
        return Q(d[0]) - Q(d[1])
    return None


def inputs(series, t, left):
    u = t - (t - next(iter(series))) % M
    if u - 2 * M < left:
        return None
    marks = [series.get(u - i * M, (None, None, None)) for i in (2, 3, 4)]
    if not all(m[1] in (0, 1) for m in marks) or not 0 < marks[0][2] < math.inf:
        return None
    if step(series, u) is None or step(series, u - M) is None:
        return None
    return u, step(series, u), int(marks[0][1])


def panel(data, group, offset=0):
    tags = PAIRS[group]
    delta = {tags[0]: offset * 10, tags[1]: 0}
    series = {k: {t + delta[k]: v for t, v in data[k].items()} for k in tags}
    for rows in series.values():
        assert len({t % M for t in rows}) == 1
    runs = [list(parent["passes"](data[k])) for k in tags]
    matches = [
        (p, q)
        for p, q in itertools.product(*runs)
        if max(abs(x - y) for x, y in zip(p, q)) <= 2 * M
    ]
    assert len(matches) == EXPECTED[group][0]
    cases, before, excluded = [], [], Counter()
    for pas, (p, q) in enumerate(matches, 1):
        start, stop = max(p[0], q[0]), min(p[1], q[1])
        left, right = max(p[0] + offset * 10, q[0]), min(p[1] + offset * 10, q[1])
        for a, b in itertools.permutations(tags):
            first = start + (next(iter(data[b])) - start) % M
            for slot, s in enumerate(range(first, stop - M + 1, 3 * M), 1):
                t = s + delta[b]
                if not left <= t <= right - M:
                    excluded["outside"] += 1
                    continue
                h = {k: inputs(series[k], t, left) for k in tags}
                if not all(h.values()):
                    reason = (
                        "early"
                        if any(t - (t - next(iter(series[k]))) % M - 2 * M < left for k in tags)
                        else "history"
                    )
                    excluded[reason] += 1
                    continue
                for k, (u, _, _) in h.items():
                    # Toggle future flags, including at t, and remove later depths.
                    changed = {
                        x: (d if x <= t else math.nan, m if x < t else 1 - m, v)
                        for x, (d, m, v) in series[k].items()
                    }
                    assert inputs(changed, t, left) == h[k]
                    if k == "sw19_244a":
                        last = (t + M if k == b else u) - delta[k]
                        assert last < GAP[0] or u - 5 * M - delta[k] >= GAP[1]
                y = step(series[b], t + M)
                if y is None:
                    excluded["target"] += 1
                    continue
                key = (pas, b, slot, h[a][2])
                cases.append(Case(*key, h[a][1], h[b][1], y))
                old = (
                    step(series[a], h[a][0] - 4 * M),
                    step(series[b], t - 4 * M),
                    step(series[b], t - 3 * M),
                )
                assert t - 3 * M < h[a][0] - 2 * M
                if None not in old:
                    before.append(Case(*key, *old))
    return cases, before, excluded


NAMES = ("buzz", "repeat", "brake", "always", "always-brake", "early", "late")


def loss_curves(cases):
    """For each rule return (MAE at zero, right slope, slope jumps by weight)."""
    groups = defaultdict(list)
    sizes = Counter()
    for row in cases:
        groups[row.pas, row.tag].append(row)
        sizes[row.pas] += 1
    base = Q()
    slopes = [Q() for _ in NAMES]
    jumps = [defaultdict(Q) for _ in NAMES]
    for group in groups.values():
        for i, row in enumerate(group):
            mass = Q(1, len(sizes) * sizes[row.pas])
            r, d, m = row.y - row.b, row.a - row.b, row.mark
            early, late = group[(i + 1) % len(group)].mark, group[i - 1].mark
            base += mass * abs(r)
            moves = (m * d, 0, -m * row.b, d, -row.b, early * d, late * d)
            for k, move in enumerate(moves):
                if not move:
                    continue
                # |r - w*move|. At a positive root the slope jumps by 2|move|.
                root = r / move
                magnitude = mass * abs(move)
                slopes[k] += -magnitude if root > 0 else magnitude
                if 0 < root < 1:
                    jumps[k][root] += 2 * magnitude
    return [(base, s, j) for s, j in zip(slopes, jumps)]


def loss(curve, w):
    base, slope, jumps = curve
    return base + w * slope + sum((w - x) * j for x, j in jumps.items() if x < w)


def wins(tests):
    """Intersect strict rival-minus-buzz > 0 on each linear piece of (0,1]."""
    knots = {Q(0), Q(1)}
    for buzz, rival in tests:
        knots.update(buzz[2], rival[2])
    pieces = []
    points = sorted(knots)
    for x, y in itertools.pairwise(points):
        left, right = x, y
        start_ok = x > 0
        end_ok = True
        for buzz, rival in tests:
            a = loss(rival, x) - loss(buzz, x)
            b = loss(rival, y) - loss(buzz, y)
            if a <= 0 and b <= 0:
                break
            if a <= 0:
                left = max(left, x + (y - x) * a / (a - b))
                start_ok = False
            if b <= 0:
                right = min(right, x + (y - x) * a / (a - b))
                end_ok = False
            if left >= right:
                break
        else:
            if pieces and pieces[-1][1] == left and start_ok:
                left = pieces.pop()[0]
            pieces.append((left, right, end_ok))
    return pieces


def ranges(pieces):
    return (
        " ".join(
            f"({float(lo):.9f},{float(hi):.9f}{']' if closed else ')'}" for lo, hi, closed in pieces
        )
        or "empty"
    )


def comparisons(cases):
    curves = loss_curves(cases)
    return [(curves[0], alternative) for alternative in curves[1:]]


def detail(group, rows, before):
    tests = comparisons(rows)
    buzz, repeat = tests[0]
    extra = loss(buzz, Q(1, 2)) - repeat[0]
    count = len({c.pas for c in rows})
    marked = [c for c in rows if c.mark]
    assert (
        count,
        len(rows),
        len(marked),
        round(float(extra), 6),
        round(float(buzz[1]), 6),
    ) == EXPECTED[group]
    print(group, "half extra, initial slope", f"{float(extra):+.6f} {float(buzz[1]):+.6f}")
    w = Q(1, 10)
    print(
        "MAE at 0.1 (m)",
        *[
            f"{name}={float(loss(curve, w)):.6f}"
            for name, curve in zip(NAMES, [buzz] + [v for _, v in tests])
        ],
    )
    for pas in sorted({c.pas for c in rows}):
        section = [c for c in rows if c.pas == pas]
        top, baseline = comparisons(section)[0]
        print(
            "pass",
            pas,
            "eligible, marked, extra vs repeat at 0.1 (m)",
            len(section),
            sum(c.mark for c in section),
            f"{float(loss(top, w) - baseline[0]):+.6f}",
        )
    for name, test in zip(NAMES[1:], tests):
        print("beats", name, ranges(wins([test])))
    print("beats all", ranges(wins(tests)))
    print("marked issues at 0.1 vs repeat (pass/recipient/nominal slot)")
    votes = defaultdict(list)
    for c in marked:
        gain = abs(c.y - c.b) - abs(c.y - c.b - w * (c.a - c.b))
        votes["win" if gain > 0 else "miss" if gain < 0 else "tie"].append(
            f"{c.pas}/{c.tag[5:]}/{c.slot}"
        )
    for key in ("win", "tie", "miss"):
        print(key, len(votes[key]), *votes[key])
    print(
        "pre-cue n, marked, missing",
        len(before),
        sum(c.mark for c in before),
        len(rows) - len(before),
    )
    if before:
        old, base = comparisons(before)[0]
        print("pre-cue extra vs repeat at 0.1 (m)", f"{float(loss(old, w) - base[0]):+.6f}")
    return tests


def main(data):
    nominal = {}
    for shift in (0, -20, 20):
        print("clock shift (s)", shift)
        panels, tests = {}, {}
        supported = True
        for group in PAIRS:
            rows, before, excluded = panel(data, group, shift)
            panels[group] = rows
            marks = {c[:3]: c.mark for c in rows}
            print(
                group,
                "slots, eligible, marked",
                len(rows) + excluded.total(),
                len(rows),
                sum(marks.values()),
                "excluded",
                dict(excluded),
            )
            if shift:
                prev = nominal[group]
                common = marks.keys() & prev.keys()
                changed = sorted(k for k in common if marks[k] != prev[k])
                print(
                    "lost",
                    sorted(prev.keys() - marks.keys()),
                    "added",
                    sorted(marks.keys() - prev.keys()),
                    "flipped",
                    changed,
                )
                supported &= len({c.pas for c in rows}) == EXPECTED[group][0] and any(
                    marks.values()
                )
                tests[group] = comparisons(rows)
            else:
                nominal[group] = marks
                tests[group] = detail(group, rows, before)
        both = list(itertools.chain.from_iterable(tests.values()))
        print("both encounters", ranges(wins(both)) if supported else "inconclusive")
        if shift:
            continue
        for name, (x, y) in zip(NAMES[1:], zip(*tests.values())):
            print("both vs", name, ranges(wins([x, y])))
        for group, rows in panels.items():
            other = next(v for k, v in tests.items() if k != group)
            print("omit", group, ranges(wins(other)))
            for pas in sorted({c.pas for c in rows}):
                kept = [c for c in rows if c.pas != pas]
                print(
                    "omit",
                    group,
                    pas,
                    ranges(wins(other + comparisons(kept)))
                    if any(c.mark for c in kept)
                    else "inconclusive",
                )


if __name__ == "__main__":
    main(parent["load"](Path(sys.argv[1])))
