"""Independent recount for experiments/two-back (written separately from run.py, no shared code).

Rebuilds the S19A development rows and the S04 test rows from the source files, refits the rival,
cue and t-3 placebo models, and recomputes G, the file bootstrap, the per-tag gains, the placebo
comparison and the verdict.
Usage: python3 -I check.py RETAG.csv S04_DIR
"""
import sys, os, math
import numpy as np
import pandas as pd
import xlrd
from scipy.optimize import minimize

retag, mayd = sys.argv[1], sys.argv[2]
DEVD = {"16-04-2014", "24-04-2014", "29-04-2014", "02-03-2015", "19-03-2015", "26-03-2015", "31-03-2015"}
KEEP = {"sw140a": [2, 3, 15, 16], "sw140b": [11, 12, 13, 14, 25], "sw143a": [1, 2, 3, 4, 5, 6, 7, 9]}


def lab(n):  # 0..8 for 3..10, 11+; -1 for <3
    return -1 if n < 3 else min(n, 11) - 3


# ---- S19A development wearer sequences
df = pd.read_csv(retag)
df["d"] = df["Date"].astype(str).str.replace("מרץ", "03").str.replace("מאי", "05")
df["d"] = df["d"].map(lambda s: "%02d-%02d-%s" % (int(s.split("-")[0]), int(s.split("-")[1]), s.split("-")[2]))
icis = ["ICI%d" % i for i in range(1, 41) if "ICI%d" % i in df.columns]
w = df[df["Focal"] == 1].copy()
# disputed credits: same date, other tag, equal clicks, all gaps within 2 ms
bad = set()
for (d, n), g in w[w.nClicks >= 2].groupby(["d", "nClicks"]):
    arr = g[icis[: n - 1]].to_numpy(float); tags = g["Tag"].to_numpy(); ix = g.index.to_numpy()
    for i in range(len(g)):
        for j in range(i + 1, len(g)):
            if tags[i] != tags[j] and np.all(np.abs(arr[i] - arr[j]) <= 0.002):
                bad.add(ix[i]); bad.add(ix[j])
nanrows = df[df["Focal"].isna()]


TALLY = {}


def tick(k):
    TALLY[k] = TALLY.get(k, 0) + 1


def rows_from(seq, tag_of, nan_times=None):
    """seq: list of (index, time, nclicks) of one record sorted by time."""
    out = []
    for _ in seq:
        tick("wearer")
    for _ in range(min(2, len(seq))):
        tick("fewer than 2 earlier")
    for j in range(2, len(seq)):
        i0, t0, n0 = seq[j]; i1, t1, n1 = seq[j - 1]; i2, t2, n2 = seq[j - 2]
        if min(n0, n1, n2) < 3:
            tick("<3 clicks"); continue
        if not (0 < t0 - t1 <= 120 and 0 < t1 - t2 <= 120):
            tick("gap rule"); continue
        if nan_times is not None and np.any((nan_times > t2) & (nan_times < t0)):
            tick("missing Focal between"); continue
        if i0 in bad or i1 in bad or i2 in bad:
            tick("disputed"); continue
        tick("scored")
        prev = [lab(s[2]) for s in seq[:j] if s[2] >= 3]
        rec5 = [lab(s[2]) for s in seq[max(0, j - 6): j - 1] if s[2] >= 3]
        l3 = lab(seq[j - 3][2]) if j >= 3 and seq[j - 3][2] >= 3 else None
        out.append(dict(y=lab(n0), a=lab(n1), b=lab(n2), c=l3, gap=t0 - t1, prev=prev, rec5=rec5, grp=tag_of))
    return out


print("recount S19A disputed rows flagged: %d; tags spanning >1 date: %d" % (len(bad), int((w.groupby("Tag")["d"].nunique() > 1).sum())))
dev, later = [], []
for tag, g in w.groupby("Tag"):
    g = g.sort_values("TsTo")
    nt = nanrows[nanrows.Tag == tag]["TsTo"].to_numpy(float)
    rr = rows_from(list(zip(g.index, g.TsTo.astype(float), g.nClicks.astype(int))), tag, nt)
    (dev if g["d"].iloc[0] in DEVD else later).extend(rr)
print("recount S19A tally:", TALLY, "dev", len(dev), "later", len(later))
TALLY.clear()

# ---- S04 (post hoc after review: also screen sw140a vs sw140b for codas credited to both wearers)
test, mayseq = [], {}
for tg, nums in KEEP.items():
    for k in nums:
        fn = "%s_Coda_%d" % (tg, k)
        sh = xlrd.open_workbook(os.path.join(mayd, fn + ".xls")).sheet_by_name("Sheet1")
        seq = []
        for r in range(1, sh.nrows):
            v = sh.row_values(r)
            t = [x for x in v[4:] if isinstance(x, float)]
            if t and v[1] == 1:
                seq.append(((fn, r), t[0], len(t), np.diff(t)))
        mayseq[fn] = sorted(seq, key=lambda s: s[1])
A = [s for f, q in mayseq.items() if f.startswith("sw140a") for s in q]
B = [s for f, q in mayseq.items() if f.startswith("sw140b") for s in q]
for x in A:
    for y in B:
        if x[2] == y[2] and x[2] >= 2 and np.all(np.abs(x[3] - y[3]) <= 0.002):
            bad.add(x[0]); bad.add(y[0])
print("recount S04 sw140a/sw140b disputed rows flagged:", sum(1 for s in A + B if s[0] in bad))
for fn, seq in mayseq.items():
    for row in rows_from([s[:3] for s in seq], fn[:6]):
        row["file"] = fn; test.append(row)
print("recount S04 tally:", TALLY)

share = np.bincount([r["y"] for r in dev], minlength=9) + 0.5
share = share / share.sum()


def feats(rows, mode):
    n = len(rows); F = []
    for r in rows:
        z = math.log(min(max(r["gap"], 0.3), 120)) - 1.5
        M = np.zeros((9, 16 + 4 + (1 if mode else 0)))
        for k in range(1, 9):
            M[k, k - 1] = 1; M[k, 8 + k - 1] = z
        M[r["a"], 16] = 1; M[r["a"], 17] = z
        cnt = np.bincount(r["prev"], minlength=9)
        M[:, 18] = np.log((cnt + 2 * share) / (len(r["prev"]) + 2))
        if r["rec5"]:
            M[:, 19] = np.bincount(r["rec5"], minlength=9) / len(r["rec5"])
        if mode == "two":
            M[r["b"], 20] = 1
        if mode == "three":
            M[r["c"], 20] = 1
        F.append(M)
    return np.array(F)


def train(rows, mode):
    X = feats(rows, mode); y = np.array([r["y"] for r in rows]); pen = np.r_[np.zeros(8), np.ones(X.shape[2] - 8)]

    def f(b):
        s = np.einsum("nkf,f->nk", X, b); mx = s.max(1); ls = mx + np.log(np.exp(s - mx[:, None]).sum(1))
        P = np.exp(s - ls[:, None]); Y = np.eye(9)[y]
        return -(s[np.arange(len(y)), y] - ls).sum() + 0.5 * (pen * b * b).sum(), -np.einsum("nk,nkf->f", Y - P, X) + pen * b
    return minimize(f, np.zeros(X.shape[2]), jac=True, method="L-BFGS-B", options={"maxiter": 5000}).x


def ll2(rows, mode, b):
    X = feats(rows, mode); y = np.array([r["y"] for r in rows])
    s = np.einsum("nkf,f->nk", X, b); mx = s.max(1); ls = mx + np.log(np.exp(s - mx[:, None]).sum(1))
    return (s[np.arange(len(y)), y] - ls) / math.log(2)


bR, bC = train(dev, None), train(dev, "two")
gain = ll2(test, "two", bC) - ll2(test, None, bR)
G = gain.mean()
files = sorted(set(r["file"] for r in test))
S = np.array([sum(gain[i] for i, r in enumerate(test) if r["file"] == f) for f in files])
N = np.array([sum(1 for r in test if r["file"] == f) for f in files])
rng = np.random.default_rng(1)
bs = [S[b].sum() / N[b].sum() for b in (rng.integers(0, len(files), len(files)) for _ in range(10000))]
lo, hi = np.percentile(bs, [2.5, 97.5])
print("recount: dev rows %d, S04 rows %d, theta %+.3f" % (len(dev), len(test), bC[-1]))
print("recount S04 G %+.4f, file bootstrap [%+.4f, %+.4f]" % (G, lo, hi))
p2 = True
for tg in KEEP:
    m = np.array([r["grp"] == tg for r in test])
    print("  %s n %d gain %+.4f" % (tg, m.sum(), gain[m].mean()))
    if m.sum() >= 10 and gain[m].mean() <= 0:
        p2 = False
d3 = [r for r in dev if r["c"] is not None]; t3 = [r for r in test if r["c"] is not None]
bP = train(d3, "three")
base = ll2(t3, None, bR)
gc = (ll2(t3, "two", bC) - base).mean(); gp = (ll2(t3, "three", bP) - base).mean()
print("  placebo rows %d: cue %+.4f, t-3 placebo %+.4f" % (len(t3), gc, gp))
p1 = G > 0 and lo > 0; p3 = gc > gp
print("RECOUNT VERDICT:", "PASS" if p1 and p2 and p3 else ("FAIL" if G <= 0 else "INCONCLUSIVE"))

# ---- added after review (post hoc): later S19A dates, and post hoc lines (a) and (c)
gl = ll2(later, "two", bC) - ll2(later, None, bR)
print("recount S19A later: n %d, gain %+.4f" % (len(later), gl.mean()))


def drop4(rows, mode):  # rival without the recent-five mix (column 19)
    return np.delete(feats(rows, mode), 19, axis=2)


def train_x(X, y):
    pen = np.r_[np.zeros(8), np.ones(X.shape[2] - 8)]

    def f(b):
        s = np.einsum("nkf,f->nk", X, b); mx = s.max(1); ls = mx + np.log(np.exp(s - mx[:, None]).sum(1))
        P = np.exp(s - ls[:, None]); Y = np.eye(9)[y]
        return -(s[np.arange(len(y)), y] - ls).sum() + 0.5 * (pen * b * b).sum(), -np.einsum("nk,nkf->f", Y - P, X) + pen * b
    return minimize(f, np.zeros(X.shape[2]), jac=True, method="L-BFGS-B", options={"maxiter": 5000}).x


def ll2_x(X, rows, b):
    y = np.array([r["y"] for r in rows]); s = np.einsum("nkf,f->nk", X, b)
    mx = s.max(1); ls = mx + np.log(np.exp(s - mx[:, None]).sum(1))
    return (s[np.arange(len(y)), y] - ls) / math.log(2)


yd = np.array([r["y"] for r in dev])
b0 = train_x(drop4(dev, None), yd); b0c = train_x(drop4(dev, "two"), yd)
ga = ll2_x(drop4(test, "two"), test, b0c) - ll2_x(drop4(test, None), test, b0)
gcx = ll2(test, None, bR) - ll2_x(drop4(test, None), test, b0)
print("recount post hoc (a) cue over the three-term rival, S04: %+.4f; (c) recent mix over the three-term rival, S04: %+.4f" % (ga.mean(), gcx.mean()))
