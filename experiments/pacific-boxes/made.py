"""Made-up whales over a box array: direct click and surface echo in flat water. Is their way found, and are clock errors?

    python3 made.py [SEED] [DEPTH m] [CLOCK ERROR us] [NOISE]        no recording is needed

NOISE 1: a click from 900 m stands 100 times above the noise, its surface echo is 2 to 4 times weaker than a click from the same distance."""
import sys

import box
import numpy as np
from box import HYD, L

C, FS, T = 1500.0, 16000, 300.0
arg = [float(a) for a in sys.argv[1:]] + [1, 641, 0, 1][len(sys.argv) - 1:]
kw = box.use(arg[1])
rng, H = np.random.default_rng(int(arg[0])), arg[1]
late = np.r_[0, rng.uniform(-1, 1, 3) * arg[2] * 1e-6]


def add(x, when, amp):
    for c in range(4):
        k = when[c] * FS
        i = int(np.floor(k))
        t = (np.arange(-40, 41) - (k - i)) / FS
        if 41 < i < x.shape[1] - 41:
            x[c, i - 40:i + 41] += amp * np.exp(-(t / 0.00012) ** 2) * np.cos(2 * np.pi * 4500 * t)


x = rng.normal(0, 1, (4, int(T * FS))).astype("f4") * 0.01 * arg[3]
truth = []
for _ in range(3):
    rg, az, dep = rng.uniform(600, max(2500, 1.5 * H)), rng.uniform(0, 360), rng.uniform(0.35, 0.85) * H
    speed, course, rise = rng.uniform(0.5, 1.6), rng.uniform(0, 360), rng.uniform(-0.5, 0.5)
    ici, t = rng.uniform(0.5, 1.1), rng.uniform(0, 1)
    p0 = np.array([rg * np.sin(np.radians(az)), rg * np.cos(np.radians(az)), H - dep])
    v = np.array([speed * np.sin(np.radians(course)), speed * np.cos(np.radians(course)), rise])
    truth.append((rg, dep - rise * T / 2, speed, course, p0, v))
    while t < T - 3:
        p = p0 + v * t
        for s, a in ((p, 1.0), (p * [1, 1, -1] + [0, 0, 2 * H], 0.5 * rng.uniform(0.5, 1))):   # the click and its mirror image
            d = np.linalg.norm(HYD - s, axis=1)
            add(x, t + d / C + late, a * 900 / d.mean() * rng.uniform(0.6, 1.4))
        t += ici
        ici = np.clip(ici * rng.normal(1, 0.01), 0.4, 1.3)                    # the pace drifts, as that of real whales does
d, _ = L.detect(x, **kw)
k = box.clocks(d[d[:, 7] > 0.35], start=[(0, 0, 0)] + [tuple(rng.uniform(-400, 400, 3)) for _ in range(12)])
print("late, us: made", (late[1:] * 1e6).round(1), "found", (k["late"][1:] * 1e6).round(1), " error of the norm %.4f, before %.4f" % (k["after"], k["before"]))
W, _ = L.whales(L.usable(box.ready(k["late"])(d)), dict(T=np.eye(3), up=np.array([0, 0, 1.0]), snr=11.8), H)
left = list(range(len(W)))
for rg, dep, speed, course, p0, v in truth:
    best = None
    for k in left:                                                           # a train belongs to one whale at most
        w = W[k]
        t = w["t"]
        e, n = w["r"] * np.sin(np.radians(-w["az"])), w["r"] * np.cos(np.radians(-w["az"]))
        q = p0 + v * t[:, None]
        miss = np.median(np.hypot(e - q[:, 0], n - q[:, 1]))
        if miss < 0.2 * rg and (best is None or miss < best[1]):
            fe, fn = np.polyfit(t, e, 1)[0], np.polyfit(t, n, 1)[0]
            best = (len(t), miss, np.median(w["r"] / np.hypot(q[:, 0], q[:, 1])), np.median(w["dep"]), np.hypot(fe, fn), np.degrees(np.arctan2(fe, fn)) % 360, k)
    if best:
        left.remove(best[-1])
    print(f"made {rg:5.0f} m, depth {dep:4.0f}, {speed:.1f} m/s to {course:3.0f}   found: " + ("none" if best is None else "%d clicks, off by %.0f m, range x%.2f, depth %.0f, %.1f m/s to %.0f" % best[:-1]))
print(len(left), "trains that are nobody's")
