"""Independent checker for experiments/voice-reply-plan.md (standard library only).

Usage: python3 -I voice_reply_check.py ROOT [--cases PATH] [--ipi exact|tick|tolerance|float]
                                           [--zero-ici missing|gap] [--coverage near|any]
       python3 -I voice_reply_check.py --self-test

Post hoc (review of #386): the IPI band edges are compared in exact rational
arithmetic on the stored decimal strings (default). "tick" first moves each
stored IPI to the nearest tick of its tag's grid; "tolerance" is the earlier
binary-float rule with 1e-9; "float" is binary floats with no tolerance on the
IPI bands.

Post hoc (contributor self-review of #386): a stored ICI of exactly 0 is not a
possible gap, so by default it ends the stored gaps and the coda's end is
unknown (as for a NaN gap). "--zero-ici gap" is the earlier rule.

Post hoc (review of #386 after #403): a non-reply (y = 0) needs an annotated coda
of any role on the same tag and REC starting in (t0 + 3, t0 + 33]; otherwise
the outcome is unknown. "--coverage any" is the frozen plan's rule (any later
coda in the REC).
"""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction

S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S01_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
DEV_DATES = ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
             "2015-03-19", "2015-03-26", "2015-03-31"]
TOL = 1e-9
BAND = "exact"  # IPI band arithmetic, see module docstring
COVER = "near"  # non-reply coverage: "near" (coda within 30 s after horizon) or "any" (plan)
ZERO = "missing"  # a stored ICI of exactly 0: "missing" (default) or "gap" (earlier)
HORIZON = 3.0
LAM = 1.0

REASONS = ["no focal label", "no recent wearer coda", "cue overlaps wearer coda",
           "wearer already calling", "no answered voice", "no IPI",
           "voice close to wearer", "ambiguous voice", "duplicate in history",
           "duplicate in target", "incomplete coda"]


def fmt(x):
    if x is None:
        return "NA"
    if isinstance(x, int):
        return str(x)
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return str(x)
    return "%.9f" % x if abs(x) >= 1e-3 or x == 0 else "%.9e" % x


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fnum(s):
    s = s.strip()
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def gap_prefix(raw, zero=None):
    """Stored gaps (strings) up to the first missing one: empty/unparsable, or 0 unless zero == "gap"."""
    zero = ZERO if zero is None else zero
    out = []
    for s in raw:
        v = fnum(s)
        if v is None or math.isnan(v) or (v == 0.0 and zero != "gap"):
            break
        out.append(v)
    return out


def dec(s):
    """Exact rational value of a plain decimal string such as '3.4666667' or '2.5e-1'."""
    s = s.strip().lower()
    if not s:
        return None
    exp = 0
    if "e" in s:
        s, e = s.split("e", 1)
        try:
            exp = int(e)
        except ValueError:
            return None
    neg = s.startswith("-")
    s = s.lstrip("+-")
    ip, _, fp = s.partition(".")
    if not (ip + fp).isdigit():
        return None
    v = Fraction(int(ip + fp), 10 ** len(fp)) * Fraction(10) ** exp
    return -v if neg else v


def mid(vals):
    vals = sorted(vals)
    m = len(vals)
    return vals[m // 2] if m % 2 else (vals[m // 2 - 1] + vals[m // 2]) / 2


def grid_rate(xs):
    """The unique integer ticks/ms in 1..200 putting every value within 0.0004 tick of a tick."""
    hits = []
    for rate in range(1, 201):
        ok = True
        for x in xs:
            t = x * rate
            if abs(t - math.floor(t + Fraction(1, 2))) > Fraction(1, 2500):
                ok = False
                break
        if ok:
            hits.append(rate)
    return hits[0] if len(hits) == 1 else None


def band_ipi(c):
    return {"exact": c.ipq, "tick": c.ipt}.get(BAND, c.ipi)


def within(x, y, lim):
    """|IPI(x) - IPI(y)| <= lim, lim a decimal string, in the BAND arithmetic."""
    u, v = band_ipi(x), band_ipi(y)
    if BAND in ("exact", "tick"):
        return abs(u - v) <= dec(lim)
    return abs(u - v) <= float(lim) + (TOL if BAND == "tolerance" else 0.0)


def norm_date(s):
    s = s.strip()
    for sep in ("/", "-"):
        parts = s.split(sep)
        if len(parts) == 3 and len(parts[2]) == 4:
            d, m, y = parts
            return "%04d-%02d-%02d" % (int(y), int(m), int(d))
    return None


class Coda:
    __slots__ = ("row", "tag", "rec", "start", "end", "n", "gaps", "focal",
                 "ipi", "flag", "date", "num", "complete", "ipq", "ipt", "raw")


def load(root):
    p19 = root + "/S19A/dswp-2014-2016-retagged-maor-2025.csv"
    p01 = root + "/S01/DominicaCodas.csv"
    if sha256(p19) != S19A_SHA:
        sys.exit("S19A checksum mismatch")
    if sha256(p01) != S01_SHA:
        sys.exit("S01 checksum mismatch")
    num_date = {}
    with open(p01, encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        h = next(r)
        ci, di = h.index("codaNUM2018"), h.index("Date")
        for rec in r:
            d = norm_date(rec[di])
            if d is not None:
                num_date[rec[ci].strip()] = d
    codas = []
    with open(p19, encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        h = next(r)
        ix = {k: i for i, k in enumerate(h)}
        ici = [ix["ICI%d" % k] for k in range(1, 41)]
        ipi = [ix["IPI%d" % k] for k in range(1, 41)]
        for i, rec in enumerate(r):
            c = Coda()
            c.row = i + 2
            c.tag = rec[ix["Tag"]].strip()
            c.rec = rec[ix["REC"]].strip()
            c.start = float(rec[ix["TsTo"]])
            c.n = int(float(rec[ix["nClicks"]]))
            # only ICI1..ICI40 exist. Post hoc (review of #386): a row whose declared
            # clicks need more gaps than it stores is incomplete; its end is unknown and
            # c.end is only the end of the stored prefix. A stored 0 counts as missing.
            need = max(c.n - 1, 0)
            gaps = gap_prefix([rec[ici[k]] for k in range(min(need, 40))])
            c.gaps = gaps
            c.complete = len(gaps) == need
            c.end = c.start + sum(gaps)
            fo = rec[ix["Focal"]].strip()
            c.focal = None if fo == "" else (1 if float(fo) == 1.0 else 0)
            vals, raw = [], []
            for k in ipi:
                v = fnum(rec[k])
                if v is not None and math.isfinite(v) and v > 0 and v != 65535:
                    vals.append(v)
                    raw.append(dec(rec[k]))
            c.raw = raw
            c.ipq = mid(raw) if len(raw) >= 3 else None
            c.ipt = None
            if len(vals) >= 3:
                vals.sort()
                m = len(vals)
                c.ipi = vals[m // 2] if m % 2 else 0.5 * (vals[m // 2 - 1] + vals[m // 2])
            else:
                c.ipi = None
            c.flag = False
            c.num = rec[ix["codaNUM2018"]].strip()
            codas.append(c)
    # tag date = most common joined date
    tagdates = defaultdict(Counter)
    for c in codas:
        d = num_date.get(c.num)
        if d is not None:
            tagdates[c.tag][d] += 1
    tag_date = {}
    for t, cnt in tagdates.items():
        best = max(cnt.values())
        tag_date[t] = min(d for d, v in cnt.items() if v == best)
    for c in codas:
        c.date = tag_date.get(c.tag)
    by_tag = defaultdict(list)
    for c in codas:
        by_tag[c.tag].extend(c.raw)
    rates = {t: grid_rate(xs) for t, xs in by_tag.items()}
    for c in codas:
        r = rates[c.tag]
        if r and c.ipq is not None:
            c.ipt = mid([Fraction(math.floor(x * r + Fraction(1, 2)), r) for x in c.raw])
    return codas, tag_date, rates


def flag_duplicates(codas):
    by_date_tag = defaultdict(lambda: defaultdict(list))
    for c in codas:
        by_date_tag[c.date][c.tag].append(c)
    for d, tags in by_date_tag.items():
        for tx, lx in tags.items():
            for ty, ly in tags.items():
                if tx == ty:
                    continue
                for a in lx:
                    if a.focal != 1 or not a.complete:
                        continue
                    for b in ly:
                        if a.n != b.n or not b.complete:
                            continue
                        if all(abs(g1 - g2) <= 0.002 + TOL for g1, g2 in zip(a.gaps, b.gaps)):
                            a.flag = True
                            b.flag = True


def build_cases(codas):
    groups = defaultdict(list)
    for c in codas:
        groups[(c.tag, c.rec)].append(c)
    for g in groups.values():
        g.sort(key=lambda c: (c.start, c.row))
    out = []  # dicts
    for c in codas:
        if c.focal is None:
            out.append({"c": c, "reason": "no focal label"})
            continue
        if c.focal != 0:
            continue
        g = groups[(c.tag, c.rec)]
        wear = [x for x in g if x.focal == 1]
        non = [x for x in g if x.focal == 0]
        t0 = c.end
        res = {"c": c}
        out.append(res)
        if not c.complete or any((not x.complete) and x.start <= t0 and x.end >= t0 - 40 - TOL
                                 for x in g):
            res["reason"] = "incomplete coda"
            continue
        cands = [x for x in wear if x.end <= t0]
        if not cands:
            res["reason"] = "no recent wearer coda"
            continue
        W = max(cands, key=lambda x: (x.end, x.row))
        if t0 - W.end > 30 + TOL:
            res["reason"] = "no recent wearer coda"
            continue
        if c.start < W.end:
            res["reason"] = "cue overlaps wearer coda"
            continue
        if any(c.start <= x.start <= t0 for x in wear):
            res["reason"] = "wearer already calling"
            continue
        # post hoc (review of #386): a wearer coda begun before the cue and not
        # finished by t0 is also already calling
        if any(x.start < c.start and x.end > t0 for x in wear):
            res["reason"] = "wearer already calling"
            continue
        ac = [x for x in non if x.end <= W.start and W.start - x.end <= 10 + TOL]
        if not ac:
            res["reason"] = "no answered voice"
            continue
        A = max(ac, key=lambda x: (x.end, x.row))
        if band_ipi(c) is None or band_ipi(A) is None or band_ipi(W) is None:
            res["reason"] = "no IPI"
            continue
        if within(c, W, "0.10") or within(A, W, "0.10"):
            res["reason"] = "voice close to wearer"
            continue
        if within(c, A, "0.10") and not within(c, A, "0.05"):
            res["reason"] = "ambiguous voice"
            continue
        same = 1 if within(c, A, "0.05") else 0
        lo = min(A.start, t0 - 30)
        if any(x.flag and x.start <= t0 and x.end >= lo for x in g):
            res["reason"] = "duplicate in history"
            continue
        if any(x.flag and t0 < x.start <= t0 + HORIZON + TOL for x in g):
            res["reason"] = "duplicate in target"
            continue
        res["reason"] = None
        res["same"] = same
        if any(t0 < x.start <= t0 + HORIZON + TOL for x in wear):
            y = 1
        elif any(x.start > t0 + HORIZON + TOL and (COVER == "any" or x.start <= t0 + HORIZON + 30 + TOL)
                 for x in g):
            y = 0
        else:
            y = None
        res["y"] = y
        f1 = math.log10(t0 - W.end) if t0 - W.end > 0 else math.log10(0.001)
        f2 = math.log10(max(c.start - W.end, 0.001))
        f3 = sum(1 for x in wear if t0 - 30 - TOL <= x.end <= t0)
        f4 = sum(1 for x in non if t0 - 30 - TOL <= x.end <= t0)
        f5 = math.log10(c.n)
        res["x"] = [f1, f2, float(f3), float(f4), f5]
        if t0 - W.end <= 0:
            res["warn"] = "t0 == W.end"
    return out


# ---------------- ridge logistic regression ----------------

def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        p = M[col][col]
        for r in range(col + 1, n):
            f = M[r][col] / p
            if f != 0.0:
                for k in range(col, n + 1):
                    M[r][k] -= f * M[col][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        s = M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))
        x[r] = s / M[r][r]
    return x


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def fit(X, y):
    k = len(X[0])
    mu = [sum(r[j] for r in X) / len(X) for j in range(k)]
    sd = []
    for j in range(k):
        v = sum((r[j] - mu[j]) ** 2 for r in X) / len(X)
        s = math.sqrt(v)
        sd.append(s if s > 0 else 1.0)
    Z = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(k)] for r in X]
    w = [0.0] * (k + 1)
    for it in range(200):
        g = [0.0] * (k + 1)
        H = [[0.0] * (k + 1) for _ in range(k + 1)]
        for z, yi in zip(Z, y):
            p = sigmoid(sum(a * b for a, b in zip(w, z)))
            r = p - yi
            q = p * (1 - p)
            for a in range(k + 1):
                g[a] += r * z[a]
                za = q * z[a]
                for b in range(k + 1):
                    H[a][b] += za * z[b]
        for a in range(1, k + 1):
            g[a] += LAM * w[a]
            H[a][a] += LAM
        step = solve(H, g)
        w = [wi - si for wi, si in zip(w, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    else:
        raise RuntimeError("Newton did not converge")
    return w, mu, sd


def predict(model, x):
    w, mu, sd = model
    z = w[0] + sum(w[j + 1] * (x[j] - mu[j]) / sd[j] for j in range(len(x)))
    return sigmoid(z)


def brier(model, cases, cue):
    s = 0.0
    for c in cases:
        x = c["x"] + ([float(c["same"])] if cue else [])
        s += (predict(model, x) - c["yy"]) ** 2
    return s / len(cases)


def fit_cases(cases, cue):
    X = [c["x"] + ([float(c["same"])] if cue else []) for c in cases]
    y = [float(c["yy"]) for c in cases]
    return fit(X, y)


def lodo(by_date, dates, label):
    dates = [d for d in dates if by_date.get(d)]
    print("LODO [%s] dates=%d" % (label, len(dates)))
    print("  date n n_same n_diff replies brier_base brier_cue gain same_coef")
    gains, coefs = [], []
    for d in dates:
        train = [c for e in dates if e != d for c in by_date[e]]
        test = by_date[d]
        mb = fit_cases(train, False)
        mc = fit_cases(train, True)
        bb, bc = brier(mb, test, False), brier(mc, test, True)
        ns = sum(c["same"] for c in test)
        rep = sum(c["yy"] for c in test)
        gains.append(bb - bc)
        coefs.append(mc[0][-1])
        print("  %s %d %d %d %d %s %s %s %s" % (d, len(test), ns, len(test) - ns, rep,
                                              fmt(bb), fmt(bc), fmt(bb - bc), fmt(mc[0][-1])))
    mg = sum(gains) / len(gains) if gains else None
    print("  mean_gain %s  dates_gain_pos %d/%d  coef_pos %d/%d" % (
        fmt(mg), sum(g > 0 for g in gains), len(gains), sum(c > 0 for c in coefs), len(coefs)))
    return mg, gains, coefs


def mh(by_date, dates):
    num = den = 0.0
    used = 0
    for d in dates:
        cs = by_date.get(d, [])
        s = [c for c in cs if c["same"] == 1]
        f = [c for c in cs if c["same"] == 0]
        if not s or not f:
            continue
        ns, nd = len(s), len(f)
        w = ns * nd / (ns + nd)
        num += w * (sum(c["yy"] for c in s) / ns - sum(c["yy"] for c in f) / nd)
        den += w
        used += 1
    return (num / den if den > 0 else None), used


def mk(row, focal, start, n=5, gap=0.2, ipi=3.0, stored=None, tag="t", rec="r"):
    c = Coda()
    c.row, c.tag, c.rec, c.focal, c.start, c.n, c.ipi = row, tag, rec, focal, start, n, ipi
    c.ipq = c.ipt = None if ipi is None else dec(repr(ipi))
    c.raw = []
    c.gaps = [gap] * (n - 1 if stored is None else stored)
    c.complete = len(c.gaps) == n - 1
    c.end = start + sum(c.gaps)
    c.flag, c.date, c.num = False, "d", ""
    return c


def self_test():
    def one(stream, cue):
        return [r for r in build_cases(stream) if r["c"] is cue][0]
    A, W = mk(1, 0, 0.0, ipi=3.5), mk(2, 1, 1.5)
    C = mk(3, 0, 3.0, ipi=3.52)
    R, Z = mk(4, 1, C.end + 1.0), mk(5, 0, C.end + 10.0, ipi=4.0)
    r = one([A, W, C, R, Z], C)
    assert r["reason"] is None and r["same"] == 1 and r["y"] == 1, r
    # incomplete wearer coda as the last wearer coda -> abstain
    Wi = mk(2, 1, 1.5, n=12, stored=4)
    assert one([A, Wi, C, R, Z], C)["reason"] == "incomplete coda"
    # incomplete cue -> abstain
    Ci = mk(3, 0, 3.0, ipi=3.52, n=9, stored=4)
    assert one([A, W, Ci, R, Z], Ci)["reason"] == "incomplete coda"
    # incomplete coda well before the history window does not block
    far = mk(0, 1, C.end - 45.0, n=12, stored=4)
    assert one([far, A, W, C, R, Z], C)["reason"] is None
    # post hoc: a stored ICI of exactly 0 is a missing gap (unknown end)
    # post hoc: non-reply coverage needs a coda within 30 s after the horizon
    global COVER
    assert one([A, W, C, mk(8, 0, C.end + 33.0, ipi=4.0)], C)["y"] == 0
    assert one([A, W, C, mk(8, 0, C.end + 33.5, ipi=4.0)], C)["y"] is None
    assert one([A, W, C, R, mk(8, 0, C.end + 33.5, ipi=4.0)], C)["y"] == 1
    COVER = "any"
    assert one([A, W, C, mk(8, 0, C.end + 33.5, ipi=4.0)], C)["y"] == 0
    COVER = "near"
    assert gap_prefix(["0.2", "0.0", "0.3"], "missing") == [0.2]
    assert gap_prefix(["0.2", "0", "0.3"], "gap") == [0.2, 0.0, 0.3]
    assert gap_prefix(["0.2", "1e-07", "", "0.3"], "missing") == [0.2, 1e-07]
    Cz = mk(3, 0, 3.0, ipi=3.52, n=5, stored=len(gap_prefix(["0.2", "0.0", "0.2", "0.2"], "missing")))
    assert one([A, W, Cz, R, Z], Cz)["reason"] == "incomplete coda"
    Wz = mk(2, 1, 1.5, n=5, stored=len(gap_prefix(["0.2", "0.2", "0.2", "0"], "missing")))
    assert one([A, Wz, C, R, Z], C)["reason"] == "incomplete coda"
    Wg = mk(2, 1, 1.5, n=5, stored=len(gap_prefix(["0.2", "0.2", "0.2", "0"], "gap")))
    assert one([A, Wg, C, R, Z], C)["reason"] is None
    # wearer coda [2.9, 4.9] already running when the cue [3.0, 3.8] starts
    Cs = mk(3, 0, 3.0, ipi=3.52)
    Wp = mk(7, 1, 2.9, gap=0.5)
    assert one([A, W, Wp, Cs, R, Z], Cs)["reason"] == "wearer already calling"
    # post hoc (review of #386): exact band edges on stored strings
    global BAND

    def edge(cue, ans, wearer="2.0", band="exact"):
        global BAND
        BAND = band
        xs = []
        for row, fo, st, sv in ((1, 0, 0.0, ans), (2, 1, 1.5, wearer), (3, 0, 3.0, cue)):
            x = mk(row, fo, st, ipi=float(sv))
            x.ipq = x.ipt = dec(sv)
            xs.append(x)
        cue_c = xs[2]
        out = one(xs + [mk(4, 1, cue_c.end + 1.0, ipi=2.0), mk(5, 0, cue_c.end + 10.0, ipi=9.0)], cue_c)
        BAND = "exact"
        return out
    assert dec("3.4666667") - dec("3.4166667") == dec("0.05")
    assert edge("3.4666667", "3.4166667")["same"] == 1            # exactly 0.05 apart: inside
    assert edge("3.4666667", "3.4166667", "2.0", "float")["reason"] == "ambiguous voice"
    assert edge("3.4666668", "3.4166667")["reason"] == "ambiguous voice"
    assert edge("3.5", "3.4")["reason"] == "ambiguous voice"      # exactly 0.10: not distant
    assert edge("3.5000001", "3.4")["same"] == 0
    assert edge("3.1", "3.5", "3.0")["reason"] == "voice close to wearer"
    assert mid([dec("3.1"), dec("3.2"), dec("3.3"), dec("3.5")]) == dec("3.25")
    assert grid_rate([dec("3.1083333"), dec("3.158333"), dec("2.95")]) == 120
    assert grid_rate([dec("3.104"), dec("3.16"), dec("2.952")]) == 125
    print("checker self-test passed")


def main():
    args = sys.argv[1:]
    if "--self-test" in args:
        self_test()
        return
    cases_path = None
    if "--cases" in args:
        i = args.index("--cases")
        cases_path = args[i + 1]
        del args[i:i + 2]
    global BAND
    if "--ipi" in args:
        i = args.index("--ipi")
        BAND = args[i + 1]
        del args[i:i + 2]
        if BAND not in ("exact", "tick", "tolerance", "float"):
            sys.exit("--ipi must be exact, tick, tolerance or float")
    global ZERO
    if "--zero-ici" in args:
        i = args.index("--zero-ici")
        ZERO = args[i + 1]
        del args[i:i + 2]
        if ZERO not in ("missing", "gap"):
            sys.exit("--zero-ici must be missing or gap")
    global COVER
    if "--coverage" in args:
        i = args.index("--coverage")
        COVER = args[i + 1]
        del args[i:i + 2]
        if COVER not in ("near", "any"):
            sys.exit("--coverage must be near or any")
    root = args[0]
    codas, tag_date, rates = load(root)
    flag_duplicates(codas)
    res = build_cases(codas)
    print("checksums OK; rows %d; flagged duplicate rows %d" % (
        len(codas), sum(c.flag for c in codas)))
    print("IPI band arithmetic: %s" % BAND)
    print("non-reply coverage: %s" % COVER)
    print("stored ICI of exactly 0: %s; incomplete rows %d" % (ZERO, sum(not c.complete for c in codas)))
    for r in sorted({v for v in rates.values()}, key=str):
        print("  IPI grid %s ticks/ms: %s" % (r, " ".join(sorted(t for t in rates if rates[t] == r))))
    print("tag dates:")
    for t in sorted(tag_date):
        print("  %s %s" % (t, tag_date[t]))
    notag = sorted({c.tag for c in codas if c.tag not in tag_date})
    if notag:
        print("tags without date:", notag)
    for r in res:
        if "warn" in r:
            print("WARNING", r["c"].tag, r["c"].row, r["warn"])

    if cases_path:
        with open(cases_path, "w", newline="") as f:
            f.write("tag\trow\tdate\tlabel\ty\n")
            for r in sorted(res, key=lambda r: r["c"].row):
                c = r["c"]
                lab = r["reason"] if r["reason"] else ("same" if r["same"] else "different")
                y = "" if r["reason"] else ("unknown" if r["y"] is None else str(r["y"]))
                f.write("%s\t%d\t%s\t%s\t%s\n" % (c.tag, c.row, c.date, lab, y))

    def reconcile(sel, title):
        nf = sum(1 for r in sel if r["reason"] == "no focal label")
        nw = len(sel) - nf
        print("%s: candidates non-wearer %d + no-focal-label %d = %d" % (title, nw, nf, len(sel)))
        cnt = Counter(r["reason"] for r in sel if r["reason"])
        for k in REASONS:
            print("  %-26s %d" % (k, cnt.get(k, 0)))
        kept = [r for r in sel if not r["reason"]]
        known = [r for r in kept if r["y"] is not None]
        unk = len(kept) - len(known)
        print("  retained known %d (same %d, different %d, replies %d); unknown %d" % (
            len(known), sum(r["same"] for r in known), sum(1 - r["same"] for r in known),
            sum(r["y"] for r in known), unk))
        tot = sum(cnt.values()) + len(known) + unk
        print("  reconcile: %d reasons + %d known + %d unknown = %d (%s)" % (
            sum(cnt.values()), len(known), unk, tot, "OK" if tot == len(sel) else "MISMATCH"))

    dev = dev_set = set(DEV_DATES)
    reconcile([r for r in res if r["c"].date in dev], "DEV")
    reconcile([r for r in res if r["c"].date not in dev], "SECONDARY")

    def by_date_of(mode):
        out = defaultdict(list)
        for r in res:
            if r["reason"]:
                continue
            y = r["y"]
            if y is None:
                if mode is None:
                    continue
                y = mode
            r2 = dict(r)
            r2["yy"] = y
            out[r["c"].date].append(r2)
        return out

    bd = by_date_of(None)
    print()
    print("Per dev date known cases (n, same, diff):")
    for d in DEV_DATES:
        cs = bd.get(d, [])
        ns = sum(c["same"] for c in cs)
        print("  %s %d %d %d" % (d, len(cs), ns, len(cs) - ns))
    enough = sum(1 for d in DEV_DATES if sum(c["same"] for c in bd.get(d, [])) >= 5
                 and sum(1 - c["same"] for c in bd.get(d, [])) >= 5)
    print("dev dates with >=5 same and >=5 different: %d (minimum 3)" % enough)
    print()
    mg, gains, coefs = lodo(bd, DEV_DATES, "primary, unknown dropped")
    rd, used = mh(bd, DEV_DATES)
    print("MH risk difference (dev, same - different): %s over %d strata" % (fmt(rd), used))
    print()
    for v in (1, 0):
        bv = by_date_of(v)
        lodo(bv, DEV_DATES, "imputation sensitivity: unknown = %d" % v)
        print("  MH risk difference: %s" % fmt(mh(bv, DEV_DATES)[0]))
        print()
    # every completion of the unknown development outcomes
    unk = [r for r in res if not r["reason"] and r["y"] is None and r["c"].date in dev_set]
    mhs, gns = [], []
    import io, contextlib
    for bits in range(2 ** len(unk)):
        val = {id(r): (bits >> k) & 1 for k, r in enumerate(unk)}
        out = defaultdict(list)
        for r in res:
            if r["reason"] or r["c"].date not in dev_set:
                continue
            r2 = dict(r)
            r2["yy"] = r["y"] if r["y"] is not None else val[id(r)]
            out[r["c"].date].append(r2)
        mhs.append(mh(out, DEV_DATES)[0])
        with contextlib.redirect_stdout(io.StringIO()):
            gns.append(lodo(out, DEV_DATES, "")[0])
    print("All %d completions of %d unknown outcomes: MH %s to %s; gain %s to %s" % (
        len(mhs), len(unk), fmt(min(mhs)), fmt(max(mhs)), fmt(min(gns)), fmt(max(gns))))
    print()
    # dominant date refit
    dd = max((d for d in DEV_DATES if bd.get(d)), key=lambda d: (len(bd[d]), d))
    print("Dominant date dropped: %s (n=%d)" % (dd, len(bd[dd])))
    lodo(bd, [d for d in DEV_DATES if d != dd], "dominant date dropped")
    print()
    # secondary
    train = [c for d in DEV_DATES for c in bd.get(d, [])]
    mb = fit_cases(train, False)
    mc = fit_cases(train, True)
    print("Model trained on all dev known cases (n=%d): same_coef %s" % (len(train), fmt(mc[0][-1])))
    print("  base weights:", " ".join(fmt(v) for v in mb[0]))
    print("  cue weights: ", " ".join(fmt(v) for v in mc[0]))
    sec = sorted(d for d in bd if d not in dev)
    print("SECONDARY (later dates), trained on all dev:")
    print("  date n n_same n_diff replies brier_base brier_cue gain")
    sg = []
    for d in sec:
        test = bd[d]
        bb, bc = brier(mb, test, False), brier(mc, test, True)
        ns = sum(c["same"] for c in test)
        sg.append(bb - bc)
        print("  %s %d %d %d %d %s %s %s" % (d, len(test), ns, len(test) - ns,
                                           sum(c["yy"] for c in test), fmt(bb), fmt(bc), fmt(bb - bc)))
    print("  mean_gain %s over %d dates" % (fmt(sum(sg) / len(sg)) if sg else "NA", len(sg)))
    rd2, used2 = mh(bd, sec)
    print("  MH risk difference (secondary): %s over %d strata" % (fmt(rd2), used2))


if __name__ == "__main__":
    main()
