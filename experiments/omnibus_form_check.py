"""T-896 independent check. Separately written; does not import omnibus_form.py.
Recounts opportunities, heard cues, placebo cues and classes with plain loops
and refits the multinomial models by Newton's method instead of L-BFGS.
Must match the primary date gains within 0.001 bits.

    python -I experiments/omnibus_form_check.py "$D/S19A/retag.csv"
"""
import csv
import hashlib
import math
import sys

import numpy as np

EXPECT = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAY = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
       "sw114b": "2014-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29",
       "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
       "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
       "sw090b": "2015-03-31"}
NC = 6


def klass(n):
    if n <= 3:
        return 0
    if n >= 8:
        return 5
    return n - 3


def hot(c):
    return [1.0 if c == i else 0.0 for i in range(NC)]


def main():
    blob = open(sys.argv[1], "rb").read()
    assert hashlib.sha256(blob).hexdigest() == EXPECT
    by = {}
    for ln, r in enumerate(csv.DictReader(blob.decode().splitlines()), 2):
        if r["Tag"] not in DAY or r["Focal"] not in ("0.0", "1.0"):
            continue
        n = int(float(r["nClicks"]))
        gaps = [float(r["ICI%d" % i]) for i in range(1, min(n, 41))]
        full = n - 1 <= 40 and all(x > 0 for x in gaps)
        d = sum(gaps) if full else float(r["Duration"])
        t = float(r["TsTo"])
        by.setdefault((r["Tag"], r["REC"]), []).append((t, ln, t + d, n, d, r["Focal"] == "1.0"))
    rows, ys, days = [], [], []
    with_cue = 0
    for key, cs in by.items():
        cs.sort()
        w = [c for c in cs if c[5]]
        o = [c for c in cs if not c[5]]
        for k in range(1, len(w)):
            a, b = w[k - 1], w[k]
            gap = b[0] - a[2]
            if not 0 < gap <= 30.0:
                continue
            a2 = w[k - 2] if k > 1 else None
            x = hot(klass(a[3])) + (hot(klass(a2[3])) if a2 else [0.0] * NC) + \
                [0.0 if a2 else 1.0, math.log(gap), math.log(max(a[4], 1e-3))]
            n60 = 0
            cue = None
            nxt = None
            for c in o:
                if b[0] - 60.0 <= c[0] < b[0]:
                    n60 += 1
                if a[2] < c[2] < b[0] and (cue is None or (c[2], c[1]) > (cue[2], cue[1])):
                    cue = c
                if b[0] < c[0] <= b[0] + 30.0 and (nxt is None or (c[0], c[1]) < (nxt[0], nxt[1])):
                    nxt = c
            slow = [math.log1p(n60), 0.0 if cue else 1.0]
            if cue:
                with_cue += 1
                heard = hot(klass(cue[3])) + [math.log(max(cue[4], 1e-3)), float(klass(cue[3]) == klass(a[3])),
                                              math.log(max(b[0] - cue[2], 1e-3))]
            else:
                heard = [0.0] * (NC + 3)
            if nxt:
                plac = hot(klass(nxt[3])) + [math.log(max(nxt[4], 1e-3)), float(klass(nxt[3]) == klass(a[3])),
                                             math.log(max(nxt[0] - b[0], 1e-3)), 0.0]
            else:
                plac = [0.0] * (NC + 3) + [1.0]
            rows.append((x, slow, heard, plac))
            ys.append(klass(b[3]))
            days.append(DAY[key[0]])
    y = np.array(ys)
    days = np.array(days)
    print(f"opportunities {len(y)}, with heard cue {with_cue}; classes " +
          " ".join(str(int((y == i).sum())) for i in range(NC)))
    X = {"M0": np.array([r[0] for r in rows]),
         "M1": np.array([r[0] + r[1] for r in rows]),
         "M2": np.array([r[0] + r[1] + r[2] for r in rows]),
         "P": np.array([r[0] + r[1] + r[3] for r in rows])}
    ll = {m: np.zeros(len(y)) for m in X}
    for d in sorted(set(days)):
        tr, te = days != d, days == d
        for m, M in X.items():
            mu = M[tr].mean(0)
            sd = M[tr].std(0)
            sd[sd == 0] = 1
            Ztr = np.hstack([np.ones((tr.sum(), 1)), (M[tr] - mu) / sd])
            Zte = np.hstack([np.ones((te.sum(), 1)), (M[te] - mu) / sd])
            p = Ztr.shape[1]
            lam = np.tile(np.r_[1e-3, np.ones(p - 1)], NC - 1)
            beta = np.zeros((NC - 1) * p)
            Y = np.eye(NC)[y[tr]][:, 1:]
            for _ in range(200):
                B = beta.reshape(NC - 1, p)
                E = np.hstack([np.zeros((len(Ztr), 1)), Ztr @ B.T])
                E -= E.max(1, keepdims=True)
                Pm = np.exp(E)
                Pm /= Pm.sum(1, keepdims=True)
                Pk = Pm[:, 1:]
                grad = ((Y - Pk).T @ Ztr).ravel() - lam * beta
                Hs = np.zeros(((NC - 1) * p, (NC - 1) * p))
                for i in range(NC - 1):
                    for j in range(NC - 1):
                        wgt = Pk[:, i] * ((i == j) - Pk[:, j])
                        Hs[i * p:(i + 1) * p, j * p:(j + 1) * p] = (Ztr * wgt[:, None]).T @ Ztr
                Hs += np.diag(lam)
                step = np.linalg.solve(Hs, grad)

                def obj(bv):
                    Ev = np.hstack([np.zeros((len(Ztr), 1)), Ztr @ bv.reshape(NC - 1, p).T])
                    lv = np.sum(Ev[np.arange(len(Ztr)), y[tr]] - np.logaddexp.reduce(Ev, axis=1))
                    return -lv + 0.5 * np.sum(lam * bv ** 2)

                f0, t = obj(beta), 1.0
                while obj(beta + t * step) > f0 and t > 1e-8:  # step halving
                    t /= 2
                beta += t * step
                if np.abs(t * step).max() < 1e-10:
                    break
            B = beta.reshape(NC - 1, p)
            E = np.hstack([np.zeros((len(Zte), 1)), Zte @ B.T])
            lse = np.logaddexp.reduce(E, axis=1)
            ll[m][te] = (E[np.arange(len(Zte)), y[te]] - lse) / math.log(2)
    for name, a, b in (("primary", "M2", "M1"), ("omnibus", "M2", "M0"), ("placebo", "P", "M1"), ("slow", "M1", "M0")):
        per = [float((ll[a] - ll[b])[days == d].mean()) for d in sorted(set(days))]
        print(f"{name:8s} {a}-{b} mean {np.mean(per):+.4f}  " + " ".join(f"{v:+.4f}" for v in per))


if __name__ == "__main__":
    main()
