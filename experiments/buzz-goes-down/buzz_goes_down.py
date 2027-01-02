"""Does a whale at the surface leave sooner when its companion has just been catching prey? buzz_goes_down.py clall.txt [--plan]

--plan   counts and power; the companion's true record is never put beside a departure
Whales, buzzes and clocks as in T-1445, the question of the lead in T-1655. Rules: plan.md"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as c  # noqa: E402

NEAR = {"sw03_253": {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91},
        "sw18_140": {"sw18_140a": 0, "sw18_140b": 2093.46},
        "sw21_215": {"sw21_215a": 0, "sw21_215b": 13570.05}}
SPEED, CAP, LEAST, WINDOW, DEALS = 1.2, 60, 20, 5, 4999      # m/s, longest rest and shortest slide in minutes, minutes of buzzes counted


def buzzes(t):
    """first click of every run of ten or more gaps under 0.1 s, runs less than 1 s apart joined"""
    fast = np.diff(t) < .1
    edge = np.flatnonzero(np.diff(np.r_[0, fast, 0]))
    runs = [(t[a], t[b]) for a, b in zip(edge[::2], edge[1::2]) if b - a >= 10]
    out = []
    for a, b in runs:
        if not out or a - out[-1][1] >= 1:
            out.append([a, b])
        else:
            out[-1][1] = b
    return np.array([a for a, _ in out])


class Tag:
    """by the minute, on the common clock: buzz or not, hunting or not; and the rests at the surface"""

    def __init__(self, t, z, offset):
        w = c.Whale(t, z)
        self.m0 = int((t[0] + offset) // 60)
        n = int((t[-1] + offset) // 60) - self.m0 + 1
        self.buzz, self.hunt, self.since = np.zeros(n), np.zeros(n), np.zeros(n)
        self.buzz[((buzzes(t) + offset) // 60).astype(int) - self.m0] = 1
        h = np.flatnonzero(w.hunt)
        for a, b in zip(w.start[h] + offset, w.end[h] + offset):
            i, j = int(a // 60) - self.m0, int(b // 60) - self.m0 + 1
            self.hunt[i:j], self.since[i:j] = 1, np.arange(j - i)
        self.rests = []
        for i, j in zip(h[:-1], h[1:]):
            k = np.searchsorted(t, w.start[j])
            first = z[k:k + 20][np.isfinite(z[k:k + 20])][:1]
            if len(first) and np.isfinite(w.last_depth[i]):
                up = (w.end[i] + offset + w.last_depth[i] / SPEED) / 60
                down = (w.start[j] + offset - first[0] / SPEED) / 60
                if 2 <= down - up <= CAP:
                    self.rests.append((int(np.ceil(up)), int(down)))   # first whole minute up, minute of leaving


def table(tags, ahead=False):
    """per directed pair: minutes of the listener's rests, whether it left in that minute, time up, own buzzes in the last ten"""
    out = []
    for g in tags.values():
        for x, a in g.items():
            for y, b in g.items():
                if x == y:
                    continue
                m, go, stay = [], [], []
                for up, down in a.rests:
                    for q in range(up, down + 1):
                        if q - WINDOW >= b.m0 and q < b.m0 + len(b.buzz):
                            m.append(q); go.append(q == down); stay.append(q - up)
                if m:
                    m = np.array(m)
                    out.append(dict(who=x, by=y, m=m, y=np.array(go, float), up=np.array(stay, float), b=b))
    return out


def cue(p, slide=0, ahead=False):
    """minutes with a buzz among the last (or the next) five; the companion's hunt: on, and minutes since it began"""
    b, n = p["b"], len(p["b"].buzz)
    i = p["m"] - b.m0 + slide
    steps = range(1, WINDOW + 1) if ahead else range(-WINDOW, 0)
    x = sum(b.buzz[(i + s) % n] for s in steps)
    j = (i - 1) % n
    return x, b.hunt[j], b.hunt[j] * np.log1p(b.since[j])


def logistic(X, y):
    w = np.zeros(X.shape[1])
    for _ in range(50):
        q = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        H = (X * (q * (1 - q))[:, None]).T @ X + 1e-3 * np.eye(len(w))
        d = np.linalg.solve(H, X.T @ (y - q) - 1e-3 * w)
        w += d
        if abs(d).max() < 1e-8:
            break
    return w, q, H


def own(T):
    who = np.concatenate([[p["who"]] * len(p["m"]) for p in T])
    up = np.concatenate([p["up"] for p in T])
    return np.c_[(who[:, None] == np.unique(who)).astype(float), np.log1p(up), up / 10]


def slope(T, X, y, slides=None, ahead=False):
    """log odds for each buzz minute, beyond the time up, the whale, and the companion's phase; and its z"""
    k = [cue(p, 0 if slides is None else slides[i], ahead) for i, p in enumerate(T)]
    x, on, since = (np.concatenate(v) for v in zip(*k))
    w, _, H = logistic(np.c_[X, on, since, x], y)
    return w[-1], w[-1] / np.sqrt(np.linalg.inv(H)[-1, -1]), x


def slides(T, rng):
    """one slide for each companion, so that both its listeners are moved alike"""
    s = {p["by"]: int(rng.integers(LEAST, max(len(p["b"].buzz) - LEAST, LEAST + 1))) for p in T}
    return [s[p["by"]] for p in T]


def load(path):
    C = c.read(path)
    return {d: {k: Tag(*C[k], o) for k, o in g.items()} for d, g in NEAR.items()}


def main():
    tags, rng = load(sys.argv[1]), np.random.default_rng(20261223)
    T = table(tags)
    X, y = own(T), np.concatenate([p["y"] for p in T])
    print("rests:", {k: len(t.rests) for g in tags.values() for k, t in g.items()}, "; buzz minutes:", {k: int(t.buzz.sum()) for g in tags.values() for k, t in g.items()})
    print(f"{len(T)} directed pairs, {len(y)} minutes at the surface, {int(y.sum())} departures")
    if "--plan" in sys.argv:
        base = logistic(X, y)[1]
        for odds in (1, 1.2, 1.4, 1.74):
            hit, seen = [], []
            for _ in range(120):
                s = slides(T, rng)                                  # a companion that is not the true one in time
                x = np.concatenate([cue(p, s[i])[0] for i, p in enumerate(T)])
                q = base * odds ** (x - x.mean())
                new = (rng.random(len(y)) < np.clip(q, 0, .95)).astype(float)
                real = slope(T, X, new, s)[1]
                null = [slope(T, X, new, [(a + b) for a, b in zip(s, slides(T, rng))])[1] for _ in range(99)]
                hit.append((1 + sum(v >= real for v in null)) / 100 <= .05)
            print(f"  odds x{odds} for each buzz minute: found in {np.mean(hit):.0%} of 120 worlds")
        return
    b, z, x = slope(T, X, y)
    null = np.array([slope(T, X, y, slides(T, rng))[:2] for _ in range(DEALS)])
    p = (1 + (null[:, 1] >= z).sum()) / (DEALS + 1)
    f = slope(T, X, y, None, True)
    print(f"odds of leaving x{np.exp(b):.2f} for each buzz minute (chance x{np.exp(np.percentile(null[:, 0], 5)):.2f} to x{np.exp(np.percentile(null[:, 0], 95)):.2f}), p {p:.4f}; buzzes of the next five minutes x{np.exp(f[0]):.2f}")
    for lo, hi in ((0, 0), (1, 2), (3, 5)):
        k = (x >= lo) & (x <= hi)
        print(f"  {lo} to {hi} buzz minutes: left in {int(y[k].sum())} of {k.sum()} minutes ({y[k].mean() if k.any() else 0:.1%})")
    print("->", "the lead is repeated" if p <= .05 and b > f[0] else "a link, but unheard buzzes tell as much" if p <= .05 else "not repeated")


if __name__ == "__main__":
    main()
