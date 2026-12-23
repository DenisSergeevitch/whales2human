"""T-866 independent check. Written separately from omnibus_granger.py and
does not import it. Recounts wearer gaps, events and bins from the S19A CSV
with plain loops, then refits M0-M3 with Newton (IRLS) instead of L-BFGS.
It must reproduce the primary date gains to within 0.001 bits.

    python3 -I experiments/omnibus_granger_check.py "$D/S19A/retag.csv"
"""
import csv
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right

import numpy as np

EXPECT = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAG_DATE = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
            "sw114b": "2014-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29",
            "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
            "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
            "sw090b": "2015-03-31"}
STEP, LIMIT, PEN = 0.25, 30.0, 1.0
EDGES = (0, 0.5, 1, 2, 4, 8, float("inf"))


def load(path):
    data = open(path, "rb").read()
    assert hashlib.sha256(data).hexdigest() == EXPECT, "checksum"
    groups = {}
    for line_no, r in enumerate(csv.DictReader(data.decode().splitlines()), 2):
        if r["Tag"] not in TAG_DATE or r["Focal"] not in ("0.0", "1.0"):
            continue
        n = int(float(r["nClicks"]))
        ici = [float(r["ICI%d" % i]) for i in range(1, min(n, 41))]
        good = n - 1 <= 40 and all(x > 0 for x in ici)
        length = sum(ici) if good else float(r["Duration"])
        t0 = float(r["TsTo"])
        groups.setdefault((r["Tag"], r["REC"]), []).append(
            (t0, line_no, t0 + length, n, length, r["Focal"] == "1.0"))
    return groups


def rows_for(groups):
    out = []  # (date, gap_id, y, haz[6], feats[14])
    gap_id = 0
    for (tag, rec), cs in groups.items():
        cs.sort()
        wear = [c for c in cs if c[5]]
        oth = [c for c in cs if not c[5]]
        o_start = [c[0] for c in oth]
        o_by_end = sorted(oth, key=lambda c: c[2])
        o_end = [c[2] for c in o_by_end]
        w_start = [c[0] for c in wear]
        for k in range(1, len(wear)):
            prev, nxt = wear[k - 1], wear[k]
            g = nxt[0] - prev[2]
            if not (0 < g <= LIMIT):
                continue
            pg = None
            if k > 1:
                x = prev[0] - wear[k - 2][2]
                if 0 < x <= LIMIT:
                    pg = x
            nb = int(g // STEP) + 1
            for j in range(nb):
                t = prev[2] + j * STEP
                el = j * STEP
                haz = [1.0 if EDGES[i] <= el < EDGES[i + 1] else 0.0 for i in range(6)]
                n60 = bisect_left(w_start, t) - bisect_left(w_start, t - 60.0)
                bfe = [math.log(prev[3]), math.log(max(prev[4], 1e-3)),
                       math.log(pg) if pg else 0.0, 0.0 if pg else 1.0, math.log1p(n60)]
                i_t = bisect_left(o_start, t)
                c30 = i_t - bisect_left(o_start, t - 30.0)
                inprog = 1.0 if any(c[2] > t for c in oth[:i_t]) else 0.0
                je = bisect_right(o_end, t) - 1
                since = t - o_end[je] if je >= 0 else float("inf")
                ends = [1.0 if lo <= since < hi else 0.0 for lo, hi in ((0, 1), (1, 2), (2, 4), (4, 8))]
                if je >= 0 and since < 30.0:
                    last = o_by_end[je]
                    form = [math.log(last[3]), math.log(max(last[4], 1e-3))]
                else:
                    form = [0.0, 0.0]
                afe = [math.log1p(c30), 1.0 if c30 == 0 else 0.0, inprog] + ends + form
                out.append((TAG_DATE[tag], gap_id, 1.0 if j == nb - 1 else 0.0, haz, bfe + afe))
            gap_id += 1
    return out, gap_id


def newton(H, X, y):
    mu = X.mean(0)
    sd = X.std(0)
    sd[sd == 0] = 1
    D = np.hstack([H, (X - mu) / sd])
    pen = np.r_[np.zeros(H.shape[1]), np.full(X.shape[1], PEN)]
    w = np.zeros(D.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-(D @ w)))
        grad = D.T @ (y - p) - pen * w
        hess = (D * (p * (1 - p))[:, None]).T @ D + np.diag(pen)
        step = np.linalg.solve(hess, grad)
        w += step
        if np.max(np.abs(step)) < 1e-10:
            break
    return w, mu, sd


def main():
    groups = load(sys.argv[1])
    data, ngaps = rows_for(groups)
    date = np.array([d for d, *_ in data])
    gid = np.array([g for _, g, *_ in data])
    y = np.array([v for _, _, v, *_ in data])
    H = np.array([h for *_, h, _ in data])
    F = np.array([f for *_, f in data])
    print(f"gaps {ngaps}, bins {len(y)}, events {int(y.sum())}")
    sets = {"M0": range(0, 5), "M1": range(0, 7), "M2": range(0, 12), "M3": range(0, 14)}
    ll = {m: np.zeros(ngaps) for m in sets}
    gdate = {}
    for g, d in zip(gid, date):
        gdate[g] = d
    days = sorted(set(date))
    for d in days:
        tr, te = date != d, date == d
        for m, idx in sets.items():
            X = F[:, list(idx)]
            w, mu, sd = newton(H[tr], X[tr], y[tr])
            eta = np.hstack([H[te], (X[te] - mu) / sd]) @ w
            np.add.at(ll[m], gid[te], (y[te] * eta - np.logaddexp(0, eta)) / math.log(2))
    gd = np.array([gdate[g] for g in range(ngaps)])
    for name, a, b in (("omnibus", "M3", "M0"), ("timing", "M2", "M1"), ("form", "M3", "M2"), ("slow", "M1", "M0")):
        per = [float((ll[a] - ll[b])[gd == d].mean()) for d in days]
        print(f"{name:8s} {a}-{b} mean {np.mean(per):+.4f}  " + " ".join(f"{x:+.4f}" for x in per))


if __name__ == "__main__":
    main()
