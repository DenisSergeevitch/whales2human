"""Separate NumPy recount of experiments/repeat_dose.py. Shares no code with it.

    python3 -I experiments/repeat_dose_check.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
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


for mirror in (False, True):
    Y, X, day = [], [], []
    for i in np.flatnonzero(kind != ""):
        S = np.flatnonzero(stream == stream[i]); other = S[role[S] != role[i]]
        own = S[(role[S] == role[i]) & (S != i) & (kind[S] != "") & (end[S] <= start[i]) & (end[S] >= start[i] - 30)]
        if not len(own): continue
        mine = kind[own[np.argmax(end[own])]]
        if mirror: near = other[(start[other] >= end[i] + .5) & (start[other] <= end[i] + 15)]
        else: near = other[(end[other] >= start[i] - 15) & (end[other] <= start[i] - .5)]
        if not len(near): continue
        a = near[np.argmin(start[near])] if mirror else near[np.argmax(end[near])]
        if kind[a] in ("", mine) or same(i, np.array([a]))[0]: continue
        A = S[(role[S] == role[a]) & (kind[S] != "")]
        A = A[(start[A] >= end[a]) & (start[A] <= end[a] + 15)] if mirror else A[(end[A] <= start[a]) & (end[A] >= start[a] - 15)]
        if not len(A): continue
        a2 = A[np.argmin(start[A])] if mirror else A[np.argmax(end[A])]
        ref = kind[(tag == tag[i]) & (kind != "") & (np.abs(start - start[i]) > 60)]
        if len(ref) < 10: continue
        Y.append(kind[i] == kind[a]); X.append([1, kind[a2] == kind[a], np.mean(ref == kind[a]), np.mean(ref == mine)]); day.append(tag[i])
    X, Y = np.array(X, float), np.array(Y, float); rep = X[:, 1] == 1
    print("mirror" if mirror else "heard ", "repeated %d/%d changed %d/%d cue %+.3f" % (Y[rep].sum(), rep.sum(), Y[~rep].sum(), (~rep).sum(), fit(X, Y)[1]))
    if not mirror: print("interval", by_date(lambda s: fit(X[s], Y[s])[1], day).round(3))
