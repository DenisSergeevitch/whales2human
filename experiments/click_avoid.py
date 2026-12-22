"""Does the tag wearer move its next click away from another whale's projected click?

Implements experiments/click-avoid-plan.md. Standard library only:

    python3 -I experiments/click_avoid.py "$D" [--test] [--cases FILE]
    python3 -I experiments/click_avoid.py --test
    python3 -I experiments/click_avoid.py "$D" --posthoc

`--posthoc` prints the checks added after scoring (not in the frozen plan),
including P7, the selection rerun with rule 5 taken from the observed prefix.

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv,
checked against experiments/click-avoid.sha256.
"""
import argparse
import bisect
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
SEED = 20261221
TOL = Fraction(2, 1000)        # duplicate and echo rule: every gap within 2 ms
ECHO_START = Fraction(1)       # echo-like: start within 1 s of a wearer row
HIST = Fraction(10)            # history: rows started in [t0 - 10 s, t0]
W = Fraction(1, 40)            # collision window, 25 ms
CLIP = 40.0                    # outcome clip, ms
MASK = Fraction(5, 1000)       # sensitivity 3: outcome within 5 ms of a non-wearer click
STEADY = math.log(1.2)
LAM = 1.0
FLIPS, POWER_REPS, POWER_FLIPS = 10000, 20, 500
EFFECT = 5.0                   # planted shift, ms
REASONS = ("wearer clicks unknown", "duplicate in target", "duplicate in history",
           "echo in history", "second wearer row running", "other clicks unknown",
           "retained")
BASE = ("lg", "dr", "first", "lk", "other", "near")
CUE = "x"
MODELS = {"M0": BASE, "M1": BASE + (CUE,)}
COLS = ("lg", "dr", "first", "lk", "other", "near", "x", "y")


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("click-avoid.sha256").read_text().splitlines():
        if line.strip():
            h, name = line.split()
            out[name] = h
    return out


def checked(root, name, hashes):
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected input: {name}")
    return path


def iso(s):
    d, m, y = s.strip().replace("/", "-").split("-")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def make_row(line, tag, n, gap_strings, start, focal, date=None):
    """One coda. `clicks` are the known click times: the onset and the
    stored gaps up to the first non-positive one. `complete` only if all
    n clicks are known (n <= 40 and every gap > 0)."""
    gaps = [Fraction(g) for g in gap_strings[:min(n - 1, 40)]]
    start = Fraction(start)
    clicks = [start]
    for g in gaps:
        if g <= 0:
            break
        clicks.append(clicks[-1] + g)
    complete = n <= 40 and len(clicks) == n
    return dict(line=line, tag=tag, n=n, gaps=gaps, start=start, clicks=clicks,
                complete=complete, end=clicks[-1] if complete else None,
                focal=focal, date=date, tdate=date)


def load(root, hashes):
    dates = {}
    with checked(root, S01, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    rows = []
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            rows.append(make_row(line, r["Tag"], int(r["nClicks"]),
                                 [r[f"ICI{j}"] for j in range(1, 41)], r["TsTo"], focal,
                                 dates.get(r["codaNUM2018"])))
    tagdate = {}
    for t in sorted({r["tag"] for r in rows}):
        c = Counter(r["date"] for r in rows if r["tag"] == t and r["date"])
        tagdate[t] = c.most_common(1)[0][0] if c else None
    for r in rows:
        r["tdate"] = tagdate[r["tag"]]
    longest = max(r["end"] - r["start"] for r in rows if r["end"] is not None)
    assert longest < HIST, longest
    return rows, tagdate


def same_gaps(a, b):
    return (a["n"] == b["n"] and len(a["gaps"]) == len(b["gaps"])
            and all(abs(x - y) <= TOL for x, y in zip(a["gaps"], b["gaps"])))


def flag_duplicates(rows):
    """A wearer row matched (same click count, every stored gap within
    2 ms) on another tag of the same date flags both rows."""
    by_date = defaultdict(list)
    for r in rows:
        if r["tdate"]:
            by_date[r["tdate"]].append(r)
    flagged = set()
    for group in by_date.values():
        for a in group:
            if a["focal"] != 1:
                continue
            for b in group:
                if b["tag"] != a["tag"] and same_gaps(a, b):
                    flagged.add(a["line"])
                    flagged.add(b["line"])
    return flagged


def flag_echoes(rows):
    """A non-wearer row with a wearer row's click count and gaps (within
    2 ms) on the same tag, starting within 1 s of it."""
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    out = set()
    for group in by_tag.values():
        wear = [r for r in group if r["focal"] == 1]
        for b in group:
            if b["focal"] == 1:
                continue
            if any(abs(b["start"] - a["start"]) <= ECHO_START and same_gaps(a, b) for a in wear):
                out.add(b["line"])
    return out


# ---------------------------------------------------------------- selection

class Tag(list):
    def __init__(self, rows):
        super().__init__(sorted(rows, key=lambda r: (r["start"], r["line"])))
        self.starts = [r["start"] for r in self]

    def started(self, lo, hi):
        """Rows with lo <= start <= hi."""
        return self[bisect.bisect_left(self.starts, lo):bisect.bisect_right(self.starts, hi)]


def projection(r, t0):
    """Projected next click of row r from its clicks at or before t0, or None."""
    past = r["clicks"][:bisect.bisect_right(r["clicks"], t0)]
    if len(past) < 2:
        return None
    f = past[-1] + (past[-1] - past[-2])
    return f if f > t0 else None


def sgn(v):
    return (v > 0) - (v < 0)


def wearer_running(r, t0, prefix=False):
    """Rule 5 for another wearer row r in the history.

    Frozen plan (default): r has an unknown end or a last click at or after
    t0. This reads r's whole row, including clicks after t0.
    prefix=True (post hoc, review of #451): only r's clicks at or before t0
    are used. r counts as running if those clicks are not all known (r has
    unknown clicks and its stored clicks end before t0, as in rule 6), if
    only one of its clicks is at or before t0, or if repeating its last
    observed gap puts its next click after t0 (the projection used for
    other voices)."""
    if not prefix:
        return r["end"] is None or r["end"] >= t0
    if not r["complete"] and r["clicks"][-1] < t0:
        return True
    if bisect.bisect_right(r["clicks"], t0) == 1:
        return True
    return projection(r, t0) is not None


def evaluate(x, k, tag, flagged, echoes, win=W, prefix=False):
    """(reason, None) or ("retained", case) for wearer row x, click k.
    prefix=True swaps rule 5 for the post hoc observed-prefix version."""
    if not x["complete"]:
        return "wearer clicks unknown", None
    if x["line"] in flagged:
        return "duplicate in target", None
    c = x["clicks"]
    t0 = c[k]
    hist = tag.started(t0 - HIST, t0)
    if any(r["line"] in flagged for r in hist if r is not x):
        return "duplicate in history", None
    if any(r["line"] in echoes for r in hist):
        return "echo in history", None
    for r in hist:
        if r is not x and r["focal"] == 1 and wearer_running(r, t0, prefix):
            return "second wearer row running", None
    oth = [r for r in hist if r["focal"] == 0]
    if any(not r["complete"] and r["clicks"][-1] < t0 for r in oth):
        return "other clicks unknown", None
    fw = t0 + (t0 - c[k - 1])
    best = None
    for r in oth:
        fo = projection(r, t0)
        if fo is None:
            continue
        key = (abs(fo - fw), r["line"])
        if best is None or key < best[0]:
            best = (key, fo, r["line"])
    case = dict(tag=x["tag"], line=x["line"], k=k, date=x["tdate"], t0=t0,
                lg=math.log(float(c[k] - c[k - 1])),
                dr=math.log(float((c[k] - c[k - 1]) / (c[k - 1] - c[k - 2]))) if k >= 2 else 0.0,
                first=int(k == 1), lk=math.log(k), other=int(best is not None),
                near=0.0, x=0.0, delta=None, cue_line=None,
                y=max(-CLIP, min(CLIP, 1000 * float(c[k + 1] - fw))),
                target=c[k + 1])
    if best is not None:
        d = best[1] - fw
        nr = max(Fraction(0), 1 - abs(d) / win)
        case.update(delta=d, cue_line=best[2], near=float(nr), x=float(-sgn(d) * nr))
    return "retained", case


def build(rows):
    tags = defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    return {t: Tag(v) for t, v in tags.items()}


def select(rows, flagged, echoes, win=W, tags=None, prefix=False):
    tags = tags or build(rows)
    table = defaultdict(Counter)
    cases = []
    short = Counter()
    for t in sorted(tags):
        for x in tags[t]:
            if x["focal"] != 1:
                continue
            if x["n"] < 3:
                short[t] += 1
                continue
            for k in range(1, x["n"] - 1):
                reason, case = evaluate(x, k, tags[t], flagged, echoes, win, prefix)
                table[t][reason] += 1
                if case:
                    cases.append(case)
    return table, cases, tags, short


def masked(case, tag):
    """Sensitivity 3: the target click lies within 5 ms of any annotated
    non-wearer click on the tag (uses marks after t0)."""
    t = case["target"]
    for r in tag.started(t - HIST, t + MASK):
        if r["focal"] == 1:
            continue
        i = bisect.bisect_left(r["clicks"], t - MASK)
        if i < len(r["clicks"]) and r["clicks"][i] <= t + MASK:
            return True
    return False


# ---------------------------------------------------------------- model

def solve(A, v):
    k = len(v)
    M = [list(A[i]) + [v[i]] for i in range(k)]
    for c in range(k):
        p = max(range(c, k), key=lambda i: abs(M[i][c]))
        M[c], M[p] = M[p], M[c]
        for i in range(k):
            if i != c:
                f = M[i][c] / M[c][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[c])]
    return [M[i][k] / M[i][i] for i in range(k)]


class Moments:
    """Raw sums over a set of cases: n, sum f, sum f f', sum f y, sum y^2,
    over the columns of M1 (M0 uses a leading subset)."""
    cols = MODELS["M1"]

    def __init__(self, cases=(), ys=()):
        m = len(self.cols)
        self.n, self.sy, self.syy = 0, 0.0, 0.0
        self.s = [0.0] * m
        self.sf = [[0.0] * m for _ in range(m)]
        self.sfy = [0.0] * m
        for c, y in zip(cases, ys):
            f = [float(c[k]) for k in self.cols]
            self.n += 1
            self.sy += y
            self.syy += y * y
            for i in range(m):
                self.s[i] += f[i]
                self.sfy[i] += f[i] * y
                row = self.sf[i]
                for j in range(m):
                    row[j] += f[i] * f[j]

    def __add__(self, o):
        r = Moments()
        m = len(self.cols)
        r.n, r.sy, r.syy = self.n + o.n, self.sy + o.sy, self.syy + o.syy
        r.s = [a + b for a, b in zip(self.s, o.s)]
        r.sf = [[self.sf[i][j] + o.sf[i][j] for j in range(m)] for i in range(m)]
        r.sfy = [a + b for a, b in zip(self.sfy, o.sfy)]
        return r


def fit_m(mo, p):
    """Ridge fit on the first p columns from moments. Returns (w, means,
    sds) with w on the standardised scale, w[0] the intercept."""
    n = mo.n
    mean = [mo.s[i] / n for i in range(p)]
    sd = []
    for i in range(p):
        var = mo.sf[i][i] / n - mean[i] ** 2
        sd.append(math.sqrt(var) if var > 1e-18 * max(1.0, mo.sf[i][i] / n) else 0.0)
    act = [i for i in range(p) if sd[i] > 0]
    # standardised design: z_i = (f_i - m_i) / s_i
    k = len(act) + 1
    A = [[0.0] * k for _ in range(k)]
    v = [0.0] * k
    A[0][0] = n
    v[0] = mo.sy
    for a, i in enumerate(act, 1):
        A[0][a] = A[a][0] = 0.0
        v[a] = (mo.sfy[i] - mean[i] * mo.sy) / sd[i]
        for b, j in enumerate(act, 1):
            A[a][b] = (mo.sf[i][j] - n * mean[i] * mean[j]) / (sd[i] * sd[j])
        A[a][a] += LAM
    sol = solve(A, v)
    w = [sol[0]] + [0.0] * p
    for a, i in enumerate(act, 1):
        w[i + 1] = sol[a]
    return w, mean, sd


def raw_coef(w, mean, sd):
    """Prediction = a + sum b_i f_i on the raw scale."""
    b = [w[i + 1] / sd[i] if sd[i] > 0 else 0.0 for i in range(len(mean))]
    a = w[0] - sum(bi * m for bi, m in zip(b, mean))
    return a, b


def sse_m(mo, a, b):
    """Sum of squared errors of a + b.f on a moment set."""
    p = len(b)
    pred2 = a * a * mo.n + 2 * a * sum(b[i] * mo.s[i] for i in range(p)) \
        + sum(b[i] * b[j] * mo.sf[i][j] for i in range(p) for j in range(p))
    cross = a * mo.sy + sum(b[i] * mo.sfy[i] for i in range(p))
    return mo.syy - 2 * cross + pred2


def predict(c, a, b, cols):
    return a + sum(bi * float(c[k]) for bi, k in zip(b, cols))


def total(ms):
    out = Moments()
    for m in ms:
        out = out + m
    return out


def lodo(cases, ys):
    dates = sorted({c["date"] for c in cases})
    by = {d: Moments([c for c in cases if c["date"] == d],
                     [y for c, y in zip(cases, ys) if c["date"] == d]) for d in dates}
    allm = total(by.values())
    sse = {m: {} for m in MODELS}
    fold_b = {}
    for d in dates:
        tr = total(by[e] for e in dates if e != d)
        for m, cols in MODELS.items():
            w, mean, sd = fit_m(tr, len(cols))
            a, b = raw_coef(w, mean, sd)
            sse[m][d] = sse_m(by[d], a, b)
            if m == "M1":
                fold_b[d] = w[-1]
    n = allm.n
    mse = {m: sum(v.values()) / n for m, v in sse.items()}
    per = {d: (by[d].n, (sse["M0"][d] - sse["M1"][d]) / by[d].n) for d in dates}
    return dates, mse, per, fold_b, allm


def flip_p(cases, ys, flips, rng):
    """S = sum r_i x_i with r from the all-date M0 fit; null flips the
    sign of x per wearer coda."""
    mo = Moments(cases, ys)
    w, mean, sd = fit_m(mo, len(BASE))
    a, b = raw_coef(w, mean, sd)
    per = defaultdict(float)
    for c, y in zip(cases, ys):
        per[(c["tag"], c["line"])] += (y - predict(c, a, b, BASE)) * c[CUE]
    vals = [per[k] for k in sorted(per)]
    obs = sum(vals)
    if flips <= 0:
        return obs, None
    hits = 0
    for _ in range(flips):
        s = sum(v if rng.random() < 0.5 else -v for v in vals)
        if s >= obs - 1e-9:
            hits += 1
    return obs, (1 + hits) / (1 + flips)


def gates(cases, ys, flips, rng):
    dates, mse, per, fold_b, allm = lodo(cases, ys)
    w1, _, _ = fit_m(allm, len(MODELS["M1"]))
    b_all = w1[-1]
    gain = mse["M0"] - mse["M1"]
    g1 = b_all > 0 and all(b > 0 for b in fold_b.values())
    nnear = Counter(c["date"] for c in cases if c["near"] > 0)
    elig = [d for d in dates if nnear[d] >= 10]
    wins = sum(per[d][1] > 0 for d in elig)
    g2 = gain > 0 and len(elig) > 0 and wins * 2 >= len(elig)
    S, p = flip_p(cases, ys, flips, rng)
    g3 = p is not None and p <= 0.05
    by_tag = Counter(c["tag"] for c in cases if c["near"] > 0)
    dom = max(sorted(by_tag), key=lambda t: by_tag[t]) if by_tag else None
    dom_date = next(c["date"] for c in cases if c["tag"] == dom) if dom else None
    keep = [i for i, c in enumerate(cases) if c["date"] != dom_date]
    rc, ry = [cases[i] for i in keep], [ys[i] for i in keep]
    if len({c["date"] for c in rc}) >= 2:
        _, mse4, _, _, all4 = lodo(rc, ry)
        gain4 = mse4["M0"] - mse4["M1"]
        b4 = fit_m(all4, len(MODELS["M1"]))[0][-1]
    else:
        gain4 = b4 = float("nan")
    g4 = gain4 > 0 and b4 > 0
    res = dict(G1=g1, G2=g2, G3=g3, G4=g4, b_all=b_all, w1=w1, fold_b=fold_b, mse=mse,
               gain=gain, per=per, nnear=nnear, elig=elig, wins=wins, S=S, p=p, dom=dom,
               dom_date=dom_date, dom_near=by_tag.get(dom, 0), nnear_all=sum(by_tag.values()),
               gain4=gain4, b4=b4)
    res["supported"] = all(res[g] for g in ("G1", "G2", "G3", "G4"))
    return res


def power(cases, ys, sign, rng):
    mo = Moments(cases, ys)
    w, mean, sd = fit_m(mo, len(BASE))
    a, b = raw_coef(w, mean, sd)
    fit0 = [predict(c, a, b, BASE) for c in cases]
    res = [y - f for y, f in zip(ys, fit0)]
    by_date = defaultdict(list)
    for i, c in enumerate(cases):
        by_date[c["date"]].append(i)
    supported = 0
    for _ in range(POWER_REPS):
        perm = {}
        for idx in by_date.values():
            sh = idx[:]
            rng.shuffle(sh)
            perm.update(zip(idx, sh))
        syn = [max(-CLIP, min(CLIP, fit0[i] + sign * EFFECT * c[CUE] + res[perm[i]]))
               for i, c in enumerate(cases)]
        supported += gates(cases, syn, POWER_FLIPS, rng)["supported"]
    return supported / POWER_REPS, supported


def verdict_of(g, pw):
    if g["supported"]:
        return "supported"
    refuted = pw >= 0.8 and (g["b_all"] <= 0 or g["gain"] <= 0 or g["p"] is None or g["p"] > 0.05)
    return "refuted" if refuted else "inconclusive"


# ---------------------------------------------------------------- self-tests

def self_test():
    def tag_of(rows):
        for r in rows:
            r["tdate"] = "d"
        return Tag(rows)

    def wr(line, start, gaps, n=None, tag="t"):
        return make_row(line, tag, n or len(gaps) + 1, list(gaps), start, 1)

    def ot(line, start, gaps, n=None, tag="t"):
        return make_row(line, tag, n or len(gaps) + 1, list(gaps), start, 0)

    w = wr(1, "10", ("0.2", "0.2", "0.2", "0.2"))      # clicks 10.0 10.2 10.4 10.6 10.8
    # k = 2: t0 = 10.4, F_w = 10.6
    o = ot(2, "10.19", ("0.2",))                        # 10.19, 10.39 -> F_o = 10.59 (10 ms early)
    r, c = evaluate(w, 2, tag_of([w, o]), set(), set())
    assert r == "retained" and c["other"] == 1 and c["delta"] == Fraction(-1, 100)
    assert abs(c["near"] - 0.6) < 1e-12 and abs(c["x"] - 0.6) < 1e-12   # other early -> later
    assert c["y"] == 0.0 and c["first"] == 0 and c["dr"] == 0.0
    o2 = ot(2, "10.19", ("0.21",))                      # 10.19, 10.40 -> F_o = 10.61, late -> x < 0
    assert abs(evaluate(w, 2, tag_of([w, o2]), set(), set())[1]["x"] + 0.6) < 1e-12
    # a click exactly at t0 enters; a click after t0 cannot
    at = ot(2, "10.2", ("0.2",))                        # 10.2, 10.4 = t0 -> F_o = 10.6, delta 0
    c = evaluate(w, 2, tag_of([w, at]), set(), set())[1]
    assert c["other"] == 1 and c["near"] == 1.0 and c["x"] == 0.0
    after = ot(2, "10.2", ("0.2000001",))               # second click just after t0
    c = evaluate(w, 2, tag_of([w, after]), set(), set())[1]
    assert c["other"] == 0 and c["x"] == 0.0 and c["near"] == 0.0
    # a projection already due at t0 does not qualify
    due = ot(2, "10.0", ("0.2",))                       # 10.0, 10.2 -> F_o = 10.4 = t0
    assert evaluate(w, 2, tag_of([w, due]), set(), set())[1]["other"] == 0
    # nearest projection wins; outside the window: other = 1, near = 0
    far = ot(3, "10.1", ("0.2",))                       # F_o = 10.5, 100 ms early
    c = evaluate(w, 2, tag_of([w, o2, far]), set(), set())[1]
    assert c["cue_line"] == 2
    c = evaluate(w, 2, tag_of([w, far]), set(), set())[1]
    assert c["other"] == 1 and c["near"] == 0.0 and c["x"] == 0.0
    # outcome clip and first click
    w3 = wr(4, "0", ("0.3", "0.3", "0.1"))
    c = evaluate(w3, 2, tag_of([w3]), set(), set())[1]
    assert c["y"] == -40.0 and c["other"] == 0
    assert evaluate(w3, 1, tag_of([w3]), set(), set())[1]["first"] == 1
    # unknown clicks
    assert not make_row(9, "t", 41, ["0.1"] * 40, "0", 1)["complete"]
    z = wr(9, "0", ("0.1", "0", "0.1"))
    assert not z["complete"] and evaluate(z, 1, tag_of([z]), set(), set())[0] == "wearer clicks unknown"
    unk = make_row(5, "t", 41, ["0.01"] * 40, "10.0", 0)     # stored clicks end at 10.4 = t0? no: 10.4
    assert evaluate(w, 2, tag_of([w, unk]), set(), set())[0] == "retained"
    unk2 = make_row(5, "t", 41, ["0.005"] * 40, "10.0", 0)   # stored clicks end at 10.2 < t0
    assert evaluate(w, 2, tag_of([w, unk2]), set(), set())[0] == "other clicks unknown"
    # a second wearer row running at t0
    w2 = wr(6, "10.3", ("0.2",))
    assert evaluate(w, 2, tag_of([w, w2]), set(), set())[0] == "second wearer row running"
    # post hoc prefix rule (review of #451): at t0 = 10.4 a second wearer row
    # with clicks 10.1, 10.3 and one with clicks 10.1, 10.3, 10.5 have the same
    # observed prefix. The frozen rule separates them (it reads 10.5 > t0);
    # the prefix rule must not.
    pa, pb = wr(6, "10.1", ("0.2",)), wr(6, "10.1", ("0.2", "0.2"))
    assert evaluate(w, 2, tag_of([w, pa]), set(), set())[0] == "retained"
    assert evaluate(w, 2, tag_of([w, pb]), set(), set())[0] == "second wearer row running"
    for p in (pa, pb):
        assert evaluate(w, 2, tag_of([w, p]), set(), set(), prefix=True)[0] == \
            "second wearer row running"
    ended = wr(6, "9.9", ("0.2",))                       # 9.9, 10.1 -> projected 10.3, due
    late = wr(6, "9.9", ("0.2", "0.5"))                  # same prefix, next click 10.6 > t0
    assert evaluate(w, 2, tag_of([w, late]), set(), set())[0] == "second wearer row running"
    for p in (ended, late):
        assert evaluate(w, 2, tag_of([w, p]), set(), set(), prefix=True)[0] == "retained"
    one = wr(6, "10.35", ("0.2",))                       # one click at or before t0
    assert evaluate(w, 2, tag_of([w, one]), set(), set(), prefix=True)[0] == \
        "second wearer row running"
    gap = make_row(6, "t", 4, ["0.1", "0", "0.1"], "10.0", 1)   # stored clicks end at 10.1 < t0
    assert evaluate(w, 2, tag_of([w, gap]), set(), set(), prefix=True)[0] == \
        "second wearer row running"
    gap2 = make_row(6, "t", 5, ["0.1", "1.35", "0"], "9.0", 1)   # 9.0 9.1 10.45, then unknown
    assert evaluate(w, 2, tag_of([w, gap2]), set(), set())[0] == "second wearer row running"
    assert evaluate(w, 2, tag_of([w, gap2]), set(), set(), prefix=True)[0] == "retained"
    # flags anywhere in the 10 s history exclude; rows older than 10 s do not
    old = ot(7, "1", ("0.1",))
    assert evaluate(w, 2, tag_of([w, old]), set(), set())[0] == "retained"
    assert evaluate(w, 2, tag_of([w, old]), {7}, set())[0] == "duplicate in history"
    gone = ot(8, "0.3", ("0.1",))                        # started before t0 - 10
    assert evaluate(w, 2, tag_of([w, gone]), {8}, set())[0] == "retained"
    assert evaluate(w, 2, tag_of([w, old]), {1}, set())[0] == "duplicate in target"
    assert evaluate(w, 2, tag_of([w, old]), set(), {7})[0] == "echo in history"
    # duplicate flags mark both sides; echo flag
    a = make_row(20, "a", 3, ["0.100", "0.200"], "0", 1, date="d")
    b = make_row(21, "b", 3, ["0.1015", "0.1985"], "5", 0, date="d")
    cc = make_row(22, "b", 3, ["0.103", "0.2"], "9", 0, date="d")
    assert flag_duplicates([a, b, cc]) == {20, 21}
    e1 = make_row(23, "a", 3, ["0.1019", "0.2"], "0.9", 0, date="d")
    e2 = make_row(24, "a", 3, ["0.1", "0.2"], "1.1", 0, date="d")
    assert flag_echoes([a, e1, e2]) == {23}
    # the selection path counts every candidate once and applies the flags
    rows = [w, o, wr(30, "100", ("0.1",)), wr(31, "200", ("0.1", "0.1", "0.1"), n=41)]
    for r in rows:
        r["tdate"] = "d"
    table, cs, _, short = select(rows, set(), set())
    assert sum(table["t"].values()) == 3 + 39 and len(cs) == 3 and short["t"] == 1
    table, cs, _, _ = select(rows, {2}, set())
    assert table["t"]["duplicate in history"] == 3 and len(cs) == 0
    # masking filter
    c = evaluate(w, 2, tag_of([w, o]), set(), set())[1]
    m = ot(40, "10.597", ("0.1",))
    assert masked(c, tag_of([w, m])) and not masked(c, tag_of([w, o]))
    # gates follow the predicted direction; unknown p blocks support
    rng = random.Random(1)
    cases, ys = [], []
    for d in range(5):
        for i in range(200):
            nr = rng.random() if rng.random() < 0.4 else 0.0
            xx = nr * rng.choice((-1, 1))
            c = dict(tag=f"t{d}", line=i // 4, date=f"d{d}", lg=rng.gauss(-1.5, 0.3),
                     dr=rng.gauss(0, 0.2), first=int(rng.random() < 0.3), lk=rng.random(),
                     other=int(nr > 0 or rng.random() < 0.2), near=nr, x=xx)
            cases.append(c)
            ys.append(4 * xx + rng.gauss(0, 3))
    g = gates(cases, ys, 300, random.Random(2))
    assert g["supported"], g
    rev = [-y for y in ys]
    g = gates(cases, rev, 300, random.Random(2))
    assert not g["G1"] and not g["G3"] and not g["supported"]
    assert verdict_of(g, 1.0) == "refuted"
    g = gates(cases, ys, 0, random.Random(2))
    assert g["p"] is None and not g["supported"] and verdict_of(g, 0.0) == "inconclusive"
    # moments path equals a direct least-squares fit
    mo = Moments(cases, ys)
    wv, mean, sd = fit_m(mo, len(MODELS["M1"]))
    cols = MODELS["M1"]
    Z = [[1.0] + [(c[k] - m) / s for k, m, s in zip(cols, mean, sd)] for c in cases]
    kk = len(cols) + 1
    A = [[sum(z[i] * z[j] for z in Z) + (LAM if i == j and i > 0 else 0) for j in range(kk)]
         for i in range(kk)]
    v = [sum(z[i] * y for z, y in zip(Z, ys)) for i in range(kk)]
    assert max(abs(p - q) for p, q in zip(solve(A, v), wv)) < 1e-9
    print("self-tests passed")


# ---------------------------------------------------------------- post hoc (added after scoring)

SHARE = Fraction(1, 1000)
TINY_LINE = 2605              # S19A CSV line (header = 1) of the sw091a wearer coda in P5


def shared_clicks(a, b, t0):
    """Clicks of row b at or before t0 lying within 1 ms of a click of row a
    at or before t0 (the same clicks annotated under two roles)."""
    mine = a["clicks"][:bisect.bisect_right(a["clicks"], t0)]
    n = 0
    for c in b["clicks"]:
        if c > t0:
            break
        i = bisect.bisect_left(mine, c - SHARE)
        if i < len(mine) and mine[i] <= c + SHARE:
            n += 1
    return n


def posthoc(rows, cases, ys, flips, extra=None):
    """Not in the frozen plan. (1) The opposite (attraction) tail of the
    same coda sign-flip null, with the same draws as G3. (2) The raw-scale
    x coefficient. (3) The gates after removing near opportunities whose
    cue row shares two or more earlier clicks with the wearer row.
    (5)-(6), added at review: leverage of the (3) + dominant-date gain on one
    microsecond-gap wearer coda and on rows with any stored gap <= 1 ms."""
    print("\nPost hoc checks (added after scoring; not gates, not in the plan)")
    mo = Moments(cases, ys)
    w, mean, sd = fit_m(mo, len(BASE))
    a, b = raw_coef(w, mean, sd)
    per = defaultdict(float)
    for c, y in zip(cases, ys):
        per[(c["tag"], c["line"])] += (y - predict(c, a, b, BASE)) * c[CUE]
    vals = [per[k] for k in sorted(per)]
    obs = sum(vals)
    rng = random.Random(SEED)
    lo = sum(sum(v if rng.random() < 0.5 else -v for v in vals) <= obs + 1e-9
             for _ in range(flips))
    print(f"P1. attraction tail of the same null: p = {(1 + lo) / (1 + flips):.4f} "
          f"({flips} draws; the plan's one-sided test is the avoidance tail)")
    w1, _, s1 = fit_m(mo, len(MODELS["M1"]))
    print(f"P2. all-date x coefficient on the raw scale: {w1[-1] / s1[-1]:+.3f} ms per unit x "
          f"(x = 1: other click projected exactly on the wearer's forecast, from the early side)")
    byline = {r["line"]: r for r in rows}
    near = [c for c in cases if c["near"] > 0]
    sh = [c for c in near if shared_clicks(byline[c["line"]], byline[c["cue_line"]], c["t0"]) >= 2]
    print(f"P3. near opportunities whose cue row shares >= 2 earlier clicks (within 1 ms) with "
          f"the wearer row: {len(sh)} of {len(near)} ("
          + ", ".join(f"{t} {n}" for t, n in sorted(Counter(c['tag'] for c in sh).items())) + ")")
    print(f"    |delta| < 1 ms: {sum(abs(c['delta']) < SHARE for c in near)} of {len(near)}")
    drop = {(c["line"], c["k"]) for c in sh}
    keep = [c for c in cases if (c["line"], c["k"]) not in drop]
    g = gates(keep, [c["y"] for c in keep], flips, random.Random(SEED))
    pos, neg = side_means(keep)
    print(f"    without them: n {len(keep)}, near > 0 {sum(c['near'] > 0 for c in keep)}; mean y "
          f"x>0 {pos}, x<0 {neg}; gain {g['gain']:+.4e}; x coefficient {g['b_all']:+.6f}, "
          f"> 0 in {sum(v > 0 for v in g['fold_b'].values())} of {len(g['fold_b'])} folds; "
          f"avoidance p {g['p']:.4f}; without {g['dom_date']}: gain {g['gain4']:+.4e}, "
          f"x coefficient {g['b4']:+.6f}")
    # P5-P6 added in the review of #451 (credit @vezmenov): leverage of the
    # P3 + dominant-date gain. Base = P3 removed and the dominant date dropped.
    base = [c for c in keep if c["date"] != g["dom_date"]]

    def lev(label, sub):
        _, mse, _, fb, allm = lodo(sub, [c["y"] for c in sub])
        b = fit_m(allm, len(MODELS["M1"]))[0][-1]
        print(f"    {label}: n {len(sub)}, near > 0 {sum(c['near'] > 0 for c in sub)}; MSE M0 "
              f"{mse['M0']:.6f}, M1 {mse['M1']:.6f}; gain {mse['M0'] - mse['M1']:+.6f}; "
              f"x coefficient {b:+.6f}, > 0 in {sum(v > 0 for v in fb.values())} of {len(fb)} folds")

    print(f"P5. one wearer coda with a microsecond gap (S19A line {TINY_LINE}, "
          f"ICI2 = 1.4e-6 s): leverage on the P3 + {g['dom_date']} gain")
    lev(f"P3 removed, {g['dom_date']} dropped (as P3 above)", base)
    nk = [c["k"] for c in base if c["line"] == TINY_LINE and c["near"] > 0]
    lev(f"  and its {len(nk)} near cases (k = {', '.join(map(str, nk))}) dropped",
        [c for c in base if not (c["line"] == TINY_LINE and c["near"] > 0)])
    lev("  and the whole wearer coda dropped", [c for c in base if c["line"] != TINY_LINE])

    def tiny(r):
        return any(x <= SHARE for x in r["gaps"])

    def screened(sub):
        return [c for c in sub if not tiny(byline[c["line"]])
                and not (c["cue_line"] is not None and tiny(byline[c["cue_line"]]))]

    print("P6. drop every case whose wearer row or selected cue row has a stored gap <= 1 ms "
          "(whole rows, retrospective)")
    lev(f"P3 removed, {g['dom_date']} dropped, then screened", screened(base))
    lev("all retained cases, screened (P3 kept, all dates)", screened(cases))
    if extra is not None:
        prefix_rule(rows, cases, flips, *extra)
    print("P4. the 12 nearest projections (tag, CSV line, click k, date, delta ms, x, y ms, cue line)")
    for c in sorted(near, key=lambda c: (-c["near"], c["tag"], c["line"], c["k"]))[:12]:
        print(f"    {c['tag']} {c['line']} {c['k']} {c['date']} {1000 * float(c['delta']):+.2f} "
              f"{c['x']:+.2f} {c['y']:+.2f} {c['cue_line']}")


def prefix_rule(rows, cases, flips, flagged, echoes, tags):
    """P7 (post hoc, review of #451): the whole selection, gates, power and
    planned sensitivities with rule 5 computed from the observed prefix
    only (see wearer_running). The frozen rule reads clicks after t0."""
    print("P7. rule 5 from the observed prefix only (post hoc, review of #451; the frozen "
          "rule reads the other wearer row's clicks after t0)")
    table, pc, _, _ = select(rows, flagged, echoes, tags=tags, prefix=True)
    tot = Counter()
    for c in table.values():
        tot += c
    print("    " + "; ".join(f"{r} {tot[r]}" for r in REASONS) + f"; total {sum(tot.values())}")
    old = {(c["line"], c["k"]): c for c in cases}
    new = {(c["line"], c["k"]): c for c in pc}
    same = sum(1 for k in old.keys() & new.keys() if all(old[k][f] == new[k][f] for f in COLS))
    print(f"    retained {len(pc)} (frozen rule {len(cases)}): {len(new.keys() - old.keys())} "
          f"added, {len(old.keys() - new.keys())} removed, {same} identical in every feature "
          f"and outcome")
    ys = [c["y"] for c in pc]
    g = gates(pc, ys, flips, random.Random(SEED))
    pw, _ = power(pc, ys, +1, random.Random(SEED + 1))
    _, rs = power(pc, ys, -1, random.Random(SEED + 2))
    fb = g["fold_b"]
    print(f"    near > 0 {g['nnear_all']}; MSE M0 {g['mse']['M0']:.10f}, M1 {g['mse']['M1']:.10f}; "
          f"gain {g['gain']:+.4e}; x coefficient {g['b_all']:+.6f}, > 0 in "
          f"{sum(b > 0 for b in fb.values())} of {len(fb)} folds; eligible dates improved "
          f"{g['wins']} of {len(g['elig'])}; S = {g['S']:+.6f}; p = {g['p']:.4f}; without "
          f"{g['dom_date']}: gain {g['gain4']:+.4e}, x coefficient {g['b4']:+.6f}")
    print("    " + ", ".join(f"{k} {'pass' if g[k] else 'fail'}" for k in ("G1", "G2", "G3", "G4"))
          + f"; power {pw:.0%} of {POWER_REPS}; reverse supported in {rs} of {POWER_REPS}; "
          f"verdict {verdict_of(g, pw)}")
    for win, lab in ((Fraction(15, 1000), "1a. W = 15 ms"), (Fraction(40, 1000), "1b. W = 40 ms")):
        summary(select(rows, flagged, echoes, win, tags=tags, prefix=True)[1], "    " + lab)
    summary([c for c in pc if c["k"] >= 2 and abs(c["dr"]) <= STEADY], "    2. steady rhythm")
    summary([c for c in pc if not masked(c, tags[c["tag"]])], "    3. masking-prone removed")


# ---------------------------------------------------------------- report

def side_means(cases):
    pos = [c["y"] for c in cases if c["x"] > 0]
    neg = [c["y"] for c in cases if c["x"] < 0]
    f = lambda v: f"{sum(v) / len(v):+.3f} (n {len(v)})" if v else "-- (n 0)"
    return f(pos), f(neg)


def summary(cases, label):
    ys = [c["y"] for c in cases]
    g = gates(cases, ys, 0, random.Random(SEED))
    pos, neg = side_means(cases)
    print(f"{label}: n {len(cases)}, near > 0 {sum(c['near'] > 0 for c in cases)}; mean y "
          f"x>0 {pos}, x<0 {neg}; gain {g['gain']:+.4e} ms^2; x coefficient "
          f"{g['b_all']:+.6f}, > 0 in {sum(b > 0 for b in g['fold_b'].values())} of "
          f"{len(g['fold_b'])} folds")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--cases")
    ap.add_argument("--flips", type=int, default=FLIPS)
    ap.add_argument("--posthoc", action="store_true")
    args = ap.parse_args()
    if args.test:
        self_test()
    if not args.root:
        return
    rows, tagdate = load(Path(args.root), manifest())
    flagged = flag_duplicates(rows)
    echoes = flag_echoes(rows)
    table, cases, tags, short = select(rows, flagged, echoes)
    _, nodup, _, _ = select(rows, set(), echoes, tags=tags)
    kept = {(c["line"], c["k"]) for c in cases}
    removed = [c for c in nodup if (c["line"], c["k"]) not in kept]
    print(f"Rows {len(rows)}; duplicate-flagged rows {len(flagged)}; echo-flagged rows {len(echoes)}")
    print(f"Rows without Focal labels (no candidates): "
          f"{sum(1 for r in rows if r['focal'] is None)} "
          f"({', '.join(sorted({r['tag'] for r in rows if r['focal'] is None}))})")
    print(f"Wearer rows with fewer than 3 clicks (no candidates): {sum(short.values())}")
    print("\nCandidates (wearer clicks k = 1 .. n-2) by tag and first failing reason")
    print("tag     date       | " + " | ".join(REASONS) + " | total | near>0")
    tot = Counter()
    for t in sorted(tagdate):
        c = table.get(t, Counter())
        tot += c
        nn = sum(1 for x in cases if x["tag"] == t and x["near"] > 0)
        print(f"{t:7} {tagdate[t]} " + " ".join(f"{c[r]:5d}" for r in REASONS)
              + f"  {sum(c.values()):5d}  {nn:4d}")
    ncand = sum(r["n"] - 2 for r in rows if r["focal"] == 1 and r["n"] >= 3)
    print("all                " + " ".join(f"{tot[r]:5d}" for r in REASONS) +
          f"  {sum(tot.values()):5d}  (candidates {ncand}; reconciled "
          f"{sum(tot.values()) == ncand})")
    print(f"\nDuplicate rule removed {len(removed)} opportunities that would otherwise be "
          f"retained ({sum(c['near'] > 0 for c in removed)} with near > 0)")
    ys = [c["y"] for c in cases]
    if args.posthoc:
        posthoc(rows, cases, ys, args.flips, (flagged, echoes, tags))
        return
    ncoda = len({(c["tag"], c["line"]) for c in cases})
    nnear = sum(c["near"] > 0 for c in cases)
    print(f"\nRetained opportunities {len(cases)} in {ncoda} wearer codas on "
          f"{len({c['tag'] for c in cases})} tags and {len({c['date'] for c in cases})} dates; "
          f"other = 1 in {sum(c['other'] for c in cases)}; near > 0 in {nnear} "
          f"(x > 0: {sum(c['x'] > 0 for c in cases)}, x < 0: {sum(c['x'] < 0 for c in cases)}) "
          f"from {len({(c['tag'], c['line']) for c in cases if c['near'] > 0})} wearer codas")
    print("(other = 0 means no annotated other-voice projection, not silence)")
    print("\nMean clipped y (ms, actual minus repeat-last-gap forecast) by side, "
          "by date and tag")
    print("  Avoidance predicts x > 0 later (positive) and x < 0 earlier (negative).")
    print("  date       tag      x > 0               x < 0               near = 0")
    for d in sorted({c["date"] for c in cases}):
        for t in sorted({c["tag"] for c in cases if c["date"] == d}):
            sub = [c for c in cases if c["tag"] == t]
            pos, neg = side_means(sub)
            z = [c["y"] for c in sub if c["near"] == 0]
            print(f"  {d} {t}  {pos:19} {neg:19} {sum(z) / len(z):+.3f} (n {len(z)})")
    pos, neg = side_means(cases)
    z = [c["y"] for c in cases if c["near"] == 0]
    print(f"  all                 {pos:19} {neg:19} {sum(z) / len(z):+.3f} (n {len(z)})")

    g = gates(cases, ys, args.flips, random.Random(SEED))
    print(f"\nDominant tag {g['dom']} ({g['dom_date']}): {g['dom_near']} of {g['nnear_all']} "
          f"opportunities with near > 0")
    names = ("intercept",) + MODELS["M1"]
    print("All-date M1 coefficients (standardised): "
          + ", ".join(f"{n} {w:+.6f}" for n, w in zip(names, g["w1"])))
    fb = g["fold_b"]
    print(f"x coefficient > 0 in {sum(b > 0 for b in fb.values())} of {len(fb)} folds; "
          f"fold range {min(fb.values()):+.6f} to {max(fb.values()):+.6f}")
    print(f"Held-out MSE (ms^2): M0 {g['mse']['M0']:.10f}, M1 {g['mse']['M1']:.10f}; "
          f"gain {g['gain']:+.4e}")
    print("Per-date gain (M0 - M1, ms^2): opportunities, near > 0, gain")
    for d, (n, v) in g["per"].items():
        print(f"  {d} {n:5d} {g['nnear'][d]:4d} {v:+.4e}{'  (eligible)' if d in g['elig'] else ''}")
    print(f"Eligible dates improved: {g['wins']} of {len(g['elig'])}")
    ptxt = "unknown (no draws)" if g["p"] is None else f"{g['p']:.4f}"
    print(f"S = {g['S']:+.6f}; coda sign-flip p (one-sided, {args.flips} draws) = {ptxt}")
    print(f"Without {g['dom_date']} (dropped from training and test): gain {g['gain4']:+.4e}, "
          f"x coefficient {g['b4']:+.6f}")
    for k in ("G1", "G2", "G3", "G4"):
        print(f"{k}: {'pass' if g[k] else 'fail'}")
    pw, _ = power(cases, ys, +1, random.Random(SEED + 1))
    _, rs = power(cases, ys, -1, random.Random(SEED + 2))
    print(f"\nPower (avoidance of up to {EFFECT:g} ms planted): supported in {pw:.0%} of {POWER_REPS}")
    print(f"Reverse (attraction planted): supported in {rs} of {POWER_REPS}")
    verdict = verdict_of(g, pw)

    print("\nPlanned sensitivity analyses (not gates)")
    for win, lab in ((Fraction(15, 1000), "1a. W = 15 ms"), (Fraction(40, 1000), "1b. W = 40 ms")):
        summary(select(rows, flagged, echoes, win, tags=tags)[1], lab)
    summary([c for c in cases if c["k"] >= 2 and abs(c["dr"]) <= STEADY],
            "2. steady rhythm (k >= 2, |dr| <= ln 1.2)")
    summary([c for c in cases if not masked(c, tags[c["tag"]])],
            "3. masking-prone outcomes removed (uses marks after t0)")
    print(f"\nVerdict: {verdict}")
    if args.cases:
        with open(args.cases, "w", newline="") as f:
            wtr = csv.writer(f, delimiter="\t", lineterminator="\n")
            wtr.writerow(["tag", "line", "k", "date"] + list(COLS))
            for c in sorted(cases, key=lambda c: (c["tag"], c["line"], c["k"])):
                wtr.writerow([c["tag"], c["line"], c["k"], c["date"]]
                             + [c[k] if k in ("first", "other") else f"{c[k] + 0.0:.12f}"
                                for k in COLS])


if __name__ == "__main__":
    sys.exit(main())
