"""Independent recount for experiments/rubato.py (written separately, NumPy).

Rebuilds the development opportunities with a different algorithm
(per-role index arrays and searchsorted instead of list scans), refits the
joint and cue-only models with numpy.linalg.lstsq, and prints descriptive
sign counts and the largest-date influence. It imports nothing from
rubato.py. Same input, same checksum.

    python3 -I experiments/rubato_check.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
"""

import csv
import hashlib
import sys

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b"]
BUF, WIN = 0.5, 15.0


def main(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "checksum"
    rows = list(csv.reader(raw.decode("utf-8").splitlines()))
    h = {k: i for i, k in enumerate(rows[0])}
    ici = [h["ICI%d" % k] for k in range(1, 41)]
    ops = []
    for tag in DEV:
        recs = {}
        for rn, r in enumerate(rows[1:], start=2):
            if r[h["Tag"]] != tag:
                continue
            n = int(r[h["nClicks"]])
            g = np.array([float(r[c]) for c in ici])[: n - 1]
            recs.setdefault(r[h["REC"]], []).append(
                (float(r[h["TsTo"]]), rn, r[h["Whale"]], r[h["guy_coda_type"]], n, g))
        for rec, cs in recs.items():
            cs.sort(key=lambda c: (c[0], c[1]))
            st = np.array([c[0] for c in cs])
            du = np.array([c[5].sum() for c in cs])
            en = st + du
            role = np.array([c[2] for c in cs])
            typ = np.array([c[3] for c in cs])
            for j in range(len(cs)):
                B = role[j]
                prev = np.nonzero(role[:j] == B)[0]
                if len(prev) == 0:
                    continue
                i0 = prev[-1]
                T = typ[j]
                if typ[i0] != T or not (0 < st[j] - st[i0] <= WIN):
                    continue
                past = np.nonzero((role != B) & (typ == T) & (st >= st[i0]) & (en <= st[j] - BUF))[0]
                if len(past) == 0:
                    continue
                k1 = past[np.lexsort(([cs[k][1] for k in past], en[past]))[-1]]
                if cs[k1][4] == cs[i0][4] and np.all(np.abs(cs[k1][5] - cs[i0][5]) < 0.002):
                    continue
                A = role[k1]
                fut = np.nonzero((role == A) & (typ == T) & (st >= st[j]) & (st < en[j]))[0]
                if len(fut) == 0:
                    continue
                k2 = fut[0]
                if cs[k2][4] == cs[j][4] and np.all(np.abs(cs[k2][5] - cs[j][5]) < 0.002):
                    continue
                hist = [k for k in prev[:-1] if typ[k] == T and st[i0] - st[k] <= 60.0][-3:]
                m = du[i0] - du[hist].mean() if hist else 0.0
                ops.append((tag, T, B, du[j] - du[i0], du[k1] - du[i0], du[k2] - du[i0], m, du[i0],
                            du[j], du[k1], du[k2], cs[j][1]))
    print("opportunities", len(ops))
    tags = np.array([o[0] for o in ops])
    T = np.array([o[1] for o in ops])
    y, xP, xF, m, d0 = (np.array([o[k] for o in ops]) for k in (3, 4, 5, 6, 7))
    mu = {t: d0[T == t].mean() for t in set(T)}
    z = d0 - np.array([mu[t] for t in T])

    def fit(mask):
        X = np.column_stack([np.ones(mask.sum()), m[mask], z[mask], xP[mask], xF[mask]])
        bj = np.linalg.lstsq(X, y[mask], rcond=None)[0]
        bc = np.linalg.lstsq(X[:, :4], y[mask], rcond=None)[0]
        return bj[3], bj[4], bj[3] - bj[4], bc[3]

    allm = np.ones(len(ops), bool)
    print("joint betaP %.4f betaF %.4f delta %.4f | betaP alone %.4f" % fit(allm))
    b1, a1, a2 = (np.array([o[k] for o in ops]) for k in (8, 9, 10))
    print("mean |b1-a1| %.4f  mean |b1-a2| %.4f" % (np.abs(b1 - a1).mean(), np.abs(b1 - a2).mean()))
    closer = int((np.abs(b1 - a1) < np.abs(b1 - a2)).sum())
    print("b1 closer to heard cue a1 than to overlapping control a2: %d of %d" % (closer, len(ops)))
    sp = int((np.sign(y) == np.sign(xP)).sum())
    sf = int((np.sign(y) == np.sign(xF)).sum())
    print("sign(y) agrees with sign(xP) %d, with sign(xF) %d, of %d" % (sp, sf, len(ops)))
    for t in sorted(set(tags)):
        print("  %s n=%d" % (t, (tags == t).sum()))
    for t in ("sw061b", "sw085a", "sw090b"):
        print("without %s: betaP %.4f betaF %.4f delta %.4f | betaP alone %.4f" % ((t,) + fit(tags != t)))
    wear = np.array([o[2] == "1" for o in ops])
    print("listener is role 1 in %d, other roles in %d" % (wear.sum(), (~wear).sum()))


if __name__ == "__main__":
    main(sys.argv[1])
