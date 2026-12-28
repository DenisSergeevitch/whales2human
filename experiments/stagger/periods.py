"""Would two voices that keep their own usual rhythm come closer as often?

Usage: python -I periods.py DATA
review   recounts the bound proposed by @abarsegov on #3430
support  prints coverage and power only, never the expected share
score    runs the comparison frozen in periods.md
swap     runs the second control added there after the first score
backwards runs the third control, the same staggers in reversed time
"""

import random
import runpy
import sys
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
s = runpy.run_path(str(HERE / "stagger.py"))
MS = 1000
LOW, HIGH = 500 * MS, 1500 * MS
WAIT, LAST = 600 * MS, 8600 * MS
NEED = 3
DRAWS = 9999


@dataclass(frozen=True)
class Case:
    key: tuple
    roles: tuple
    d: int
    pa: int
    pb: int
    mine: tuple
    theirs: tuple

    @property
    def day(self):
        return self.key[0][:6]

    @property
    def narrow(self):
        return 0 < self.pa - self.pb < 2 * self.d

    def share(self):
        """Chance of narrowing if both waits are drawn from the usual ones."""
        hits = 0
        for a in self.mine:
            # B's wait must lie strictly between a - 2d and a.
            hits += bisect_right(self.theirs, a - 1)
            hits -= bisect_right(self.theirs, a - 2 * self.d)
        return hits / (len(self.mine) * len(self.theirs))


def cases(clips, space=False):
    """Every complete pair of stagger.py with the other waits of both voices."""
    seqs = {
        clip[0].rec: sorted(clip, key=lambda v: (v.t, v.i)) for clip in clips if clip
    }
    out = []
    for r in s["complete"](s["collect"](clips, space=space)):
        rec, ia, ib = r.key
        starts = {v.i: v.t for v in seqs[rec]}
        ta, tb = starts[ia], starts[ib]
        waits = []
        for who, first, floor, top in [
            (r.roles[0], ta, r.d + WAIT, r.d + LAST),
            (r.roles[1], tb, WAIT, LAST),
        ]:
            times = sorted({v.t for v in seqs[rec] if v.who == who})
            waits.append(
                tuple(
                    sorted(
                        y - x
                        for x, y in pairwise(times)
                        if x != first and floor < y - x <= top
                    )
                )
            )
        ra, rb = (starts[i] for i in r.target)
        case = Case(r.key, r.roles, r.d, ra - ta, rb - tb, *waits)
        if case.narrow != (abs(r.f) < r.d):
            raise ValueError("narrowing identity")
        out.append(case)
    return out


def usable(v):
    return [c for c in v if min(len(c.mine), len(c.theirs)) >= NEED]


def dated(v, values):
    days = defaultdict(list)
    for c, x in zip(v, values, strict=True):
        days[c.day].append(x)
    return {d: mean(x) for d, x in sorted(days.items())}


def draws(v, shares, rng, n):
    size = defaultdict(int)
    for c in v:
        size[c.day] += 1
    w = [1 / (len(size) * size[c.day]) for c in v]
    return [
        sum(a for a, p in zip(w, shares, strict=True) if rng.random() < p)
        for _ in range(n)
    ]


def review(name, v):
    """Slide one stream over (0.5, 1.5] s and keep both waits."""
    always = sum(0 < c.pa - c.pb <= 2 * LOW for c in v)
    never = sum(not 0 < c.pa - c.pb < 2 * HIGH for c in v)
    grid = range(LOW + MS, HIGH + 1, MS)

    def saving(d, x):
        g = abs(d - x)
        return (abs(g - d) - abs(g - d / 2)) / MS

    seen = dated(v, [saving(c.d, c.pa - c.pb) for c in v])
    slid = dated(v, [mean(saving(d, c.pa - c.pb) for d in grid) for c in v])
    print(
        name,
        f"pairs {len(v)} narrow {sum(c.narrow for c in v)}",
        f"always {always} never {never} either {len(v) - always - never}",
        f"half saves {mean(seen.values()):.2f} ms, slid {mean(slid.values()):.2f} ms",
    )


def support(name, v):
    u = usable(v)
    rng = random.Random(3430)
    shares = [c.share() for c in u]
    base = sorted(draws(u, shares, rng, DRAWS))
    cut = base[int(0.95 * DRAWS)]
    power = []
    for lift in (0.1, 0.15, 0.2, 0.25):
        up = draws(u, [min(1, p + lift) for p in shares], rng, 2000)
        power.append(f"+{100 * lift:.0f}: {mean(x > cut for x in up):.2f}")
    days = {c.day for c in u}
    print(name, f"usable {len(u)} of {len(v)} on {len(days)} dates; power", *power)


def score(name, v):
    u = usable(v)
    shares = [c.share() for c in u]
    seen, usual = dated(u, [c.narrow for c in u]), dated(u, shares)
    gain = {d: seen[d] - usual[d] for d in seen}
    total = mean(gain.values())
    real = mean(seen.values())
    sims = draws(u, shares, random.Random(3430), DRAWS)
    p = (1 + sum(x >= real - 1e-12 for x in sims)) / (1 + DRAWS)
    rng = random.Random(1604)
    boot = sorted(
        mean(rng.choices(list(gain.values()), k=len(gain))) for _ in range(DRAWS)
    )
    lo, hi = boot[int(0.025 * DRAWS)], boot[int(0.975 * DRAWS)]
    print(
        name,
        f"narrow {sum(c.narrow for c in u)} of {len(u)}, usual rhythm {sum(shares):.2f}",
        f"| by date {100 * real:.1f}% against {100 * mean(usual.values()):.1f}%",
        f"excess {100 * total:+.1f} ({100 * lo:+.1f} to {100 * hi:+.1f}) p {p:.4f}",
    )
    if len(gain) > 1:
        rest = {d: (sum(gain.values()) - g) / (len(gain) - 1) for d, g in gain.items()}
        d = min(rest, key=rest.get)
        print(f"  smallest without one date {100 * rest[d]:+.1f} ({d})")
    for d, g in gain.items():
        n = sum(c.day == d for c in u)
        print(f"  {d} {n} {100 * seen[d]:.1f} {100 * usual[d]:.1f} {100 * g:+.1f}")
    for label, key, pool in [("A", "pa", "mine"), ("B", "pb", "theirs")]:
        # Where the real wait falls among the usual ones: 0.5 means typical.
        ranks = []
        for c in u:
            x, w = getattr(c, key), getattr(c, pool)
            below = sum(q < x for q in w)
            ranks.append((below + 0.5 * sum(q == x for q in w)) / len(w))
        print(f"  rank of {label}'s wait {mean(dated(u, ranks).values()):.3f}")


def swap(name, v):
    """Exchange the two waits: same pace and difference, other sign."""
    fair = [c for c in v if c.pb > c.d + WAIT and c.pa <= LAST]
    if not fair:
        print(name, "no fair case")
        return
    turn = [int(c.narrow) - int(0 < c.pb - c.pa < 2 * c.d) for c in fair]
    daily = dated(fair, turn)
    real = mean(daily.values())
    n = {d: sum(c.day == d for c in fair) for d in daily}
    w = [x / (len(daily) * n[c.day]) for c, x in zip(fair, turn, strict=True)]
    rng = random.Random(3430)
    sims = [sum(x if rng.random() < 0.5 else -x for x in w) for _ in range(DRAWS)]
    p = (1 + sum(x >= real - 1e-12 for x in sims)) / (1 + DRAWS)
    left = [c for c in v if c not in fair]
    print(
        name,
        f"fair {len(fair)} of {len(v)}, left out {len(left)} ({sum(c.narrow for c in left)} narrow)",
        f"| narrower {turn.count(1)} against {turn.count(-1)} after the swap, neither {turn.count(0)}",
        f"| by date {100 * real:+.1f} p {p:.4f}",
    )
    if len(daily) > 1:
        rest = {
            d: (sum(daily.values()) - g) / (len(daily) - 1) for d, g in daily.items()
        }
        d = min(rest, key=rest.get)
        print(f"  smallest without one date {100 * rest[d]:+.1f} ({d})")
    print("  " + ", ".join(f"{d} {n[d]} {100 * g:+.0f}" for d, g in daily.items()))


def centres(clips):
    """Waits after and before each stagger of the mirror test."""
    seqs = {clip[0].rec: clip for clip in clips if clip}
    for rec, ia, ib in s["mirror"](clips):
        a, b = (next(v for v in seqs[rec] if v.i == i) for i in (ia, ib))
        waits = []
        for m in (a, b):
            times = [v.t for v in seqs[rec] if v.who == m.who]
            waits.append(
                (
                    min(t for t in times if t > m.t) - m.t,
                    m.t - max(t for t in times if t < m.t),
                )
            )
        (after_a, before_a), (after_b, before_b) = waits
        d = b.t - a.t
        # Backwards B comes first, so its earlier wait takes the place of A's.
        yield rec[:6], d, (after_a, after_b), (before_b, before_a)


def backwards(name, clips):
    rows = list(centres(clips))

    def fair(d, w):
        return w[1] > d + WAIT and w[0] <= LAST

    def turn(d, w):
        x = w[0] - w[1]
        return int(0 < x < 2 * d) - int(0 < -x < 2 * d)

    kept = [r for r in rows if fair(r[1], r[2]) and fair(r[1], r[3])]
    if not kept:
        print(name, "no centre")
        return
    size = defaultdict(int)
    for r in kept:
        size[r[0]] += 1
    w = [100 / (len(size) * size[r[0]]) for r in kept]
    after = [turn(r[1], r[2]) for r in kept]
    before = [turn(r[1], r[3]) for r in kept]
    diff = [k * (x - y) for k, x, y in zip(w, after, before, strict=True)]
    rng = random.Random(3430)
    sims = [sum(x if rng.random() < 0.5 else -x for x in diff) for _ in range(DRAWS)]
    p = (1 + sum(x >= sum(diff) - 1e-9 for x in sims)) / (1 + DRAWS)
    print(
        name,
        f"centres {len(kept)} of {len(rows)} on {len(size)} dates",
        f"| after {after.count(1)} against {after.count(-1)},",
        f"before {before.count(1)} against {before.count(-1)}",
        f"| by date after {sum(k * x for k, x in zip(w, after, strict=True)):+.1f}",
        f"before {sum(k * x for k, x in zip(w, before, strict=True)):+.1f}",
        f"difference {sum(diff):+.1f} p {p:.4f}",
    )


def run(root):
    for mode in ("review", "support", "score", "swap", "backwards"):
        print("---", mode)
        main(mode, root)


def main(mode, root):
    panels = s["api"]["data"](Path(root))
    for name, clips in panels.items():
        if not clips:
            continue
        if mode == "backwards":
            backwards(name, clips)
            continue
        for tag, space in [("", False), (" disjoint", True)]:
            v = cases(clips, space)
            if v:
                {"review": review, "support": support, "score": score, "swap": swap}[
                    mode
                ](name + tag, v)


if __name__ == "__main__":
    run(sys.argv[1])
