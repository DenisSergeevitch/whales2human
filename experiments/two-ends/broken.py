"""Tracks that broke, the gap in one_whale.py. Made after all scores, no vote.

    python3 broken.py          # broken.txt

1. Two tracks of one recording, the second begins 2 to 60 s after the end of the first, bearings within 5 degrees at the break and the click pace within 5%: mostly one whale
whose track broke. How often do the rules call them two? Some of them are two, so this is an upper limit.
2. A rule that a jump in distance cannot fool. The bearing is good even when the distance is not. Two whales are surely two if the way ACROSS the line of sight is too far, with
every distance taken 30% too long: 0.7 * the smaller distance * sin(angle), or that distance itself beyond 90 degrees, more than 2.504 m/s times the time and 100 m."""
import numpy as np

import again as G
import more as M
from leak import get

A = G.A
g = {k: np.array([float(q[k]) for q in G.ROWS]) for k in ("first", "last", "x0", "y0", "from0", "till0", "x1", "y1", "from1", "till1", "range")}
name = np.array([q["deployment"] + q["file"] for q in G.ROWS])
season = np.array([next(s for s, v in A.SEASONS.items() if q["deployment"] in v) for q in G.ROWS])
pace = np.concatenate([M.load(s)["pace"] for s in A.SEASONS])
order = np.concatenate([np.flatnonzero(season == s) for s in A.SEASONS])
P = np.full(len(name), np.nan)
P[order] = pace
print("1. tracks that broke")
for s in ("test", "development"):
    hit = []
    for f in dict.fromkeys(name[season == s]):
        k = np.flatnonzero(name == f)
        for i in k:
            for j in k:
                wait = g["first"][j] - g["last"][i]
                if i == j or not 2 <= wait <= 60:
                    continue
                turn = abs(np.degrees(np.angle((g["x1"][i] + 1j * g["y1"][i]) / (g["x0"][j] + 1j * g["y0"][j]))))
                if turn > 5 or (np.isfinite(P[i]) and np.isfinite(P[j]) and abs(P[i] - P[j]) > .05):
                    continue
                far = max(g["range"][i], g["range"][j])
                spare = np.hypot(g["x1"][i] - g["x0"][j], g["y1"][i] - g["y0"][j]) - G.FAST * (g["till0"][j] - g["from1"][i] + 1)
                hit.append((spare > G.SURE[s][np.digitize(far, [2000, 2500, 3000, 3500])], spare > 300, np.isfinite(P[i]) and np.isfinite(P[j])))
    h = np.array(hit, bool)
    print(f"  {s}: {len(h)} breaks, {h[:, 2].sum()} with a pace on both sides. Called two by the rule of the second step {h[:, 0].mean():.1%}, by that of the first {h[:, 1].mean():.1%}")

print("2. surely two by the bearing")
rng = np.random.default_rng(9)
for what in ("depth", "pace", "sideways"):
    a, b, pairs, late = [], [], 0, 0
    for s in A.SEASONS:
        _, y, c = get(s, what)
        Q = G.Later(s, "ends", -1e9)
        k = np.flatnonzero(np.array([q["deployment"] in A.SEASONS[s] for q in G.ROWS]))
        i, j = k[Q.i], k[Q.j]
        one, two = g["x1"][i] + 1j * g["y1"][i], g["x0"][j] + 1j * g["y0"][j]
        turn = abs(np.angle(one / two))
        near = .7 * np.minimum(abs(one), abs(two))
        across = near * np.where(turn < np.pi / 2, np.sin(turn), 1)
        t0 = np.array([A.datetime.strptime(q["file"], "%Y%m%dT%H%M%S").timestamp() for q in G.ROWS])
        most = G.FAST * (t0[j] + g["till0"][j] - t0[i] - g["from1"][i] + 1)
        e = np.cos(np.radians(Q.W.a[Q.i] - Q.W.a[Q.j])) if what == "sideways" else np.ones(len(Q.i))
        m = np.isfinite(y[Q.i]) & np.isfinite(y[Q.j]) & (across > most + 100)
        w = 1 / np.maximum(np.bincount(Q.j[m], minlength=len(y)), 1)[Q.j[m]]
        n = len(Q.names)
        a.append(np.bincount(Q.day[m], w * e[m] * y[Q.i[m]] * y[Q.j[m]], n))
        b.append(np.bincount(Q.day[m], w * e[m] ** 2 * (y[Q.i[m]] ** 2 + y[Q.j[m]] ** 2) / 2, n))
        pairs, late = pairs + m.sum(), late + len(set(Q.j[m]))
    a, b = np.concatenate(a), np.concatenate(b)
    a, b = a[b > 0], b[b > 0]
    k = rng.integers(len(a), size=(A.REPS, len(a)))
    lo, hi = np.percentile(a[k].sum(1) / b[k].sum(1), [2.5, 97.5])
    t = np.mean(rng.choice([-1.0, 1.0], (20000, len(a))) @ a >= a.sum() - 1e-9)
    print(f"  {what}: {a.sum() / b.sum():+.2f} ({lo:+.2f} to {hi:+.2f}), {pairs} pairs, {late} later whales, {len(a)} days, days turned as high {t:.4f}")
