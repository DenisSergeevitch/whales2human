"""The checks named in the plan. checks.py clall.txt"""
import sys

import numpy as np

import buzz_goes_down as m


def line(name, tags, phase=True, few=False, n=999):
    rng = np.random.default_rng(1)
    T = m.table(tags)
    if not T:
        return
    X, y = m.own(T), np.concatenate([p["y"] for p in T])

    def one(s, ahead=False):
        k = [m.cue(p, 0 if s is None else s[i], ahead) for i, p in enumerate(T)]
        x, on, since = (np.concatenate(v) for v in zip(*k))
        if few:
            x = (x >= 3).astype(float)
        w, _, H = m.logistic(np.c_[X, on, since, x] if phase else np.c_[X, x], y)
        return w[-1], w[-1] / np.sqrt(np.linalg.inv(H)[-1, -1])

    b, z = one(None)
    null = np.array([one(m.slides(T, rng)) for _ in range(n)])
    lo, hi = np.exp(b + np.array([-1.645, 1.645]) * b / z) if z else (0, 0)
    print(f"  {name:36s} x{np.exp(b):.2f} (90% x{lo:.2f} to x{hi:.2f}), p {(1 + (null[:, 1] >= z).sum()) / (n + 1):.3f}, unheard x{np.exp(one(None, True)[0]):.2f}; {int(y.sum())} departures")


tags = m.load(sys.argv[1])
line("as planned", tags)
for d in tags:
    line(f"only {d}", {d: tags[d]})
for d in tags:
    line(f"without {d}", {k: v for k, v in tags.items() if k != d})
for w in (2, 10):
    m.WINDOW = w
    line(f"buzzes of the last {w} minutes", tags)
m.WINDOW = 5
line("without the companion's phase", tags, phase=False)
line("three to five buzz minutes or fewer", tags, few=True)
for v in (.9, 1.5):
    m.SPEED = v
    line(f"up and down at {v} m/s", m.load(sys.argv[1]))
