"""Separate NumPy recount of experiments/matched_start.py. Shares no code with it.

    python3 -I experiments/matched_start_check.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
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
    Y, X, day, left = [], [], [], []
    for s in np.unique(stream):
        S = np.flatnonzero(stream == s); S = S[np.argsort(start[S], kind="stable")]
        quiet = start[S][1:] - np.maximum.accumulate(end[S])[:-1] > 30
        for e in np.split(S, np.flatnonzero(quiet) + 1):
            if mirror: e = e[::-1][np.argsort(-end[e[::-1]], kind="stable")]
            j = np.flatnonzero(role[e] != role[e[0]])
            if not len(j) or not kind[e[0]] or not kind[e[j[0]]] or same(e[0], e[j[:1]])[0]: continue
            a, b = kind[e[0]], kind[e[j[0]]]; n = len(e) - 1 - j[0]
            Y.append(np.log1p(n)); X.append([1, a == b, a == "1+1+3", b == "1+1+3"]); day.append(tag[e[0]]); left.append(n)
    X, Y, left = np.array(X, float), np.array(Y), np.array(left); m = X[:, 1] == 1
    print("backwards" if mirror else "forwards ", "matched %d different %d cue %+.3f" % (m.sum(), (~m).sum(), fit(X, Y)[1]))
    if not mirror:
        def stat(s): return fit(X[s], Y[s])[1] if np.linalg.matrix_rank(X[s]) == 4 else np.nan
        print("medians left", np.median(left[m]), np.median(left[~m]))
        days = np.array(day); u = np.unique(days); rng = np.random.default_rng(7)
        v = [stat(np.concatenate([np.flatnonzero(days == d) for d in rng.choice(u, len(u))])) for _ in range(2000)]
        print("interval", np.nanpercentile(v, [2.5, 97.5]).round(3), "usable draws", int(np.isfinite(v).sum()))
