"""Independent re-implementation of experiments/size-reply-plan.md.

Pure standard library: own CSV parsing, own ridge-logistic Newton solver.
Usage: python -I size_reply_check.py DATA_ROOT [--cases FILE] [--coverage-any] [--wearer-ipi-all]
"""
import hashlib
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
SHA = {S19A: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       S01: "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"}
DEV = ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
       "2015-03-19", "2015-03-26", "2015-03-31"]
TOL = 1e-9
# post hoc fix 3: exact IPIs, each stored string snapped to its tag's ms grid
GRID = {"sw115b": 125, "sw133b": 125, "sw134a": 125}  # all other tags: 120
BAND = Fraction(1, 10)
REACH = 10.0  # post hoc fix 1: reach of an incomplete coda of unknown end (s)
# post hoc fix 4: y = 0 needs a coda (any role) starting in (t0 + 3, t0 + 3 + COVER];
# COVER = None restores the frozen rule (any later coda)
COVER = 30.0
# post hoc fix 5: flagged (disputed) wearer codas never enter the wearer IPI;
# True restores the first-scored rule
FLAGGED_IPI = False
REASONS = ["no focal label", "end unknown", "no recent wearer coda", "cue overlaps wearer coda",
           "wearer already calling", "no IPI", "voice close to wearer",
           "duplicate in history", "duplicate in target", "wearer IPI only flagged"]


# ---------------------------------------------------------------- CSV
def split_line(line):
    """Split one CSV line honouring double quotes (no embedded newlines)."""
    out, cur, inq, i = [], [], False, 0
    while i < len(line):
        ch = line[i]
        if inq:
            if ch == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    cur.append('"'); i += 1
                else:
                    inq = False
            else:
                cur.append(ch)
        elif ch == '"':
            inq = True
        elif ch == ',':
            out.append("".join(cur)); cur = []
        else:
            cur.append(ch)
        i += 1
    out.append("".join(cur))
    return out


def read_csv(path):
    with open(path, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8-sig")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lines = [ln[:-1] if ln.endswith("\r") else ln for ln in lines]
    header = split_line(lines[0])
    rows = []
    for k, ln in enumerate(lines[1:], start=2):  # header is line 1
        vals = split_line(ln)
        if len(vals) != len(header):
            raise ValueError("bad field count at line %d of %s" % (k, path))
        rows.append((k, dict(zip(header, vals))))
    return rows


def fnum(s):
    try:
        v = float(s)
    except ValueError:
        return float("nan")
    return v


def key_num(s):
    v = fnum(s)
    return int(v) if math.isfinite(v) and v == int(v) else s.strip()


def median(v):
    v = sorted(v); n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def exact_ipi(s, tag):
    """Stored IPI string -> Fraction on the tag's grid, or None (not usable)."""
    try:
        v = Fraction(s.strip())
    except (ValueError, ZeroDivisionError):
        return None
    if v <= 0 or v == 65535:
        return None
    g = GRID.get(tag, 120)
    k = round(v * g)
    if abs(v * g - k) > Fraction(g, 100000):
        raise ValueError("IPI %s on %s is off the 1/%d ms grid" % (s, tag, g))
    return Fraction(k, g)


# ---------------------------------------------------------------- data
class Coda:
    pass


def load(root):
    for rel, h in SHA.items():
        with open(root + "/" + rel, "rb") as f:
            got = hashlib.sha256(f.read()).hexdigest()
        if got != h:
            sys.exit("SHA-256 mismatch for %s: %s" % (rel, got))
    s01 = {}
    for _, r in read_csv(root + "/" + S01):
        d, m, y = r["Date"].strip().replace("-", "/").split("/")  # dd/mm/yyyy or dd-mm-yyyy
        s01[key_num(r["codaNUM2018"])] = "%04d-%02d-%02d" % (int(y), int(m), int(d))
    codas, tagdates = [], defaultdict(Counter)
    for rid, r in read_csv(root + "/" + S19A):
        c = Coda()
        c.row, c.tag, c.rec = rid, r["Tag"], r["REC"]
        c.focal = {"1.0": 1, "0.0": 0}.get(r["Focal"])
        c.n = int(fnum(r["nClicks"]))
        c.start = fnum(r["TsTo"])
        gaps = []
        for i in range(1, c.n):
            g = fnum(r.get("ICI%d" % i, ""))  # columns stop at ICI40: missing -> 0
            gaps.append(g if math.isfinite(g) else 0.0)
        c.gaps = gaps
        c.end = c.start + sum(gaps)  # lower bound if the gap vector is incomplete
        # post hoc fix 1: only 40 ICI columns exist and stored zeros mean missing gaps
        c.complete = c.n - 1 <= 40 and all(g > 0 for g in gaps)
        ipis = [exact_ipi(r["IPI%d" % i], c.tag) for i in range(1, 41)]
        ipis = [v for v in ipis if v is not None]
        c.ipi = median(ipis) if len(ipis) >= 3 else None
        c.flag = False
        k = key_num(r["codaNUM2018"])
        if k in s01:
            tagdates[c.tag][s01[k]] += 1
        codas.append(c)
    tagdate = {}
    for t, cnt in tagdates.items():
        best = max(cnt.values())
        tagdate[t] = min(d for d, v in cnt.items() if v == best)  # tie: earliest
    for c in codas:
        c.date = tagdate.get(c.tag)
    return codas


def flag_duplicates(codas):
    bydate = defaultdict(lambda: defaultdict(list))
    for c in codas:
        bydate[c.date][c.tag].append(c)
    for tags in bydate.values():
        for x in tags:
            for y in tags:
                if x == y:
                    continue
                for a in tags[x]:
                    if a.focal != 1:
                        continue
                    for b in tags[y]:
                        if a.n == b.n and all(abs(p - q) <= 0.002 + TOL
                                              for p, q in zip(a.gaps, b.gaps)):
                            a.flag = b.flag = True


# ---------------------------------------------------------------- cases
def build_cases(codas):
    streams = defaultdict(list)
    for c in codas:
        streams[(c.tag, c.rec)].append(c)
    for s in streams.values():
        s.sort(key=lambda c: (c.start, c.row))
    out = []
    for c in codas:
        if c.focal == 1:
            continue
        case = {"c": c, "label": None, "y": None}
        out.append(case)
        if c.focal is None:
            case["label"] = "no focal label"; continue
        s = streams[(c.tag, c.rec)]
        t0 = c.end
        if not c.complete or any(
                x is not c and not x.complete and t0 - 30 - REACH <= x.start <= t0 for x in s):
            case["label"] = "end unknown"; continue
        fin_w = sorted((x for x in s if x.focal == 1 and x.end <= t0 and x is not c),
                       key=lambda x: (x.end, x.row))
        if not fin_w or t0 - fin_w[-1].end > 30 + TOL:
            case["label"] = "no recent wearer coda"; continue
        W = fin_w[-1]
        if c.start < W.end:
            case["label"] = "cue overlaps wearer coda"; continue
        # post hoc fix 2: a wearer coda that started before the cue and still runs
        # at the cue start counts as already calling
        if any(x.focal == 1 and x is not c and x.start <= t0
               and (x.start >= c.start or x.end > c.start) for x in s):
            case["label"] = "wearer already calling"; continue
        any_ipi = [x for x in fin_w if x.ipi is not None]
        with_ipi = [x.ipi for x in any_ipi if FLAGGED_IPI or not x.flag][-5:]
        if c.ipi is None or not any_ipi:
            case["label"] = "no IPI"; continue
        if with_ipi:
            wipi = median(with_ipi)
            delta = c.ipi - wipi
            if abs(delta) <= BAND:
                case["label"] = "voice close to wearer"; continue
        if any(x.flag and x.start <= t0 and x.end >= t0 - 30 for x in s):
            case["label"] = "duplicate in history"; continue
        if any(x.flag and t0 < x.start <= t0 + 3 for x in s):
            case["label"] = "duplicate in target"; continue
        if not with_ipi:
            case["label"] = "wearer IPI only flagged"; continue
        case["label"] = "larger" if delta > 0 else "smaller"
        nw = sum(1 for x in s if x.focal == 1 and x.end <= t0 and x.end >= t0 - 30)
        nn = 1 + sum(1 for x in s if x.focal == 0 and x is not c
                     and x.end <= t0 and x.end >= t0 - 30)
        case["x"] = [math.log10(t0 - W.end), math.log10(max(c.start - W.end, 0.001)),
                     nw, nn, math.log10(c.n), float(wipi)]
        case["cue"] = 1 if delta > 0 else 0
        if any(x.focal == 1 and t0 < x.start <= t0 + 3 for x in s):
            case["y"] = 1
        elif any(x.start > t0 + 3 and (COVER is None or x.start <= t0 + 3 + COVER + TOL)
                 for x in s):
            case["y"] = 0
        else:
            case["y"] = "unknown"
    return out


# ---------------------------------------------------------------- model
def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for k in range(n):
        p = max(range(k, n), key=lambda i: abs(M[i][k]))
        M[k], M[p] = M[p], M[k]
        for i in range(k + 1, n):
            f = M[i][k] / M[k][k]
            if f:
                for j in range(k, n + 1):
                    M[i][j] -= f * M[k][j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def fit(X, y):
    m = len(X[0])
    mu = [sum(r[j] for r in X) / len(X) for j in range(m)]
    sd = []
    for j in range(m):
        v = math.sqrt(sum((r[j] - mu[j]) ** 2 for r in X) / len(X))
        sd.append(v if v > 0 else 1.0)
    Z = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(m)] for r in X]
    k = m + 1
    w = [0.0] * k
    for _ in range(200):
        g = [0.0 if j == 0 else w[j] for j in range(k)]
        H = [[(1.0 if (i == j and i > 0) else 0.0) for j in range(k)] for i in range(k)]
        for z, t in zip(Z, y):
            p = sigmoid(sum(a * b for a, b in zip(w, z)))
            r, s = p - t, p * (1 - p)
            for i in range(k):
                g[i] += r * z[i]
                si = s * z[i]
                for j in range(i, k):
                    H[i][j] += si * z[j]
        for i in range(k):
            for j in range(i):
                H[i][j] = H[j][i]
        step = solve(H, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(v) for v in step) < 1e-10:
            break
    else:
        raise RuntimeError("Newton did not converge")
    return mu, sd, w


def predict(model, X):
    mu, sd, w = model
    return [sigmoid(w[0] + sum(w[j + 1] * (r[j] - mu[j]) / sd[j] for j in range(len(mu))))
            for r in X]


def brier(p, y):
    return sum((a - b) ** 2 for a, b in zip(p, y)) / len(y)


def design(cs, cue):
    return [c["x"] + ([c["cue"]] if cue else []) for c in cs]


def score_date(train, test):
    ytr, yte = [c["y"] for c in train], [c["y"] for c in test]
    mb, mc = fit(design(train, False), ytr), fit(design(train, True), ytr)
    bb = brier(predict(mb, design(test, False)), yte)
    bc = brier(predict(mc, design(test, True)), yte)
    return bb, bc, bb - bc, mc[2][-1]


def lodo(cases, dates, show=True):
    gains = []
    for d in dates:
        test = [c for c in cases if c["c"].date == d]
        train = [c for c in cases if c["c"].date != d and c["c"].date in dates]
        if not test or not train:
            continue
        bb, bc, g, coef = score_date(train, test)
        gains.append(g)
        if show:
            print("  %s n=%d brier_base=%.9f brier_cue=%.9f gain=%.9f coef_cue=%.9f"
                  % (d, len(test), bb, bc, g, coef))
    mean = sum(gains) / len(gains) if gains else float("nan")
    if show:
        print("  date-mean gain = %.9f (%d dates)" % (mean, len(gains)))
    return mean


def mh_rd(cases, key):
    strata = defaultdict(list)
    for c in cases:
        strata[key(c)].append(c)
    num = den = 0.0
    for cs in strata.values():
        y1 = [c["y"] for c in cs if c["cue"] == 1]
        y0 = [c["y"] for c in cs if c["cue"] == 0]
        if not y1 or not y0:
            continue
        w = len(y1) * len(y0) / (len(y1) + len(y0))
        num += w * (sum(y1) / len(y1) - sum(y0) / len(y0))
        den += w
    return num / den if den else float("nan")


TAGKEY = lambda c: (c["c"].tag, c["c"].date)
DATEKEY = lambda c: c["c"].date


# ---------------------------------------------------------------- self-test
def mk(row, focal, start, n=5, gap=0.2, ipi=3.0, complete=True, tag="t"):
    c = Coda()
    c.row, c.tag, c.rec, c.focal, c.date = row, tag, "r", focal, "d"
    c.n, c.start, c.gaps, c.ipi, c.flag = n, start, [gap] * (n - 1), ipi, False
    c.end = start + sum(c.gaps)
    c.complete = complete
    return c


def label_of(target, codas):
    return [k for k in build_cases(codas) if k["c"] is target][0]


def self_test():
    W = mk(2, 1, 1.5)
    C = mk(3, 0, 3.0, ipi=3.52)
    R = mk(4, 1, C.end + 1.0)
    Z = mk(5, 0, C.end + 10.0, ipi=4.0)
    base = label_of(C, [W, C, R, Z])
    assert base["label"] == "larger" and base["y"] == 1, base
    # fix 1: incomplete gap vectors have an unknown end
    Ci = mk(3, 0, 3.0, ipi=3.52, complete=False)
    assert label_of(Ci, [W, Ci, R, Z])["label"] == "end unknown"
    Wi = mk(2, 1, 1.5, complete=False)
    assert label_of(C, [Wi, C, R, Z])["label"] == "end unknown"
    old = mk(7, 1, C.end - 30 - REACH - 1, complete=False)
    assert label_of(C, [old, W, C, R, Z])["label"] == "larger"
    Ri = mk(4, 1, C.end + 1.0, complete=False)
    k = label_of(C, [W, C, Ri, Z])
    assert k["label"] == "larger" and k["y"] == 1
    # fix 2: cue [3.0, 3.8], wearer coda [2.9, 4.9] running through the cue
    Cq = mk(3, 0, 3.0, ipi=3.52)
    Wr = mk(6, 1, 2.9, n=11)
    W0 = mk(2, 1, 0.5, n=3)
    assert abs(Cq.end - 3.8) < 1e-12 and abs(Wr.end - 4.9) < 1e-12
    assert label_of(Cq, [W0, Wr, Cq, Z])["label"] == "wearer already calling"
    Wend = mk(6, 1, 2.2)  # [2.2, 3.0] ends exactly at the cue start: not calling
    assert label_of(Cq, [W0, Wend, Cq, Z, mk(9, 1, Cq.end + 1.0)])["label"] == "larger"
    # fix 3: band edges in exact arithmetic (mixed 6/7-decimal strings, exact medians)
    Wg = mk(2, 1, 1.5, ipi=median([exact_ipi("3.033333", "t")] * 3))
    for s, want in (("3.1333333", "voice close to wearer"), ("3.133333", "voice close to wearer"),
                    ("2.9333333", "voice close to wearer"), ("3.1416667", "larger"),
                    ("2.925", "smaller")):
        cc = mk(3, 0, 3.0, ipi=median([exact_ipi(s, "t")] * 3))
        assert label_of(cc, [Wg, cc, R, Z])["label"] == want, (s, want)
    w = median([exact_ipi(s, "sw134a") for s in ("1.216", "1.216", "1.224", "1.224")])
    assert w == Fraction(61, 50)
    cc = mk(3, 0, 3.0, ipi=exact_ipi("1.32", "sw134a"), tag="sw134a")
    assert label_of(cc, [mk(2, 1, 1.5, ipi=w, tag="sw134a"), cc])["label"] == "voice close to wearer"
    assert exact_ipi("65535.0", "t") is None and exact_ipi("nan", "t") is None
    # fix 5: a flagged wearer coda 50 s back must not enter the wearer IPI
    global FLAGGED_IPI
    Wf = mk(8, 1, -46.0, ipi=4.0)
    Wf.flag = True
    Cf = mk(3, 0, 3.0, ipi=3.3)
    k = label_of(Cf, [Wf, W, Cf, R, Z])
    assert k["label"] == "larger" and k["x"][-1] == 3.0, k
    FLAGGED_IPI = True
    k = label_of(Cf, [Wf, W, Cf, R, Z])
    assert k["label"] == "smaller" and k["x"][-1] == 3.5, k
    FLAGGED_IPI = False
    Wn = mk(2, 1, 1.5, ipi=None)
    assert label_of(Cf, [Wf, Wn, Cf, R, Z])["label"] == "wearer IPI only flagged"
    # fix 4: a non-reply needs annotation within COVER s after the horizon
    global COVER
    Wc, Cc = mk(2, 1, 1.5), mk(3, 0, 3.0, ipi=3.52)
    far, near = mk(5, 0, Cc.end + 3 + 31.0), mk(5, 0, Cc.end + 3 + 29.0)
    assert label_of(Cc, [Wc, Cc, far])["y"] == "unknown"
    assert label_of(Cc, [Wc, Cc, near])["y"] == 0
    COVER = None
    assert label_of(Cc, [Wc, Cc, far])["y"] == 0
    COVER = 30.0
    print("checker self-test passed")


# ---------------------------------------------------------------- main
def main(argv):
    if "--self-test" in argv:
        self_test()
        return
    global COVER, FLAGGED_IPI
    root, cases_file = argv[1], None
    if "--wearer-ipi-all" in argv:
        FLAGGED_IPI = True
        print("SENSITIVITY: flagged wearer codas may enter the wearer IPI")
    if "--coverage-any" in argv:
        COVER = None
        print("SENSITIVITY: y = 0 from any later coda (frozen rule)")
    if "--cases" in argv:
        cases_file = argv[argv.index("--cases") + 1]
    codas = load(root)
    flag_duplicates(codas)
    cases = build_cases(codas)

    for name, sel in (("development", lambda d: d in DEV), ("later", lambda d: d not in DEV)):
        cs = [c for c in cases if sel(c["c"].date)]
        cnt = Counter(c["label"] for c in cs)
        print("%s: candidates=%d" % (name, len(cs)))
        for r in REASONS:
            print("  %-26s %d" % (r, cnt[r]))
        for lab in ("larger", "smaller"):
            yc = Counter(str(c["y"]) for c in cs if c["label"] == lab)
            print("  %-26s %d (y=1 %d, y=0 %d, unknown %d)" % (
                lab, cnt[lab], yc["1"], yc["0"], yc["unknown"]))
        print("  reconciled: %d = %d" % (len(cs), sum(cnt.values())))

    if cases_file:
        with open(cases_file, "w") as f:
            for c in sorted(cases, key=lambda c: c["c"].row):
                y = "" if c["y"] is None else str(c["y"])
                f.write("%s\t%d\t%s\t%s\t%s\n" % (c["c"].tag, c["c"].row, c["c"].date,
                                                 c["label"], y))

    labelled = [c for c in cases if c["label"] in ("larger", "smaller")]
    known = [c for c in labelled if c["y"] in (0, 1)]
    dev = [c for c in known if c["c"].date in DEV]

    print("primary LODO (development, known):")
    lodo(dev, DEV)
    print("MH RD tag-view stratified = %.9f" % mh_rd(dev, TAGKEY))
    print("MH RD date stratified     = %.9f" % mh_rd(dev, DATEKEY))
    per = Counter(c["c"].date for c in dev)
    dom = sorted(per, key=lambda d: (-per[d], d))[0]
    print("dominant date dropped: %s (n=%d)" % (dom, per[dom]))
    lodo(dev, [d for d in DEV if d != dom])

    for fill in (1, 0):
        bc = []
        for c in labelled:
            if c["c"].date in DEV:
                d = dict(c)
                if d["y"] == "unknown":
                    d["y"] = fill
                bc.append(d)
        print("bound unknown=%d: date-mean gain = %.9f, tag MH RD = %.9f"
              % (fill, lodo(bc, DEV, show=False), mh_rd(bc, TAGKEY)))

    print("secondary (train all development, test later dates):")
    later = sorted({c["c"].date for c in known if c["c"].date not in DEV}, key=str)
    gains = []
    for d in later:
        test = [c for c in known if c["c"].date == d]
        bb, bc_, g, coef = score_date(dev, test)
        gains.append(g)
        print("  %s n=%d brier_base=%.9f brier_cue=%.9f gain=%.9f"
              % (d, len(test), bb, bc_, g))
    if gains:
        print("  later mean gain = %.9f (%d dates)" % (sum(gains) / len(gains), len(gains)))


if __name__ == "__main__":
    main(sys.argv)
