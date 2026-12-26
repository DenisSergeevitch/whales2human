"""Independent recount of the primary result, written separately from score.py.

Rebuilds every event from the source files with its own parsing, recomputes
features, refits both logistic models with scipy (not Newton), rescores S04 and
the S01 later dates, recomputes the verdict, and compares with result.json.

usage: python3 -I check.py --data DIR --result result.json --out FILE
"""
import argparse
import csv
import json
import math
import os
from collections import defaultdict

import numpy as np
import xlrd
from scipy.optimize import minimize

DEV = ("106", "114", "119", "061", "078", "085", "090")
LATER = ("091", "097", "100", "115", "133", "134")
CLIPS = ["sw140a_Coda_2", "sw140a_Coda_3", "sw140a_Coda_15", "sw140a_Coda_16",
         "sw140b_Coda_11", "sw140b_Coda_12", "sw140b_Coda_13",
         "sw140b_Coda_14", "sw140b_Coda_25"] + [
         "sw143a_Coda_%d" % i for i in (1, 2, 3, 4, 5, 6, 7, 9)]


def s01_rows(path):
    recs = defaultdict(list)
    for r in csv.reader(open(path, newline="")):
        if r[0] == "REC":
            hdr = r
            iw, it, inc = hdr.index("Whale"), hdr.index("TsTo"), hdr.index("nClicks")
            i1 = hdr.index("ICI1")
            continue
        n = int(float(r[inc]))
        if n < 2 or not r[iw].strip():
            continue
        t = [float(r[it])]
        for j in range(n - 1):
            t.append(t[-1] + float(r[i1 + j]))
        recs[r[0]].append((t[0], t[-1], r[iw].strip(), t))
    return recs


def s04_rows(data):
    out = {}
    for c in CLIPS:
        sh = xlrd.open_workbook(os.path.join(data, "S04", c + ".xls")).sheet_by_index(0)
        rows = []
        for i in range(1, sh.nrows):
            v = sh.row_values(i)
            t = sorted(float(x) for x in v[4:] if isinstance(x, float))
            if len(t) >= 2 and isinstance(v[1], float):
                rows.append((t[0], t[-1], "F" if v[1] == 1.0 else "N", t))
        out[c] = rows
    return out


def unit_events(rows, W=3.0):
    rows = sorted(rows, key=lambda r: (r[0], r[1]))
    xid, latest, x = [], None, 0
    for r in rows:
        if latest is not None and r[0] - latest > 10.0:
            x += 1
        xid.append(x)
        latest = r[1] if latest is None else max(latest, r[1])
    ch = []
    for k in range(1, len(rows)):
        a, b = rows[k - 1], rows[k]
        if xid[k] != xid[k - 1] or a[2] == b[2] or not a[0] < b[0]:
            continue
        if b[0] - a[1] > W:
            continue
        if min(abs(p - q) for p in a[3] for q in b[3]) < 0.001:
            continue
        ch.append((k, 1 if b[0] < a[1] else 0))
    ev = []
    for i, (k, y) in enumerate(ch):
        cands = [c for c in ch[:i] if c[0] < k and xid[c[0]] == xid[k]]
        if not cands:
            continue
        kc, xc = cands[-1]
        a0 = rows[k - 1][0]
        A, B = rows[k - 1][2], rows[k][2]
        bs = [r for j, r in enumerate(rows[:k - 1]) if xid[j] == xid[k] and r[2] == B and r[0] < a0]
        As = [r for j, r in enumerate(rows[:k - 1]) if xid[j] == xid[k] and r[2] == A and r[0] < a0]
        if len(bs) < 2 or not As:
            continue
        m = (bs[-1][0] + (bs[-1][0] - bs[-2][0])) - (a0 + (As[-1][1] - As[-1][0]))
        m = max(-5.0, min(5.0, m))
        n30 = sum(1 for r in rows if a0 - 30.0 <= r[0] < a0)
        prior = [c[1] for c in ch if rows[c[0]][0] < rows[kc][0]]
        f = [m, 1.0 if m < 0 else 0.0,
             math.log(max(As[-1][1] - As[-1][0], 0.01)),
             math.log(max(bs[-1][1] - bs[-1][0], 0.01)),
             math.log(1 + n30), (sum(prior) + 0.5) / (len(prior) + 1),
             math.log(1 + len(prior))]
        ev.append((f, xc, y))
    return ev


def collect(units, keep, label):
    F, X, Y, G, U = [], [], [], [], []
    for u, rows in units.items():
        if not keep(u):
            continue
        for f, x, y in unit_events(rows):
            F.append(f); X.append(x); Y.append(y); G.append(label(u)); U.append(u)
    return np.array(F), np.array(X, float), np.array(Y, float), G, U


def nll(w, M, y, lam=1.0):
    z = M @ w
    return np.sum(np.logaddexp(0, z) - y * z) + 0.5 * lam * np.sum(w[1:] ** 2)


def grad(w, M, y, lam=1.0):
    p = 1 / (1 + np.exp(-(M @ w)))
    g = M.T @ (p - y)
    g[1:] += lam * w[1:]
    return g


def fitw(M, y):
    return minimize(nll, np.zeros(M.shape[1]), args=(M, y), jac=grad,
                    method="BFGS", options=dict(gtol=1e-10, maxiter=10000)).x


def loglik(M, w, y):
    z = M @ w
    return y * z - np.logaddexp(0, z)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--result", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    s01 = s01_rows(os.path.join(a.data, "S01", "sperm-whale-dialogues.csv"))
    s04 = s04_rows(a.data)
    Fd, Xd, Yd, _, _ = collect(s01, lambda u: u[2:5] in DEV, lambda u: u[2:5])
    mu, sd = Fd.mean(0), Fd.std(0)
    sd[sd == 0] = 1
    def mats(F, X):
        Z = (F - mu) / sd
        R = np.column_stack([np.ones(len(F)), Z])
        return R, np.column_stack([R, X])
    Rd, Fdm = mats(Fd, Xd)
    wR, wF = fitw(Rd, Yd), fitw(Fdm, Yd)
    rep = {"n_dev": len(Yd), "dev_X_coef": float(wF[-1])}
    for name, units, keep, lab in [
            ("may", s04, lambda u: True, lambda u: "2018-05-20" if u.startswith("sw140") else "2018-05-23"),
            ("later", s01, lambda u: u[2:5] in LATER, lambda u: u[2:5])]:
        F, X, Y, G, U = collect(units, keep, lab)
        R, Fm = mats(F, X)
        d = loglik(Fm, wF, Y) - loglik(R, wR, Y)
        rep[name] = {"n": len(Y), "overlaps": int(Y.sum()), "cue1": int(X.sum()),
                     "gain": float(d.mean()),
                     "by_group": {g: float(d[np.array(G) == g].mean()) for g in sorted(set(G))}}
    may = rep["may"]
    if may["n"] < 40 or may["overlaps"] < 10 or may["n"] - may["overlaps"] < 10:
        v = "INSUFFICIENT"
    elif may["gain"] <= 0:
        v = "FAILED"
    else:
        v = "NEEDS_CI_AND_SHUFFLE"
    rep["verdict"] = v
    ref = json.load(open(a.result))["primary"]
    diffs = [abs(rep["may"]["gain"] - ref["may"]["gain"]),
             abs(rep["later"]["gain"] - ref["later"]["gain"]),
             abs(rep["dev_X_coef"] - ref["coef_F"]["X"])]
    same = (rep["n_dev"] == ref["dev"]["n"] and rep["may"]["n"] == ref["may"]["n"]
            and rep["may"]["overlaps"] == ref["may"]["overlaps"]
            and rep["may"]["cue1"] == ref["may"]["cue_overlap"]
            and rep["later"]["n"] == ref["later"]["n"]
            and max(diffs) < 1e-5 and v == ref["verdict"])
    rep["max_abs_diff"] = max(diffs)
    rep["CHECK"] = "PASS" if same else "MISMATCH"
    with open(a.out, "w") as f:
        json.dump(rep, f, indent=1, sort_keys=True)
        f.write("\n")
    print(rep["CHECK"], rep["verdict"], rep["max_abs_diff"])


if __name__ == "__main__":
    main()
