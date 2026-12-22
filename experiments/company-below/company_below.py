"""Does a hunting whale stay down longer once a companion starts to click below?

company_below.py clall.txt --plan   counts and power on dealt-out dives, never the true order
company_below.py clall.txt          the planned score and checks
Clicks, dives, clocks and doubtful clicks: experiments/companion-stop/companion_stop.py (T-1229). Rules: plan.md
"""
import sys
from itertools import permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as cs  # noqa: E402

GROUPS = {**cs.DEPTH, **cs.SHARED_CLICKS, "sw03_253": [{"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91}]}
YOUNG, LEFT = 300, 10          # the listener is this long into its hunt, and has this much left
DRAWS = 9999


class Date:
    """Complete hunts of every whale, and the ages of a listener at which a companion began to click."""

    def __init__(self, date, groups, clicks, clean=True):
        whale = {t: cs.Whale(*clicks[t]) for g in groups for t in g}
        self.start, self.length, self.case, bad = {}, {}, [], {}
        for t, w in whale.items():
            hit = np.zeros(len(w.start), bool)
            for g in groups:
                for o in g:
                    if t in g and o != t and date not in cs.NOMINAL:
                        twice = cs.shared(w.t + g[t], whale[o].t + g[o]) - g[t]
                        hit |= cs.beside(w.start, twice) | cs.beside(w.end, twice)
            bad[t] = hit & clean
            quiet = cs.QUIET[date] - groups[0][t] if date in cs.QUIET else 0
            keep = w.whole & ~bad[t] & (w.start >= quiet)
            self.start[t], self.length[t] = w.start[keep], (w.end - w.start)[keep]
        for n, g in enumerate(groups):
            for a, b in permutations(g, 2):
                w, quiet = whale[b], cs.QUIET[date] - g[b] if date in cs.QUIET else 0
                low, high = cs.SPAN.get((date, n, b), (0, np.inf))
                began = w.start[w.hunt & w.seen_start & ~bad[b] & (w.start >= max(low, quiet)) & (w.start <= high)]
                low, high = cs.SPAN.get((date, n, a), (0, np.inf))
                for x in began + g[b] - g[a]:
                    d = np.searchsorted(self.start[a], x, "right") - 1
                    if d >= 0 and low <= x <= high and x - self.start[a][d] >= YOUNG:
                        self.case.append((a, d, x - self.start[a][d], b))

    def extra(self, lengths, move=0):
        """Minutes that hunts still going at a companion's start last beyond the whale's hunts that lasted as long: sum, cases"""
        total, n = 0., 0
        for t, d, age, _ in self.case:
            age, x = age + move, lengths[t]
            alive = x > age + LEFT
            if age >= YOUNG and alive[d] and alive.sum() > 1:
                total, n = total + (x[d] - x[alive].mean()) * alive.sum() / (alive.sum() - 1) / 60, n + 1
        return np.array([total, n])

    def dealt(self, rng, turn=False):
        return {t: np.roll(x, rng.integers(len(x))) if turn and len(x) else rng.permutation(x) for t, x in self.length.items()}


def mean(days, lengths, move=0):
    s, n = sum(d.extra(x, move) for d, x in zip(days, lengths))
    return s / n if n else 0.


def test(days, rng, n=DRAWS, turn=False, move=0, lengths=None):
    """Mean extra minutes, chance values with each whale's own hunts dealt out again over its own starts, one-sided p"""
    real = mean(days, lengths or [d.length for d in days], move)
    null = np.array([mean(days, [d.dealt(rng, turn) for d in days], move) for _ in range(n)])
    return real, null, (1 + (null >= real - 1e-9).sum()) / (n + 1)


def power(days, rng, add, worlds=300):
    """A listener's hunt is prolonged by this many minutes, in worlds whose order of hunts is random"""
    null, hit = np.array([mean(days, [d.dealt(rng) for d in days]) for _ in range(1999)]), 0
    for _ in range(worlds):
        L = [d.dealt(rng) for d in days]
        for day, x in zip(days, L):
            base = {t: v.copy() for t, v in x.items()}
            for t, d in {(t, d) for t, d, age, _ in day.case if base[t][d] > age + LEFT}:
                x[t][d] += 60 * add
        hit += (1 + (null >= mean(days, L) - 1e-9).sum()) / 2000 <= .05
    return hit / worlds


def tell(name, days, rng, n=DRAWS, **how):
    real, null, p = test(days, rng, n, **how)
    k = sum(d.extra(d.length, how.get("move", 0))[1] for d in days)
    print(f"  {name:34s} {k:3.0f} cases  {real:+6.2f} min  chance {np.percentile(null, 5):+.2f} to {np.percentile(null, 95):+.2f}  p {p:.4f}")
    return p


def main():
    clicks, rng = cs.read(sys.argv[1]), np.random.default_rng(3)
    days = {d: Date(d, g, clicks) for d, g in GROUPS.items()}
    nominal = {d: Date(d, g, clicks) for d, g in cs.NOMINAL.items()}
    if "--plan" in sys.argv:
        for d, x in (days | nominal).items():
            print(f"  {d}: complete hunts", " ".join(f"{t[-1]}{len(v)}" for t, v in x.length.items()), "| companion starts, at least 5 min after the listener's own:", len(x.case))
        for name, use in (("measured clocks", days), ("with the two Azores dates", days | nominal)):
            use = list(use.values())
            n = np.mean([sum(d.extra(d.dealt(rng))[1] for d in use) for _ in range(200)])
            print(f"{name}: about {n:.0f} cases still hunting. Found if a hunt is prolonged by", ", ".join(f"{m} min {power(use, rng, m):.0%}" for m in (0, 2, 4, 6, 8)))
        return
    both = list((days | nominal).values())
    p = tell("planned score", both, rng)
    print("  ->", "longer" if p <= .05 else "not shown")
    print("planned checks")
    tell("measured clocks", list(days.values()), rng)
    tell("own hunts rotated, not dealt", both, rng, turn=True)
    for m in (-10, -5, 5):
        tell(f"companion's start moved {m:+d} min", both, rng, 1999, move=60 * m)
    dirty = [Date(d, g, clicks, clean=False) for d, g in (GROUPS | cs.NOMINAL).items()]
    tell("doubtful starts kept", dirty, rng, 1999)
    for d, x in (days | nominal).items():
        tell(d, [x], rng, 1999)
    for d in days | nominal:
        tell("without " + d, [x for k, x in (days | nominal).items() if k != d], rng, 1999)


if __name__ == "__main__":
    main()
