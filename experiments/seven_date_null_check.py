"""Separate recount of #253 and #254 for seven_date_null.py. Imports no project code.

python -I experiments/seven_date_null_check.py PATH/sperm-whale-dialogues.csv
Own CSV parsing, case rules, solvers and random draws. Needs NumPy.
"""
import csv
import sys
import numpy as np

TAGS = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
DRAWS = 400

rows = {}
with open(sys.argv[1], newline="", encoding="utf-8-sig") as fh:
    for line, d in enumerate(csv.DictReader(fh), 2):
        if d["REC"][:6] in TAGS:
            g = np.array([float(d["ICI%d" % i]) for i in range(1, int(d["nClicks"]))])
            t = float(d["TsTo"])
            rows.setdefault(d["REC"], []).append((t, line, d["Whale"], g, t + sum(g.tolist())))
for v in rows.values():
    v.sort(key=lambda r: (r[0], r[1]))


def ok(g, least):
    return len(g) + 1 >= least and (g > 0).all() and (g <= 1).all()


def size(g):
    return int(np.searchsorted([4, 5, 6, 10], len(g) + 1, side="right"))


def history(v, r, at):
    before = [o[0] for o in v if o[2] != r[2] and o[0] < r[0]]
    gap = min(60., at - before[-1]) if before else 60.
    return [np.log1p(gap), sum(b >= at - 30 for b in before),
            sum(o[2] == r[2] and at - 30 <= o[0] < r[0] for o in v)]


def slow(g):
    return np.log(g[-1] / np.median(g[:-1]))


def cases(which):
    X, f, y, tag, k = [], [], [], [], []
    for rec, v in sorted(rows.items()):
        for r in v:
            t, _, who, g, end = r
            other = [o for o in v if o[2] != who]
            if not ok(g, 4 if which == 253 else 3):
                continue
            if which == 254:
                if any(t <= o[0] <= end or (o[0] < end < o[4]) for o in other) or end + 2 > v[-1][0]:
                    continue
                X.append(history(v, r, end) + [size(g) == j for j in range(5)])
                f.append(-np.log(sum(g.tolist()) / len(g)))
                y.append(any(end < o[0] <= end + 2 for o in other))
            else:
                if any(o[0] <= end and o[4] > t for o in other):
                    continue
                nxt = [o for o in other if end < o[0] <= end + 10]
                if not nxt:
                    continue
                a = nxt[0]
                own = [o for o in v if o[2] == a[2] and t - 60 <= o[0] < t]
                if not own or not ok(own[-1][3], 4) or not ok(a[3], 4):
                    continue
                X.append([slow(own[-1][3])] + history(v, r, t) + [np.log(a[0] - end)])
                f.append(slow(g))
                y.append(slow(a[3]))
            tag.append(rec[:6])
            k.append(size(g))
    return [np.array(a, float) for a in (X, f, y)] + [np.array(tag), np.array(k)]


def predict(A, y, B, binary):
    mu, sd = A.mean(0), A.std(0)
    sd = np.where(sd == 0, 1, sd)
    A, B = (np.c_[np.ones(len(M)), (M - mu) / sd] for M in (A, B))
    ridge = np.eye(A.shape[1])[1:]
    if not binary:  # ridge as extra least-squares rows
        w = np.linalg.lstsq(np.r_[A, ridge], np.r_[y, np.zeros(len(ridge))], rcond=None)[0]
        return B @ w
    w = np.zeros(A.shape[1])
    for _ in range(40):  # reweighted augmented least squares
        eta = A @ w
        p = 1 / (1 + np.exp(-eta))
        s = np.sqrt(p * (1 - p))
        z = eta + (y - p) / (p * (1 - p))
        new = np.linalg.lstsq(np.r_[A * s[:, None], ridge], np.r_[z * s, np.zeros(len(ridge))], rcond=None)[0]
        done, w = abs(new - w).max() < 1e-9, new
        if done:
            break
    return 1 / (1 + np.exp(-B @ w))


for which in (253, 254):
    X, f, y, tag, k = cases(which)
    binary = which == 254
    folds = [(tag != t, tag == t) for t in TAGS]
    base = [((predict(X[a], y[a], X[b], binary) - y[b]) ** 2).mean() for a, b in folds]

    def gains(cue):
        A = np.c_[X, cue]
        return np.array([q - ((predict(A[a], y[a], A[b], binary) - y[b]) ** 2).mean() for q, (a, b) in zip(base, folds)])
    rng = np.random.default_rng(20261222 + which)

    def shuffled():
        c = f.copy()
        for t in TAGS:
            for j in range(5):
                i = np.flatnonzero((tag == t) & (k == j))
                c[i] = f[rng.permutation(i)]
        return c
    real = gains(f)
    s = np.mean([(gains(shuffled()) > 0).sum() >= 5 for _ in range(DRAWS)])
    n = np.mean([(gains(rng.standard_normal(len(f))) > 0).sum() >= 5 for _ in range(DRAWS)])
    print(f"#{which}: {len(f)} cases, real {(real > 0).sum()}/7, gain {real.mean():+.5f}, "
          f"useless cue wins >=5: shuffle {s:.1%}, noise {n:.1%} ({DRAWS} draws each)")
