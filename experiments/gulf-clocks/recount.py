"""Second count for the gulf-clocks plan, written from plan.md alone (the first program and its output were not opened).

Usage: python -I recount.py DATA_FOLDER [slides=1999] [kernel=gauss|flat|tri] [origin=start|midnight] [slide=open|ring]
Lag of a pair = time of the event of the alphabetically later whale minus that of the earlier whale; pairs in ORDER below.
All 25**3 clock settings are scored at once: a pair's soft count is a table over lag, and the four clocks index the six tables.
"""
import sys
import zipfile
from itertools import combinations
import numpy as np
import pandas as pd

WHALES = ["4400837", "4405841", "4405843", "4405963"]
PAIRS = list(combinations(range(4), 2))
START, END = (pd.Timestamp(t).timestamp() for t in ("2007-03-27 21:50", "2007-03-30 00:00"))
SPAN = END - START
GRID = np.arange(-120, 121, 10)
CLOCK = np.stack(np.meshgrid([0], GRID, GRID, GRID, indexing="ij"), -1).reshape(-1, 4)  # first tag is the reference
LAGS = np.arange(-240, 241, 10)
CELL = np.stack([(CLOCK[:, j] - CLOCK[:, i] + 240) // 10 for i, j in PAIRS])  # row of LAGS, per pair and clock setting
opt = dict(a.split("=") for a in sys.argv[2:])
N, KERNEL = int(opt.get("slides", 1999)), opt.get("kernel", "gauss")
ORIGIN = START if opt.get("origin", "start") == "start" else START // 86400 * 86400
RING = opt.get("slide", "open") == "ring"
SOFT = {"gauss": lambda d: np.exp(-(d / 15) ** 2 / 2), "flat": lambda d: d <= 15.0, "tri": lambda d: np.clip(1 - d / 15, 0, 1)}[KERNEL]


def read(folder):
    """Departures and arrivals (s) of each whale over its whole record: runs of samples below 10 m that reach 200 m."""
    parts = []
    names = ["individual-local-identifier", "timestamp", "bar:barometric-depth"]
    with zipfile.ZipFile(folder + "/accessory.csv.zip") as z, z.open("Sperm whales Gulf of California 2007-2008-accessory.csv") as f:
        for c in pd.read_csv(f, usecols=names, dtype={names[0]: str, names[1]: str}, chunksize=2_000_000):
            c = c[c[names[0]].isin(WHALES) & c[names[1]].str.startswith(("2007-03", "2007-04-0")) & c[names[2]].notna()]
            parts.append(pd.DataFrame({"w": c[names[0]], "t": pd.to_datetime(c[names[1]]).astype("datetime64[ms]").astype("int64") / 1e3, "d": -c[names[2]]}))
    data, out = pd.concat(parts), []
    for w in WHALES:
        g = data[data.w == w].drop_duplicates("t").sort_values("t")
        t, d = g.t.to_numpy(), g.d.to_numpy()
        run = np.cumsum(np.r_[True, np.diff((d > 10).astype(int)) != 0]) - 1  # number of the run each sample is in
        first, deepest = np.flatnonzero(np.r_[True, np.diff(run) > 0]), np.maximum.reduceat(d, np.flatnonzero(np.r_[True, np.diff(run) > 0]))
        k = np.flatnonzero(deepest > 200)
        k = k[(k > 0) & (k + 1 < len(first))]  # whole dives only
        out.append((t[first[k]], t[first[k + 1]]))
        inside = t[(t >= START) & (t < END)]
        print(w, "record starts", pd.Timestamp(t[0], unit="s"), "| longest gap in window", np.diff(inside).max(), "s | departures, arrivals in window", *[int(((e >= START) & (e < END)).sum()) for e in out[-1]])
    return out


def gaps(events, shift):
    """For each kind and pair: (times of the first whale's events, matrix of lags to all events of the second)."""
    def place(e, s):
        if RING:
            return np.sort((e[(e >= START) & (e < END)] - START + s) % SPAN + START)
        e = e + s
        return e[(e >= START) & (e < END)]
    ev = [[place(e, s) for e in both] for both, s in zip(events, shift)]
    return [[(ev[i][k], ev[j][k][None] - ev[i][k][:, None]) for i, j in PAIRS] for k in (0, 1)]


def score(g, hours=4):
    """Held-out counts within 30 s at fitted, mirrored and zero lags (per kind), and the clocks of each half."""
    soft, hits = np.zeros((2, 6, 49)), np.zeros((2, 2, 6, 49))
    for k in (0, 1):
        for p, (t, lag) in enumerate(g[k]):
            near = np.abs(lag[:, :, None] - LAGS).min(1)  # event x lag: distance to the nearest companion event
            half = ((t - ORIGIN) // (hours * 3600)).astype(int) % 2
            for h in (0, 1):
                soft[h, p] += SOFT(near[half == h]).sum(0)
                hits[h, k, p] = (near[half == h] <= 30).sum(0)
    best = [int(np.argmax(soft[h][np.arange(6)[:, None], CELL].sum(0))) for h in (0, 1)]
    row = np.arange(6)
    out = [sum(hits[1 - h][:, row, c].sum(1) for h, c in enumerate(cs)) for cs in ([CELL[:, b] for b in best], [48 - CELL[:, b] for b in best], [np.full(6, 24)] * 2)]
    return np.array(out), CLOCK[best]


def plain(g):
    """Nearest-companion events within 60 and 120 s, per kind; signs of the 60 to 120 s ones per pair."""
    near = [[lag[np.arange(len(t)), np.abs(lag).argmin(1)] for t, lag in kind] for kind in g]
    count = np.array([[sum((np.abs(x) <= m).sum() for x in kind) for m in (60, 120)] for kind in near])
    signs = [[(int(((x > 60) & (x <= 120)).sum()), int(((x < -60) & (x >= -120)).sum())) for x in kind] for kind in near]
    return count, signs


events = read(sys.argv[1])
rng = np.random.default_rng(20261222)
real = gaps(events, [0] * 4)
(seen, clocks), (count, signs) = score(real), plain(real)
slid = [gaps(events, rng.uniform(-2400, 2400, 4)) for _ in range(N)]
null = np.array([score(g)[0] for g in slid])
null_count = np.array([plain(g)[0] for g in slid])
print(opt, "clocks fitted on each half (s, first tag = 0):", clocks.tolist())
for name, s, z in [("both", seen.sum(1), null.sum(2)), ("departures", seen[:, 0], null[:, :, 0]), ("arrivals", seen[:, 1], null[:, :, 1])]:
    d, dz = s[0] - s[1], z[:, 0] - z[:, 1]
    print(f"{name}: fitted {s[0]:.0f} mirrored {s[1]:.0f} zero {s[2]:.0f} | chance {z.mean(0).round(2)} | difference {d:.0f}, chance {dz.mean():.2f}, p {(1 + (dz >= d).sum()) / (N + 1):.4f}")
for k, name in enumerate(("departures", "arrivals")):
    for m in (0, 1):
        z = null_count[:, k, m]
        print(f"{name} within {60 + 60 * m} s: {count[k, m]}, chance {z.mean():.1f}, p {(1 + (z >= count[k, m]).sum()) / (N + 1):.4f}")
    print("  60-120 s, (second whale later, first whale later):", {f"{WHALES[i][-3:]}-{WHALES[j][-3:]}": s for (i, j), s in zip(PAIRS, signs[k])}, "sum", np.sum(signs[k], 0).tolist())
