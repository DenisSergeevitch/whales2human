"""Chosen after the first map failed its check: which forecast of a whale from its own record holds on another date? No companion is involved.

own_forecasts.py S06 clall.txt retag.csv
"""
import json
import sys
from pathlib import Path

import numpy as np

import listener_map as m

# columns of rows(): 1, log age, age knots, last, mean, first, log depth, speed
SETS = {"planned: Gulf forecast, new level, depth and speed": None,
        "Gulf forecast, new level": lambda X, eta, q: np.c_[np.ones(len(X)), eta] * [1, 0],
        "Gulf forecast, new level and slope": lambda X, eta, q: np.c_[np.ones(len(X)), eta],
        "Dominica only: time in the state and earlier ones": lambda X, eta, q: X[:, :-2],
        "Dominica only: a constant rate": lambda X, eta, q: X[:, :1]}


def main():
    m.load(*sys.argv[1:])
    own = json.loads(Path(__file__).with_name("own.json").read_text())
    for q, kind in ((0, "leave"), (1, "turn")):
        L = m.G["L"][q]
        print(m.MOVES[q], "- bits per event against a constant rate, held-out dates (dates better), largest forecast sum of one rest or dive")
        res = {}
        for name, f in SETS.items():
            res[name] = {}
            worst = 0
            for t in L:
                o = [u for u in L if u[:8] != t[:8]]
                if f is None:
                    p = L[t]["p"]
                else:
                    D = {u: f(L[u]["x"], L[u]["x"] @ np.array(own[kind]["own"]), q) for u in [*o, t]}
                    off = {u: L[u]["x"] @ np.array(own[kind]["own"]) if name.endswith("new level") else np.zeros(len(L[u]["y"])) for u in [*o, t]}
                    b = m.logistic(np.concatenate([D[u] for u in o]), np.concatenate([L[u]["y"] for u in o]), np.concatenate([off[u] for u in o]))
                    p = 1 / (1 + np.exp(-(off[t] + D[t] @ b)))
                y = L[t]["y"]
                p = np.clip(p, 1e-9, 1 - 1e-9)
                res[name].setdefault(t[:8], []).append(((y * np.log2(p) + (1 - y) * np.log2(1 - p)).sum(), y.sum()))
                worst = max(worst, max(p[L[t]["n"] == n].sum() for n in set(L[t]["n"])))
            tot = {k: np.sum(v, 0) for k, v in res[name].items()}
            res[name] = tot, worst
        base = res["Dominica only: a constant rate"][0]
        for name, (tot, worst) in res.items():
            g = {k: tot[k][0] - base[k][0] for k in tot}
            print(f"   {name:52s} {sum(g.values()) / sum(v[1] for v in tot.values()):+.3f}  ({sum(x > 0 for x in g.values())} of {len(g)})   {worst:.1f}")


if __name__ == "__main__":
    main()
