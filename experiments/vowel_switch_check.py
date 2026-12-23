#!/usr/bin/env python3
"""Independent checker for experiments/vowel-switch-plan.md.

Written from the plan only (no shared code with the main scorer).
Standard library only. Run:
    python3 -I experiments/vowel_switch_check.py INPUT_DIR --cases OUT.tsv
"""
import argparse
import csv
import hashlib
import io
import math
import os
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation

HERE = os.path.dirname(os.path.abspath(__file__))
HASH_FILE = os.path.join(HERE, "vowel-switch.sha256")
FILES = {
    "s01": "S01/DominicaCodas.csv",
    "s19": "S19A/dswp-2014-2016-retagged-maor-2025.csv",
    "md": "S58B/codamd.csv",
    "sp": "S58B/codasp.csv",
}
LOOKBACK = Decimal(120)
PREV_MAX = Decimal(60)
DUP_TOL = Decimal("0.002")
DUR_TOL = Decimal("0.001")
MAX_GAPS = 40
FEATS0 = ["prev_i", "own_i", "prev_sw", "log_gap", "prev_113", "prev_ovl"]
FEATS1 = FEATS0 + ["heard"]
REASONS = ["target unlabelled", "duplicate in target", "wearer already calling",
           "no previous own coda", "previous unlabelled", "other voice running",
           "feature unknown", "duplicate in history", "retained"]


# ---------------------------------------------------------------- input
def load_hashes():
    want = {}
    with open(HASH_FILE, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            h, name = ln.split(None, 1)
            want[name.strip().lstrip("*")] = h.lower()
    return want


def read_verified(base, rel, want):
    with open(os.path.join(base, rel), "rb") as fh:
        data = fh.read()
    got = hashlib.sha256(data).hexdigest()
    if want.get(rel) != got:
        sys.exit("REFUSED: %s has sha256 %s, expected %s" % (rel, got, want.get(rel)))
    # decode the verified bytes themselves (no second open, no TOCTOU)
    text = data.decode("utf-8-sig")
    return text


def dict_rows(text):
    rdr = csv.reader(io.StringIO(text, newline=""))
    header = next(rdr)
    out = []
    for rec in rdr:
        if not rec:
            continue
        line = rdr.line_num  # physical line where this record ends (header = 1)
        d = {header[k]: (rec[k] if k < len(rec) else "") for k in range(len(header))}
        out.append((line, d))
    return out


def dec(s):
    try:
        v = Decimal(s.strip())
    except (InvalidOperation, AttributeError):
        return None
    if not v.is_finite():
        return None
    return v


def norm_id(s):
    v = dec(s)
    if v is None or v != v.to_integral_value():
        return None
    return int(v)


def iso_date(s):
    s = s.strip()
    for sep in ("/", "-"):
        parts = s.split(sep)
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            d, m, y = (int(p) for p in parts)
            if 1 <= d <= 31 and 1 <= m <= 12 and len(parts[2]) == 4:
                return "%04d-%02d-%02d" % (y, m, d)
    return None


class Row:
    __slots__ = ("idx", "line", "tag", "start", "n", "gaps", "end", "focal",
                 "dur", "ctype", "num", "flag")


def parse_s19(rows):
    out = []
    for i, (line, d) in enumerate(rows):
        r = Row()
        r.idx = i
        r.line = line
        r.tag = d["Tag"].strip()
        r.start = dec(d["TsTo"])
        nv = dec(d["nClicks"])
        r.n = int(nv) if nv is not None and nv == nv.to_integral_value() else None
        f = d["Focal"].strip()
        r.focal = 1 if f == "1.0" else (0 if f == "0.0" else None)
        r.dur = dec(d["Duration"])
        r.ctype = d["guy_coda_type"].strip()
        r.num = norm_id(d["codaNUM2018"])
        r.flag = False
        stored = [d.get("ICI%d" % k, "") for k in range(1, MAX_GAPS + 1)]
        # the coda's own stored gaps: first min(n-1, 40) columns
        if r.n is None or r.n < 1:
            r.gaps = None
            r.end = None
        else:
            ng = min(r.n - 1, MAX_GAPS)
            r.gaps = [dec(x) for x in stored[:ng]]
            r.end = None
            if r.start is not None and r.n <= MAX_GAPS:
                t = r.start
                ok = True
                for g in r.gaps:
                    if g is None or g <= 0:
                        ok = False  # ICIs stop at first non-positive gap
                        break
                    t += g
                if ok:
                    r.end = t
        if r.start is None:
            sys.exit("unparseable TsTo on line %d" % line)
        out.append(r)
    return out


# ---------------------------------------------------------------- linear algebra
def cholesky_solve(A, b):
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = A[i][j]
            for k in range(j):
                s -= L[i][k] * L[j][k]
            if i == j:
                if s <= 0:
                    raise ArithmeticError("matrix not positive definite")
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    z = [0.0] * n
    for i in range(n):
        s = b[i]
        for k in range(i):
            s -= L[i][k] * z[k]
        z[i] = s / L[i][i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = z[i]
        for k in range(i + 1, n):
            s -= L[k][i] * x[k]
        x[i] = s / L[i][i]
    return x


def softplus(z):
    # ln(1 + e^z), stable
    return max(z, 0.0) + math.log1p(math.exp(-abs(z)))


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def standardiser(train, names):
    """per-feature (mean, sd) from train cases; population SD."""
    st = []
    for f in names:
        vals = [c[f] for c in train]
        mu = math.fsum(vals) / len(vals)
        var = math.fsum((v - mu) ** 2 for v in vals) / len(vals)
        st.append((mu, math.sqrt(var)))
    return st


def design(cases, names, st):
    X = []
    for c in cases:
        row = [1.0]
        for f, (mu, sd) in zip(names, st):
            row.append((c[f] - mu) / sd if sd > 0 else 0.0)
        X.append(row)
    return X


def fit_ridge(X, y, lam=1.0):
    p = len(X[0])
    beta = [0.0] * p
    for _ in range(500):
        H = [[0.0] * p for _ in range(p)]
        g = [0.0] * p
        for xi, yi in zip(X, y):
            z = math.fsum(a * b for a, b in zip(xi, beta))
            pi = sigmoid(z)
            w = pi * (1.0 - pi)
            r = pi - yi
            for a in range(p):
                g[a] += r * xi[a]
                wa = w * xi[a]
                Ha = H[a]
                for b2 in range(a + 1):
                    Ha[b2] += wa * xi[b2]
        for a in range(p):
            for b2 in range(a):
                H[b2][a] = H[a][b2]
        for j in range(1, p):
            g[j] += lam * beta[j]
            H[j][j] += lam
        step = cholesky_solve(H, g)
        beta = [bj - sj for bj, sj in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            return beta
    raise ArithmeticError("Newton did not converge")


def logloss(beta, X, y):
    out = []
    for xi, yi in zip(X, y):
        z = math.fsum(a * b for a, b in zip(xi, beta))
        out.append(softplus(z) - yi * z)
    return out


def fit_all(cases, names):
    st = standardiser(cases, names)
    X = design(cases, names, st)
    return fit_ridge(X, [c["y"] for c in cases]), X


def lodo(cases, names):
    dates = sorted(set(c["date"] for c in cases))
    loss = {}
    coefs = {}
    for d in dates:
        tr = [c for c in cases if c["date"] != d]
        te = [c for c in cases if c["date"] == d]
        st = standardiser(tr, names)
        b = fit_ridge(design(tr, names, st), [c["y"] for c in tr])
        coefs[d] = b
        for c, l in zip(te, logloss(b, design(te, names, st), [c["y"] for c in te])):
            loss[id(c)] = l
    return loss, coefs


def evaluate(cases, label):
    """LODO M0/M1, gain, per-date gains, all-date M1 coefficients."""
    l0, _ = lodo(cases, FEATS0)
    l1, c1 = lodo(cases, FEATS1)
    n = len(cases)
    m0 = math.fsum(l0[id(c)] for c in cases) / n
    m1 = math.fsum(l1[id(c)] for c in cases) / n
    b1, _ = fit_all(cases, FEATS1)
    per = {}
    for d in sorted(set(c["date"] for c in cases)):
        cc = [c for c in cases if c["date"] == d]
        per[d] = (len(cc), sum(c["heard"] for c in cc),
                  math.fsum(l0[id(c)] - l1[id(c)] for c in cc) / len(cc))
    return {"label": label, "n": n, "M0": m0, "M1": m1, "gain": m0 - m1,
            "beta1": b1, "fold_heard": {d: b[-1] for d, b in c1.items()}, "per": per}


# ---------------------------------------------------------------- selection
def build_labels(md_rows, sp_rows, field):
    """codanum -> (focal, Duration, label)"""
    md = {}
    for _, d in md_rows:
        k = norm_id(d["codanum"])
        if k is None:
            continue
        md[k] = (d["focal"].strip(), dec(d["Duration"]), d["handv"].strip())
    if field == "handv":
        return md
    sp = {}
    for _, d in sp_rows:
        k = norm_id(d["codanum"])
        if k is None:
            continue
        # codasp has no Duration column: use codamd's Duration for the same codanum
        dur = md[k][1] if k in md else None
        sp[k] = (d["focal"].strip(), dur, d["autovbycoda"].strip())
    return sp


def vowel_of(r, lab):
    e = lab.get(r.num)
    if e is None:
        return None
    focal, dur, v = e
    if focal != "True" or dur is None or r.dur is None:
        return None
    if abs(dur - r.dur) > DUR_TOL:
        return None
    return v if v in ("a", "i") else None


def select(rows, by_tag, tag_date, lab, use_flags=True, notes=None):
    vowel = {r.idx: vowel_of(r, lab) for r in rows}
    cases = []
    reasons = {}
    ties = 0
    for tag in sorted(by_tag):
        trs = by_tag[tag]  # sorted by start
        starts = [r.start for r in trs]
        for r in trs:
            if r.focal != 1:
                continue
            t0 = r.start
            lo = t0 - LOOKBACK
            hist = [h for h in trs if lo <= h.start < t0 and h is not r]
            reason = None
            yv = vowel[r.idx]
            wear = [h for h in hist if h.focal == 1]
            other = [h for h in hist if h.focal == 0]
            prev = None
            if yv is None:
                reason = REASONS[0]
            elif use_flags and r.flag:
                reason = REASONS[1]
            elif any(h.end is None or h.end >= t0 for h in wear):
                # end == t0 would give gap 0, which the plan files here
                reason = REASONS[2]
            else:
                if wear:
                    emax = max(h.end for h in wear)
                    top = [h for h in wear if h.end == emax]
                    if len(top) > 1:
                        ties += 1
                    prev = max(top, key=lambda h: (h.start, h.line))
                if prev is None or prev.end < t0 - PREV_MAX:
                    reason = REASONS[3]
                elif vowel[prev.idx] is None:
                    reason = REASONS[4]
                elif any(h.end is not None and h.end > t0 for h in other):
                    reason = REASONS[5]
                elif any(h.end is None for h in other):
                    reason = REASONS[6]
                elif use_flags and any(h.flag for h in hist):
                    reason = REASONS[7]
                else:
                    reason = REASONS[8]
            reasons[r.idx] = reason
            if reason != REASONS[8]:
                continue
            e_prev = prev.end
            pv = vowel[prev.idx]
            lab_w = [h for h in wear if vowel[h.idx] is not None]
            own_i = sum(1 for h in lab_w if vowel[h.idx] == "i") / len(lab_w)
            before = [h for h in lab_w if h is not prev]
            if before:
                eb = max(h.end for h in before)
                bt = [h for h in before if h.end == eb]
                if len(bt) > 1:
                    ties += 1
                bb = max(bt, key=lambda h: (h.start, h.line))
                prev_sw = 1 if vowel[bb.idx] != pv else 0
            else:
                prev_sw = 0
            gap = t0 - e_prev
            assert gap > 0
            heard = 1 if any(e_prev < h.end <= t0 for h in other) else 0
            ovl = 1 if any(h.start < e_prev and h.end > prev.start for h in other) else 0
            # clean-target flag (sensitivity 1; uses marks after t0)
            if r.end is None:
                clean = False
            else:
                clean = True
                for h in trs:
                    if h.focal != 0 or h is r:
                        continue
                    if not (h.start < r.end):
                        continue
                    if h.start < lo:
                        # plan assumption: a row started before t0-120 ended before t0
                        continue
                    if h.end is None:
                        # history rows with unknown end were excluded at step 7, so
                        # this row starts at/after t0 and before the target's end
                        if notes is not None:
                            notes["unknown_end_overlap"] += 1
                        clean = False
                        break
                    if h.end > t0:
                        clean = False
                        break
            cases.append({
                "tag": tag, "line": r.line, "date": tag_date[tag], "t0": t0,
                "heard": heard, "prev_i": 1 if pv == "i" else 0, "own_i": own_i,
                "prev_sw": prev_sw, "log_gap": math.log(float(gap)),
                "prev_113": 1 if prev.ctype == "1+1+3" else 0, "prev_ovl": ovl,
                "y": 1 if yv != pv else 0, "clean": clean,
                "t_end_unknown": r.end is None,
            })
    if notes is not None:
        notes["ties"] += ties
    return cases, reasons


# ---------------------------------------------------------------- report
def fmt_beta(b, names):
    return "  ".join("%s=%+.9f" % (n, v) for n, v in zip(["intercept"] + names, b))


def print_eval(ev):
    print("  n=%d  M0=%.12f  M1=%.12f  gain=%+.12f" % (ev["n"], ev["M0"], ev["M1"], ev["gain"]))
    print("  all-date M1: " + fmt_beta(ev["beta1"], FEATS1))
    print("  per-fold heard coefficient (held-out date):")
    for d, v in ev["fold_heard"].items():
        print("    %s  %+.9f  %s" % (d, v, "pos" if v > 0 else "NON-POS"))
    print("  per-date gain (date, n, heard=1 n, gain):")
    for d, (n, h, g) in ev["per"].items():
        print("    %s  %4d  %4d  %+.12f" % (d, n, h, g))


def rotation_S(cases):
    b0, X0 = fit_all(cases, FEATS0)
    h = [c["heard"] for c in cases]
    mu = math.fsum(h) / len(h)
    sd = math.sqrt(math.fsum((v - mu) ** 2 for v in h) / len(h))
    S = 0.0
    terms = []
    for c, xi in zip(cases, X0):
        p0 = sigmoid(math.fsum(a * b for a, b in zip(xi, b0)))
        terms.append((c["y"] - p0) * ((c["heard"] - mu) / sd if sd > 0 else 0.0))
    return math.fsum(terms)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--cases", required=True)
    a = ap.parse_args()
    want = load_hashes()
    texts = {k: read_verified(a.inputs, rel, want) for k, rel in FILES.items()}
    print("SHA-256 verified for all 4 inputs")

    s01 = dict_rows(texts["s01"])
    s19 = dict_rows(texts["s19"])
    md_rows = dict_rows(texts["md"])
    sp_rows = dict_rows(texts["sp"])

    s01_date = {}
    bad_dates = 0
    for _, d in s01:
        k = norm_id(d["codaNUM2018"])
        iso = iso_date(d["Date"])
        if iso is None:
            bad_dates += 1
        if k is not None and iso is not None:
            s01_date[k] = iso
    rows = parse_s19(s19)
    print("S19A rows: %d  (Focal 1: %d, Focal 0: %d, other/blank: %d)" % (
        len(rows), sum(r.focal == 1 for r in rows), sum(r.focal == 0 for r in rows),
        sum(r.focal is None for r in rows)))
    nolab = Counter(r.tag for r in rows if r.focal is None)
    print("rows with no Focal label, by tag: %s" % dict(sorted(nolab.items())))
    print("S01 unparseable dates: %d" % bad_dates)

    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r.tag].append(r)
    for t in by_tag:
        by_tag[t].sort(key=lambda r: (r.start, r.line))
    tag_date = {}
    for t, trs in sorted(by_tag.items()):
        cnt = Counter(s01_date[r.num] for r in trs if r.num in s01_date)
        if not cnt:
            sys.exit("tag %s has no S01 date" % t)
        top = cnt.most_common()
        if len(top) > 1 and top[0][1] == top[1][1]:
            sys.exit("tag %s: tied most common date" % t)
        tag_date[t] = top[0][0]
    unknown_end = sum(r.end is None for r in rows)
    over40 = sum(1 for r in rows if r.n is not None and r.n > MAX_GAPS)
    print("rows with unknown end: %d (of which nClicks > 40: %d)" % (unknown_end, over40))
    longest = max((r.end - r.start for r in rows if r.end is not None))
    assert longest < 60, "a row with known end lasts >= 60 s"
    print("longest known-end row: %s s (< 60 asserted)" % longest)

    # duplicate flags
    grp = defaultdict(list)
    for r in rows:
        if r.n is not None and r.gaps is not None:
            grp[(tag_date[r.tag], r.n)].append(r)
    pairs = 0
    for key, rs in grp.items():
        for w in rs:
            if w.focal != 1 or any(g is None for g in w.gaps):
                continue
            for o in rs:
                if o.tag == w.tag or any(g is None for g in o.gaps):
                    continue
                if all(abs(x - y) <= DUP_TOL for x, y in zip(w.gaps, o.gaps)):
                    w.flag = True
                    o.flag = True
                    pairs += 1
    nflag = sum(r.flag for r in rows)
    print("duplicate flags: %d flagged rows (%d ordered wearer->other matches); by tag %s" % (
        nflag, pairs, dict(sorted(Counter(r.tag for r in rows if r.flag).items()))))

    # post hoc (review of #445): the plan's wording "every stored gap" read
    # literally, i.e. all 40 ICI columns, blank only matching blank
    ici = {line: [d.get("ICI%d" % k, "").strip() for k in range(1, MAX_GAPS + 1)] for line, d in s19}
    flag40 = set()
    for key, rs in grp.items():
        for w in rs:
            if w.focal != 1:
                continue
            for o in rs:
                if o.tag == w.tag:
                    continue
                ok = True
                for x, y in zip(ici[w.line], ici[o.line]):
                    if not x and not y:
                        continue
                    dx, dy = dec(x), dec(y)
                    if dx is None or dy is None or abs(dx - dy) > DUP_TOL:
                        ok = False
                        break
                if ok:
                    flag40.add(w.line)
                    flag40.add(o.line)
    print("post hoc: flagged rows comparing all 40 stored ICI columns: %d (lines only under the "
          "first n-1 rule: %s)" % (len(flag40), sorted({r.line for r in rows if r.flag} - flag40)))

    print("\ntag dates:")
    for t in sorted(tag_date):
        print("  %s %s" % (t, tag_date[t]))

    lab_h = build_labels(md_rows, sp_rows, "handv")
    notes = Counter()
    cases, reasons = select(rows, by_tag, tag_date, lab_h, True, notes)
    cases_nf, reasons_nf = select(rows, by_tag, tag_date, lab_h, False)
    print("\nprevious-coda / before-previous end-time ties encountered: %d" % notes["ties"])

    # counts per tag
    print("\nEligibility by tag (first failing reason):")
    short = ["unlab", "dupT", "wcall", "noprev", "prevunl", "othrun", "featunk", "dupH", "ret"]
    print("  %-7s %-10s %5s " % ("tag", "date", "cand") + " ".join("%7s" % s for s in short) + " %6s %6s" % ("heard1", "check"))
    tot = Counter()
    heard_by_tag = Counter(c["tag"] for c in cases if c["heard"])
    for t in sorted(by_tag):
        rc = Counter(reasons[r.idx] for r in by_tag[t] if r.focal == 1)
        cand = sum(1 for r in by_tag[t] if r.focal == 1)
        ok = sum(rc.values()) == cand
        tot.update(rc)
        tot["_cand"] += cand
        print("  %-7s %-10s %5d " % (t, tag_date[t], cand) + " ".join("%7d" % rc[x] for x in REASONS)
              + " %6d %6s" % (heard_by_tag[t], "ok" if ok else "BAD"))
    print("  %-7s %-10s %5d " % ("TOTAL", "", tot["_cand"]) + " ".join("%7d" % tot[x] for x in REASONS)
          + " %6d %6s" % (sum(heard_by_tag.values()),
                          "ok" if sum(tot[x] for x in REASONS) == tot["_cand"] else "BAD"))
    print("  reconciled: retained %d + exclusions %d = candidates %d" % (
        tot["retained"], sum(tot[x] for x in REASONS[:-1]), tot["_cand"]))
    ret_f = {k for k, v in reasons.items() if v == "retained"}
    ret_nf = {k for k, v in reasons_nf.items() if v == "retained"}
    print("  duplicate rule removes %d cases (retained without flags: %d); "
          "retained with flags but not without: %d" % (len(ret_nf - ret_f), len(ret_nf), len(ret_f - ret_nf)))

    by_date = defaultdict(Counter)
    for t in sorted(by_tag):
        for r in by_tag[t]:
            if r.focal == 1:
                by_date[tag_date[t]][reasons[r.idx]] += 1
                by_date[tag_date[t]]["_cand"] += 1
    print("\nBy date: candidates / retained / heard=1")
    for d in sorted(by_date):
        print("  %s %5d %5d %5d" % (d, by_date[d]["_cand"], by_date[d]["retained"],
                                    sum(c["heard"] for c in cases if c["date"] == d)))

    n = len(cases)
    nh = sum(c["heard"] for c in cases)
    print("\nRetained n=%d, heard=1 n=%d, heard=0 n=%d" % (n, nh, n - nh))
    for hv in (0, 1):
        cc = [c for c in cases if c["heard"] == hv]
        sw = sum(c["y"] for c in cc)
        print("  heard=%d: switches %d / %d (%.4f)" % (hv, sw, len(cc), sw / len(cc) if cc else float("nan")))
    print("  switch counts by date and heard (date: sw/n heard0 | sw/n heard1):")
    for d in sorted(set(c["date"] for c in cases)):
        z = [[sum(c["y"] for c in cases if c["date"] == d and c["heard"] == hv),
              sum(1 for c in cases if c["date"] == d and c["heard"] == hv)] for hv in (0, 1)]
        print("    %s  %d/%d | %d/%d" % (d, z[0][0], z[0][1], z[1][0], z[1][1]))
    print("  switch counts by tag and heard:")
    for t in sorted(set(c["tag"] for c in cases)):
        z = [[sum(c["y"] for c in cases if c["tag"] == t and c["heard"] == hv),
              sum(1 for c in cases if c["tag"] == t and c["heard"] == hv)] for hv in (0, 1)]
        print("    %s  %d/%d | %d/%d" % (t, z[0][0], z[0][1], z[1][0], z[1][1]))

    print("\nMAIN (handv):")
    ev = evaluate(cases, "main")
    print_eval(ev)
    b0, _ = fit_all(cases, FEATS0)
    print("  all-date M0: " + fmt_beta(b0, FEATS0))
    print("  rotation-null observed S = %.12f" % rotation_S(cases))
    dom_tag = max(sorted(heard_by_tag), key=lambda t: heard_by_tag[t])
    print("  dominant tag (most heard=1): %s (%d of %d heard=1 cases, share %.4f), date %s" % (
        dom_tag, heard_by_tag[dom_tag], nh, heard_by_tag[dom_tag] / nh, tag_date[dom_tag]))
    eligible_dates = [d for d, v in ev["per"].items() if v[1] >= 10]
    pos = sum(1 for d in eligible_dates if ev["per"][d][2] > 0)
    print("  dates with >=10 heard=1 cases: %d; per-date gain > 0 on %d" % (len(eligible_dates), pos))

    # post hoc (review of #445): raw and stratified odds ratios, nested covariate sets
    def cells(cc, key="heard"):
        return [[sum(1 for c in cc if c[key] == hv and c["y"] == yv) for yv in (1, 0)] for hv in (1, 0)]
    (a1, a0), (b1, b0) = cells(cases)
    print("  post hoc raw cue OR: %.6f" % ((a1 * b0) / (a0 * b1)))
    for key in ("tag", "date"):
        num = den = 0.0
        for k in sorted(set(c[key] for c in cases)):
            cc = [c for c in cases if c[key] == k]
            (x1, x0), (z1, z0) = cells(cc)
            num += x1 * z0 / len(cc)
            den += z1 * x0 / len(cc)
        print("  post hoc Mantel-Haenszel cue OR by %s: %.6f" % (key, num / den))
    for names in (["heard"], ["prev_i", "own_i", "prev_sw", "prev_113", "heard"],
                  ["log_gap", "heard"], ["prev_ovl", "heard"], ["log_gap", "prev_ovl", "heard"]):
        bb, _ = fit_all(cases, names)
        _, cf = lodo(cases, names)
        print("  post hoc cue coefficient with %s: %+.6f (negative in %d of %d folds)" % (
            "+".join(names), bb[-1], sum(1 for b in cf.values() if b[-1] < 0), len(cf)))

    for hv in (1, 0):
        gp = sorted(math.exp(c["log_gap"]) for c in cases if c["heard"] == hv)
        k = len(gp)
        med = gp[k // 2] if k % 2 else (gp[k // 2 - 1] + gp[k // 2]) / 2
        print("  post hoc median pause with heard=%d: %.4f s" % (hv, med))

    print("\nG4 (drop date %s):" % tag_date[dom_tag])
    rest = [c for c in cases if c["date"] != tag_date[dom_tag]]
    ev4 = evaluate(rest, "g4")
    print_eval(ev4)

    print("\nSENSITIVITY 1 (clean targets):")
    clean = [c for c in cases if c["clean"]]
    print("  targets dropped because an unknown-end non-wearer row starts in [t0, target end): %d" % notes["unknown_end_overlap"])
    print("  retained targets with unknown end (dropped): %d" % sum(1 for c in cases if c["t_end_unknown"]))
    print_eval(evaluate(clean, "clean"))

    print("\nSENSITIVITY 2 (autovbycoda labels):")
    lab_a = build_labels(md_rows, sp_rows, "autovbycoda")
    pairs = Counter((vowel_of(r, lab_h), vowel_of(r, lab_a)) for r in rows if r.focal == 1)
    nb = sum(v for (h, x), v in pairs.items() if h and x)
    print("  post hoc label agreement on wearer codas with both labels: %d of %d; disagreements %s" % (
        sum(v for (h, x), v in pairs.items() if h and x and h == x), nb,
        {"%s/%s" % k: v for k, v in pairs.items() if k[0] and k[1] and k[0] != k[1]}))
    cases_a, reasons_a = select(rows, by_tag, tag_date, lab_a, True)
    ca = Counter(reasons_a[r.idx] for r in rows if r.focal == 1)
    print("  eligibility: " + ", ".join("%s=%d" % (k, ca[k]) for k in REASONS))
    print("  heard=1 n=%d" % sum(c["heard"] for c in cases_a))
    print_eval(evaluate(cases_a, "auto"))

    with open(a.cases, "w", encoding="utf-8", newline="") as fh:
        cols = ["tag", "line", "date", "heard", "prev_i", "own_i", "prev_sw",
                "log_gap", "prev_113", "prev_ovl", "y"]
        fh.write("\t".join(cols) + "\n")
        for c in sorted(cases, key=lambda c: (c["tag"], c["line"])):
            out = []
            for k in cols:
                v = c[k]
                out.append("%.12f" % v if isinstance(v, float) else str(v))
            fh.write("\t".join(out) + "\n")
    print("\nwrote %d cases to %s" % (n, a.cases))


if __name__ == "__main__":
    main()
