"""Development only, second idea (exploratory): a slow click in a surface minute and the start of the next deep dive.

python3 -I dev2.py PAGES Manuscript_mtab_etab.Rd 2019.Rdata"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import rest  # noqa: E402
from dev import load  # noqa: E402
from rule import dives  # noqa: E402

H = 5  # rows ahead


def surface_moments(T):
    """Surface rows between a deep dive and the next deep dive: period, row, minutes since surfacing, slow in row, dive starts within H rows."""
    t, z = T["t"], T["z"]
    D = dives(t, z)
    i = np.searchsorted(t, T["slow"], side="right") - 1
    slowrow = set(k for k, s in zip(i, T["slow"]) if k >= 0 and s - t[k] < 60)
    out = []
    deep = [(a, b) for a, b in D if z[a:b].max() >= rest.DEEP_DIVE]
    for p, ((a, b), (a2, b2)) in enumerate(zip(deep[:-1], deep[1:])):
        step = np.diff(t[b:a2 + 1])
        if len(step) and abs(step - 60).max() >= 5:
            continue
        for k in range(b, a2):
            if z[k] <= 10 and T["heard"][k]:
                out.append((p, k, (t[k] - t[b]) / 60, k in slowrow, a2 - k <= H))
    return np.array(out, float).reshape(-1, 5)


if __name__ == "__main__":
    tables = load(*sys.argv[1:4])
    tot = dict(rows=0, slowrows=0)
    seen = exp = cases = 0
    per = []
    for w, T in tables.items():
        M = surface_moments(T)
        if not len(M):
            continue
        tot["rows"] += len(M)
        tot["slowrows"] += int(M[:, 3].sum())
        s = e = c = 0
        for p in np.unique(M[M[:, 3] == 1, 0]):
            j = np.flatnonzero((M[:, 0] == p) & (M[:, 3] == 1))[0]
            others = [np.flatnonzero((M[:, 0] == q) & (abs(M[:, 2] - M[j, 2]) <= 1)) for q in np.unique(M[:, 0]) if q != p]
            others = [o[abs(M[o, 2] - M[j, 2]).argmin()] for o in others if len(o)]
            if others:
                s += M[j, 4]
                e += M[others, 4].mean()
                c += 1
        if c:
            per.append((w, c, s, e))
            seen += s
            exp += e
            cases += c
    print(tot, f"cases {cases} whales {len(per)} dive within {H} min: seen {seen:.0f} expected {exp:.1f}")
    for w, c, s, e in per:
        print(f"  {w} {c} {s:.0f} {e:.1f}")
    d = [(s - e) / c for w, c, s, e in per]
    print(f"whales sooner {sum(x > 0 for x in d)} later {sum(x < 0 for x in d)}; signflip sooner {rest.signflip(d, 1):.4f} later {rest.signflip(d, -1):.4f}")
