"""Surface version. Outcomes on the development tags (2016, 2017, 2019); on the six test males only counts, no outcome.

python3 -I explore_surface.py --data DIR --out explore_surface.txt"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from explore import load
from blind import tables as test_tables
import surface as S

R = S.R


def run(tables, use=("since", "dur", "clicking"), draws=20000):
    X = {}
    for w, T in tables.items():
        M = S.moments(T)
        X[w] = M, S.expected(M, use), R.marked(T, M)
    return R.score(X, draws)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    dev, out = load(a.data), []
    out.append("DEVELOPMENT, score = expected minus seen minutes left at the surface, summed over cases; chance from 20,000 rolls\n" + R.HEAD)
    R.line("full match: since surfacing, dive before, clicking", run(dev), out)
    R.line("also depth of the dive before", run(dev, ("since", "dur", "clicking", "depth")), out)
    R.line("also time since the last buzz", run(dev, ("since", "dur", "clicking", "ago")), out)
    R.line("since surfacing only", run(dev, ("since",)), out)
    R.line("2016-2017 only", run({w: t for w, t in dev.items() if w[2:4] in ("16", "17")}), out)
    R.line("2019 only", run({w: t for w, t in dev.items() if w[2:4] == "19"}), out)
    s = run(dev)
    out.append("whale, cases, minutes seen, expected: " + ", ".join(f"{w} {n} {x:.0f} {e:.1f}" for w, (n, x, e) in s["each"].items()))
    allm = np.concatenate([S.moments(t) for t in dev.values()])
    out.append(f"development surface minutes: {len(allm)}, mean minutes left {allm[:, 7].mean():.1f}")
    T, _ = test_tables(a.data)
    out.append("\nTEST, counts only: whale, surface minutes with sound, marked minutes, surfacings with a mark, cases")
    tot = np.zeros(4, int)
    for w, t in T.items():
        M = S.moments(t); on = R.marked(t, M); base = S.expected(M)
        j = np.flatnonzero(on); j = j[np.unique(M[j, 0], return_index=True)[1]]
        row = np.array([len(M), on.sum(), len(j), (~np.isnan(base[j])).sum()]); tot += row
        out.append(f"  {w}: {', '.join(map(str, row))}")
    out.append(f"  all: {', '.join(map(str, tot))}")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
