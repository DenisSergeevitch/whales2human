"""Chosen after the score, from two reviews by separate agents. after.py DIR

They found that the planned p depends on where the four-hour blocks start and on the zero of the depth sensors, and that one pair leans one way.
"""
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import percentile_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gulf_clocks as m  # noqa: E402

STARTS = np.arange(0, 4, .5) * 3600
rng = np.random.default_rng(m.SEED + 2)


def corrected(folder):
    """As read(), with each tag's own surface reading (5th percentile over two hours) set to zero. Also breaks in the records."""
    z = zipfile.ZipFile(Path(folder) / "accessory.csv.zip")
    name = next(n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n)
    who, when, depth = "individual-local-identifier", "timestamp", "bar:barometric-depth"
    q = pd.concat([k[k[who].isin(m.GROUP)] for k in pd.read_csv(z.open(name), usecols=[who, when, depth], dtype={who: str}, chunksize=2_000_000)])
    out, zero, breaks = [], [], []
    for _, k in q.groupby(who):
        t = pd.to_datetime(k[when]).to_numpy().astype("datetime64[ms]").astype("int64") / 1000
        d = -k[depth].to_numpy(float)
        low = np.interp(np.arange(len(d)), np.arange(0, len(d), 20), percentile_filter(d[::20], 5, 361))
        use = (t >= m.START) & (t < m.STOP)
        zero.append((np.median(low[use]), low[use].min(), low[use].max()))
        breaks.append([(float(round((t[i] - m.START) / 3600, 1)), int(t[i + 1] - t[i])) for i in np.flatnonzero(np.diff(t) != 1)])
        d = d - low
        e = np.flatnonzero(np.diff(np.r_[0, (d >= 10).astype(int), 0]))
        run = [(a, b) for a, b in zip(e[::2], e[1::2]) if a > 60 and b < len(d) and d[a:b].max() >= 200]
        out.append(tuple(t[[r[s] for r in run]] for s in (0, 1)))
    return out, zero, breaks


def all_lags(ev, move, pairs=range(6)):
    """signed lags, pair and time of the first-named whale's event, for lags up to 300 s"""
    G, P, T = [], [], []
    for kind in range(2):
        for p in pairs:
            i, j = m.PAIRS[p]
            a, b = ev[i][kind] + move[i], ev[j][kind] + move[j]
            a = a[(a >= m.START) & (a < m.STOP)]
            g = b[None] - a[:, None]
            r, c = np.nonzero(abs(g) <= 300)
            G.append(g[r, c]), P.append(np.full(len(r), p)), T.append(a[r] - m.START)
    return map(np.concatenate, (G, P, T))


def averaged(ev, move=(0, 0, 0, 0)):
    """the planned score for each of eight starts of the blocks: fitted, mirrored, zero"""
    g, p, t = all_lags(ev, move)
    d = g[:, None] - m.LAG[None]
    soft, hard = np.exp(-.5 * (d / m.SOFT) ** 2), abs(d) <= m.NEAR
    out = np.zeros((len(STARTS), 3))
    for n, s in enumerate(STARTS):
        half = ((t + s) // m.BLOCK).astype(int) % 2
        for f in range(2):
            S = np.array([soft[(half == f) & (p == k)].sum(0) for k in range(6)])
            H = np.array([hard[(half != f) & (p == k)].sum(0) for k in range(6)])
            q = m.IDX[:, sum(S[k][m.IDX[k]] for k in range(6)).argmax()]
            out[n] += H[range(6), q].sum(), H[range(6), 48 - q].sum(), H[:, 24].sum()
    return out


def lean(ev, move=(0, 0, 0, 0)):
    """per pair, departures and arrivals within 120 s: second-named whale later minus earlier"""
    g, p, _ = all_lags(ev, move)
    g, p = g[abs(g) <= 120], p[abs(g) <= 120]
    return np.array([[(g[p == k] > 0).sum(), (g[p == k] < 0).sum()] for k in range(6)])


def near(ev, kind, s, move=(0, 0, 0, 0)):
    n = 0
    for i, j in m.PAIRS:
        a, b = ev[i][kind] + move[i], ev[j][kind] + move[j]
        a = a[(a >= m.START) & (a < m.STOP)]
        n += (abs(b[None] - a[:, None]).min(1) <= s).sum()
    return n


raw = m.read(sys.argv[1])
fixed, zero, breaks = corrected(sys.argv[1])
print("what each tag reads at the surface, m, median (lowest to highest): " + ", ".join(f"{w} {a:.0f} ({b:.0f} to {c:.0f})" for w, (a, b, c) in zip(m.GROUP, zero)))
print("breaks in the records, hours from the start of the window and seconds lost: " + ", ".join(f"{w} {b}" for w, b in zip(m.GROUP, breaks) if b))
for name, ev in (("depth as published", raw), ("depth with each tag's surface at zero", fixed)):
    print(name)
    real, null = averaged(ev), np.array([averaged(ev, m.slide(rng)) for _ in range(999)])
    each = [(1 + (null[:, n, 0] - null[:, n, 1] >= real[n, 0] - real[n, 1]).sum()) / 1000 for n in range(len(STARTS))]
    print("  p for each start of the blocks, half an hour apart: " + ", ".join(f"{p:.2f}" for p in each))
    real, null = real.mean(0), null.mean(1)
    d = null[:, 0] - null[:, 1]
    print(f"  averaged over eight block starts: fitted {real[0]:.1f}, mirrored {real[1]:.1f}, zero {real[2]:.1f}; slid {null[:, 0].mean():.1f}, {null[:, 1].mean():.1f}, {null[:, 2].mean():.1f}; p {(1 + (d >= real[0] - real[1]).sum()) / 1000:.3f}")
    moves = [m.slide(rng) for _ in range(1999)]
    for kind, what in enumerate(("departures", "arrivals")):
        row = []
        for s in (60, 120):
            n, c = near(ev, kind, s), np.array([near(ev, kind, s, v) for v in moves])
            row.append(f"within {s} s {n} against {c.mean():.1f}, p {(1 + (c >= n).sum()) / 2000:.4f}")
        print(f"  {what}: " + "; ".join(row))
    x, c = lean(ev), np.array([lean(ev, v) for v in moves])
    z = abs(c[:, :, 0] - c[:, :, 1])
    print("  second-named whale later : earlier, within 120 s: " + ", ".join(f"{m.GROUP[i][-3:]}/{m.GROUP[j][-3:]} {a}:{b}" for (i, j), (a, b) in zip(m.PAIRS, x)))
    gap = abs(x[:, 0] - x[:, 1])
    print(f"  the largest lean is {gap.max()}; as large in any of the six pairs of slid records: p {(1 + (z.max(1) >= gap.max()).sum()) / 2000:.3f}")
print("without the pair 4405841 and 4405963, depth with each tag's surface at zero")
for kind, what in enumerate(("departures", "arrivals")):
    keep = [p for p in m.PAIRS if p != (1, 3)]
    def some(s, move=(0, 0, 0, 0)):
        old, m.PAIRS = m.PAIRS, keep
        try:
            return near(fixed, kind, s, move)
        finally:
            m.PAIRS = old
    row = []
    for s in (60, 120):
        n, c = some(s), np.array([some(s, v) for v in moves])
        row.append(f"within {s} s {n} against {c.mean():.1f}, p {(1 + (c >= n).sum()) / 2000:.4f}")
    print(f"  {what}: " + "; ".join(row))
# If 963's clock were late against 841's, 963 should also be late against 841 when both are measured from 837.
g, p, _ = all_lags(fixed, (0, 0, 0, 0))
for k, n in ((0, "837 to 841"), (2, "837 to 963"), (4, "841 to 963")):
    h = np.histogram(g[p == k], np.arange(-300, 301, 60))[0]
    print(f"  lags {n}, by minute from -5 to +5: {h.tolist()}")
