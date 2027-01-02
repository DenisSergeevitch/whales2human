"""python3 -I second.py REPO page68.svg : a recount after the score.

Shares only the reading of lines and marks (coda-then-stays/figure.py) with azores.py. Rules 2 to 6 of ../who-turns/plan.md and its
section on the Azores are written again here, following who-turns/second.py by @sergey-nechaev. No chances by lot."""
import sys, math, pathlib, collections
E = pathlib.Path(sys.argv[1]).resolve() / "experiments"; page = sys.argv[2]
sys.argv = ["figure", str(E / "coda-then-stays")]; sys.path.insert(0, sys.argv[1])
import figure, numpy as np
STEP = 3600 / figure.HOUR; M, C = [], []
for whale, pieces in figure.whales(page).items():
    for piece, (x, z, marks) in enumerate(pieces):
        corner = {}
        for a, b in zip(x, z): corner[a] = b                                   # of several corners in a column the last counts
        cols = sorted(corner); n = int((cols[-1] - cols[0]) * STEP) + 1; name = f"{whale}/{piece}"; day = whale[:3]
        z = np.interp(np.arange(n), [(c - cols[0]) * STEP for c in cols], [corner[c] for c in cols])
        codas = [((c - cols[0]) * STEP, (c - cols[0] + 1) * STEP) for c in sorted({m for m, _ in marks}) if c >= cols[0]]
        top = z <= 22.5; edge = np.flatnonzero(np.diff(np.r_[0, ~top, 0])).reshape(-1, 2); dives = [(a, b) for a, b in edge if z[a:b].max() >= 200]
        point, age, cyc = np.full(n, "", object), np.zeros(n), np.full(n, -1); lastup = None; j = 0
        for k, (a, b) in enumerate(dives):
            if b < n: cyc[b:] = k
        for t in range(n):
            while j < len(dives) and t >= dives[j][1]: lastup = dives[j][1]; j += 1
            if j < len(dives) and t >= dives[j][0] + int(np.argmax(z[dives[j][0]:dives[j][1]] >= 200)):
                d = z[t] - z[max(t - 60, 0)]; point[t] = "rises" if d <= -13.5 else "sinks" if d >= 13.5 else "level"; age[t] = t - (dives[j][0] - 1)
            elif lastup is not None: point[t] = "top" if top[t] else "under"; age[t] = t - lastup
        end = np.zeros(n)
        for _, b in codas:
            if b < n: end[math.ceil(b):] = b
        for t in range(n - 1080):
            w = np.diff(z[t + 360:t + 1081:60]); net = (np.sum(w >= 13.5) - np.sum(w <= -13.5)) / 12
            if point[t]: M.append((name, day, cyc[t], t, point[t], age[t], z[t], t - end[t] >= 1800, net))
        last = 0
        for a, b in codas:
            t = math.ceil(b)
            if a - last >= 1800 and t < n - 1080 and point[t]: C.append((name, day, cyc[t], t, point[t], age[t], z[t], M[-(n - 1080 - t)][8]))
            last = b
tag, day, cyc, sec, point, age, depth, quiet, net = (np.array(c) for c in zip(*M)); by = collections.defaultdict(list)
for g, d, c, t, w, a, h, seen in C:
    ok = quiet & (point == w) & ~((day == d) & (tag != g)) & ~((tag == g) & ((cyc == c) | (abs(sec - t) < 3240))); old = w in ("top", "under") and a >= 1200
    if w != "top": ok &= abs(depth - h) <= max(25, .15 * h)
    ok &= age >= 1200 if old else (abs(age - a) <= {"top": 60, "under": 300}.get(w, 600)) & ((age < 1200) | (w not in ("top", "under")))
    cells = collections.defaultdict(list)
    for i in np.flatnonzero(ok): cells[tag[i], cyc[i]].append(i)
    if len(cells) >= 10: by[d].append((seen, np.mean([net[v[::60]].mean() if old else net[min(v, key=lambda i: (abs(age[i] - a), sec[i]))] for v in cells.values()]), net[[i for v in cells.values() for i in v[::60]]].mean(), w))
points = collections.Counter(r[3] for v in by.values() for r in v)
e = np.mean([np.mean([r[:3] for r in v], axis=0) for v in by.values()], axis=0)
print(f"{len(C)} first calls, {sum(map(len, by.values()))} count on {len(by)} days {({k: len(v) for k, v in by.items()})}, points {dict(points)}")
print(f"seen {e[0]:+.4f}, foretold {e[1]:+.4f} and {e[2]:+.4f} with every minute alike, more by {e[0] - e[1]:+.4f} and {e[0] - e[2]:+.4f}")
