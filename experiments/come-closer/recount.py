"""Second calculation. recount.py DIR. Own reading of the distance plot, own rows and own least squares, plain loops.
Only the reader of the feeding marks and the fixed clock of #344 (37,732 s, panels B, C, A) are reused. Same agent wrote both."""
import contextlib
import io
import random
import sys
from math import sqrt
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments import trio_choice  # noqa: E402

D = Path(sys.argv[1])
depth, dist = [{}, {}, {}], [{}, {}, {}]
for d in pymupdf.open(D / "latte.pdf")[378].get_drawings():
    if d["type"] != "f":
        continue
    b = d["rect"]
    u, v = (b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2
    n = round((569.941 - v) / 404.784 * 13748)
    k = 1 if d["fill"][0] else 2 if d["fill"][1] else 0
    if u > 280:
        dist[k][n] = (421.353 - u) * 3000 / 134.708
    else:
        depth[k][n] = (u - 93.548) * 800 / 168.868
with contextlib.redirect_stdout(io.StringIO()):
    g = trio_choice.gulf(D / "swss.pdf")
mark = {1: g["top"], 2: g["mid"], 0: g["low"]}
WHO = {0: (0, 1), 1: (1, 2), 2: (0, 2)}


def n_at(minute):
    return (minute * 60 - 37732 - 2450) // 3


def apart(p, minute):
    n = n_at(minute)
    if any(n not in s for s in (dist[p], depth[WHO[p][0]], depth[WHO[p][1]])):
        return None
    if all(n in s for s in dist):
        v = sorted(s[n] for s in dist)
        if v[2] > v[0] + v[1] + 20:
            return None
    return sqrt(max(0, dist[p][n] ** 2 - (depth[WHO[p][0]][n] - depth[WHO[p][1]][n]) ** 2))


rows = []
for p, pair in WHO.items():
    for s, l in (pair, pair[::-1]):
        for t in range(675, 931):
            h = [apart(p, t + q) for q in (-4, 0, 1, 6)]
            if None in h or depth[s].get(n_at(t), 0) < 300:
                continue
            rows.append(((h[2] - h[3]) / 300, [p == 0, p == 1, p == 2, (h[0] - h[1]) / 240, h[1] / 1000, depth[l][n_at(t)] >= 300], s, t))


def solve(a, b):
    a = [r[:] + [q] for r, q in zip(a, b)]
    for i in range(len(a)):
        k = max(range(i, len(a)), key=lambda q: abs(a[q][i]))
        a[i], a[k] = a[k], a[i]
        for q in range(len(a)):
            if q != i:
                f = a[q][i] / a[i][i]
                a[q] = [x - f * y for x, y in zip(a[q], a[i])]
    return [r[-1] / r[i] for i, r in enumerate(a)]


def last(on):
    x = [[float(v) for v in r[1]] + [float(on[r[2]][r[3]])] for r in rows]
    m = len(x[0])
    return solve([[sum(r[i] * r[k] for r in x) for k in range(m)] for i in range(m)],
                 [sum(r[i] * y[0] for r, y in zip(x, rows)) for i in range(m)])[-1]


real = {w: {t: mark[w][t * 60][1] for t in range(675, 931)} for w in range(3)}
got = last(real)
random.seed(5)
low = {w: [t for t in range(675, 931) if depth[w].get(n_at(t), 0) >= 300] for w in range(3)}
more = 0
for _ in range(999):
    on = {}
    for w in range(3):
        k = random.randrange(10, len(low[w]) - 9)
        on[w] = dict.fromkeys(range(675, 931), 0)
        for i, t in enumerate(low[w]):
            on[w][t] = real[w][low[w][i - k]]
    more += last(on) >= got
print(f"{len(rows)} rows, {sum(real[r[2]][r[3]] for r in rows)} after a mark, extra closing {got:+.3f} m/s, p closer {(1 + more) / 1000:.3f}")
