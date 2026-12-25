"""When a sperm whale leaves the surface while a tagged companion is already clicking, does it start to click sooner or later? See plan.md.

python3 -I start_clicking.py clall.txt DIVES.csv DEPLOYMENTS.csv [--score]        needs numpy
Without the last word: counts and power, with the companion's state dealt at random. The true split is never printed.
"""
import csv, hashlib, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# seconds to add to the time on each tag to get the clock of its day. By sounds on both tags (T-1229), * by photographs (T-2023, T-2858)
DAYS = [{"sw14_106a": 0, "sw14_106b": 12897}, {"sw14_114a": 0, "sw14_114b": 4288}, {"sw14_119a": 0, "sw14_119b": 1870}, {"sw15_061a": -4986, "sw15_061b": 0, "sw15_061c": 3834},
        {"sw15_078a": 0, "sw15_078b": 1224, "sw15_078c": 2467}, {"sw15_090a": 0, "sw15_090b": 1450, "sw15_090c": 4789}, {"sw15_091a": 0, "sw15_091b": 2011}, {"sw15_100a": 0, "sw15_100b": 2752}]
DEEP, LEAST, STEADY, BEFORE, BUSY = 200, 100, (10, 30), 60, 20        # m; clicks in a dive; clicks within s; s before leaving; clicks of the companion in them
CLIP = (60, 600)                                                     # s: nothing sooner or later than this counts as such
DRAWS, LIMIT = 9999, np.log(1.25)


def read(clicks, dives, deployments):
    with open(clicks, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA
    want, C, D = {t for g in DAYS for t in g}, defaultdict(list), defaultdict(list)
    with open(clicks) as f:
        next(f)
        for line in f:
            _, s, t, _ = line.split(); t = t[1:-1]
            if t in want:
                C[t].append(float(s))
    for r in csv.DictReader(open(dives)):
        D[r["tag"]].append((float(r["start_s"]), float(r["end_s"]), float(r["max_depth_m"])))
    return {t: np.unique(v) for t, v in C.items()}, D, {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(open(deployments))}


def foreign(k, other):
    """Clicks of k in a run of 3 gaps that the companion's list also has, within 3 ms and at most 15 s away: they may be the companion's."""
    g, h, bad = np.diff(k), np.diff(other), np.zeros(len(k), bool)
    for i in range(len(k) - 3):
        a, b = np.searchsorted(other, (k[i] - 15, k[i] + 15)); b = min(b, len(other) - 3)
        if b > a and (np.abs(np.stack([h[a + q:b + q] - g[i + q] for q in range(3)])) < .003).all(0).any():
            bad[i:i + 4] = True
    return bad


def steady(k):
    q = np.flatnonzero(k[STEADY[0]:] - k[:-STEADY[0]] <= STEADY[1]) if len(k) > STEADY[0] else []; return k[q[0]] if len(q) else np.nan


def cases(C, D, W, before=BEFORE):
    """One row for each deep dive that begins with a companion's tag on its whale: whale, day, seconds from leaving to steady clicking, by the list as it is and without clicks
    that both tags have, companion clicking (1), silent (0) or between (-1), begun together, rest before, time of day."""
    out = []
    for d, g in enumerate(DAYS):
        for t in g:
            last = None
            for a, b, z in D[t]:
                rest, last = (a - last if last is not None and z >= DEEP else np.nan), (b if z >= 50 else last)
                if z < DEEP:
                    continue
                k = C[t][(C[t] >= a) & (C[t] <= b)]; on = [u for u in g if u != t and W[u][0] <= a - before + g[t] - g[u] and a + g[t] - g[u] <= W[u][1]]
                if len(k) < LEAST or not on:
                    continue
                head = k[k <= a + 1200]; own = head
                for u in on:
                    o = C[u] + g[u] - g[t]; o = o[(o > a - 30) & (o < a + 1230)]
                    if len(o) > 4 and len(own) > 4:
                        own = own[~foreign(own, o)]
                y = [np.clip(steady(v) - a, *CLIP) for v in (head, own)]
                if not np.isfinite(y).all():
                    continue
                n = max(int(((C[u] + g[u] - g[t] >= a - before) & (C[u] + g[u] - g[t] < a)).sum()) for u in on)
                joint = any(abs(x + g[u] - g[t] - a) <= 120 and y >= DEEP for u in on for x, _, y in D[u])
                out.append((t, d, y, 1 if n >= BUSY else 0 if n == 0 else -1, joint, rest, a + g[t]))
    return out


class Test:
    def __init__(self, rows):
        rows = [r for r in rows if r[3] >= 0]; self.tag = np.array([r[0] for r in rows]); self.day = np.array([r[1] for r in rows]); self.y = np.log(np.array([r[2] for r in rows]).T); self.x = np.array([r[3] for r in rows], float)
        self.who = [np.flatnonzero(self.tag == t) for t in dict.fromkeys(self.tag)]

    def effect(self, y, x):
        """Mean difference of log seconds, companion clicking less silent, inside each whale (least squares with a level for each whale). x may have many rows."""
        x = np.atleast_2d(x).astype(float); num, den = 0, 0
        for k in self.who:
            u = x[:, k] - x[:, k].mean(1, keepdims=True); num = num + u @ (y[k] - y[k].mean()); den = den + (u ** 2).sum(1)
        return num / np.maximum(den, 1e-9)

    def deal(self, rng, n):
        """The companion's state dealt again among the dives of each whale."""
        X = np.tile(self.x, (n, 1))
        for k in self.who:
            X[:, k] = rng.permuted(X[:, k], axis=1)
        return X

    def run(self, y, x, rng, n=DRAWS):
        """effect, two-sided p, and the range of effects not excluded at 5%"""
        X = self.deal(rng, n) if x is self.x else Test.deal(self, rng, n); e = self.effect(y, x)[0]

        def p(b):
            r = y - b * x; s = abs(self.effect(r, x)[0]); return (1 + (abs(self.effect(r, X)) >= s - 1e-12).sum()) / (n + 1)
        grid = np.arange(-1, 1.0001, .02); keep = [b for b in grid if p(e + b) > .05]; return e, p(0), e + min(keep), e + max(keep)


def verdict(R):
    """R: effect, p and range by the list as it is, then without shared clicks. A yes or a no needs both."""
    if all(r[1] <= .05 for r in R) and R[0][0] * R[1][0] > 0:
        return "YES, sooner" if R[0][0] < 0 else "YES, later"
    return "NO" if all(-LIMIT < r[2] and r[3] < LIMIT for r in R) else "OPEN"


def power(j):
    rows, b, seed, n = j; T = Test(rows); rng = np.random.default_rng(seed); out, keep = [], T.x
    for _ in range(n):
        T.x = keep; T.x = T.deal(rng, 1)[0]; out.append(verdict([T.run(y + b * T.x, T.x, rng, 299) for y in T.y]))      # true delays, dealt states, planted effect
    return out


def tell(name, rows, rng, n=1999):
    T = Test(rows); R = [T.run(y, T.x, rng, n) for y in T.y]
    print(f"  {name:58s} {int(T.x.sum()):3d} and {int((1 - T.x).sum()):3d}  " + " | ".join(f"{100 * np.expm1(e):+4.0f}% ({100 * np.expm1(lo):+.0f} to {100 * np.expm1(hi):+.0f}) p {p:.3f}" for e, p, lo, hi in R), flush=True); return R


def main():
    C, D, W = read(*sys.argv[1:4]); rows = cases(C, D, W); T = Test(rows); rng = np.random.default_rng(20261225)
    both = [k for k in T.who if 0 < T.x[k].sum() < len(k)]; print(f"dives that begin with a companion's tag on its whale: {len(rows)}, companion clicking {int(T.x.sum())}, silent {int((1 - T.x).sum())}, between and left out {sum(r[3] < 0 for r in rows)}")
    print(f"whales {len(T.who)} on {len(set(T.day))} days, with both states {len(both)}: {sum(len(k) for k in both)} dives; steady clicking begins after " + " and ".join(f"{np.exp(np.median(y)):.0f} s in the middle, spread of the log inside a whale {np.sqrt(sum(((y[k] - y[k].mean()) ** 2).sum() for k in T.who) / (len(y) - len(T.who))):.2f}" for y in T.y) + " (without clicks on both tags)")
    print(f"silent and leaving within 2 min of the companion: {sum(r[4] and r[3] == 0 for r in rows)}")
    if "--score" not in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            for b in (0, -.1, -.2, -.3, -.4, .3):
                v = sum(ex.map(power, [(rows, b, 10 * k + int(100 * abs(b)), 50) for k in range(6)]), []); print(f"  planted {100 * np.expm1(b):+.0f}%: YES {np.mean([q[:3] == 'YES' for q in v]):.0%}, NO {np.mean([q == 'NO' for q in v]):.0%}, OPEN {np.mean([q == 'OPEN' for q in v]):.0%}", flush=True)
        return
    print("dives with the companion clicking and silent, change in the time to steady clicking (range) by the list as it is | without clicks that both tags have"); print("VERDICT", verdict(tell("PLANNED", rows, rng, DRAWS))); print("checks, no decision")
    tell("silent dives begun together with the companion left out", [r for r in rows if not (r[4] and r[3] == 0)], rng)
    tell("every dive begun together with the companion left out", [r for r in rows if not r[4]], rng)
    tell("companion clicking in the last 5 min in place of 1", cases(C, D, W, before=300), rng)
    tell("first dive of each tag left out", [r for r in rows if np.isfinite(r[5])], rng)
    tell("rest before the dive under 25 min", [r for r in rows if r[5] < 1500], rng)
    for d, g in enumerate(DAYS):
        tell("without " + min(g)[:8], [r for r in rows if r[1] != d], rng)


if __name__ == "__main__":
    main()
