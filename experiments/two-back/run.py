"""Does a whale's coda two back forecast its next coda type? Scorer for experiments/two-back/plan.md.

Fit on S19A wearer codas of the 7 development dates; score once on S04 May 2018 wearer codas.
Usage: python3 -I run.py --retag RETAG.csv --may S04_DIR --gero GERO.xlsx [--weights OUT.json]
"""
import argparse, hashlib, json, math, os, sys
import numpy as np
import pandas as pd
import xlrd
from scipy.optimize import minimize

SHA = {
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "gero": "832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc",
}
DEV = ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31"]
LATER = ["2015-04-01", "2015-04-07", "2015-04-10", "2016-04-12", "2016-04-24", "2016-05-12", "2016-05-13"]
MAY_FILES = ["sw140a_Coda_2", "sw140a_Coda_3", "sw140a_Coda_15", "sw140a_Coda_16",
             "sw140b_Coda_11", "sw140b_Coda_12", "sw140b_Coda_13", "sw140b_Coda_14", "sw140b_Coda_25",
             "sw143a_Coda_1", "sw143a_Coda_2", "sw143a_Coda_3", "sw143a_Coda_4", "sw143a_Coda_5",
             "sw143a_Coda_6", "sw143a_Coda_7", "sw143a_Coda_9"]
CLASSES = [3, 4, 5, 6, 7, 8, 9, 10, 11]  # 11 = 11+
K = len(CLASSES)
MAXGAP, LAM, NBOOT = 120.0, 1.0, 10000


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def cls(n):
    if n < 3:
        return None
    return CLASSES.index(min(n, 11))


def parse_date(s):
    s = str(s).replace("מרץ", "03").replace("מאי", "05")
    d, m, y = s.split("-")
    return f"{y}-{int(m):02d}-{int(d):02d}"


# ---------- loading ----------
def load_retag(path):
    e = pd.read_csv(path)
    e["date"] = e["Date"].map(parse_date)
    ici = [c for c in e.columns if c.startswith("ICI")]
    codas = []
    for i, r in e.iterrows():
        n = int(r["nClicks"])
        iv = [float(r[c]) for c in ici[: max(n - 1, 0)]]
        f = r["Focal"]
        codas.append(dict(row=i, rec=r["Tag"], date=r["date"], t=float(r["TsTo"]), n=n, iv=iv,
                          focal=None if pd.isna(f) else int(f)))
    return codas


def load_may(d):
    codas, mismatch = [], 0
    for fn in MAY_FILES:
        s = xlrd.open_workbook(os.path.join(d, fn + ".xls")).sheet_by_name("Sheet1")
        for i in range(1, s.nrows):
            r = s.row_values(i)
            if r[0] == "" or r[0] is None:
                continue
            toa = [float(x) for x in r[4:] if x != "" and x is not None]
            if not toa:
                continue
            if int(float(r[0])) != len(toa):
                mismatch += 1
            f = r[1]
            focal = None if f == "" else int(float(f))
            codas.append(dict(row=i, rec=fn, date="2018-05-20" if fn.startswith("sw140") else "2018-05-23",
                              tag=fn[:6], t=toa[0], n=len(toa), iv=list(np.diff(toa)), focal=focal))
    return codas, mismatch


def load_gero(path):
    x = pd.read_excel(path)
    x = x[x["CodaName"].astype(str) != "NOISE"]
    codas = []
    for i, r in x.iterrows():
        w = str(r["WhaleID"]).strip()
        if w in ("", "0", "nan", "6070/6068"):
            continue
        codas.append(dict(row=i, rec=f"{int(r['Date'])}_{w}", date=int(r["Date"]), t=float(r["CodaNumber"]),
                          n=int(r["nClicks"]), iv=[], focal=1))
    return codas


# ---------- screens ----------
def dispute_flags(codas, same_day_groups):
    """Wearer codas with equal click count and every interval within 2 ms of a wearer coda on another
    record group of the same day. same_day_groups(c) -> key of the tag; compared across different tags."""
    flags = set()
    wear = [c for c in codas if c["focal"] == 1 and c["n"] >= 2]
    by = {}
    for c in wear:
        by.setdefault((c["date"], c["n"]), []).append(c)
    for lst in by.values():
        for a in range(len(lst)):
            for b in range(a + 1, len(lst)):
                x, y = lst[a], lst[b]
                if same_day_groups(x) == same_day_groups(y):
                    continue
                if all(abs(p - q) <= 0.002 for p, q in zip(x["iv"], y["iv"])):
                    flags.add(id(x)); flags.add(id(y))
    return flags


# ---------- cases ----------
def build_cases(codas, flags, use_gap, nan_rule, counts):
    recs = {}
    for c in codas:
        recs.setdefault(c["rec"], []).append(c)
    cases = []
    for rec, lst in recs.items():
        lst.sort(key=lambda c: c["t"])
        nan_t = [c["t"] for c in lst if c["focal"] is None]
        wear = [c for c in lst if c["focal"] == 1]
        for j, c in enumerate(wear):
            counts["wearer"] += 1
            if cls(c["n"]) is None:
                counts["t<3 clicks"] += 1; continue
            if j < 2:
                counts["fewer than 2 earlier wearer codas"] += 1; continue
            a, b = wear[j - 1], wear[j - 2]
            if cls(a["n"]) is None or cls(b["n"]) is None:
                counts["t-1 or t-2 <3 clicks"] += 1; continue
            g1, g2 = c["t"] - a["t"], a["t"] - b["t"]
            if use_gap and not (0 < g1 <= MAXGAP and 0 < g2 <= MAXGAP):
                counts["gap rule"] += 1; continue
            if nan_rule and any(b["t"] < x < c["t"] for x in nan_t):
                counts["missing-Focal row between"] += 1; continue
            if id(c) in flags or id(a) in flags or id(b) in flags:
                counts["disputed credit"] += 1; continue
            hist = [cls(w["n"]) for w in wear[:j] if cls(w["n"]) is not None]
            win = [cls(w["n"]) for w in wear[max(0, j - 6): j - 1] if cls(w["n"]) is not None]
            t3 = None
            if j >= 3 and cls(wear[j - 3]["n"]) is not None:
                t3 = cls(wear[j - 3]["n"])
            z = math.log(min(max(g1, 0.3), MAXGAP)) - 1.5 if use_gap else 0.0
            cases.append(dict(rec=rec, date=c["date"], tag=c.get("tag", rec), row=c["row"], y=cls(c["n"]),
                              l1=cls(a["n"]), l2=cls(b["n"]), l3=t3, z=z, hist=hist, win=win))
            counts["scored"] += 1
    return cases


def design(cases, pi, use_gap, extra):
    """Return X (n, K, F). Columns: K-1 intercepts, [K-1 slopes], x1, [x2], x3, x4, [extra]."""
    n = len(cases)
    cols = []
    I = np.zeros((n, K, K - 1))
    for k in range(1, K):
        I[:, k, k - 1] = 1
    cols.append(I)
    z = np.array([c["z"] for c in cases])
    if use_gap:
        cols.append(I * z[:, None, None])
    x1 = np.zeros((n, K)); x3 = np.zeros((n, K)); x4 = np.zeros((n, K)); xe = np.zeros((n, K))
    for i, c in enumerate(cases):
        x1[i, c["l1"]] = 1
        cnt = np.bincount(c["hist"], minlength=K)
        x3[i] = np.log((cnt + 2 * pi) / (len(c["hist"]) + 2))
        if c["win"]:
            x4[i] = np.bincount(c["win"], minlength=K) / len(c["win"])
        if extra == "t2":
            xe[i, c["l2"]] = 1
        elif extra == "t3":
            xe[i, c["l3"]] = 1
    f = [x1]
    if use_gap:
        f.append(x1 * z[:, None])
    f += [x3, x4]
    if extra:
        f.append(xe)
    cols.append(np.stack(f, axis=2))
    return np.concatenate(cols, axis=2)


def n_icpt():
    return K - 1


def fit(X, y):
    F = X.shape[2]
    pen = np.ones(F); pen[: n_icpt()] = 0

    def nll(w):
        s = X @ w
        m = s.max(1, keepdims=True)
        lse = (m[:, 0] + np.log(np.exp(s - m).sum(1)))
        ll = s[np.arange(len(y)), y] - lse
        p = np.exp(s - lse[:, None])
        oh = np.zeros_like(p); oh[np.arange(len(y)), y] = 1
        g = -np.einsum("nk,nkf->f", oh - p, X) + LAM * pen * w
        return -ll.sum() + 0.5 * LAM * (pen * w * w).sum(), g

    r = minimize(nll, np.zeros(F), jac=True, method="L-BFGS-B", options=dict(maxiter=5000))
    return r.x


def logp2(X, y, w):
    s = X @ w
    m = s.max(1, keepdims=True)
    lse = m[:, 0] + np.log(np.exp(s - m).sum(1))
    return (s[np.arange(len(y)), y] - lse) / math.log(2)


def gains(dev, test, pi, use_gap, extra="t2"):
    yd = np.array([c["y"] for c in dev]); yt = np.array([c["y"] for c in test])
    wR = fit(design(dev, pi, use_gap, None), yd)
    wC = fit(design(dev, pi, use_gap, extra), yd)
    g = logp2(design(test, pi, use_gap, extra), yt, wC) - logp2(design(test, pi, use_gap, None), yt, wR)
    return g, wR, wC


def boot(g, groups, seed=1, nb=NBOOT):
    rng = np.random.default_rng(seed)
    keys = sorted(set(groups))
    idx = {k: np.where(np.array(groups) == k)[0] for k in keys}
    s = np.array([g[idx[k]].sum() for k in keys]); n = np.array([len(idx[k]) for k in keys])
    out = []
    for _ in range(nb):
        b = rng.integers(0, len(keys), len(keys))
        out.append(s[b].sum() / n[b].sum())
    return np.percentile(out, [2.5, 97.5])


def report_counts(name, counts):
    print(f"[{name}] " + ", ".join(f"{k} {v}" for k, v in counts.items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True); ap.add_argument("--may", required=True); ap.add_argument("--gero")
    ap.add_argument("--weights", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "weights.json"))
    a = ap.parse_args()
    if sha(a.retag) != SHA["retag"]:
        sys.exit("retag checksum mismatch")
    ref = {}
    here = os.path.dirname(os.path.abspath(__file__))
    for line in open(os.path.join(here, "..", "inputs.sha256")):
        p = line.split()
        if len(p) == 2 and p[1].startswith("S04/"):
            ref[p[1][4:-4]] = p[0]
    for fn in MAY_FILES:
        if sha(os.path.join(a.may, fn + ".xls")) != ref[fn]:
            sys.exit(f"S04 checksum mismatch {fn}")
    print("inputs: checksums OK (S19A retag, 17 S04 worksheets)")

    # S19A
    s19 = load_retag(a.retag)
    fl19 = dispute_flags(s19, lambda c: c["rec"])
    print(f"S19A disputed wearer credits flagged: {len(fl19)} rows")
    from collections import Counter
    cnt = Counter(); allc = build_cases(s19, fl19, True, True, cnt); report_counts("S19A all dates", cnt)
    dev = [c for c in allc if c["date"] in DEV]; later = [c for c in allc if c["date"] in LATER]
    other = [c for c in allc if c["date"] not in DEV + LATER]
    print(f"S19A scored: dev {len(dev)}, later {len(later)}, other dates {len(other)}")
    for d in DEV:
        print(f"  dev {d}: {sum(c['date']==d for c in dev)}")
    pi = np.bincount([c["y"] for c in dev], minlength=K) + 0.5
    pi = pi / pi.sum()
    print("dev class shares (3..10,11+): " + " ".join(f"{p:.3f}" for p in pi))

    # S04
    may, mm = load_may(a.may)
    flm = dispute_flags(may, lambda c: c["tag"])
    print(f"S04 rows {len(may)}, wearer {sum(c['focal']==1 for c in may)}, missing Focal {sum(c['focal'] is None for c in may)}, "
          f"Coda size != click cells {mm}, disputed wearer credits flagged {len(flm)}")
    cnt = Counter(); test = build_cases(may, flm, True, False, cnt); report_counts("S04", cnt)

    # Dev fit (frozen) and S04 score
    yd = np.array([c["y"] for c in dev])
    wR = fit(design(dev, pi, True, None), yd); wC = fit(design(dev, pi, True, "t2"), yd)
    names = [f"b{c}" for c in CLASSES[1:]] + [f"g{c}" for c in CLASSES[1:]] + ["x1_repeat", "x2_repeat_x_z", "x3_repertoire", "x4_recent5"]
    print("rival R weights: " + ", ".join(f"{n} {v:+.3f}" for n, v in zip(names, wR)))
    print("cue C weights:   " + ", ".join(f"{n} {v:+.3f}" for n, v in zip(names + ["theta_t2"], wC)))
    json.dump(dict(classes=CLASSES, pi=list(pi), R=list(wR), C=list(wC), names=names + ["theta_t2"]),
              open(a.weights, "w"), indent=1)

    yt = np.array([c["y"] for c in test])
    g = logp2(design(test, pi, True, "t2"), yt, wC) - logp2(design(test, pi, True, None), yt, wR)
    G = g.mean(); lo, hi = boot(g, [c["rec"] for c in test])
    print(f"\nS04 PRIMARY: scored {len(test)}, gain G {G:+.4f} bits/coda, file bootstrap 95% [{lo:+.4f}, {hi:+.4f}]")
    print(f"  log2-lik R {logp2(design(test, pi, True, None), yt, wR).sum():.2f}, C {logp2(design(test, pi, True, 't2'), yt, wC).sum():.2f}")
    p2 = True
    for tg in ["sw140a", "sw140b", "sw143a"]:
        m = np.array([c["tag"] == tg for c in test])
        if m.sum():
            print(f"  tag {tg}: n {m.sum()}, gain {g[m].mean():+.4f}")
        if m.sum() >= 10 and g[m].mean() <= 0:
            p2 = False
    for f in MAY_FILES:
        m = np.array([c["rec"] == f for c in test])
        if m.sum():
            print(f"    file {f}: n {m.sum()}, gain {g[m].mean():+.4f}, switches t-1!=t-2 {sum(c['l1']!=c['l2'] for c,k in zip(test,m) if k)}")
    sw = np.array([c["l1"] != c["l2"] for c in test])
    print(f"  switch rows (t-1 != t-2): n {sw.sum()}, gain {g[sw].mean() if sw.sum() else float('nan'):+.4f}; "
          f"non-switch n {(~sw).sum()}, gain {g[~sw].mean():+.4f}")
    if sw.sum():
        ret = sum(c["y"] == c["l2"] for c, k in zip(test, sw) if k); rep = sum(c["y"] == c["l1"] for c, k in zip(test, sw) if k)
        print(f"  after a switch A,B: next = A (return) {ret}, next = B (repeat) {rep}, other {sw.sum()-ret-rep}")

    # Placebo on rows with t-3
    t3 = [c for c in test if c["l3"] is not None]; d3 = dev  # placebo fitted on dev rows that have t-3
    d3 = [c for c in dev if c["l3"] is not None]
    y3d = np.array([c["y"] for c in d3]); y3t = np.array([c["y"] for c in t3])
    wP = fit(design(d3, pi, True, "t3"), y3d)
    lR = logp2(design(t3, pi, True, None), y3t, wR)
    gc = logp2(design(t3, pi, True, "t2"), y3t, wC) - lR
    gp = logp2(design(t3, pi, True, "t3"), y3t, wP) - lR
    print(f"  placebo rows (have t-3): n {len(t3)}, cue gain {gc.mean():+.4f}, t-3 placebo gain {gp.mean():+.4f} (theta' {wP[-1]:+.3f})")

    p1 = G > 0 and lo > 0; p3 = gc.mean() > gp.mean()
    verdict = "PASS" if (p1 and p2 and p3) else ("FAIL" if G <= 0 else "INCONCLUSIVE")
    print(f"P1 {p1}, P2 {p2}, P3 {p3} -> VERDICT: {verdict}")

    # Development leave-one-date-out (exploratory, found)
    print("\nS19A development leave-one-date-out (exploratory):")
    allg = []
    for d in DEV:
        tr = [c for c in dev if c["date"] != d]; te = [c for c in dev if c["date"] == d]
        if not te:
            continue
        gg, _, wc = gains(tr, te, pi, True)
        allg.append(gg); print(f"  {d}: n {len(te)}, gain {gg.mean():+.4f}, theta {wc[-1]:+.3f}")
    allg = np.concatenate(allg); print(f"  pooled LODO gain {allg.mean():+.4f} over {len(allg)}")
    # Later dates sensitivity
    yl = np.array([c["y"] for c in later])
    gl = logp2(design(later, pi, True, "t2"), yl, wC) - logp2(design(later, pi, True, None), yl, wR)
    lo2, hi2 = boot(gl, [c["date"] for c in later])
    print(f"\nS19A later dates (sensitivity, spent): n {len(later)}, gain {gl.mean():+.4f}, date bootstrap [{lo2:+.4f}, {hi2:+.4f}]")
    for d in LATER:
        m = np.array([c["date"] == d for c in later])
        if m.sum():
            print(f"  {d}: n {m.sum()}, gain {gl[m].mean():+.4f}")
    # S24G secondary
    if a.gero:
        if sha(a.gero) != SHA["gero"]:
            sys.exit("gero checksum mismatch")
        ge = load_gero(a.gero)
        cnt = Counter(); gc_ = build_cases(ge, set(), False, False, cnt); report_counts("S24G", cnt)
        dev0 = [dict(c, z=0.0) for c in dev]
        yd0 = np.array([c["y"] for c in dev0]); yg = np.array([c["y"] for c in gc_])
        wR0 = fit(design(dev0, pi, False, None), yd0); wC0 = fit(design(dev0, pi, False, "t2"), yd0)
        gg = logp2(design(gc_, pi, False, "t2"), yg, wC0) - logp2(design(gc_, pi, False, None), yg, wR0)
        lo3, hi3 = boot(gg, [c["date"] for c in gc_])
        print(f"S24G secondary (no time terms): n {len(gc_)}, gain {gg.mean():+.4f}, date bootstrap [{lo3:+.4f}, {hi3:+.4f}], theta {wC0[-1]:+.3f}")


if __name__ == "__main__":
    main()
