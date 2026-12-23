"""The checks named in plan.md, and one power check chosen after the score. checks.py DIR"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gulf_clocks as m  # noqa: E402

ev, NONE = m.read(sys.argv[1]), np.array([-1e12])
rng = np.random.default_rng(m.SEED + 1)


def line(name, e=ev, n=999):
    at, mirror, zero, fits = m.score(e)
    b = m.null(e, rng, n)
    d = b[:, 0] - b[:, 1]
    print(f"  {name:34s} fitted {at:3.0f}, mirrored {mirror:3.0f}, zero {zero:3.0f}; slid {b[:, 0].mean():4.1f}, {b[:, 1].mean():4.1f}, {b[:, 2].mean():4.1f}; p {(1 + (d >= at - mirror).sum()) / (n + 1):.3f}")
    return fits


print("the planned checks")
fits = line("as planned")
gap = [abs((fits[0][j] - fits[0][i]) - (fits[1][j] - fits[1][i])) for i, j in m.PAIRS]
print(f"  lags fitted on the two halves agree within 30 s for {sum(g <= 30 for g in gap)} of 6 pairs")
line("departures only", [(a, NONE) for a, _ in ev])
line("arrivals only", [(NONE, b) for _, b in ev])
for h in (2, 6, 25.08):
    m.BLOCK = h * 3600
    line(f"blocks of {h} h" if h < 25 else "first against second half")
m.BLOCK = 4 * 3600
for s in (20, 45):
    m.NEAR = float(s)
    line(f"within {s} s")
m.NEAR = 30.0
for w in range(4):
    line(f"without {m.GROUP[w]}", [(NONE, NONE) if k == w else e for k, e in enumerate(ev)])

print("who is first, lags of 60 to 120 s: first-named whale first, other first")
for kind, name in enumerate(("departures", "arrivals")):
    out = []
    for i, j in m.PAIRS:
        a, b = ev[i][kind], ev[j][kind]
        a = a[(a >= m.START) & (a < m.STOP)]
        g = b[None] - a[:, None]
        out.append((((g >= 60) & (g <= 120)).sum(), ((g <= -60) & (g >= -120)).sum()))
    print(f"  {name}: " + ", ".join(f"{m.GROUP[i][-3:]}/{m.GROUP[j][-3:]} {x}:{y}" for (i, j), (x, y) in zip(m.PAIRS, out)))

print("clocks up to 300 s, steps of 20 s")
m.OFF, m.LAG = np.arange(-300, 301, 20), np.arange(-600, 601, 20)
m.AT = np.array(np.meshgrid([0], m.OFF, m.OFF, m.OFF, indexing="ij")).reshape(4, -1)
m.IDX = np.stack([(m.AT[j] - m.AT[i]) // 20 + 30 for i, j in m.PAIRS])


def wide(e, move=(0, 0, 0, 0)):
    soft, hard = np.zeros((2, 6, 61)), np.zeros((2, 6, 61))
    for kind in range(2):
        for p, (i, j) in enumerate(m.PAIRS):
            a, b = e[i][kind] + move[i], e[j][kind] + move[j]
            a = a[(a >= m.START) & (a < m.STOP)]
            g = b[None] - a[:, None]
            r, c = np.nonzero(abs(g) <= 660)
            g, fold = g[r, c], ((a[r] - m.START) // m.BLOCK).astype(int) % 2
            for f in range(2):
                d = g[fold == f][:, None] - m.LAG[None]
                soft[f, p] += np.exp(-.5 * (d / 15) ** 2).sum(0)
                hard[f, p] += (abs(d) <= 30).sum(0)
    out = np.zeros(2)
    for f in range(2):
        k = np.argmax(sum(soft[f, p][m.IDX[p]] for p in range(6)))
        for p in range(6):
            out += hard[1 - f, p, m.IDX[p, k]], hard[1 - f, p, 60 - m.IDX[p, k]]
    return out


real = wide(ev)
b = np.array([wide(ev, m.slide(rng)) for _ in range(399)])
print(f"  fitted {real[0]:.0f}, mirrored {real[1]:.0f}; slid {b[:, 0].mean():.1f}, {b[:, 1].mean():.1f}; p {(1 + (b[:, 0] - b[:, 1] >= real[0] - real[1]).sum()) / 400:.3f}")
