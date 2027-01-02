"""Rebuild periods.py from the source rows with separate code.

Usage: python -I check_periods.py DATA
Pairs come from the independent selection in ../duet/check.py. The expected
share is counted pair by pair and the swap control by its exact distribution.
"""

import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = runpy.run_path(str(HERE.parent / "duet" / "check.py"))
mine = runpy.run_path(str(HERE / "periods.py"))


def pairs(marks, part, space):
    for q in base["independently"](marks, part, 0, space):
        if q.lag <= 500000 or None in q.returns:
            continue
        rec, i, j = q.key
        clip = marks[part, rec]
        at = {m.line: m for m in clip}
        a, b, x, y = (at[n] for n in (i, j, *q.returns))
        pools = []
        for m, low in [(a, q.lag + 600000), (b, 600000)]:
            times = sorted({z.start for z in clip if z.role == m.role})
            after = {t: min((u for u in times if u > t), default=None) for t in times}
            pools.append(
                [
                    u - t
                    for t, u in after.items()
                    if u is not None and t != m.start and low < u - t <= low + 8000000
                ]
            )
        yield rec[:6], q.lag, x.start - a.start, y.start - b.start, pools


def average(values):
    """Exact mean over dates of the means within each date."""
    days = defaultdict(list)
    for day, x in values:
        days[day].append(F(x))
    return sum(sum(v) / len(v) for v in days.values()) / len(days)


def exact_tail(values):
    """Exact one-sided chance that random signs reach the observed mean."""
    size = Counter(d for d, _ in values)
    w = [F(x) / (len(size) * size[d]) for d, x in values if x]
    real = sum(w)
    law = {F(0): 1}
    for x in w:
        new = Counter()
        for total, n in law.items():
            new[total + x] += n
            new[total - x] += n
        law = new
    return real, F(sum(n for t, n in law.items() if t >= real), 2 ** len(w))


def around(marks, part):
    """Waits after and before each stagger, from neighbouring source rows."""
    for (panel, rec), clip in marks.items():
        if panel != part:
            continue
        clip = sorted(clip, key=lambda m: (m.start, m.line))
        often = Counter(m.start for m in clip)
        for a, b in pairwise(clip):
            d = b.start - a.start
            if a.role == b.role or not 500000 < d <= 1500000:
                continue
            if often[a.start] > 1 or often[b.start] > 1:
                continue
            if not all(m.gaps and 20000 <= m.gaps[0] <= 600000 for m in (a, b)):
                continue
            w = {}
            for name, m in (("a", a), ("b", b)):
                times = [z.start for z in clip if z.role == m.role]
                w[name, 1] = min((t - m.start for t in times if t > m.start), default=0)
                w[name, 0] = min((m.start - t for t in times if t < m.start), default=0)
            # Windows open 0.6 s outside the stagger and last eight seconds.
            low = {("a", 1): d, ("b", 1): 0, ("a", 0): 0, ("b", 0): d}
            if all(600000 < w[k] - low[k] <= 8600000 for k in w):
                yield rec[:6], d, (w["a", 1], w["b", 1]), (w["b", 0], w["a", 0])


def level(d, w):
    return w[1] > d + 600000 and w[0] <= 8600000


def closer(d, a, b):
    return abs(d + b - a) < d


def run(root):
    marks = base["raw"](root)
    panels = mine["s"]["api"]["data"](root)
    for part, clips in panels.items():
        if not clips:
            continue
        both = [
            r for r in around(marks, part) if level(r[1], r[2]) and level(r[1], r[3])
        ]
        diff = [
            (
                day,
                sum(
                    k * (closer(d, *w) - closer(d, *w[::-1]))
                    for k, w in ((1, u), (-1, v))
                ),
            )
            for day, d, u, v in both
        ]
        real, tail = exact_tail(diff)
        print(
            f"{part} backwards, centres {len(both)}: {100 * float(real):+.1f},",
            f"exact p {float(tail):.4f}",
        )
        for space in (False, True):
            rows = list(pairs(marks, part, space))
            other = mine["cases"](clips, space)
            key = [
                (d, lag, a, b, sorted(p), sorted(q)) for d, lag, a, b, (p, q) in rows
            ]
            twin = [
                (c.day, c.d, c.pa, c.pb, list(c.mine), list(c.theirs)) for c in other
            ]
            base["ensure"](sorted(key) == sorted(twin), part)
            wide = [r for r in rows if min(map(len, r[4])) >= 3]
            seen = average([(r[0], closer(*r[1:4])) for r in wide])
            usual = average(
                [
                    (
                        day,
                        F(sum(closer(d, a, b) for a in p for b in q), len(p) * len(q)),
                    )
                    for day, d, _, _, (p, q) in wide
                ]
            )
            fair = [r for r in rows if r[3] > r[1] + 600000 and r[2] <= 8600000]
            turn = [
                (day, closer(d, a, b) - closer(d, b, a)) for day, d, a, b, _ in fair
            ]
            real, tail = exact_tail(turn)
            print(
                part + (" disjoint" if space else ""),
                f"{len(rows)} pairs, usable {len(wide)}:",
                f"{100 * float(seen):.1f}% against {100 * float(usual):.1f}%,",
                f"fair {len(fair)}: {100 * float(real):+.1f}, exact p {float(tail):.4f}",
            )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
