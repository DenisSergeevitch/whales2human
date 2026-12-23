"""Independent checker for experiments/chorus-join-plan.md (standard library only).

Written from the plan alone. Usage:
  python3 -I experiments/chorus_join_check.py INPUT_ROOT --cases OUT.tsv [--shuffles N]
  python3 -I experiments/chorus_join_check.py --self-test

Conventions: row = 1-based CSV line (header = 1). Gaps = ICI1..ICI(nClicks-1).
Post hoc (review fix 1): S19A stores at most ICI40. A row needing a gap that is
not stored (beyond ICI40, blank or NaN) is "incomplete": its end is unknown,
bounded below by the end of the recoverable prefix and, for a wearer row, above
by the next wearer start on the same tag and REC (one whale cannot overlap
itself); non-wearer bounds are +inf. Earlier version: missing gaps were 0.
end = TsTo + sum(recoverable gaps). Streams = (Tag, REC), sorted by (start, row).
Post hoc (review fix 3): the 0.10 ms close-voice band is decided in exact
rational arithmetic (Fraction of the stored IPI strings, exact medians);
--float-ipi reruns the earlier float + EPS rule as a sensitivity. IPIs sit on a
1/125 ms grid on sw115b, sw133b and sw134a and on 1/120 ms elsewhere.
Post hoc (review fix 4): y = 0 needs another annotated coda (any role) on the
same tag and REC starting in (t0 + 3, t0 + 33] s; otherwise the outcome is
unknown. --coverage-any reruns the earlier rule (any later coda in the REC).
Post hoc (review fix 5): a stored 0 among ICI1..ICI(nClicks-1) is a missing gap
(no real inter-click gap is 0), so the row is incomplete like a gap beyond ICI40.
--zero-gaps-real reruns the earlier rule (0 kept as a 0 s gap).
Post hoc (review fix 6, the bounded rule of the sibling #403): every incomplete
row ends at most 10 s after its start (the longest S19A Duration is 3.453 s);
a wearer row also before the next wearer start. --unbounded-end reruns the
earlier rule (non-wearer bound +inf). --duration-end (sensitivity): a zero-gap
row (all needed gaps within ICI1..ICI40) ends at TsTo + Duration; its gaps
still cannot match as an echo or duplicate.
--positive-gaps (post hoc sensitivity, review comment by @vezmenov on #416): a
row whose needed gaps hit a stored 0 takes as its gaps the first nClicks-1
positive values of ICI1..ICI40 in column order, if that many exist and they sum
to Duration within 1e-7 s; it is then complete (end and rhythm). Rows short of
that count (sw061b 396, sw085a 1637 and 1802) stay incomplete.
Other threshold comparisons use EPS = 1e-9 in the lenient direction; event-to-event
comparisons (e.g. C.start < W.end) are exact.
Shuffle null: random.Random(20261220); for each DEV date in order, the date's
known cases sorted by (tag, REC, start, row), groups (tag, REC) taken in order
of first appearance, and the overlapped labels of each group shuffled in place
with rng.shuffle; then the LODO date-mean gain is refitted.
"""
import argparse, csv, hashlib, math, os, random, statistics, sys
from collections import Counter, defaultdict
from fractions import Fraction

EPS = 1e-9
S19A = ("S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
S01 = ("S01/DominicaCodas.csv",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
DEV = ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
       "2015-03-26", "2015-03-31"]
REASONS = ["no focal label", "coda end unknown", "no recent wearer coda", "cue overlaps wearer coda",
           "other voice still calling at t0", "overlap may be echo",
           "overlap with close voice", "partner overlaps wearer coda",
           "wearer already calling", "duplicate in history", "duplicate in target"]


def fnum(s):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return math.nan
    return v


def load(root):
    for rel, digest in (S19A, S01):
        with open(os.path.join(root, rel), "rb") as fh:
            got = hashlib.sha256(fh.read()).hexdigest()
        if got != digest:
            sys.exit(f"checksum mismatch for {rel}: {got}")
    s01 = {}
    with open(os.path.join(root, S01[0]), encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            d, m, y = r["Date"].strip().replace("-", "/").split("/")  # dd/mm/yyyy or dd-mm-yyyy
            s01[int(float(r["codaNUM2018"]))] = f"{y}-{m.zfill(2)}-{d.zfill(2)}"
    rows = []
    with open(os.path.join(root, S19A[0]), encoding="utf-8-sig", newline="") as fh:
        for line, r in enumerate(csv.DictReader(fh), start=2):
            n = int(float(r["nClicks"]))
            gaps = gaps_of(r, n)
            if POSITIVE and len(gaps) < n - 1:
                alt = first_positive(r, n)
                if alt is not None and abs(sum(alt) - fnum(r["Duration"])) <= 1e-7 + EPS:
                    gaps = alt
            ipis = [v for v in (fnum(r.get(f"IPI{i}")) for i in range(1, 41))
                    if math.isfinite(v) and v > 0 and v != 65535]
            qx = []
            for i in range(1, 41):
                t = (r.get(f"IPI{i}") or "").strip()
                if t and math.isfinite(fnum(t)):
                    q = Fraction(t)
                    if q > 0 and q != 65535:
                        qx.append(q)
            start = float(r["TsTo"])
            full = len(gaps) == n - 1
            end = start + sum(gaps)
            rhythm = full
            if DURATION_END and not full and n - 1 <= 40:
                end, full = start + float(r["Duration"]), True
            focal = {"1.0": "w", "0.0": "o"}.get(r["Focal"].strip(), None)
            num = r["codaNUM2018"].strip()
            rows.append(dict(row=line, tag=r["Tag"], rec=r["REC"], n=n, gaps=gaps,
                             start=start, end=end, role=focal,
                             ipi=statistics.median(ipis) if len(ipis) >= 3 else None,
                             ipiq=statistics.median(qx) if len(qx) >= 3 else None,
                             num=int(float(num)) if num else None, flag=False,
                             full=full, rhythm=rhythm))
    by_tag = defaultdict(Counter)
    for r in rows:
        if r["num"] in s01:
            by_tag[r["tag"]][s01[r["num"]]] += 1
    # most common date; ties broken by earliest date
    tag_date = {t: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
                for t, c in by_tag.items()}
    for r in rows:
        r["date"] = tag_date.get(r["tag"], "unknown")
    set_upper_ends(rows)
    return rows


ZERO_REAL = False  # sensitivity switch (--zero-gaps-real): earlier rule
UNBOUNDED = False  # sensitivity switch (--unbounded-end): earlier rule
DURATION_END = False  # sensitivity switch (--duration-end)
POSITIVE = False  # post hoc sensitivity switch (--positive-gaps)
REACH = 10.0


def upper0(r):
    if r["full"]:
        return r["end"]
    return math.inf if UNBOUNDED else max(r["end"], r["start"] + REACH)


def gaps_of(r, n):
    out = []
    for i in range(1, n):
        v = fnum(r.get(f"ICI{i}")) if i <= 40 else math.nan
        if math.isnan(v) or (v == 0 and not ZERO_REAL):
            break
        out.append(v)
    return out


def first_positive(r, n):
    vals = [fnum(r.get(f"ICI{i}")) for i in range(1, 41)]
    pos = [v for v in vals if math.isfinite(v) and v > 0][:n - 1]
    return pos if len(pos) == n - 1 else None


def set_upper_ends(rows):
    wear = defaultdict(list)
    for r in rows:
        r["end_max"] = upper0(r)
        if r["role"] == "w":
            wear[(r["tag"], r["rec"])].append(r)
    for s in wear.values():
        s.sort(key=lambda r: (r["start"], r["row"]))
        for i, r in enumerate(s):
            if not r["full"] and i + 1 < len(s):
                r["end_max"] = min(r["end_max"], s[i + 1]["start"])


def same_gaps(a, b):
    return a["rhythm"] and b["rhythm"] and a["n"] == b["n"] and all(abs(x - y) <= 0.002 + EPS
                                    for x, y in zip(a["gaps"], b["gaps"]))


def flag_duplicates(rows):
    by_date = defaultdict(list)
    for r in rows:
        by_date[r["date"]].append(r)
    for rs in by_date.values():
        for a in rs:
            if a["role"] != "w":
                continue
            for b in rs:
                if b["tag"] != a["tag"] and same_gaps(a, b):
                    a["flag"] = b["flag"] = True


def build_cases(rows):
    streams = defaultdict(list)
    for r in rows:
        streams[(r["tag"], r["rec"])].append(r)
    for s in streams.values():
        s.sort(key=lambda r: (r["start"], r["row"]))
    out = []
    for r in sorted(rows, key=lambda r: r["row"]):
        if r["role"] == "w":
            continue
        c = dict(tag=r["tag"], rec=r["rec"], row=r["row"], date=r["date"],
                 start=r["start"], label=None, y=None)
        out.append(c)
        if r["role"] is None:
            c["label"] = "no focal label"
            continue
        c["label"], info = classify(r, streams[(r["tag"], r["rec"])])
        c.update(info)
    return out


FLOAT_IPI = False  # sensitivity switch (--float-ipi): earlier float + EPS rule
COVER_ANY = False  # sensitivity switch (--coverage-any): earlier coverage rule


def near_voice(a, b):
    if FLOAT_IPI:
        return (a["ipi"] is not None and b["ipi"] is not None
                and abs(a["ipi"] - b["ipi"]) <= 0.10 + EPS)
    return (a["ipiq"] is not None and b["ipiq"] is not None
            and abs(a["ipiq"] - b["ipiq"]) <= Fraction(1, 10))


def classify(C, s):
    t0 = C["end"]
    if not C["full"]:
        return "coda end unknown", {}
    if any(x is not C and not x["full"] and x["start"] <= t0 and x["end_max"] >= t0 - 30 - EPS
           for x in s):
        return "coda end unknown", {}
    W = None
    for x in s:
        if x["role"] == "w" and x["end"] <= t0 and (W is None or x["end"] >= W["end"]):
            W = x
    if W is None or t0 - W["end"] > 30 + EPS:
        return "no recent wearer coda", {}
    if C["start"] < W["end"]:
        return "cue overlaps wearer coda", {}
    nw = [x for x in s if x["role"] == "o" and x is not C]
    if any(x["start"] < t0 < x["end"] for x in nw):
        return "other voice still calling at t0", {}
    P0 = [x for x in nw if x["end"] <= t0 and x["end"] > C["start"]]
    P = [x for x in P0 if not same_gaps(x, C)]
    if P0 and not P:
        return "overlap may be echo", {}
    if any(near_voice(x, C) for x in P):
        return "overlap with close voice", {}
    s0 = min([C["start"]] + [x["start"] for x in P])
    if s0 < W["end"]:
        return "partner overlaps wearer coda", {}
    # post hoc fix 2: a wearer coda that began earlier but is still running at s0
    if any(x["role"] == "w" and x["start"] <= t0 and (x["start"] >= s0 or x["end"] > s0)
           for x in s):
        return "wearer already calling", {}
    if any(x["flag"] and x["start"] <= t0 and x["end"] >= t0 - 30 - EPS for x in s):
        return "duplicate in history", {}
    if any(x["flag"] and t0 < x["start"] <= t0 + 3 + EPS for x in s):
        return "duplicate in target", {}
    if any(x["role"] == "w" and t0 < x["start"] <= t0 + 3 + EPS for x in s):
        y = 1
    elif any(t0 + 3 + EPS < x["start"] <= t0 + 33 + EPS for x in s):
        y = 0
    elif COVER_ANY and any(x["start"] > t0 + 3 + EPS for x in s):
        y = 0
    else:
        y = "unknown"
    prev = [x for x in nw if x["end"] <= C["start"]]
    close = bool(prev) and C["start"] - max(x["end"] for x in prev) <= 2 + EPS
    feats = [math.log10(t0 - W["end"]), math.log10(max(s0 - W["end"], 0.001)),
             sum(1 for x in s if x["role"] == "w" and t0 - 30 - EPS <= x["end"] <= t0),
             sum(1 for x in s if x["role"] == "o" and t0 - 30 - EPS <= x["end"] <= t0),
             sum(1 for x in nw if t0 - 10 - EPS <= x["end"] <= t0),
             math.log10(C["n"])]
    ov = 1 if P else 0
    return ("overlapped" if ov else "single"), dict(
        y=y, x=feats, ov=ov, close=close,
        ipi_unknown=ov and (C["ipi"] is None or any(x["ipi"] is None for x in P)))


# ---------- ridge logistic regression (Gaussian elimination + Newton) ----------
def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for k in range(n):
        p = max(range(k, n), key=lambda i: abs(M[i][k]))
        M[k], M[p] = M[p], M[k]
        for i in range(k + 1, n):
            f = M[i][k] / M[k][k]
            for j in range(k, n + 1):
                M[i][j] -= f * M[k][j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x


def sigmoid(z):
    return 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))


def fit(X, y, lam=1.0):
    k = len(X[0])
    mu = [sum(r[j] for r in X) / len(X) for j in range(k)]
    sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in X) / len(X)) or 1.0 for j in range(k)]
    Z = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(k)] for r in X]
    w = [0.0] * (k + 1)
    for _ in range(200):
        p = [sigmoid(sum(a * b for a, b in zip(z, w))) for z in Z]
        g = [sum((p[i] - y[i]) * Z[i][j] for i in range(len(Z))) + (lam * w[j] if j else 0)
             for j in range(k + 1)]
        H = [[sum(p[i] * (1 - p[i]) * Z[i][a] * Z[i][b] for i in range(len(Z)))
              + (lam if a == b and a else 0) for b in range(k + 1)] for a in range(k + 1)]
        step = solve(H, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(v) for v in step) < 1e-10:
            break
    return mu, sd, w


def predict(m, r):
    mu, sd, w = m
    return sigmoid(w[0] + sum(wj * (v - a) / s for wj, v, a, s in zip(w[1:], r, mu, sd)))


def brier(m, X, y):
    return sum((predict(m, r) - t) ** 2 for r, t in zip(X, y)) / len(y)


def score(train, test):
    """Return (Brier baseline, Brier cue, cue coefficient in standardized space)."""
    yb = [c["yy"] for c in train]
    mb = fit([c["x"] for c in train], yb)
    mc = fit([c["x"] + [c["ovv"]] for c in train], yb)
    yt = [c["yy"] for c in test]
    return (brier(mb, [c["x"] for c in test], yt),
            brier(mc, [c["x"] + [c["ovv"]] for c in test], yt), mc[2][-1])


def lodo(cases):
    dates = [d for d in DEV if any(c["date"] == d for c in cases)]
    folds = []
    for d in dates:
        bb, bc, coef = score([c for c in cases if c["date"] != d],
                             [c for c in cases if c["date"] == d])
        folds.append((d, bb, bc, bb - bc, coef))
    return folds, sum(f[3] for f in folds) / len(folds)


def mh(cases, key):
    num = den = 0.0
    strata = defaultdict(list)
    for c in cases:
        strata[key(c)].append(c)
    for cs in strata.values():
        n1 = sum(c["ovv"] for c in cs)
        n0 = len(cs) - n1
        if n1 == 0 or n0 == 0:
            continue
        a = sum(c["yy"] for c in cs if c["ovv"])
        b = sum(c["yy"] for c in cs if not c["ovv"])
        N = len(cs)
        num += (a * n0 - b * n1) / N
        den += n1 * n0 / N
    return num / den if den else math.nan


def prep(cases, fill=None):
    out = []
    for c in cases:
        y = c["y"] if c["y"] != "unknown" else fill
        if y is not None:
            out.append(dict(c, yy=y, ovv=c["ov"]))
    return out


def report_lodo(name, cases):
    folds, mean = lodo(cases)
    print(f"\n{name}")
    for d, bb, bc, g, coef in folds:
        print(f"  {d}  n={sum(c['date'] == d for c in cases):4d}  brier_base={bb:.9f}"
              f"  brier_cue={bc:.9f}  gain={g:.9f}  cue_coef={coef:.9f}")
    print(f"  date-mean gain = {mean:.9f}")
    print(f"  MH RD tag-stratified = {mh(cases, lambda c: c['tag']):.9f}")
    print(f"  MH RD date-stratified = {mh(cases, lambda c: c['date']):.9f}")
    return folds, mean


# ---------- synthetic self-tests of the post hoc review fixes ----------
def decide(dates_ok, n_ov, gain, mh_tag, folds, p, dgain, dfolds):
    """Frozen-plan verdict. p is None when the shuffle null was not run; an unknown p
    never satisfies the shuffle gate, so it cannot give "supported" (post hoc fix,
    review of #416)."""
    if dates_ok < 2 or n_ov < 20:
        return "evidence gap"
    if gain <= 0 or mh_tag <= 0:
        return "fails"
    if (sum(f[3] > 0 for f in folds) * 2 > len(folds) and all(f[4] > 0 for f in folds)
            and p is not None and p <= 0.05 and dgain > 0 and all(f[4] > 0 for f in dfolds)):
        return "supported"
    return "inconclusive"


def mk(row, role, start, gaps, ipi=3.0, n=None):
    n = len(gaps) + 1 if n is None else n
    q = None if ipi is None else Fraction(str(ipi))
    r = dict(row=row, tag="t", rec="r", n=n, gaps=list(gaps), start=start,
             end=start + sum(gaps), role=role, ipi=None if ipi is None else float(ipi),
             ipiq=q, num=None, flag=False,
             full=len(gaps) == n - 1, date="d")
    r["rhythm"] = r["full"]
    r["end_max"] = upper0(r)
    return r


def self_test():
    W = mk(1, "w", 1.5, [0.2] * 4)              # wearer 1.5-2.3
    D = mk(2, "o", 3.0, [0.19] * 4, 4.0)        # 3.0-3.76
    C = mk(3, "o", 3.5, [0.2] * 4, 5.0)         # 3.5-4.3
    R = mk(4, "w", 5.3, [0.2] * 4)
    Z = mk(5, "o", 14.3, [0.2] * 4, 6.0)
    assert classify(C, [W, D, C, R, Z])[0] == "overlapped"
    # fix 1: incomplete gap vectors
    row = {f"ICI{i}": "0.1" for i in range(1, 41)}
    assert len(gaps_of(row, 54)) == 40 and len(gaps_of(dict(row, ICI3="NaN"), 10)) == 2
    Ci = mk(3, "o", 3.5, [0.2] * 4, 5.0, n=9)
    assert classify(Ci, [W, D, Ci, R, Z])[0] == "coda end unknown"
    Wi = mk(1, "w", 1.5, [0.2] * 4, n=60)
    assert classify(C, [Wi, D, C, R, Z])[0] == "coda end unknown"
    Di = mk(2, "o", 3.0, [0.19] * 4, 4.0, n=50)
    assert classify(C, [W, Di, C, R, Z])[0] == "coda end unknown"
    Wo, Wn = mk(8, "w", -60.0, [0.2] * 4, n=50), mk(9, "w", -40.0, [0.2] * 4)
    set_upper_ends([Wo, Wn, W])
    assert Wo["end_max"] == -50.0 and classify(C, [Wo, Wn, W, D, C, R, Z])[0] == "overlapped"
    # fix 6: 10 s bound on every incomplete row; earlier rule (--unbounded-end) +inf
    global UNBOUNDED
    set_upper_ends([Wo, W])
    assert Wo["end_max"] == -50.0 and classify(C, [Wo, W, D, C, R, Z])[0] == "overlapped"
    UNBOUNDED = True
    set_upper_ends([Wo, W])
    assert Wo["end_max"] == 1.5 and classify(C, [Wo, W, D, C, R, Z])[0] == "coda end unknown"
    UNBOUNDED = False
    for st, want in ((-35.6, "coda end unknown"), (-20.0, "coda end unknown"),
                     (-35.8, "overlapped"), (-1000.0, "overlapped")):   # t0 - 40 = -35.7
        X = mk(6, "o", st, [0.2] * 4, 7.0, n=20)
        assert X["end_max"] == st + 10.0
        assert classify(C, [X, W, D, C, R, Z])[0] == want, st
        UNBOUNDED = True
        X = mk(6, "o", st, [0.2] * 4, 7.0, n=20)
        assert X["end_max"] == math.inf and classify(C, [X, W, D, C, R, Z])[0] == "coda end unknown"
        UNBOUNDED = False
    for UNBOUNDED in (False, True):   # cue, anchor and partner abstain under either rule
        assert classify(Ci, [W, D, Ci, R, Z])[0] == "coda end unknown"
        assert classify(C, [mk(1, "w", 1.5, [0.2] * 4, n=60), D, C, R, Z])[0] == "coda end unknown"
        assert classify(C, [W, mk(2, "o", 3.0, [0.19] * 4, 4.0, n=50), C, R, Z])[0] == "coda end unknown"
    UNBOUNDED = False
    assert not same_gaps(Ci, dict(Ci))
    # fix 5: a stored 0 among the needed gaps is missing (unknown end)
    global ZERO_REAL
    assert len(gaps_of(dict(row, ICI2="0"), 10)) == 1 and len(gaps_of(dict(row, ICI9="0.0"), 9)) == 8
    Cz = mk(3, "o", 3.5, gaps_of({"ICI1": "0.2", "ICI2": "0.0", "ICI3": "0.2", "ICI4": "0.2"}, 5), 5.0, n=5)
    assert classify(Cz, [W, D, Cz, R, Z])[0] == "coda end unknown"
    ZERO_REAL = True
    assert len(gaps_of(dict(row, ICI2="0"), 10)) == 9
    ZERO_REAL = False
    # fix 2: cue [3.0, 3.8], wearer coda [2.9, 4.9] already running
    C2 = mk(3, "o", 3.0, [0.2] * 4, 5.0)
    Wr = mk(6, "w", 2.9, [0.2] * 10)
    assert abs(C2["end"] - 3.8) < 1e-12 and abs(Wr["end"] - 4.9) < 1e-12
    assert classify(C2, [W, C2, Z])[0] == "single"
    assert classify(C2, [W, Wr, C2, Z])[0] == "wearer already calling"
    assert classify(C, [W, mk(6, "w", 2.95, [0.2] * 9), D, C, R, Z])[0] == "wearer already calling"
    # fix 3: exact band edge, inclusive at exactly 0.10 ms
    for a, b, want in (("3.0083333", "3.1083333", True), ("3.144", "3.244", True),
                       ("3.2", "3.1", True), ("3.0", "3.1000001", False), ("3.0", "3.108", False)):
        Dx, Cx = mk(2, "o", 3.0, [0.19] * 4, a), mk(3, "o", 3.5, [0.2] * 4, b)
        got = classify(Cx, [W, Dx, Cx, R, Z])[0] == "overlap with close voice"
        assert got is want, (a, b)
    # fix 4: coverage needs a coda within 30 s after the horizon (t0 = 4.3, horizon 7.3)
    global COVER_ANY
    for zs, want in ((37.3, 0), (37.8, "unknown"), (2000.0, "unknown")):
        Zx = mk(5, "o", zs, [0.2] * 4, 6.0)
        assert classify(C, [W, D, C, Zx])[1]["y"] == want, zs
        COVER_ANY = True
        assert classify(C, [W, D, C, Zx])[1]["y"] == 0, zs
        COVER_ANY = False
    # post hoc --positive-gaps: first n-1 positive ICIs in column order
    pr = dict({f"ICI{i}": "0.0" for i in range(1, 41)}, ICI1="0.1", ICI2="0.2", ICI4="0.3",
              ICI9="0.4", ICI40="6.95")
    assert gaps_of(pr, 5) == [0.1, 0.2] and first_positive(pr, 5) == [0.1, 0.2, 0.3, 0.4]
    assert first_positive(pr, 7) is None and first_positive(dict(pr, ICI40="NaN"), 6) is None
    # verdict gate: every other condition passes; only the shuffle p decides
    fo = [(0, 0, 0, 0.01, 0.5)] * 5
    good = (3, 40, 0.01, 0.1, fo)
    assert decide(*good, 0.01, 0.01, fo) == "supported"
    assert decide(*good, 0.17, 0.01, fo) == "inconclusive"
    assert decide(*good, None, 0.01, fo) == "inconclusive", "skipped shuffle gave supported"
    assert decide(1, 40, 0.01, 0.1, fo, None, 0.01, fo) == "evidence gap"
    assert decide(3, 40, -0.01, 0.1, fo, None, 0.01, fo) == "fails"
    print("checker self-test passed: incomplete gap vectors, wearer running into the cue, "
          "exact IPI band edges, 30 s coverage rule, stored 0 gaps, 10 s end bound "
          "(and the earlier unbounded rule), first-positive-gap sensitivity, "
          "skipped shuffle never supported")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--cases")
    ap.add_argument("--shuffles", type=int, default=1000)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--float-ipi", action="store_true",
                    help="sensitivity: earlier float + EPS close-voice rule")
    ap.add_argument("--coverage-any", action="store_true",
                    help="sensitivity: earlier coverage rule (any later coda in the REC)")
    ap.add_argument("--zero-gaps-real", action="store_true",
                    help="sensitivity: earlier rule, a stored 0 ICI is a real 0 s gap")
    ap.add_argument("--unbounded-end", action="store_true",
                    help="sensitivity: earlier rule, an incomplete non-wearer row's end is unbounded")
    ap.add_argument("--duration-end", action="store_true",
                    help="sensitivity: a zero-gap row ends at TsTo + S19A Duration")
    ap.add_argument("--positive-gaps", action="store_true",
                    help="post hoc sensitivity: restore a zero-gap row from the first "
                         "nClicks-1 positive ICIs when they sum to Duration")
    a = ap.parse_args()
    global FLOAT_IPI, COVER_ANY, ZERO_REAL, UNBOUNDED, DURATION_END
    FLOAT_IPI, COVER_ANY, ZERO_REAL = a.float_ipi, a.coverage_any, a.zero_gaps_real
    UNBOUNDED, DURATION_END = a.unbounded_end, a.duration_end
    global POSITIVE
    POSITIVE = a.positive_gaps
    if a.self_test:
        self_test()
        return
    if not a.root or not a.cases:
        ap.error("INPUT_ROOT and --cases are required")
    rows = load(a.root)
    flag_duplicates(rows)
    cases = build_cases(rows)
    with open(a.cases, "w", encoding="utf-8") as fh:
        for c in cases:
            y = "" if c["y"] is None else str(c["y"])
            fh.write(f"{c['tag']}\t{c['row']}\t{c['date']}\t{c['label']}\t{y}\n")

    inc = [r for r in rows if not r["full"]]
    print(f"incomplete rows (end unknown): {len(inc)} "
          + " ".join(f"{r['tag']}:{r['row']}(n={r['n']},gaps={len(r['gaps'])})" for r in inc))
    print(f"close-voice band: {'float + EPS (sensitivity)' if FLOAT_IPI else 'exact Fraction'}")
    print(f"gap rule: {'stored 0 ICI is a 0 s gap (earlier rule, sensitivity)' if ZERO_REAL else 'stored 0 ICI is missing (post hoc fix 5)'}")
    print(f"end bound: {'non-wearer unbounded (earlier rule, sensitivity)' if UNBOUNDED else 'at most 10 s after the start (post hoc fix 6)'}"
          + ("; zero-gap rows end at TsTo + Duration (sensitivity)" if DURATION_END else ""))
    if POSITIVE:
        print("gap restoration: first nClicks-1 positive ICIs where they sum to Duration "
              "(post hoc sensitivity --positive-gaps)")
    print(f"coverage rule: {'any later coda (earlier rule, sensitivity)' if COVER_ANY else 'a coda within 30 s after the horizon (post hoc fix 4)'}")
    print(f"flagged cross-view duplicate rows: {sum(r['flag'] for r in rows)}")
    for period, keep in (("development", lambda d: d in DEV), ("later (spent)", lambda d: d not in DEV)):
        cs = [c for c in cases if keep(c["date"])]
        cnt = Counter(c["label"] for c in cs)
        print(f"\n{period}: candidates = {len(cs)}")
        for r in REASONS + ["overlapped", "single"]:
            print(f"  {r:34s} {cnt[r]}")
        ret = [c for c in cs if c["label"] in ("overlapped", "single")]
        unk = sum(c["y"] == "unknown" for c in ret)
        exc = sum(cnt[r] for r in REASONS)
        print(f"  excluded {exc} + retained {len(ret)} (known {len(ret) - unk}, unknown {unk})"
              f" = {exc + len(ret)}  reconciled={exc + len(ret) == len(cs)}")

    dev = [c for c in cases if c["date"] in DEV and c["label"] in ("overlapped", "single")]
    known = prep(dev)
    print("\nknown development cases per date (n, replies):")
    for d in DEV:
        o = [c for c in known if c["date"] == d and c["ov"]]
        s = [c for c in known if c["date"] == d and not c["ov"]]
        print(f"  {d}  overlapped {len(o):3d} ({sum(c['yy'] for c in o):3d})"
              f"  single {len(s):4d} ({sum(c['yy'] for c in s):4d})")
    print(f"  overlapped cases with unknown partner/C IPI: {sum(bool(c['ipi_unknown']) for c in known)}")
    close = [c for c in known if c["ov"] or c["close"]]
    print(f"  descriptive: overlapped vs close-succession singles"
          f" (n_close={sum(not c['ov'] for c in close)}) tag-stratified MH ="
          f" {mh(close, lambda c: c['tag']):.9f}")

    folds, gain = report_lodo("PRIMARY LODO (known development cases)", known)
    mh_tag = mh(known, lambda c: c["tag"])

    per_date = Counter(c["date"] for c in known)
    dom = max(per_date, key=lambda d: (per_date[d], d))
    dfolds, dgain = report_lodo(f"DOMINANT-DATE DROP (without {dom}, {per_date[dom]} known cases)",
                                [c for c in known if c["date"] != dom])
    print(f"  cue coefficient signs: {['+' if f[4] > 0 else '-' for f in dfolds]}")

    for fill in (1, 0):
        report_lodo(f"COVERAGE BOUND (unknown = {fill})", prep(dev, fill))

    if a.shuffles:
        rng = random.Random(20261220)
        hits = 0
        for _ in range(a.shuffles):
            sh = []
            for d in DEV:
                cs = sorted([c for c in known if c["date"] == d],
                            key=lambda c: (c["tag"], c["rec"], c["start"], c["row"]))
                groups = defaultdict(list)
                for c in cs:
                    groups[(c["tag"], c["rec"])].append(c)
                for g in groups.values():          # insertion order = first appearance
                    labels = [c["ovv"] for c in g]
                    rng.shuffle(labels)
                    sh += [dict(c, ovv=v) for c, v in zip(g, labels)]
            hits += lodo(sh)[1] >= gain
        p = hits / a.shuffles
        print(f"\nshuffle null: {hits}/{a.shuffles} >= observed, p = {p:.6f}")
    else:
        p = None
        print("\nshuffle null: not run (--shuffles 0); p unknown, so supported is not possible")

    dates_ok = sum(1 for d in DEV
                   if sum(c["ov"] for c in known if c["date"] == d) >= 5
                   and sum(1 - c["ov"] for c in known if c["date"] == d) >= 5)
    n_ov = sum(c["ov"] for c in known)
    verdict = decide(dates_ok, n_ov, gain, mh_tag, folds, p, dgain, dfolds)
    print(f"minimum data: {dates_ok} dates with >=5/>=5, {n_ov} overlapped known")
    print(f"VERDICT: {verdict}")

    later = [c for c in prep([c for c in cases if c["date"] not in DEV
                              and c["label"] in ("overlapped", "single")])]
    print("\nSECONDARY later (spent) dates, trained on all development known cases:")
    gains = []
    for d in sorted({c["date"] for c in later}):
        t = [c for c in later if c["date"] == d]
        bb, bc, _ = score(known, t)
        gains.append(bb - bc)
        print(f"  {d}  n={len(t):4d} overlapped={sum(c['ov'] for c in t)}  gain={bb - bc:.9f}")
    if gains:
        print(f"  date-mean gain = {sum(gains) / len(gains):.9f}")


if __name__ == "__main__":
    main()
