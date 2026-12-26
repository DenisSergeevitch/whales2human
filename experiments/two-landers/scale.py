"""Do two landers side by side confirm the distances that echoes give? See plan.md

    python3 scale.py power table.csv.gz     blind: whales where AMAR384 puts them, everything AMAR705 hears is made up
    python3 scale.py score table.csv.gz     the planned score, once
    python3 scale.py try table.csv.gz       the score on made-up arrivals, to see that it runs

The arrival times of the same clicks give the way from one lander to the other in metres, whatever the echoes say. The same way seen from the whales, as the
difference of their bearings, shrinks with their distance. So the two together measure the distance. S is the true distance over that of the echoes."""
import copy
import csv
import gzip
import sys
from multiprocessing import Pool

import numpy as np
from scipy.optimize import least_squares

C = 1500.0                                                                            # m/s, as in lander.py
SECOND = "20191105"                                                                   # AMAR384 leans another way from here on, and its bearings may start elsewhere
SA, SR, ST = 2.5, 0.12, 0.010                                                         # error of a bearing (degrees), of a distance (share), of an arrival (s)
LEAN = 1.0                                                                            # degrees that the upright axis of AMAR384 may lean from where we have it
BEND = 2.0                                                                            # degrees that a frame of hydrophones may bend bearings, in each of four waves
WIDER = 1.4                                                                           # times the interval of the draws
REPS, WORLDS = 1000, 100


def turn(x):
    return (x + 180) % 360 - 180


class Table:
    def __init__(self, path):
        r = list(csv.DictReader(gzip.open(path, "rt")))
        f = lambda k: np.array([float(q[k]) for q in r])
        self.whale = np.unique(np.array([int(q["whale"]) for q in r]), return_inverse=True)[1]
        self.a1, self.r1, self.z1, self.a2, self.r2, self.z2, self.dt = (f(k) for k in ("bearing_384", "distance_384", "depth_384", "bearing_705", "distance_705", "depth_705", "later_at_384"))
        stem = np.array([q["recording_384"].split(".")[1][:8] for q in r])
        self.day = np.unique(stem, return_inverse=True)[1]
        self.late = stem >= SECOND
        self.pair = np.unique(np.array([q["recording_384"] + q["recording_705"] for q in r]), return_inverse=True)[1]
        self.w = 1 / np.bincount(self.whale)[self.whale]                              # every whale weighs one


def model(p, T, start=None):
    """p: way to lander 2 (m, along the axes of AMAR384 in its first stand), turn of its second stand, turn of lander 2, scale, four waves of the frame of lander 2,
    and if there are more: four waves of the frame of AMAR384 and how far its upright axis leans, two directions, degrees"""
    bx, by, second, psi, s, *wave = p
    a, r1 = T.a1, T.r1
    if len(p) > 9:
        q, k = np.radians(a), p[9:]
        a = a - k[0] * np.cos(q) - k[1] * np.sin(q) - k[2] * np.cos(2 * q) - k[3] * np.sin(2 * q)
        r1 = r1 / (1 + np.radians(k[4] * np.cos(q) + k[5] * np.sin(q)) * r1 / HIGH)
    a = np.radians(a + np.where(T.late, second, 0))
    x, y = s * r1 * np.cos(a), s * r1 * np.sin(a)
    x2, y2 = x - bx, y - by
    a2 = np.degrees(np.arctan2(y2, x2)) - psi
    q = np.radians(a2)
    a2 = a2 + wave[0] * np.cos(q) + wave[1] * np.sin(q) + wave[2] * np.cos(2 * q) + wave[3] * np.sin(2 * q)
    r2 = np.hypot(x2, y2)
    h = HIGH - T.z1                                                                   # height of the whale over the floor
    return a2, r2 / s, (np.hypot(s * r1, h) - np.hypot(r2, h)) / C


HIGH = 868.0


def left(p, T, W, how):
    """what is left of bearings, distances and arrivals. Each pair of recordings has its own clock, or all have one that runs evenly"""
    a2, r2, dt = model(p, T)
    e = [np.sqrt(W) * np.tanh(turn(T.a2 - a2) / SA / 4) * 4]                          # a whale far off counts no more than four errors
    if "far" in how:
        e.append(np.sqrt(W) * np.tanh((T.r2 - r2) / (SR * T.r1) / 4) * 4)
    d = T.dt - dt
    clock = np.bincount(T.pair, W * d, T.pair.max() + 1) / np.maximum(np.bincount(T.pair, W, T.pair.max() + 1), 1e-12)
    for _ in range(2):                                                                # one bad arrival must not carry its clock away
        v = W / (1 + ((d - clock[T.pair]) / ST / 2) ** 2)
        clock = np.bincount(T.pair, v * d, T.pair.max() + 1) / np.maximum(np.bincount(T.pair, v, T.pair.max() + 1), 1e-12)
    e.append(np.sqrt(W) * np.tanh((d - clock[T.pair]) / ST / 4) * 4)
    e.append(np.array(p[5:9]) / BEND)
    if len(p) > 9:
        e.append(np.array(p[9:13]) / BEND), e.append(np.array(p[13:]) / LEAN)
    return np.concatenate(e)


def middle(x, w):
    """circular middle of angles, a few far off do no harm"""
    z = np.exp(1j * np.radians(x))
    m = (w * z).sum()
    for _ in range(20):
        v = w / np.maximum(abs(z - m / abs(m)), .05)
        m = (v * z).sum()
    return np.degrees(np.angle(m)), abs((w * np.exp(1j * np.radians(turn(x - np.degrees(np.angle(m))) * 4))).sum()) / w.sum()


def fit(T, W, how, start=None):
    """the best of twelve directions and two lengths. The bearings of AMAR705 may grow the other way round and begin anywhere, which their middle shows"""
    if start is not None:
        return least_squares(left, start, args=(T, W, how), max_nfev=200, x_scale=X[:len(start)])
    e = ~T.late if W[~T.late].sum() else T.late                                       # without the first stand the second serves as the first
    psi, _ = middle(T.a1[e] - T.a2[e], W[e])
    second = turn(middle(T.a2[T.late] + psi - T.a1[T.late], W[T.late])[0]) if W[T.late].sum() else 0.0
    more = 6 if "both" in how else 0
    starts = [(b * np.cos(q), b * np.sin(q), second, psi, 1.0) + (0,) * (4 + more) for b in (90, 280) for q in np.radians(np.arange(0, 360, 30))]
    few = [least_squares(left, p, args=(T, W, how), max_nfev=12, x_scale=X[:len(p)]) for p in starts]
    return min((fit(T, W, how, q.x) for q in sorted(few, key=lambda q: q.cost)[:3]), key=lambda q: q.cost)


def sense(T):
    """do both landers count bearings the same way round? The way in which the difference is steadier, and how steady each is"""
    e = ~T.late
    one, other = middle(T.a1[e] - T.a2[e], T.w[e])[1], middle(T.a1[e] + T.a2[e], T.w[e])[1]
    if other > one:
        T.a2 = -T.a2
    return one, other


def draws(T, how, best, reps, seed=0):
    """way between the landers and scale, 95% with days drawn or pairs of recordings drawn, whichever is wider, and WIDER times as wide, because made-up whales
    with bent frames ask for it"""
    out = []
    for g in (T.day, T.pair):
        rng, n = np.random.default_rng(seed), g.max() + 1
        jobs = [(T, T.w * np.bincount(rng.integers(n, size=n), minlength=n)[g], how, best) for _ in range(reps)]
        out.append(np.percentile([again(j) for j in jobs] if POOL is None else POOL.map(again, jobs), [2.5, 97.5], axis=0))
    said = []
    for k, x in enumerate((np.hypot(*best[:2]), best[4])):
        lo, hi = max((q[:, k] for q in out), key=lambda q: q[1] - q[0])
        said.append((x - WIDER * (x - lo), x + WIDER * (hi - x)))
    return said


def again(j):
    T, W, how, best = j
    x = fit(T, W, how, best).x
    return np.hypot(*x[:2]), x[4]


def verdict(lo, hi):
    return "CONFIRMED" if lo > .80 and hi < 1.25 else "WRONG" if lo > 1.1 or hi < .9 else "UNDECIDED"


X = np.array([100, 100, 5, 5, .2] + [1.0] * 10)
HOW = "bearings and far, both frames"
POOL = None


def made(a):
    """AMAR705 as it would hear the whales that AMAR384 places, with errors of every whale and of every half minute"""
    path, seed, b, s = a
    rng, T = np.random.default_rng(seed), Table(path)
    q = rng.uniform(0, 2 * np.pi)
    true = (b * np.cos(q), b * np.sin(q), rng.uniform(-180, 180), rng.uniform(-180, 180), s, *rng.normal(0, 1, 4))
    n = T.whale.max() + 1
    T.a2, T.r2, T.dt = model(true, T)
    T.a2 = T.a2 + rng.normal(0, 1.5, n)[T.whale] + rng.normal(0, 1.5, len(T.a2)) + 0
    T.r2 = T.r2 * np.exp(rng.normal(0, .08, n)[T.whale] + rng.normal(0, .08, len(T.r2)))
    T.dt = T.dt + rng.normal(0, .003, len(T.dt)) + rng.normal(0, .3, T.pair.max() + 1)[T.pair]
    q, lean, way = np.radians(T.a1), rng.normal(0, 1), rng.uniform(0, 2 * np.pi)     # a frame that bends and an upright axis a degree off, neither known to the fit
    k = rng.normal(0, 1, 4)
    T.r1 = T.r1 * (1 + np.radians(lean) * np.cos(q - way) * T.r1 / HIGH)
    T.a1 = T.a1 + k[0] * np.cos(q) + k[1] * np.sin(q) + k[2] * np.cos(2 * q) + k[3] * np.sin(2 * q)
    T.a1 = T.a1 + rng.normal(0, 1.5, n)[T.whale] + rng.normal(0, 1.5, len(T.a1))
    T.r1 = T.r1 * np.exp(rng.normal(0, .08, n)[T.whale] + rng.normal(0, .08, len(T.r1)))
    if seed % 2:
        T.a2 = -T.a2
    T.a2 = turn(T.a2)
    return T


def world(a):
    T, seed = made(a), a[1]
    sense(T)
    f = fit(T, T.w, HOW)
    lo, hi = draws(T, HOW, f.x, 30, seed)[1]
    return np.hypot(*f.x[:2]), f.x[4], lo, hi


def off(T, p):
    """middle error of bearing, distance and arrival"""
    a2, r2, dt = model(p, T)
    d = T.dt - dt
    clock = np.array([np.median(d[T.pair == k]) for k in range(T.pair.max() + 1)])
    return np.median(abs(turn(T.a2 - a2))), np.median(abs(T.r2 / r2 - 1)), np.median(abs(d - clock[T.pair]))


def held(T, length, how=HOW):
    """the best fit with the landers a given way apart"""
    f = fit(T, T.w, how)
    put = lambda v: np.r_[length * np.cos(v[0]), length * np.sin(v[0]), v[1:]]
    q = [least_squares(lambda v: left(put(v), T, T.w, how), np.r_[np.arctan2(f.x[1], f.x[0]) + turn_by, f.x[2:]], max_nfev=200) for turn_by in np.radians(np.arange(0, 360, 60))]
    q = min(q, key=lambda q: q.cost)
    return q.cost, put(q.x)


def some(T, keep):
    """only a part of the windows"""
    out = object.__new__(Table)
    for k, v in vars(T).items():
        setattr(out, k, v[keep])
    for k in ("whale", "day", "pair"):
        setattr(out, k, np.unique(getattr(out, k), return_inverse=True)[1])
    out.w = 1 / np.bincount(out.whale)[out.whale]
    return out


def say(name, T, reps, how=HOW):
    f = fit(T, T.w, how)
    (a, b), (lo, hi) = draws(T, how, f.x, reps)
    e = off(T, f.x)
    print(f"{name:52s} {len(T.w):3d} windows, {T.whale.max() + 1:3d} whales | landers {np.hypot(*f.x[:2]):3.0f} m apart ({a:.0f} to {b:.0f}), {np.degrees(np.arctan2(f.x[1], f.x[0])) % 360:3.0f} degrees in the frame of AMAR384 | "
          f"scale {f.x[4]:.2f} ({lo:.2f} to {hi:.2f}) {verdict(lo, hi):9s} | middle errors {e[0]:.1f} degrees, {e[1]:.0%} of the distance, {e[2] * 1000:.1f} ms", flush=True)
    return f


def score(T):
    one, other = sense(T)
    print(f"bearings counted the same way {one:.2f} steady, the other way {other:.2f}")
    f = say("PLANNED", T, REPS)
    print("turn of AMAR384 on 5 November {:.1f}, AMAR705 begins at {:.1f}, waves of its frame {:.1f} {:.1f} {:.1f} {:.1f}, of AMAR384 {:.1f} {:.1f} {:.1f} {:.1f}, lean {:.1f} {:.1f}".format(*f.x[2:4], *f.x[5:]))
    for b in (89, np.hypot(*f.x[:2])):
        c, p = held(T, b)
        print("held {:.0f} m apart: misfit {:.0f}, scale {:.2f}, middle errors {:.1f} degrees, {:.0%}, {:.1f} ms".format(b, c, p[4], *(v * k for v, k in zip(off(T, p), (1, 1, 1000)))))
    for s in (.7, .8, .9, 1, 1.1, 1.25, 1.4):
        q = least_squares(lambda v: left(np.r_[v[:4], s, v[4:]], T, T.w, HOW), np.delete(f.x, 4), max_nfev=200)
        print(f"scale held at {s}: misfit {q.cost:.1f}, landers {np.hypot(*q.x[:2]):.0f} m apart")
    rng, U = np.random.default_rng(1), copy.deepcopy(T)                                  # control: arrivals dealt out among the windows of a pair of recordings
    for k in range(U.pair.max() + 1):
        i = np.flatnonzero(U.pair == k)
        U.dt[i] = U.dt[rng.permutation(i)]
    say("control, arrivals dealt out again", U, 200)
    say("no bent frames of AMAR384", T, 200, "bearings and far")
    say("without the distances of AMAR705", T, 200, "bearings, both frames")
    for name, keep in (("until 4 November", ~T.late), ("from 5 November", T.late), ("nearer than 3.2 km", T.r1 < 3200), ("farther than 3.2 km", T.r1 >= 3200),
                       ("without the day with most windows", T.day != np.bincount(T.day).argmax())):
        say(name, some(T, keep), 200)
    T.r2 = T.r2 * 900 / HIGH
    say("900 m of water over AMAR705, about", T, 200)


if __name__ == "__main__":
    if sys.argv[1] == "score":
        with Pool(4) as POOL:
            score(Table(sys.argv[2]))
    if sys.argv[1] == "try":
        with Pool(4) as POOL:
            score(made((sys.argv[2], 5, 278, 1.0)))
    if sys.argv[1] == "power":
        with Pool(4) as p:
            for b, s in ((278, 1.0), (278, .75), (278, 1.3), (278, .9), (278, 1.1), (89, 1.0), (89, .75), (89, 1.3)):
                v = np.array(p.map(world, [(sys.argv[2], k, b, s) for k in range(WORLDS)]))
                said = [verdict(*q) for q in v[:, 2:]]
                print(f"landers {b} m apart, true scale {s}: way found {np.median(v[:, 0]):.0f} m ({np.percentile(v[:, 0], 10):.0f} to {np.percentile(v[:, 0], 90):.0f}), scale {np.median(v[:, 1]):.2f}, eight tenths "
                      f"{np.percentile(v[:, 1], 10):.2f} to {np.percentile(v[:, 1], 90):.2f}, interval {np.median(v[:, 3] - v[:, 2]):.2f} wide, holds the truth in {np.mean((v[:, 2] <= s) & (v[:, 3] >= s)):.0%} | "
                      + ", ".join(f"{k} {said.count(k) / len(said):.0%}" for k in ("CONFIRMED", "UNDECIDED", "WRONG")), flush=True)
