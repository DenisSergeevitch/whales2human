"""Separate NumPy recount of experiments/crowd_pause.py. Shares no code with it.

    python3 -I experiments/crowd_pause_check.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
"""
import csv, sys
import numpy as np

DEV = "sw106a sw114b sw119b sw061b sw078a sw085a sw090b".split()
rows = [r for r in csv.DictReader(open(sys.argv[1], newline="")) if r["Tag"] in DEV]
gaps = np.array([[float(r["ICI%d" % k]) for k in range(1, 41)] for r in rows])
nclick = np.array([int(r["nClicks"]) for r in rows])
gaps[np.arange(1, 41)[None, :] >= nclick[:, None]] = 0
start = np.array([float(r["TsTo"]) for r in rows]); length = gaps.sum(1); end = start + length
tag = np.array([r["Tag"] for r in rows]); role = np.array([r["Whale"] for r in rows])
kind = np.array(["" if "NOISE" in r["guy_coda_type"].upper() else r["guy_coda_type"].strip() for r in rows])
part = np.where(np.array([r["REC"] for r in rows]) == "sw061b00", np.digitize(start, [15000, 24000]).astype(str), "")
stream = np.char.add(np.char.add(tag, np.array([r["REC"] for r in rows])), part)
keep = (length > 0) & ~((tag == "sw106a") & (end >= 30655))
start, end, length, tag, role, kind, stream, gaps, nclick = (v[keep] for v in (start, end, length, tag, role, kind, stream, gaps, nclick))
same = lambda i, J: (nclick[J] == nclick[i]) & (np.abs(gaps[J] - gaps[i]).max(1) < .002)


def fit(X, y): return np.linalg.lstsq(np.asarray(X, float), np.asarray(y, float), rcond=None)[0]


def by_date(stat, days, draws=2000):
    """Date bootstrap with a different generator and seed; expect small differences from the scorer."""
    days = np.asarray(days); u = np.unique(days); where = {d: np.flatnonzero(days == d) for d in u}
    rng = np.random.default_rng(7)
    v = [stat(np.concatenate([where[d] for d in rng.choice(u, len(u))])) for _ in range(draws)]
    return np.percentile(v, [2.5, 97.5])


Y, C, M, Z, G, day = [], [], [], [], [], []
for i in range(len(start)):
    S = np.flatnonzero(stream == stream[i]); mine = S[(role[S] == role[i]) & (S != i)]; other = S[role[S] != role[i]]
    before, after = mine[end[mine] <= start[i]], mine[start[mine] >= start[i]]
    if not len(before) or not len(after): continue
    j = after[np.argmin(start[after])]
    wait, last = start[j] - end[i], start[i] - end[before].max()
    if not (0 < wait <= 30 and 0 < last <= 30): continue
    other = other[~same(i, other) & ~same(j, other)]
    k = len(set(role[other[(end[other] >= start[i] - 20) & (end[other] <= end[i])]]))
    m = len(set(role[other[(start[other] >= end[j]) & (start[other] <= end[j] + 20)]]))
    if k: Y.append(np.log(wait)); C.append(k > 1); M.append(m > 1); Z.append(np.log(last)); G.append(stream[i] + "|" + role[i]); day.append(tag[i])
G = np.array(G); u, n = np.unique(G, return_counts=True); ok = np.isin(G, u[n > 1])
Y, C, M, Z, G, day = (np.asarray(v)[ok] for v in (Y, C, M, Z, G, day))
# dummy variables for every role in every stream, instead of subtracting means
D = (G[:, None] == np.unique(G)[None, :]).astype(float); X = np.column_stack([C, Z, M, D])
b = fit(X, Y); print("cases", len(Y), "crowded", int(C.sum()), "cue %+.3f mirror %+.3f" % (b[0], b[2]))
hat = lambda v: v - D @ (D.T @ v / D.sum(0)); XX, YY = np.column_stack([hat(v.astype(float)) for v in (C, Z, M)]), hat(Y)
print("interval", by_date(lambda s: fit(np.column_stack([np.ones(len(s)), XX[s]]), YY[s])[1], day).round(3))
