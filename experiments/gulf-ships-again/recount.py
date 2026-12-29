"""Second program for plan.md, written without the functions of ships_gulf.py, turns_on.py and ship_drift.py that do the same.

    python3 recount.py score stretches.csv [OTHER.csv]     share of strangers as much alike as the whales, 180 and 360 s apart. OTHER is joined to the first
    python3 recount.py power stretches.csv                 made-up ships with the rates of stretches.csv: how often would the rule of plan.md hold?"""
import collections
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "newcomer-course"))
import elsewhere as E                                                                      # noqa: E402

LAGS, CUT = (180, 360), 3.0
NEW = {180: (79, 47), 360: (33, 33)}                                                       # pairs and passages of the new ships, counted before the score


class Whales:
    """new whales of the Gulf and those heard before them, as arrays"""

    def __init__(self):
        R = E.load([E.HERE.parent / f"{x}.csv.gz" for x in E.INSIDE])
        C = E.cases(R)
        u = E.encounters(C, R)
        most = max(len(c[3]) for c in C)
        pad = lambda k, fill: np.array([[h[k] for h in c[3]] + [fill] * (most - len(c[3])) for c in C], float)
        self.cos, self.rate, self.err = pad(0, 0.0), pad(1, 0.0), pad(2, 1.0)
        self.n = np.array([len(c[3]) for c in C])
        self.new = np.array([c[2] for c in C])
        self.rec = np.unique([f"{c[0]} {c[1]}" for c in C], return_inverse=True)[1]
        site = np.array([c[0] for c in C])
        self.other = []
        for i in range(len(C)):
            o = np.flatnonzero((u != u[i]) & (site == site[i]))
            self.other.append(o if len(o) else np.flatnonzero(u != u[i]))
        self.real = self.like(np.arange(len(C))[None], np.zeros((1, len(C))), np.zeros((1, len(C))))[0]

    def like(self, j, before, after):
        """j: whose hunters each new whale gets. before, after: turns in degrees a minute. All of shape (tries, new whales)"""
        z = lambda x, e: np.clip(x / e, -CUT, CUT)
        a = z(self.new[:, 0] + after / 60, self.new[:, 1])
        h = self.cos[j] * z(self.rate[j] + before[..., None] / 60, self.err[j])
        w = self.n[j] ** -0.5
        return (a * h.sum(-1) * w).sum(1) / (abs(a) * abs(h).sum(-1) * w).sum(1)

    def share(self, V, n, rng):
        j = np.stack([o[rng.integers(len(o), size=n)] for o in self.other], 1)
        k = rng.integers(len(V), size=(n, self.rec.max() + 1))[:, self.rec]
        return (self.like(j, V[k, 0], V[k, 1]) >= self.real).mean()

    def redrawn(self, V, who, n, tries, rng):
        by = [np.flatnonzero(who == p) for p in np.unique(who)]
        return np.percentile([self.share(V[np.concatenate([by[i] for i in rng.integers(len(by), size=len(by))])], tries, rng) for _ in range(n)], 95)


def pairs(rows, lag):
    at = {(r["recorder"], r["recording"], r["ship"], int(float(r["from_s"]))): float(r["left_over"]) for r in rows if float(r["by_wrong_place"]) < 0.2}
    both = [(k, v, at[(*k[:3], k[3] + lag)]) for k, v in at.items() if (*k[:3], k[3] + lag) in at]
    return np.array([p[1:] for p in both]), np.unique(["|".join(p[0][:3]) for p in both], return_inverse=True)[1]


def world(job):
    """one made-up set of ships: do both lags hold? rates are drawn from real ships and tied by a normal copula"""
    rho, seed, rates = job
    rng, ok = np.random.default_rng(seed), []
    rates = np.sort(rates)
    for lag in LAGS:
        n, m = NEW[lag]
        who = np.sort(np.concatenate([np.arange(m), rng.integers(m, size=n - m)]))
        x = rng.normal(size=(n, 2))
        x[:, 1] = rho * x[:, 0] + np.sqrt(1 - rho ** 2) * x[:, 1]
        rank = x.argsort(0).argsort(0) / (n - 1)
        V = np.quantile(rates[rng.integers(len(rates), size=len(rates))], rank)
        ok.append((WHALES.share(V, 2000, rng) < 0.05, WHALES.redrawn(V, who, 100, 300, rng) < 0.10))
    return [a and b for a, b in ok] + [a for a, _ in ok]


WHALES = Whales()

if __name__ == "__main__":
    rows = [r for p in sys.argv[2:] for r in csv.DictReader(open(p))]
    if sys.argv[1] == "power":
        rates = np.array([float(r["left_over"]) for r in rows if float(r["by_wrong_place"]) < 0.2])
        print(f"{len(rates)} stretches, root mean square {np.sqrt((rates ** 2).mean()):.2f} degrees a minute. 200 made-up sets for each line")
        with Pool(6) as pool:
            for rho in (0, 0.15, 0.26, 0.5, 0.7):
                x = np.array(pool.map(world, [(rho, s, rates) for s in range(200)], chunksize=5))
                print(f"likeness of neighbouring stretches {rho:.2f}: the rule holds in {(x[:, 0] & x[:, 1]).mean():4.0%} (180 s alone {x[:, 0].mean():4.0%}, 360 s alone {x[:, 1].mean():4.0%}), share below 5% at 360 s in {x[:, 3].mean():4.0%}", flush=True)
        sys.exit()
    print(f"{len(WHALES.n)} new whales, likeness {WHALES.real:+.3f}")
    for lag in LAGS:
        V, who = pairs(rows, lag)
        rng = np.random.default_rng(100 + lag)
        print(f"{lag} s: {len(V)} pairs in {who.max() + 1} passages, as high as the whales in {WHALES.share(V, 20000, rng):.1%}, passages drawn again 95% below {WHALES.redrawn(V, who, 400, 1000, rng):.1%}", flush=True)
