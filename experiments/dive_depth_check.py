"""Independent check of experiments/dive_depth.py, written from dive-depth-plan.md.

Does not import the scorer. Own CSV reader, own dive search, own duplicate
rule, own standardisation and a plain-Python Gaussian elimination for the
same ridge objective  sum (y - Xw)^2 + 1.0 * sum_{j>0} w_j^2  on features
standardised with training means and population standard deviations.

    python -I experiments/dive_depth_check.py "$D" [--cases FILE]

Also recomputes the post hoc "recovered coda ends" sensitivity added after
the #428 review and the post hoc re-admission of the target-blocked paired
development dive added after @siriusfreak's recount (neither is a verdict gate).

Needs NumPy and SciPy only to read the MATLAB sensor files.
"""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DEV = ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
       "2015-03-19", "2015-03-26", "2015-03-31"]
COLS = ["prev_max", "prev_dur", "surf_min", "descent", "own"]


def sha_ok(path, want):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    if h.hexdigest() != want:
        raise SystemExit(f"checksum mismatch {path}")


def pins():
    out = {}
    for ln in (Path(__file__).parent / "dive-depth.sha256").read_text().split("\n"):
        if ln.strip():
            a, b = ln.split()
            out[b] = a
    return out


def read(root, pin):
    s01 = root / "S01/DominicaCodas.csv"
    s19 = root / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    sha_ok(s01, pin["S01/DominicaCodas.csv"])
    sha_ok(s19, pin["S19A/dswp-2014-2016-retagged-maor-2025.csv"])
    date = {}
    with open(s01, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dd, mm, yy = r["Date"].strip().replace("-", "/").split("/")
            date[r["codaNUM2018"]] = "%04d-%02d-%02d" % (int(yy), int(mm), int(dd))
    rows = []
    with open(s19, encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        ix = {k: j for j, k in enumerate(head)}
        for no, v in enumerate(rd, start=2):
            n = int(v[ix["nClicks"]])
            m = min(n - 1, 40)
            g = [Decimal(v[ix["ICI%d" % j]]) for j in range(1, m + 1)]
            st = Decimal(v[ix["TsTo"]])
            en = st + sum(g, Decimal(0)) if (n <= 40 and min(g, default=1) > 0) else None
            fo = v[ix["Focal"]].strip()
            rows.append(dict(no=no, tag=v[ix["Tag"]][2:], n=n, g=g, st=st, en=en,
                             g40=[Decimal(v[ix["ICI%d" % j]]) for j in range(1, 41)],
                             dur=Decimal(v[ix["Duration"]]),
                             fo=1 if fo == "1.0" else (0 if fo == "0.0" else None),
                             cd=date.get(v[ix["codaNUM2018"]])))
    tdate = {}
    per = defaultdict(Counter)
    for r in rows:
        if r["cd"]:
            per[r["tag"]][r["cd"]] += 1
    for t in {r["tag"] for r in rows}:
        tdate[t] = per[t].most_common(1)[0][0] if per[t] else None
    return rows, tdate


def dups(rows, tdate):
    flag = set()
    lim = Decimal("0.002")
    for a in rows:
        if a["fo"] != 1 or tdate[a["tag"]] is None:
            continue
        for b in rows:
            if b["tag"] != a["tag"] and tdate[b["tag"]] == tdate[a["tag"]] and b["n"] == a["n"] \
                    and all(abs(x - y) <= lim for x, y in zip(a["g"], b["g"])):
                flag.add(a["no"])
                flag.add(b["no"])
    return flag


def fill_ends(rows, how):
    """Post hoc: 'gaps' = first n-1 positive ICIs if they sum to Duration
    (|diff| <= 1e-12 s); 'duration' = TsTo + Duration for every unknown end."""
    out = []
    for r in rows:
        r = dict(r)
        if r["en"] is None:
            if how == "duration":
                r["en"] = r["st"] + r["dur"]
            else:
                pos = [x for x in r["g40"] if x > 0][:r["n"] - 1]
                if len(pos) == r["n"] - 1 and abs(sum(pos, Decimal(0)) - r["dur"]) <= Decimal("1e-12"):
                    r["en"] = r["st"] + sum(pos, Decimal(0))
        out.append(r)
    return out


def descents(p):
    """Vectorised dive search: candidate = first >=100 sample after a <10 sample
    (or after record start), end = next <10 sample."""
    sh = np.flatnonzero(p < 10)
    dp = np.flatnonzero(p >= 100)
    out = []
    pos = 0          # earliest index at which a new descent may be found
    while True:
        j = np.searchsorted(dp, pos)
        if j >= len(dp):
            break
        i = int(dp[j])
        k = np.searchsorted(sh, i) - 1
        s = int(sh[k]) if k >= 0 else None
        k2 = np.searchsorted(sh, i)
        e = int(sh[k2]) if k2 < len(sh) else None
        out.append((s, i, e))
        if e is None:
            break
        pos = e
    return out


def bad(p, a, b):
    x = p[a:b + 1]
    return (x.size == 0 or not np.isfinite(x).all() or
            (x.size > 1 and np.abs(np.diff(x)).max() > 10) or x.max() > 2000)


def cohort(root, pin, rows, tdate, flag):
    tags = defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    reasons = Counter()
    cases = []
    for tag in sorted(tags):
        fn = [k for k in pin if k.startswith("S06/sw") and k[9:13] == tag]
        if not fn or not (root / fn[0]).exists():
            continue
        sha_ok(root / fn[0], pin[fn[0]])
        m = loadmat(root / fn[0], variable_names=["p", "fs"])
        p = np.asarray(m["p"], float).ravel()
        fs = Decimal(str(float(np.asarray(m["fs"]).ravel()[0])))
        dv = descents(p)
        rs = tags[tag]
        if all(r["fo"] is None for r in rs):
            reasons["tag without wearer label"] += len(dv)
            continue
        for k, (s, i, e) in enumerate(dv):
            pv = dv[k - 1] if k else None
            why = None
            if s is None:
                why = "starts at record start"
            else:
                lo = (pv[0] if pv[0] is not None else pv[1]) if pv else s
                hi = e if e is not None else len(p) - 1
                if bad(p, lo, hi):
                    why = "sensor glitch"
                elif e is None:
                    why = "dive incomplete"
                elif pv is None or pv[0] is None or pv[2] is None:
                    why = "no previous dive"
            if why:
                reasons[why] += 1
                continue
            t0 = Decimal(i) / fs
            a = Decimal(pv[2]) / fs
            te = Decimal(e) / fs
            hist = [r for r in rs if a < r["st"] <= t0]
            endd = [r for r in rs if r["en"] is not None and a < r["en"] <= t0]
            if any(r["en"] is None for r in hist):
                reasons["coda end unknown"] += 1
                continue
            if any(r["no"] in flag for r in hist + endd):
                reasons["duplicate in history"] += 1
                continue
            tgt = any(r["no"] in flag and (t0 < r["st"] <= te or
                                           (r["en"] is not None and t0 < r["en"] <= te)) for r in rs)
            w = int(30 * fs)
            j0 = max(i - w, 0)
            no_ = sum(r["fo"] == 0 for r in endd)
            nw = sum(r["fo"] == 1 for r in endd)
            c = dict(tag=tag, k=k, date=tdate[tag], blocked=tgt, n_other=no_, n_own=nw,
                     prev_max=float(p[pv[1]:pv[2] + 1].max()),
                     prev_dur=float(Decimal(pv[2] - pv[1]) / fs / 60),
                     surf_min=float(Decimal(i - pv[2]) / fs / 60),
                     descent=float((p[i] - p[j0]) / float(Decimal(i - j0) / fs)),
                     own=math.log1p(nw), cue=math.log1p(no_), y=float(p[i:e + 1].max()))
            reasons["duplicate in target" if tgt else "retained"] += 1
            cases.append(c)
    return cases, reasons


def gauss(A, b):
    n = len(A)
    M = [list(map(float, A[r])) + [float(b[r])] for r in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for q in range(c, n + 1):
                    M[r][q] -= f * M[c][q]
    return [M[r][n] / M[r][r] for r in range(n)]


def fit_predict(train, test, cols):
    k = len(cols)
    mu, sd = [], []
    for c in cols:
        v = [t[c] for t in train]
        m = sum(v) / len(v)
        s = math.sqrt(sum((x - m) ** 2 for x in v) / len(v))
        mu.append(m)
        sd.append(s if s > 0 else 1.0)
    Z = [[1.0] + [(t[c] - mu[j]) / sd[j] for j, c in enumerate(cols)] for t in train]
    A = [[sum(z[a] * z[b] for z in Z) + (1.0 if a == b and a > 0 else 0.0)
          for b in range(k + 1)] for a in range(k + 1)]
    rhs = [sum(z[a] * t["y"] for z, t in zip(Z, train)) for a in range(k + 1)]
    w = gauss(A, rhs)
    pred = [w[0] + sum(w[j + 1] * (t[c] - mu[j]) / sd[j] for j, c in enumerate(cols)) for t in test]
    return pred, w


def loo(use, dates):
    res = []
    coefs = []
    for d in dates:
        te = [c for c in use if c["date"] == d]
        tr = [c for c in use if c["date"] in dates and c["date"] != d]
        if not te or not tr:
            continue
        pb, _ = fit_predict(tr, te, COLS)
        pf, w = fit_predict(tr, te, COLS + ["cue"])
        coefs.append((d, w[-1]))
        for c, x, z in zip(te, pb, pf):
            c["pb"], c["pf"] = x, z
            res.append(c)
    mb = sum((c["y"] - c["pb"]) ** 2 for c in res) / len(res)
    mf = sum((c["y"] - c["pf"]) ** 2 for c in res) / len(res)
    return res, coefs, mb, mf


def g1_g3(cases):
    use = [dict(c) for c in cases if not c["blocked"] and c["date"] in DEV]
    res, _, mb, mf = loo(use, DEV)
    per = Counter(c["date"] for c in use if c["n_other"] > 0)
    top = sorted(per, key=lambda d: (-per[d], d))[0]
    rest = [d for d in DEV if d != top]
    _, _, mb3, mf3 = loo([dict(c) for c in use if c["date"] != top], rest)
    return len(use), mb - mf, top, mb3 - mf3


def readmit(cases, keep):
    """POST HOC: re-admit target-blocked development dives on the tags in `keep`."""
    use = [dict(c) for c in cases if c["date"] in DEV and (not c["blocked"] or c["tag"] in keep)]
    res, coefs, mb, mf = loo(use, DEV)
    cr = [c["y"] - c["pb"] for c in res if c["n_other"] > 0]
    pos = sum(w > 0 for _, w in coefs)
    g1 = mb - mf
    r = sum(cr) / len(cr)
    if g1 <= 0 and (r <= 0 or pos < len(coefs) / 2):
        rule = "refuted"
    else:
        rule = "not refuted"
    return len(use), g1, len(cr), r, pos, len(coefs), rule


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--cases", type=Path)
    a = ap.parse_args()
    pin = pins()
    rows, tdate = read(a.root, pin)
    flag = dups(rows, tdate)
    cases, reasons = cohort(a.root, pin, rows, tdate, flag)
    print(f"flagged rows {len(flag)}")
    print("reasons:", dict(sorted(reasons.items())), "total", sum(reasons.values()))
    use = [c for c in cases if not c["blocked"]]
    res, coefs, mb, mf = loo(use, DEV)
    cr = [c["y"] - c["pb"] for c in res if c["n_other"] > 0]
    print(f"development held-out: n {len(res)}, MSE base {mb:.6f}, cue {mf:.6f}, gain {mb - mf:+.6f}")
    print(f"cue dives {len(cr)}, mean baseline residual {sum(cr) / len(cr):+.6f}")
    print("cue coefficients:", ", ".join(f"{d} {w:+.6f}" for d, w in coefs))
    tr = [c for c in use if c["date"] in DEV]
    lt = [c for c in use if c["date"] not in DEV]
    if lt:
        pb, _ = fit_predict(tr, lt, COLS)
        pf, _ = fit_predict(tr, lt, COLS + ["cue"])
        sb = sum((c["y"] - x) ** 2 for c, x in zip(lt, pb)) / len(lt)
        sf = sum((c["y"] - x) ** 2 for c, x in zip(lt, pf)) / len(lt)
        print(f"later dates (spent secondary): n {len(lt)}, cue dives {sum(c['n_other'] > 0 for c in lt)}, "
              f"MSE base {sb:.6f}, cue {sf:.6f}, gain {sb - sf:+.6f}")
    print("post hoc recovered coda ends (not a verdict gate):")
    for how in ("gaps", "duration"):
        rr = fill_ends(rows, how)
        cs, rs = cohort(a.root, pin, rr, tdate, flag)
        n, g1, top, g3 = g1_g3(cs)
        left = sorted(r["no"] for r in rr if r["en"] is None)
        print(f"  {how}: still unknown {left}; development dives {n}; G1 gain {g1:+.6f}; "
              f"G3 without {top} {g3:+.6f}")
    print("post hoc paired target-blocked dive (not a verdict gate):")
    bl = sorted({c["tag"] for c in cases if c["blocked"] and c["date"] in DEV})
    for keep in [set(bl)] + [{t} for t in bl]:
        n, g1, nc, r, pos, nf, rule = readmit(cases, keep)
        print(f"  re-admit {'+'.join(sorted(keep))}: dives {n}, G1 gain {g1:+.6f}, cue dives {nc}, "
              f"mean residual {r:+.6f}, coefficient > 0 in {pos}/{nf}, refutation rule: {rule}")
    if a.cases:
        with a.cases.open("w") as f:
            f.write("tag\tk\tdate\tn_other\tn_own\tprev_max\tprev_dur\tsurf_min\tdescent\ty\tblocked\tpb\tpf\n")
            for c in sorted(cases, key=lambda c: (c["tag"], c["k"])):
                f.write(f"{c['tag']}\t{c['k']}\t{c['date']}\t{c['n_other']}\t{c['n_own']}\t"
                        f"{c['prev_max']:.6f}\t{c['prev_dur']:.6f}\t{c['surf_min']:.6f}\t{c['descent']:.6f}\t"
                        f"{c['y']:.6f}\t{int(c['blocked'])}\t"
                        f"{format(c['pb'], '.6f') if 'pb' in c else ''}\t{format(c['pf'], '.6f') if 'pf' in c else ''}\n")


if __name__ == "__main__":
    main()
