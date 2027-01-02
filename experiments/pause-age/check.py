"""Recount by searching backward from each opening, sharing only pinned decoding."""

import sys
from functools import lru_cache
from itertools import pairwise
from math import isfinite
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recheck-descent-pause-resumption"))
from inputs import D, recordings


def check(r, offset):
    def index(t):
        return int(t * r.rate) + offset

    def depth(t):
        return float(r.pressure[index(t)])

    @lru_cache(maxsize=24000)
    def rate(a, b):
        i, j = index(a), index(b)
        if i < 0 or j >= len(r.good) or not all(r.good[i : j + 1]):
            return float("nan")
        n = j - i + 1
        num = sum((2 * l - n + 1) * float(p) for l, p in enumerate(r.pressure[i : j + 1]))
        return num * 6 * float(r.rate) / (n * (n * n - 1))

    @lru_cache(maxsize=24000)
    def pause(k):
        if k < 3 or index(k) >= len(r.good) or depth(k) < 3:
            return None
        for age in range(1, 31):
            s = k - age
            a, b = rate(s - 2, s - 1), rate(s - 1, s)
            v = (a + b) / 2
            if a >= 0.2 and b >= 0.2 and all(rate(h - 1, h) <= v / 2 for h in range(s + 1, k + 1)):
                return age, v
        return None

    def clean(t, skip=None):
        return not any(
            t - (1 if other.wearer else D(".1")) <= m <= t + 1
            for other in r.codas
            if other.line != skip
            for m in other.marks
        )

    def history(t, v):
        if rate(t - 1, t) <= v / 2 and rate(t, t + 1) <= v / 2 and depth(t + 1) >= 3:
            return (depth(t + 1), v, rate(t, t + 1), sum(t - 10 <= c.start < t for c in r.codas))
        return None

    def outcome(t, v):
        if not isfinite(rate(t + 1, t + 6)):
            raise ValueError("unexpected coverage gap")
        return int(rate(t + 2, t + 6) >= 0.8 * v)

    seen = set()
    for c in sorted(r.codas, key=lambda x: (x.start, x.line)):
        clicks = [m for m in c.marks if m <= c.start + 1]
        if (
            not c.outside
            or len(clicks) < 3
            or any(y - x < D(".015") for x, y in pairwise(clicks[:3]))
            or not clean(c.start, c.line)
        ):
            continue
        for lead in (0, 7):
            t = c.start - lead
            k = int(t)
            if not pause(k) or (lead and not clean(t)):
                continue
            age, v = pause(k)
            current = history(t, v)
            if not current or (lead, k - age) in seen:
                continue
            seen.add((lead, k - age))
            choices = []
            for lag in range(1, 3601):
                u = t - lag
                old = pause(k - lag)
                if u + 6 >= k - age or not old or old[0] != age:
                    continue
                prev = history(u, old[1])
                if prev and clean(u):
                    delta = [
                        abs(x - y) / limit
                        for x, y, limit in zip(prev, current, (30, 0.30, 0.20, 2))
                    ]
                    if all(d <= 1 for d in delta[:3]):
                        choices.append((sum(delta), lag, old[1]))
            best = sorted(choices)[:5]
            print(
                offset,
                lead,
                r.tag,
                c.line,
                age,
                outcome(t, v),
                [(lag, outcome(t - lag, ref)) for _, lag, ref in best],
            )
            if not lead and not offset:
                for lag, ref in [(0, v)] + [(lag, ref) for _, lag, ref in best]:
                    u = t - lag
                    print(
                        "  reference / before / at issue / later",
                        *(
                            round(z, 4)
                            for z in [ref, rate(u - 1, u), rate(u, u + 1), rate(u + 2, u + 6)]
                        ),
                    )


if __name__ == "__main__":
    for rec in recordings(*map(Path, sys.argv[1:])):
        for shift in (0, -1, 1):
            check(rec, shift)
