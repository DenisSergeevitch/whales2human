"""Second calculation with plain loops for clocks, ranges, blocks and ranks. Only the named stretches come from
../click-maker/recount.py, which shares no code with click_maker.py. The same agent wrote all of it. recount.py D"""
import math
import sys
import warnings
from pathlib import Path
from statistics import mean, median

import rdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "click-maker"))
import recount as rc  # noqa: E402

warnings.filterwarnings("ignore")
D = sys.argv[1]
times, z = rc.rd(D + "/clall.txt", ["sw19_241a", "sw19_241b"])
A, B = times["sw19_241a"], [x + 4230 for x in times["sw19_241b"]]
S = []
for c in rc.stretches(A, B):
    n = rc.name(A, B, c)
    if n:
        dz = median(abs(z["sw19_241a"][p] - z["sw19_241b"][min(z["sw19_241b"], key=lambda v: abs(v + 4230 - q))]) for p, q in c[::max(1, len(c) // 15)])
        S.append((median(p for p, _ in c), n, median(q - p for p, q in c), dz))
mid = (S[0][0] + S[-1][0]) / 2
fits = []
for o in range(-100, 101):
    for p in range(-50, 51):
        trip = [n * (d - o / 100 - p * 1e-6 * (t - mid)) for t, n, d, _ in S]
        if all(x > max(0, s[3] / 1500 - .02) for x, s in zip(trip, S)):
            fits.append([math.sqrt(max(0, (1500 * x) ** 2 - s[3] ** 2)) for x, s in zip(trip, S)])
group = [[0]]
for k in range(1, len(S)):
    if S[k][0] - S[k - 1][0] > 600:
        group.append([])
    group[-1].append(k)
far = [median(median(f[k] for k in g) for f in fits) for g in group]
least = min(max(q) - min(q) for q in ([median(f[k] for k in g) for g in group] for f in fits))
x = rdata.read_rda(D + "/Supplementary_data.Rdata")["mtab"]
depth = {}
for tag, ind, sec, dep in zip("x" * len(x), x["ind"].astype(str), x["datetime"], x["depth_first"]):
    if ind in ("sw19_241a", "sw19_241b"):
        depth.setdefault(ind[-1], []).append((float(sec) - 1567067565.2, float(dep)))


def at(rows, t):
    for (t0, d0), (t1, d1) in zip(rows, rows[1:]):
        if t0 <= t <= t1:
            return d0 + (d1 - d0) * (t - t0) / (t1 - t0)


pairs = []
for g, f in zip(group, far):
    w = median(S[k][0] for k in g)
    pts = [(d, at(depth["b"], t)) for t, d in depth["a"] if abs(t - w) <= 1800]
    pts = [q for q in pts if q[1] is not None]
    if len(pts) >= 45:
        u, v = [q[0] for q in pts], [q[1] for q in pts]
        mu, mv = mean(u), mean(v)
        pairs.append((f, sum((i - mu) * (j - mv) for i, j in pts) / math.sqrt(sum((i - mu) ** 2 for i in u) * sum((j - mv) ** 2 for j in v))))
n = len(pairs)
R = [sorted(q[0] for q in pairs).index(p[0]) for p in pairs]
Q = [sorted(q[1] for q in pairs).index(p[1]) for p in pairs]


def rho(r):
    return 1 - 6 * sum((i - j) ** 2 for i, j in zip(r, Q)) / (n * (n * n - 1))


turned = [rho(r[k:] + r[:k]) for r in (R, R[::-1]) for k in range(n)]
print(f"{len(S)} stretches, {len(group)} blocks, {len(fits)} clocks, {n} with depth")
print(f"range {min(far):.0f} to {max(far):.0f} m, median {median(far):.0f}, least change {least:.0f} m")
print(f"Spearman {rho(R):+.2f}, p {sum(v <= rho(R) + 1e-9 for v in turned) / len(turned):.3f}")
