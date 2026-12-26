"""Reviewer's attack on the checks made after the score (pairs.py, after.py). Uses check2.py for the measure
and borrows only the made-up worlds of duet.py and after.py.

usage: python3 -I check2_after.py NOTES_CSV [RUNS]
"""
import os, sys, warnings
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check2 as c2, duet, after

np.seterr(all="ignore")
warnings.simplefilter("ignore")
RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 200
FACTORS = (-2, -1, -.5, 0, .25, .5, .75, 1, 1.25, 1.5, 2, 3)
whales = c2.read(sys.argv[1])
base = [c2.rhythm(w[:, 0]) for w in whales]
zero = np.zeros(len(whales))


def at(w, b, move, f, lo=12, hi=40):
    c2.SPEED = 1.5 / f if f else 1e9
    r = c2.rows(w, b, move, lo, hi)
    c2.SPEED = 1.5
    return r


size = lambda r: np.hypot(*c2.pull(r))
turn = lambda w: [np.column_stack([-q[::-1, 0], q[::-1, 1:]]) for q in w]

print("1. time turned round, by distance: forward, backward")
bw = turn(whales)
bb = [c2.rhythm(w[:, 0]) for w in bw]
for lo, hi in ((3, 40), (3, 12), (12, 40)):
    print(f"  {lo} to {hi} km: {size(at(whales, base, zero, 1, lo, hi)):.3f}, {size(at(bw, bb, zero, 1, lo, hi)):.3f}")

print("2. who carries the 12 to 40 km pull at the moment of singing, and at the arrival")
for f in (0, 1):
    r = at(whales, base, zero, f)
    v = c2.pull(r)
    two = np.sort(r[:, [0, 2]], axis=1)
    names = np.unique(two, axis=0)
    g = [(size(r[(two != q).any(1)]), (two == q).all(1).sum()) for q in names]
    g.sort()
    d = sorted((size(r[r[:, 5] != q]), (r[:, 5] == q).sum(), str(np.datetime64(int(q), "D"))) for q in np.unique(r[:, 5]))
    print(f"  travel time x{f}: {np.hypot(*v):.3f} (cos {v[0]:+.3f}, sin {v[1]:+.3f}), rows {len(r)}, pairs {len(names)}; "
          f"without one pair {g[0][0]:.3f} ({g[0][1]} rows), {g[1][0]:.3f}, {g[2][0]:.3f}; without one day {d[0][0]:.3f} ({d[0][2]}, {d[0][1]} rows), {d[1][0]:.3f}")

print("3. link cut: the largest far pull over the 12 travel times")
real = max(size(at(whales, base, zero, f)) for f in FACTORS)
rng = np.random.default_rng(31)
m = []
for _ in range(RUNS):
    mv = rng.integers(-600, 601, len(whales)).astype(float)
    m.append(max(size(at(whales, base, mv, f)) for f in FACTORS))
m = np.array(m)
print(f"  real {real:.3f}; {RUNS} cut worlds: median {np.median(m):.3f}, 95% {np.quantile(m, .95):.3f}, 99% {np.quantile(m, .99):.3f}, p {(1 + (m >= real).sum()) / (RUNS + 1):.3f}")

print("4. reactions the page did not try: far pull at singing and arrival, all-distance pull forward and backward")
tr = duet.load(sys.argv[1])


def measure(t):
    w = [np.column_stack(q) for q in t]
    b = [c2.rhythm(q[:, 0]) for q in w]
    o = np.zeros(len(w))
    x = turn(w)
    return size(at(w, b, o, 0)), size(at(w, b, o, 1)), size(at(w, b, o, 1, 3)), size(at(x, [c2.rhythm(q[:, 0]) for q in x], o, 1, 3))


R = measure(tr)
print("  real                                 %.3f %.3f | %.3f %.3f" % R)
KIND = {
    "shared, up to 0.2 s": lambda t, g: duet.sing(t, .2, np.pi, rng=g),
    "shared 0.15 s + measured loss": lambda t, g: after.lose_as_measured(duet.sing(t, .15, np.pi, rng=g), g),
    "shared 0.15 s + twice the loss": lambda t, g: duet.lose(duet.sing(t, .15, np.pi, rng=g), g),
    "own place, up to 0.5 s": lambda t, g: duet.sing(t, .5, 0, rng=g, own_angle=True),
    "own place, up to 1 s": lambda t, g: duet.sing(t, 1, 0, rng=g, own_angle=True),
}
for name, make in KIND.items():
    g = np.random.default_rng([32, *name.encode()])
    B = np.array([measure(make(duet.cut(tr, g), g)) for _ in range(RUNS)])
    s = B.mean(0)
    print(f"  {name:34s} {s[0]:.3f} {s[1]:.3f} | {s[2]:.3f} {s[3]:.3f}; share of worlds: singing at least the real one {(B[:, 0] >= R[0]).mean():.3f}, "
          f"singing above arrival by the real margin {(B[:, 0] - B[:, 1] >= R[0] - R[1]).mean():.3f}, forward at least real {(B[:, 2] >= R[2]).mean():.3f}, "
          f"backward at least real {(B[:, 3] >= R[3]).mean():.3f}, difference at most real {(B[:, 2] - B[:, 3] <= R[2] - R[3]).mean():.3f}", flush=True)

print("5. a shared reaction up to 0.3 s in any direction (the page tried only the direction seen), 150 worlds")
g = np.random.default_rng(55)
A, B = [], []
for _ in range(150):
    t = duet.sing(duet.cut(tr, g), .3, g.uniform(0, 2 * np.pi), rng=g)
    for keep in (A, B):
        z = duet.table(t, duet.overlaps(t))
        keep.append(np.hypot(*duet.pull(z[0], z[1])))
        t = after.lose_as_measured(t, g) if keep is A else t
A, B = np.array(A), np.array(B)
print(f"  mean {A.mean():.3f}, share above 0.124 {(A > .124).mean():.3f}; with the measured loss {B.mean():.3f}, {(B > .124).mean():.3f}")
