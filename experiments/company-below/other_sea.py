"""The lead of T-1642 on whales of another sea: do fewer hunts end just after a companion's hunt begins than just before?

other_sea.py dives.csv --plan   counts and power on dealt-out dives, never the true order
other_sea.py dives.csv          the planned score and checks
dives.csv: 252 dives of #1540, from Irvine et al. 2019, CC0. Rules: plan-other-sea.md
"""
import csv
import hashlib
import sys
from datetime import datetime

import numpy as np

SHA256 = "96cf13738d9c4f12a9cca1f8a99567c7c50b9f6eb29dee6333d27f4cc51f4291"
DOWN, UP = 2.9, 5.0                        # min from the surface to the first click, and from the last click to the surface
YOUNG, WINDOW = 5.0, 10.0                  # min
TAGGED = datetime.fromisoformat("2007-03-27T18:50:00+00:00").timestamp()   # the last of the four tags
FROM, FOURTH = 6, 14                       # hours after it: start of the score, and how long 4405843 stayed near
DRAWS = 4999


def load(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw.replace(b"\r", b"")).hexdigest() == SHA256, "another table"
    out = {}
    for r in csv.DictReader(raw.decode().splitlines()):
        a, b = ((datetime.fromisoformat(r[k].replace("Z", "+00:00")).timestamp() - TAGGED) / 60 for k in ("start_utc", "end_utc"))
        out.setdefault(r["whale"], []).append((a, b))
    return {k: np.array(sorted(v)) for k, v in out.items()}


class Group:
    def __init__(self, dives, first=FROM, last=99, down=DOWN, up=UP, slide=None):
        self.length, self.case = {}, []
        hunts = {}
        for w, d in dives.items():
            stop = min(last, FOURTH) if w == "4405843" else last
            d = d[(d[:, 0] >= 60 * first) & (d[:, 0] < 60 * stop)]
            h = d + [down, -up]
            hunts[w] = h[h[:, 1] - h[:, 0] >= YOUNG]
            self.length[w] = hunts[w][:, 1] - hunts[w][:, 0]
        for a in hunts:
            for b in hunts:
                if a == b:
                    continue
                move = slide[b] - slide[a] if slide else 0
                for x in hunts[b][:, 0] + move:
                    if (a == "4405843" or b == "4405843") and not hunts["4405843"].size:
                        continue
                    i = np.searchsorted(hunts[a][:, 0], x, "right") - 1
                    if i >= 0:
                        self.case.append((a, i, x - hunts[a][i, 0]))
        self.w = np.array([c[0] for c in self.case])
        self.i = np.array([c[1] for c in self.case], int)
        self.age = np.array([c[2] for c in self.case], float)
        # expected ends need, for each whale, its own hunts only, so they do not change when hunts are dealt out:
        self.sorted = {w: np.sort(v) for w, v in self.length.items()}
        self.hazard = {w: np.r_[0, np.cumsum(1 / (len(v) - np.searchsorted(v, v, "left")))] for w, v in self.sorted.items()}

    def tally(self, lengths, low, high):
        """hunts that end between two moments around the companion's start, and the number expected from the whale's own hunts"""
        seen = expected = 0.
        for w, v in self.sorted.items():
            k = self.w == w
            age, x = self.age[k], lengths[w][self.i[k]]
            a, b = np.maximum(age + low, YOUNG), age + high
            ok = (b > a) & (x > a)
            a, b, x = a[ok], b[ok], x[ok]
            seen += (x <= b).sum()
            H = self.hazard[w]
            expected += (H[np.searchsorted(v, np.minimum(b, x), "right")] - H[np.searchsorted(v, a, "right")]).sum()
        return np.array([seen, expected])

    def gains(self, lengths, k=WINDOW):
        b, a = self.tally(lengths, -k, 0), self.tally(lengths, 0, k)
        return b, a, a[0] - a[1], (a[0] - a[1]) - (b[0] - b[1])

    def dealt(self, rng, turn=False):
        return {w: np.roll(v, rng.integers(len(v))) if turn else rng.permutation(v) for w, v in self.length.items()}


def test(g, rng, n=DRAWS, k=WINDOW, turn=False):
    b, a, after, step = g.gains(g.length, k)
    null = np.array([g.gains(g.dealt(rng, turn), k)[2:] for _ in range(n)])
    return b, a, [(1 + (null[:, j] <= v + 1e-9).sum()) / (n + 1) for j, v in enumerate((after, step))]


def tell(name, g, rng, n=999, **how):
    b, a, p = test(g, rng, n, **how)
    print(f"  {name:38s} before {b[0]:3.0f} against {b[1]:5.1f} | after {a[0]:3.0f} against {a[1]:5.1f} | p fewer after {p[0]:.4f}, after less before {p[1]:.4f}")
    return p


def power(g, rng, share, worlds=300):
    """a hunt due to end in the 10 min after a companion's start goes on past them with this chance"""
    null = np.array([g.gains(g.dealt(rng))[2:] for _ in range(1999)])
    hit = np.zeros(3)
    for _ in range(worlds):
        L = g.dealt(rng)
        for w, i, age in g.case:
            x = L[w][i]
            if age >= 0 and max(age, YOUNG) < x <= age + WINDOW and rng.random() < share:
                L[w][i] = age + WINDOW + rng.uniform(0, 5)
        q = Group.__new__(Group)
        q.__dict__.update(g.__dict__)
        q.length = L
        q.sorted = {w: np.sort(v) for w, v in L.items()}
        q.hazard = {w: np.r_[0, np.cumsum(1 / (len(v) - np.searchsorted(v, v, "left")))] for w, v in q.sorted.items()}
        real = q.gains(L)[2:]
        p = [(1 + (null[:, j] <= real[j] + 1e-9).sum()) / 2000 for j in (0, 1)]
        hit += [p[0] <= .05, p[1] <= .05, max(p) <= .05]
    return hit / worlds


def main():
    d, rng = load(sys.argv[1]), np.random.default_rng(21)
    if "--plan" in sys.argv:
        for first in (3, 6, 12):
            g = Group(d, first)
            e = np.mean([[g.tally(L, -WINDOW, 0)[1], g.tally(L, 0, WINDOW)[1]] for L in (g.dealt(rng) for _ in range(300))], 0)
            print(f"from hour {first}: hunts", {w: (len(v), round(float(np.median(v)), 1)) for w, v in g.length.items()}, f"expected ends before {e[0]:.1f}, after {e[1]:.1f}")
            if first == FROM:
                for q in (0, .15, .3, .45):
                    print(f"   a hunt due to end goes on in {q:.0%} of cases: fewer after found in {(h := power(g, rng, q))[0]:.0%}, step found in {h[1]:.0%}, both {h[2]:.0%}")
        return
    g = Group(d)
    p = tell("planned score", g, rng, DRAWS)
    print("  ->", "repeated" if max(p) <= .05 else "not repeated")
    print("planned checks")
    tell("own hunts rotated, not dealt", g, rng, turn=True)
    for k in (5, 7.5):
        tell(f"windows of {k} min", g, rng, k=k)
    for first in (3, 12, 24):
        tell(f"from hour {first}", Group(d, first), rng)
    for up in (3, 7):
        tell(f"{up} min from last click to the surface", Group(d, up=up), rng)
    tell("clock from leaving the surface", Group(d, down=0), rng)
    for w in d:
        tell("without " + w, Group({k: v for k, v in d.items() if k != w}), rng)
    slid = np.array([[(x := Group(d, slide={w: rng.uniform(-40, 40) for w in d}).gains(g.length))[2], x[3]] for _ in range(999)])
    real = g.gains(g.length)[2:]
    print(f"  whole records slid by up to 40 min: after {real[0]:+.1f}, by chance {slid[:, 0].mean():+.1f}, p {(1 + (slid[:, 0] <= real[0]).sum()) / 1000:.3f}; step {real[1]:+.1f}, by chance {slid[:, 1].mean():+.1f}, p {(1 + (slid[:, 1] <= real[1]).sum()) / 1000:.3f}")


if __name__ == "__main__":
    main()
