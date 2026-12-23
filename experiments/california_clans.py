"""Usage: python3 -s -E experiments/california_clans.py S02.csv

How coda-like is a run of clicks, and which published Pacific clan (S02) does a set of codas resemble? Both answers use one
density per clan and number of clicks: a Gaussian kernel over the logarithms of the gaps. california_codas.py imports the
first. Run alone, this prints how many codas of each clan the rule keeps, and how often sets of published codas from an
unseen area find their clan, and a set without its clan, or a mixture of clans, finds one. Needs numpy.
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

WIDTH = 0.12  # kernel, in log seconds: 12% of a gap
SPAN = (0.025, 0.45)  # s, the gaps the finder can join
COUNTS = range(4, 13)  # clicks per coda; clans are compared on FULL
FULL = range(5, 11)
FLOOR = 0.05  # share of a flat density mixed into each clan, so one odd coda cannot decide
LIKE = 3.0  # log likelihood ratio, published rhythms over evenly spread gaps, that a coda must reach
MARGIN = 0.25  # mean log likelihood per coda by which the first clan must lead the second
SETS, SEED = 400, 20261222


def published(path):
    """[(clan, area, group, log gaps)] of S02 codas that the finder could hold whole."""
    out = []
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            n = int(r["nclicks"])
            if n in COUNTS and r["clan_name"] != "#N/A":
                g = np.array([float(r[f"ICI{i}"]) for i in range(1, n)])
                if (g > SPAN[0]).all() and (g < SPAN[1]).all():
                    out.append((r["clan_name"], r["loc"], (r["loc"], r["date"][:4], r["grpvar"]), np.log(g)))
    return out


def flat(n):
    return -(n - 1) * np.log(np.log(SPAN[1] / SPAN[0]))


class Clans:
    def __init__(self, codas, most=1500):
        self.known = defaultdict(list)
        for clan, _, _, g in codas:
            self.known[clan, len(g) + 1].append(g)
        rng = np.random.default_rng(SEED)
        for k, v in self.known.items():
            self.known[k] = np.array(v)[rng.permutation(len(v))[:most]]
        self.names = sorted({c for c, _ in self.known})

    def density(self, gaps):
        """Codas by clans: log density of each coda's rhythm given its number of clicks."""
        out = np.empty((len(gaps), len(self.names)))
        by = defaultdict(list)
        for i, g in enumerate(gaps):
            by[len(g) + 1].append(i)
        for n, rows in by.items():
            x = np.array([gaps[i] for i in rows])
            for j, clan in enumerate(self.names):
                known = self.known.get((clan, n), np.empty((0, n - 1)))
                d = np.zeros(len(x))
                if len(known):
                    far = ((x[:, None] - known[None]) ** 2).sum(2) / (2 * WIDTH**2)
                    d = np.exp(-far).mean(1) / (WIDTH * np.sqrt(2 * np.pi)) ** (n - 1)
                out[rows, j] = np.log((1 - FLOOR) * d + FLOOR * np.exp(flat(n)))
        return out

    def like(self, gaps):
        """Log likelihood ratio of a published rhythm, all clans equal, over evenly spread gaps."""
        d = self.density(gaps)
        return np.logaddexp.reduce(d, 1) - np.log(d.shape[1]) - np.array([flat(len(g) + 1) for g in gaps])


def verdict(density, names):
    """The leading clan and its lead over the second, in log likelihood per coda."""
    m = density.mean(0)
    a, b = np.argsort(m)[::-1][:2]
    return names[a], float(m[a] - m[b])


def power(codas):
    rng = np.random.default_rng(SEED)
    codas = [c for c in codas if len(c[3]) + 1 in FULL]
    areas = sorted({c[1] for c in codas})
    groups = defaultdict(list)
    for area in areas:
        clans = Clans([c for c in codas if c[1] != area])
        rows = [c for c in codas if c[1] == area]
        gaps = [c[3] for c in rows]
        ok = clans.like(gaps) >= LIKE
        for c, d, good in zip(rows, clans.density(gaps), ok):
            if good:
                groups[c[0], c[2]].append(dict(zip(clans.names, d)))
    names = sorted({c for c, _ in groups})
    for clan in names:
        n = sum(c[0] == clan for c in codas)
        print(f"{clan}: {n} codas, {sum(len(v) for (c, _), v in groups.items() if c == clan) / n:.2f} pass the rhythm rule")
    table = {k: np.array([[d.get(n, -np.inf) for n in names] for d in v]) for k, v in groups.items()}
    print("codas right wrong none | clan absent: named | mixture of clans: named", "clans", names)
    for size in (5, 10, 20, 40, 80):
        usable = defaultdict(list)
        for (clan, _), v in table.items():
            if len(v) >= min(size, 20):
                usable[clan].append(v)
        score = np.zeros(5)
        each = defaultdict(list)
        for _ in range(SETS):
            clan = names[rng.integers(len(names))]
            if clan not in usable:
                continue
            v = usable[clan][rng.integers(len(usable[clan]))]
            d = v[rng.integers(0, len(v), size)]
            name, lead = verdict(d, names)
            score[0] += name == clan and lead > MARGIN
            score[1] += name != clan and lead > MARGIN
            each[clan].append(name == clan and lead > MARGIN)
            rest = [i for i, n in enumerate(names) if n != clan]
            score[2] += verdict(d[:, rest], [names[i] for i in rest])[1] > MARGIN
            share = rng.dirichlet(np.ones(len(names)))
            mix = []
            for k in rng.choice(len(names), size, p=share):
                w = usable[names[k]][rng.integers(len(usable[names[k]]))] if names[k] in usable else v
                mix.append(w[rng.integers(len(w))])
            score[3] += verdict(np.array(mix), names)[1] > MARGIN
            score[4] += 1
        r = score[:4] / score[4]
        shown = " ".join(f"{k} {np.mean(v):.2f}" for k, v in sorted(each.items()))
        print(f"{size:5d} {r[0]:.2f} {r[1]:.2f} {1 - r[0] - r[1]:.2f} | {r[2]:.2f} | {r[3]:.2f} | {shown}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("s02", type=Path)
    power(published(ap.parse_args().s02))


if __name__ == "__main__":
    main()
