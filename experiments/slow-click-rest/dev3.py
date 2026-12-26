"""Development only, third idea (exploratory): a slow click on the climb and the caller's NEXT deep dive.

Outcomes: log duration, max depth / 100 m, log(1 + buzzes) of the next deep dive. Same rival and score as rest.py.
python3 -I dev3.py PAGES Manuscript_mtab_etab.Rd 2019.Rdata"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import rest  # noqa: E402
from dev import load  # noqa: E402
from rule import dives  # noqa: E402


def nextdive(T, R):
    t, z, buzz = T["t"], T["z"], T["buzz"]
    D = dives(t, z)
    out = []
    for row in R:
        n = int(row[0])
        nxt = next(((a, b) for a, b in D[n + 1:] if z[a:b].max() >= rest.DEEP_DIVE), None)
        a, b = nxt
        ok = T["heard"][a:b].all()
        out.append([np.log((t[b] - t[a]) / 60), z[a:b].max() / 100, np.log1p(buzz[a:b].sum()) if ok else np.nan])
    return np.array(out)


if __name__ == "__main__":
    tables = load(*sys.argv[1:4])
    R, Y = {}, {}
    for w, T in tables.items():
        r, _ = rest.rests(T)
        if len(r):
            R[w], Y[w] = r, nextdive(T, r)
    for j, name in enumerate(["next dive log minutes", "next dive max depth/100", "next dive log(1+buzzes)"]):
        Rj = {}
        for w in R:
            ok = ~np.isnan(Y[w][:, j])
            if ok.any():
                x = R[w][ok].copy()
                x[:, 2] = Y[w][ok, j]
                Rj[w] = x
        beta = rest.fit(Rj)
        pw = rest.per_whale(Rj, beta)
        d = [v[2] for v in pw.values()]
        print(f"{name}: whales {len(pw)} mean diff {np.mean(d):+.3f}, up {sum(x > 0 for x in d)} down {sum(x < 0 for x in d)}, "
              f"signflip up {rest.signflip(d, 1):.3f} down {rest.signflip(d, -1):.3f}, roll up {rest.shifted(Rj, beta, 1, 2000):.3f} down {rest.shifted(Rj, beta, -1, 2000):.3f}")
