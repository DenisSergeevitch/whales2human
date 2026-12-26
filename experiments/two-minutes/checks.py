"""The checks named in the plan. checks.py Supplementary_data.Rdata"""
import sys

import numpy as np

import two_minutes as m

D, rng = m.load(sys.argv[1]), np.random.default_rng(1)


def line(name, a, b, near=120.0):
    if len(a) < 4 or len(b) < 4:
        print(f"  {name:34s} too few ({len(a)}, {len(b)})")
        return
    r, null, p = m.test(a, b, rng, near)
    _, _, q = m.test(a, b, rng, near, least=180, shift=480)
    print(f"  {name:34s} {r:2d} of {len(a)}, by chance {null.mean():4.1f}, p {p:.4f}; slid by 3 to 8 min p {q:.4f}")


x, y = m.PAIR
a, b = m.pick(D, x, y)
line("as planned", a, b)
line("within 60 s", a, b, 60.0)
line("within 180 s", a, b, 180.0)
line("from hour 1", *m.pick(D, x, y, first=1))
line("with the minutes of sonar", *m.pick(D, x, y, base=False))
line("the other way round", *m.pick(D, y, x))
up = {k: (-v[0][::-1], v[1][::-1], v[2][::-1]) for k, v in D.items()}       # time backwards: an arrival becomes a departure


def arrive(x, y):
    a, b = -m.leave(*up[x][:2])[::-1], -m.leave(*up[y][:2])[::-1]
    t, u, k = D[x][0], D[y][0], D[x][2]
    keep = (a >= max(t[0], u[0]) + 3 * 3600) & (a <= min(t[-1], u[-1])) & k[np.clip(np.searchsorted(t, a) - 1, 0, len(t) - 1)]
    return a[keep], b


line("arrivals at 10 m", *arrive(x, y))
print("pairs 5 to 59 km apart")
for u, v in (("sw19_244a", "sw19_245a"), ("sw19_255b", "sw19_255c"), ("sw19_254a", "sw19_255b")):
    line(f"{u[5:]} / {v[5:]}", *m.pick(D, u, v))
a = m.pick(D, x, y, first=0, base=False)[0]
near = np.array([b[abs(b - t).argmin()] - t for t in a]) / 60
t0 = max(D[x][0][0], D[y][0][0])
print("every departure of 241a, hours after the later tagging: minutes until the nearest of 241b (minus: 241b left first)")
print("  " + ", ".join(f"{(t - t0) / 3600:.1f}: {n:+.1f}" for t, n in zip(a, near)))
