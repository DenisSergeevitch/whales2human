#!/usr/bin/env python3
"""K for each lag, and K weighted by the lags of the tags. Proposed by @solucas1 and fixed before the score, without a vote. See plan.md.

  python3 -I lags.py OUT        reads plants.csv of the planned run
"""
import csv, math, pathlib, sys
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import loss

EDGES = (.05, .15, .3, .5, .75, 1.)
TAGS = (2.9, 2.1, 1.8, 1.4, .8)           # pairs of wearer and another whale in S19A for each second of lag, over that at 3 to 10 s: the table of @solucas1 on #5599


def bins(rows, a, b): return [r for r in rows if r["arm"] == "near" and a <= abs(float(r["lag"])) < b]


def weighted(rows):
    """Logarithm of the share kept near, each bin with the share of tag pairs that lie in it, over the share kept local."""
    w = np.array([t * (b - a) for t, a, b in zip(TAGS, EDGES, EDGES[1:])]); got = [[r["kept"] for r in bins(rows, a, b)] for a, b in zip(EDGES, EDGES[1:])]
    have = np.array([len(g) > 0 for g in got]); near = sum(x * np.mean(g) for x, g in zip(w, got) if g) / w[have].sum()
    return math.log(max(near, 1e-9) / np.mean([r["kept"] for r in rows if r["arm"] == "local"]))


if __name__ == "__main__":
    with open(pathlib.Path(sys.argv[1]) / "plants.csv", newline="") as f: p = [dict(r, kept=int(r["kept"])) for r in csv.DictReader(f)]
    for what in ("close", "wide", "groups"):
        some = [r for r in p if r["what"] == what]; local = [r for r in some if r["arm"] == "local"]; print(what)
        for a, b in zip(EDGES, EDGES[1:]):
            near = bins(some, a, b); k = loss.ratio(near + local)
            print(f"  {a:.2f} to {b:.2f} s: {len(near)} plants, kept {np.mean([r['kept'] for r in near]):.3f}, K {k[0]:.3f} ({k[1]:.3f} to {k[2]:.3f})")
        k = loss.limits(weighted(some), [weighted([r for r in some if r["block"] != b]) for b in sorted({r["block"] for r in some})])
        print(f"  weighted by the lags of the tags: K {k[0]:.3f} ({k[1]:.3f} to {k[2]:.3f})")
