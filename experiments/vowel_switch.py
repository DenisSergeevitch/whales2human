"""Does another voice's coda in between predict that the tag wearer switches vowel?

Implements experiments/vowel-switch-plan.md. Standard library only:

    python3 -I experiments/vowel_switch.py "$D" [--test] [--cases FILE]
    python3 -I experiments/vowel_switch.py --test

D holds S01/DominicaCodas.csv, S19A/dswp-2014-2016-retagged-maor-2025.csv and
S58B/codamd.csv, S58B/codasp.csv, checked against experiments/vowel-switch.sha256.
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
MD, SP = "S58B/codamd.csv", "S58B/codasp.csv"
SEED = 20261221
TOL = Fraction(2, 1000)        # duplicate rule: every gap within 2 ms
DUR_TOL = Fraction(1, 1000)    # S58B label must match the S19A duration within 1 ms
PREV_WIN = Fraction(60)        # previous own coda must end in [t0 - 60, t0]
HIST = Fraction(120)           # history: rows started in [t0 - 120, t0)
LAM = 1.0
SHUFFLES, POWER_REPS, POWER_SHUF = 10000, 20, 500
POSTHOC_REPS = 200             # post hoc (review): more replicates of the planned power check
EFFECT = math.log(2.0)
IDENTITY = "1+1+3"
VOWELS = ("a", "i")
REASONS = ("target unlabelled", "duplicate in target", "wearer already calling",
           "no previous own coda", "previous unlabelled", "other voice running",
           "feature unknown", "duplicate in history", "retained")
BASE = ("prev_i", "own_i", "prev_sw", "log_gap", "prev_113", "prev_ovl")
CUE = "heard"
MODELS = {"M0": BASE, "M1": BASE + (CUE,)}
COLS = (CUE,) + BASE          # case-table column order


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("vowel-switch.sha256").read_text().splitlines():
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


def make_row(line, tag, n, gap_strings, start, focal, ctype="", date=None,
             dur=None, hand=None, auto=None):
    """One coda. `clicks` are the known click times: the onset and the
    stored gaps up to the first non-positive one. `end` is the last click
    only if every click is known (n <= 40 and all gaps > 0)."""
    gaps = [Fraction(g) for g in gap_strings[:min(n - 1, 40)]]
    start = Fraction(start)
    clicks = [start]
    for g in gaps:
        if g <= 0:
            break
        clicks.append(clicks[-1] + g)
    known = n <= 40 and len(clicks) == n
    return dict(line=line, tag=tag, n=n, gaps=gaps, start=start, clicks=clicks,
                end=clicks[-1] if known else None, focal=focal, ctype=ctype,
                date=date, tdate=date, dur=dur, vowel={"hand": hand, "auto": auto})


def s58b(root, name, hashes, col):
    out = {}
    with checked(root, name, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            out[r["codanum"].strip()] = r
    return out, col


def label(r19, md, sp):
    """(hand, auto) vowel labels for one S19A row, or None when unusable."""
    num = r19["codaNUM2018"].strip()
    dur = Fraction(r19["Duration"]) if r19["Duration"].strip() else None
    out = []
    for table, col in ((md, "handv"), (sp, "autovbycoda")):
        r = table.get(num)
        v = None
        if r is not None and r["focal"].strip() == "True" and dur is not None:
            d58 = r.get("Duration", "").strip()
            if col == "autovbycoda":            # codasp has no Duration: use codamd's
                d58 = md.get(num, {}).get("Duration", "").strip()
            if d58 and abs(Fraction(d58) - dur) <= DUR_TOL and r[col].strip() in VOWELS:
                v = r[col].strip()
        out.append(v)
    return out


def load(root, hashes):
    dates = {}
    with checked(root, S01, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    md, _ = s58b(root, MD, hashes, "handv")
    sp, _ = s58b(root, SP, hashes, "autovbycoda")
    rows = []
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            hand, auto = label(r, md, sp) if focal == 1 else (None, None)
            rows.append(make_row(line, r["Tag"], int(r["nClicks"]),
                                 [r[f"ICI{j}"] for j in range(1, 41)], r["TsTo"], focal,
                                 r["guy_coda_type"].strip(), dates.get(r["codaNUM2018"]),
                                 r["Duration"], hand, auto))
    tagdate = {}
    for t in sorted({r["tag"] for r in rows}):
        c = Counter(r["date"] for r in rows if r["tag"] == t and r["date"])
        tagdate[t] = c.most_common(1)[0][0] if c else None
    for r in rows:
        r["tdate"] = tagdate[r["tag"]]
    longest = max(r["end"] - r["start"] for r in rows if r["end"] is not None)
    assert longest < PREV_WIN, longest
    return rows, tagdate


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
                if b["tag"] == a["tag"] or b["n"] != a["n"] or len(b["gaps"]) != len(a["gaps"]):
                    continue
                if all(abs(x - y) <= TOL for x, y in zip(a["gaps"], b["gaps"])):
                    flagged.add(a["line"])
                    flagged.add(b["line"])
    return flagged


# ---------------------------------------------------------------- selection

class Tag(list):
    def __init__(self, rows):
        super().__init__(sorted(rows, key=lambda r: (r["start"], r["line"])))
        self.starts = [r["start"] for r in self]

    def started(self, lo, hi):
        """Rows with lo <= start < hi."""
        return self[bisect.bisect_left(self.starts, lo):bisect.bisect_left(self.starts, hi)]


def evaluate(x, tag, flagged, kind="hand"):
    """(reason, None) or ("retained", case dict) for one wearer row."""
    vt = x["vowel"][kind]
    if vt is None:
        return "target unlabelled", None
    if x["line"] in flagged:
        return "duplicate in target", None
    t0 = x["start"]
    hist = [r for r in tag.started(t0 - HIST, t0) if r is not x]
    own = [w for w in hist if w["focal"] == 1]
    for w in own:
        if w["end"] is None or w["end"] >= t0:
            # a wearer coda ending exactly at t0 would make the gap 0 (plan: already calling)
            return "wearer already calling", None
    if not own:
        return "no previous own coda", None
    prev = max(own, key=lambda w: (w["end"], w["start"], w["line"]))
    if prev["end"] < t0 - PREV_WIN:
        return "no previous own coda", None
    vp = prev["vowel"][kind]
    if vp is None:
        return "previous unlabelled", None
    oth = [r for r in hist if r["focal"] == 0]
    if any(r["end"] is not None and r["end"] > t0 for r in oth):
        return "other voice running", None
    if any(r["end"] is None for r in oth):
        return "feature unknown", None
    if any(r["line"] in flagged for r in hist):
        return "duplicate in history", None
    lab = [w for w in own if w["vowel"][kind] is not None]
    before = [w for w in lab if w["end"] < prev["end"]]
    pp = max(before, key=lambda w: (w["end"], w["start"], w["line"])) if before else None
    e_prev = prev["end"]
    case = dict(tag=x["tag"], line=x["line"], prev_line=prev["line"], date=x["tdate"],
                start=t0, end=x["end"],
                prev_i=int(vp == "i"),
                own_i=sum(w["vowel"][kind] == "i" for w in lab) / len(lab),
                prev_sw=int(pp is not None and pp["vowel"][kind] != vp),
                log_gap=math.log(float(t0 - e_prev)),
                prev_113=int(prev["ctype"] == IDENTITY),
                prev_ovl=int(any(r["start"] < e_prev and r["end"] > prev["start"] for r in oth)),
                heard=int(any(e_prev < r["end"] <= t0 for r in oth)),
                y=int(vt != vp))
    return "retained", case


def select(rows, flagged, kind="hand"):
    tags = defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    tags = {t: Tag(v) for t, v in tags.items()}
    table = defaultdict(Counter)
    cases = []
    for t in sorted(tags):
        for x in tags[t]:
            if x["focal"] != 1:
                continue
            reason, case = evaluate(x, tags[t], flagged, kind)
            table[t][reason] += 1
            if case:
                cases.append(case)
    return table, cases, tags


def overlapped(case, tag):
    """Sensitivity 1: the target overlaps a non-wearer coda in time (uses
    marks after t0). Targets with unknown end count as overlapped."""
    if case["end"] is None:
        return True
    for r in tag.started(case["start"] - HIST, case["end"]):
        if r["focal"] != 0 or r["line"] == case["line"]:
            continue
        last = r["end"] if r["end"] is not None else r["clicks"][-1]
        if r["end"] is None and r["start"] < case["end"]:
            return True
        if r["start"] < case["end"] and last > case["start"]:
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


def scaler(cases, cols):
    out = []
    for k in cols:
        v = [float(c[k]) for c in cases]
        m = sum(v) / len(v)
        sd = math.sqrt(sum((a - m) ** 2 for a in v) / len(v))
        out.append((m, sd))
    return out


def xrow(c, cols, sc):
    return [1.0] + [(float(c[k]) - m) / sd if sd > 0 else 0.0 for k, (m, sd) in zip(cols, sc)]


def sigmoid(z):
    return 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))


def fit(X, ys):
    """Minimise sum log loss + LAM/2 * sum beta_j^2 (intercept free)."""
    k = len(X[0])
    w = [0.0] * k
    for _ in range(100):
        g = [0.0] * k
        H = [[0.0] * k for _ in range(k)]
        for x, y in zip(X, ys):
            p = sigmoid(sum(a * b for a, b in zip(w, x)))
            r, s = p - y, p * (1 - p)
            for i in range(k):
                g[i] += r * x[i]
                for j in range(i, k):
                    H[i][j] += s * x[i] * x[j]
        for i in range(k):
            for j in range(i):
                H[i][j] = H[j][i]
            if i > 0:
                g[i] += LAM * w[i]
                H[i][i] += LAM
        step = solve(H, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(s) for s in step) < 1e-10:
            return w
    raise RuntimeError("Newton did not converge")


def logloss(p, y):
    return -math.log(p) if y == 1 else -math.log(1 - p)


def fit_predict(train, ty, test, cols):
    sc = scaler(train, cols)
    w = fit([xrow(c, cols, sc) for c in train], ty)
    return w, [sigmoid(sum(a * b for a, b in zip(w, xrow(c, cols, sc)))) for c in test]


def lodo(cases, ys):
    dates = sorted({c["date"] for c in cases})
    err = {m: [0.0] * len(cases) for m in MODELS}
    fold_b = {}
    for d in dates:
        tr = [i for i, c in enumerate(cases) if c["date"] != d]
        te = [i for i, c in enumerate(cases) if c["date"] == d]
        for m, cols in MODELS.items():
            w, ps = fit_predict([cases[i] for i in tr], [ys[i] for i in tr],
                                [cases[i] for i in te], cols)
            for i, p in zip(te, ps):
                err[m][i] = logloss(p, ys[i])
            if m == "M1":
                fold_b[d] = w[-1]
    return dates, err, fold_b


def mean(v):
    return sum(v) / len(v) if v else float("nan")


def rotation_p(cases, ys, shuffles, rng):
    """Score statistic for adding the cue to the all-date M0 and its
    within-tag rotation null."""
    _, p0 = fit_predict(cases, ys, cases, MODELS["M0"])
    (m, sd), = scaler(cases, (CUE,))
    h = [(c[CUE] - m) / sd if sd > 0 else 0.0 for c in cases]
    res = [y - p for y, p in zip(ys, p0)]
    obs = sum(a * b for a, b in zip(res, h))
    if shuffles <= 0:
        return obs, None
    by_tag = defaultdict(list)
    for i, c in enumerate(cases):
        by_tag[c["tag"]].append(i)
    for idx in by_tag.values():
        idx.sort(key=lambda i: (cases[i]["start"], cases[i]["line"]))
    hits = 0
    for _ in range(shuffles):
        s = 0.0
        for idx in by_tag.values():
            k = rng.randrange(len(idx))
            vals = [h[i] for i in idx]
            vals = vals[k:] + vals[:k]
            s += sum(res[i] * a for i, a in zip(idx, vals))
        if s >= obs - 1e-12:
            hits += 1
    return obs, (1 + hits) / (1 + shuffles)


def dropped_fit(cases, ys, drop_date):
    keep = [i for i, c in enumerate(cases) if c["date"] != drop_date]
    rc, ry = [cases[i] for i in keep], [ys[i] for i in keep]
    if len({c["date"] for c in rc}) < 2:
        return float("nan"), float("nan")
    _, e, _ = lodo(rc, ry)
    return mean(e["M0"]) - mean(e["M1"]), fit_predict(rc, ry, [], MODELS["M1"])[0][-1]


def gates(cases, ys, shuffles, rng):
    dates, err, fold_b = lodo(cases, ys)
    w1, _ = fit_predict(cases, ys, [], MODELS["M1"])
    b_all = w1[-1]
    ll = {m: mean(e) for m, e in err.items()}
    gain = ll["M0"] - ll["M1"]
    g1 = b_all > 0 and all(b > 0 for b in fold_b.values())
    per = {}
    for d in dates:
        idx = [i for i, c in enumerate(cases) if c["date"] == d]
        cue = sum(cases[i][CUE] for i in idx)
        per[d] = (len(idx), cue, mean([err["M0"][i] for i in idx]) - mean([err["M1"][i] for i in idx]))
    elig = [d for d in dates if per[d][1] >= 10]
    wins = sum(per[d][2] > 0 for d in elig)
    g2 = gain > 0 and len(elig) > 0 and wins * 2 >= len(elig)
    S, p = rotation_p(cases, ys, shuffles, rng)
    g3 = p is not None and p <= 0.05
    cue_by_tag = Counter(c["tag"] for c in cases if c[CUE])
    dom = max(sorted(cue_by_tag), key=lambda t: cue_by_tag[t]) if cue_by_tag else None
    dom_date = next(c["date"] for c in cases if c["tag"] == dom) if dom else None
    gain4, b4 = dropped_fit(cases, ys, dom_date)
    g4 = gain4 > 0 and b4 > 0
    res = dict(G1=g1, G2=g2, G3=g3, G4=g4, b_all=b_all, fold_b=fold_b, ll=ll, gain=gain,
               per=per, elig=elig, wins=wins, S=S, p=p, dom=dom, dom_date=dom_date,
               dom_cue=cue_by_tag.get(dom, 0), ncue=sum(cue_by_tag.values()),
               gain4=gain4, b4=b4, w1=w1)
    res["supported"] = all(res[g] for g in ("G1", "G2", "G3", "G4"))
    return res


def power(cases, ys, sign, rng, reps=POWER_REPS):
    _, p0 = fit_predict(cases, ys, cases, MODELS["M0"])
    mh = mean([c[CUE] for c in cases])
    supported = 0
    for _ in range(reps):
        syn = []
        for c, p in zip(cases, p0):
            z = math.log(p / (1 - p)) + sign * EFFECT * (c[CUE] - mh)
            syn.append(int(rng.random() < sigmoid(z)))
        supported += gates(cases, syn, POWER_SHUF, rng)["supported"]
    return supported / reps, supported


def verdict_of(g, pw):
    if g["supported"]:
        return "supported"
    refuted = pw >= 0.8 and (g["b_all"] <= 0 or g["gain"] <= 0 or g["p"] is None or g["p"] > 0.05)
    return "refuted" if refuted else "inconclusive"


# ---------------------------------------------------------------- self-tests

def self_test():
    W, O = 1, 0

    def setup(rows):
        for r in rows:
            r["tdate"] = "d"
        return Tag(rows)

    def wr(line, start, v, gaps=("0.2",) * 4, ctype="5R1", n=None):
        n = n or len(gaps) + 1
        return make_row(line, "t", n, list(gaps), start, W, ctype, hand=v, auto=v)

    def ot(line, start, gaps=("0.1", "0.1"), n=None):
        n = n or len(gaps) + 1
        return make_row(line, "t", n, list(gaps), start, O)

    pp = wr(1, "2", "a")                                # ends 2.8
    prev = wr(2, "10", "i", ctype=IDENTITY)             # ends 10.8
    tgt = wr(3, "20", "a")
    assert make_row(9, "t", 41, ["0.1"] * 40, "0", O)["end"] is None
    assert make_row(9, "t", 5, ["0.1", "0", "0.1", "0.1"], "0", O)["end"] is None
    r, c = evaluate(tgt, setup([pp, prev, tgt]), set())
    assert r == "retained", r
    assert c["y"] == 1 and c["prev_i"] == 1 and c["prev_sw"] == 1 and c["heard"] == 0
    assert c["prev_113"] == 1 and abs(c["own_i"] - 0.5) < 1e-12 and c["prev_ovl"] == 0
    assert abs(c["log_gap"] - math.log(9.2)) < 1e-12
    # an other-voice coda finished in the gap is the cue
    a = ot(4, "12")                                    # ends 12.2
    assert evaluate(tgt, setup([pp, prev, a, tgt]), set())[1]["heard"] == 1
    # one ending exactly at t0 counts; one ending exactly at e_prev does not
    edge = ot(4, "19", ("1",))
    assert evaluate(tgt, setup([pp, prev, edge, tgt]), set())[1]["heard"] == 1
    early = ot(4, "10.7", ("0.1",))                      # ends 10.8 = e_prev
    c = evaluate(tgt, setup([pp, prev, early, tgt]), set())[1]
    assert c["heard"] == 0 and c["prev_ovl"] == 1
    # a coda ending after t0 cannot enter any feature: it excludes the case instead
    late = ot(4, "19", ("1.0000001",))
    assert evaluate(tgt, setup([pp, prev, late, tgt]), set())[0] == "other voice running"
    # a row starting exactly at t0 is not history and changes nothing
    same = ot(4, "20", ("0.1",))
    assert evaluate(tgt, setup([pp, prev, same, tgt]), set())[1]["heard"] == 0
    # wearer still calling at t0, unknown-end wearer row, wearer ending exactly at t0
    lw = wr(5, "19.5", "a", gaps=("0.5000001",))
    assert evaluate(tgt, setup([pp, prev, lw, tgt]), set())[0] == "wearer already calling"
    lw0 = wr(5, "19.5", "a", gaps=("0.5",))
    assert evaluate(tgt, setup([pp, prev, lw0, tgt]), set())[0] == "wearer already calling"
    unkw = wr(5, "5", "a", gaps=("0.1",) * 40, n=41)
    assert evaluate(tgt, setup([pp, prev, unkw, tgt]), set())[0] == "wearer already calling"
    # unknown-end other voice in the history abstains
    unk = make_row(6, "t", 41, ["0.1"] * 40, "5", O)
    assert evaluate(tgt, setup([pp, prev, unk, tgt]), set())[0] == "feature unknown"
    # previous coda must end within 60 s; a wearer row older than 120 s is not history
    far = wr(2, "-45", "i")                               # ends -44.2
    assert evaluate(tgt, setup([far, tgt]), set())[0] == "no previous own coda"
    old = wr(2, "-101", "i")                              # starts before t0 - 120
    assert evaluate(tgt, setup([old, tgt]), set())[0] == "no previous own coda"
    # labels
    unl = wr(2, "10", None)
    assert evaluate(tgt, setup([pp, unl, tgt]), set())[0] == "previous unlabelled"
    assert evaluate(wr(3, "20", None), setup([pp, prev]), set())[0] == "target unlabelled"
    # flagged rows anywhere in the history, or the target, exclude the case
    quiet = ot(11, "-90")
    assert evaluate(tgt, setup([quiet, pp, prev, tgt]), {11})[0] == "duplicate in history"
    assert evaluate(tgt, setup([pp, prev, tgt]), {1})[0] == "duplicate in history"
    assert evaluate(tgt, setup([pp, prev, tgt]), {3})[0] == "duplicate in target"
    # duplicate flags mark both sides
    a = make_row(20, "a", 3, ["0.100", "0.200"], "0", W, date="d")
    b = make_row(21, "b", 3, ["0.1015", "0.1985"], "5", O, date="d")
    cc = make_row(22, "b", 3, ["0.103", "0.2"], "9", O, date="d")
    assert flag_duplicates([a, b, cc]) == {20, 21}
    # the selection path counts every candidate once and applies the flags
    rows = [pp, prev, tgt, wr(30, "300", "a")]
    for r in rows:
        r["tdate"] = "d"
    table, cs, _ = select(rows, set())
    assert sum(table["t"].values()) == 4 and len(cs) == 2
    table, cs, _ = select(rows, {2})
    assert table["t"]["duplicate in target"] == 1 and table["t"]["duplicate in history"] == 1
    assert len(cs) == 0
    # sensitivity overlap test
    t = setup([pp, prev, tgt, ot(40, "20.5")])
    _, _, tags = select(list(t), set())
    c = evaluate(tgt, setup([pp, prev, tgt]), set())[1]
    assert overlapped(c, tags["t"]) and not overlapped(c, setup([pp, prev, tgt]))
    # gates follow the predicted direction; unknown p blocks support
    rng = random.Random(1)
    cases, ys = [], []
    for d in range(5):
        for i in range(120):
            h = int(rng.random() < 0.4)
            c = dict(tag=f"t{d}", date=f"d{d}", line=i, start=i, heard=h,
                     prev_i=rng.randrange(2), own_i=rng.random(), prev_sw=rng.randrange(2),
                     log_gap=rng.random() + h * 0.3, prev_113=rng.randrange(2),
                     prev_ovl=rng.randrange(2))
            cases.append(c)
            ys.append(int(rng.random() < sigmoid(-1.5 + 1.5 * h)))
    g = gates(cases, ys, 300, random.Random(2))
    assert g["supported"], g
    rev = [int(rng.random() < sigmoid(-0.5 - 1.5 * c["heard"])) for c in cases]
    g = gates(cases, rev, 300, random.Random(2))
    assert not g["G1"] and not g["G3"] and not g["supported"]
    assert verdict_of(g, 1.0) == "refuted"
    g = gates(cases, ys, 0, random.Random(2))
    assert g["p"] is None and not g["supported"] and verdict_of(g, 0.0) == "inconclusive"
    print("self-tests passed")


# ---------------------------------------------------------------- report

def common_support(hand, auto):
    """Post hoc diagnostic (not in the plan, added after a PR #445 comment):
    join the hand- and automated-label case tables on the (previous,
    current) S19A lines and cross-tabulate the two switch labels by `heard`.
    Descriptive counts only; nothing is refitted."""
    a = {(c["prev_line"], c["line"]): c for c in auto}
    pairs = [(h, a[(h["prev_line"], h["line"])]) for h in hand
             if (h["prev_line"], h["line"]) in a]
    for h, x in pairs:
        assert h["heard"] == x["heard"] and h["date"] == x["date"]
    return pairs


def report_common(hand, auto):
    pairs = common_support(hand, auto)
    print(f"\nPost hoc diagnostic: common support of hand and automated labels")
    print(f"hand cases {len(hand)}, automated cases {len(auto)}, common transitions "
          f"{len(pairs)}")
    print("  heard  n    both  hand only  auto only  neither | hand  auto")
    for k in (1, 0):
        sub = [(h["y"], x["y"]) for h, x in pairs if h[CUE] == k]
        n = len(sub)
        cnt = Counter(sub)
        print(f"  {k:5d} {n:4d} {cnt[(1, 1)]:6d} {cnt[(1, 0)]:10d} {cnt[(0, 1)]:10d} "
              f"{cnt[(0, 0)]:8d} | {cnt[(1, 1)] + cnt[(1, 0)]:2d}/{n:<4d}"
              f"{cnt[(1, 1)] + cnt[(0, 1)]:2d}/{n}")
    both = [(h, x) for h, x in pairs if h["y"] and x["y"]]
    same_dir = sum(1 for h, x in both if h["prev_i"] == x["prev_i"])
    print(f"Switches labelled by both methods: {len(both)}, same direction (a->i or i->a) "
          f"in {same_dir} (by date: "
          + ", ".join(f"{d} {k}" for d, k in sorted(Counter(h["date"] for h, _ in both).items()))
          + "; by tag: "
          + ", ".join(f"{t} {k}" for t, k in sorted(Counter(h["tag"] for h, _ in both).items()))
          + ")")
    keys = {(h["prev_line"], h["line"]) for h, _ in pairs}
    for name, cs in (("hand", hand), ("automated", auto)):
        for k in (1, 0):
            lost = [c for c in cs if c[CUE] == k and c["y"]
                    and (c["prev_line"], c["line"]) not in keys]
            tot = sum(1 for c in cs if c[CUE] == k and c["y"])
            print(f"  {name} switches with heard = {k} outside common support: "
                  f"{len(lost)} of {tot} ("
                  + ", ".join(f"{t} {n}" for t, n in sorted(Counter(c["tag"] for c in lost).items()))
                  + ")")
    big = Counter(h["date"] for h, _ in both).most_common(1)
    if big:
        d = big[0][0]
        for name, j in (("hand", 0), ("automated", 1)):
            cells = []
            for k in (1, 0):
                sub = [p[j]["y"] for p in pairs if p[0][CUE] == k and p[0]["date"] != d]
                cells.append(f"{sum(sub)}/{len(sub)}")
            print(f"  without {d}, {name} label on common support: heard = 1 {cells[0]}, "
                  f"heard = 0 {cells[1]}")


# ---------------------------------------------------------------- post hoc (review by @siriusfreak)
# Everything below this line up to summary() was added after the #445 review.
# None of it is in the frozen plan, none of it is a gate, and none of it can
# change the verdict. Descriptive diagnostics on the same 498 cases.

def all_columns_flags(root, hashes, rows):
    """Records check: the plan says 'every stored gap'. The scorer compares
    the first min(n - 1, 40) gaps. Recount with all 40 ICI columns (blank
    columns must be blank on both sides)."""
    raw = {}
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            raw[line] = [r[f"ICI{j}"].strip() for j in range(1, 41)]
    stray = [r for r in rows if any(g and Fraction(g) != 0 for g in raw[r["line"]][min(r["n"] - 1, 40):])]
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
                if b["tag"] == a["tag"] or b["n"] != a["n"]:
                    continue
                if all((not x and not y) or (x and y and abs(Fraction(x) - Fraction(y)) <= TOL)
                       for x, y in zip(raw[a["line"]], raw[b["line"]])):
                    flagged.add(a["line"])
                    flagged.add(b["line"])
    return flagged, stray


def per_date_switches(cases):
    """Per-date switch counts beside the pooled figures."""
    out = []
    tot = sum(c["y"] for c in cases)
    for d in sorted({c["date"] for c in cases}):
        sub = [c for c in cases if c["date"] == d]
        cells = [(sum(c["y"] for c in sub if c[CUE] == k), sum(1 for c in sub if c[CUE] == k))
                 for k in (1, 0)]
        out.append((d, len(sub), cells, sum(c["y"] for c in sub), tot))
    return out


def table2(cases, key=CUE):
    """(switches with key = 1, cases with key = 1, switches with key = 0, cases with key = 0)."""
    a = sum(c["y"] for c in cases if c[key])
    n1 = sum(1 for c in cases if c[key])
    b = sum(c["y"] for c in cases if not c[key])
    return a, n1, b, len(cases) - n1


def odds_ratio(a, n1, b, n0):
    return (a * (n0 - b)) / (b * (n1 - a)) if b * (n1 - a) else float("inf")


def lchoose(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def noncentral(psi, n1, n0, m):
    """Conditional distribution of the heard = 1 switch count given the margins."""
    ks = range(max(0, m - n0), min(m, n1) + 1)
    lw = [lchoose(n1, k) + lchoose(n0, m - k) + k * math.log(psi) for k in ks]
    top = max(lw)
    w = [math.exp(v - top) for v in lw]
    tot = sum(w)
    return dict(zip(ks, (v / tot for v in w)))


def fisher_p(a, n1, b, n0):
    """Two-sided Fisher exact p (sum of tables no more probable than the observed)."""
    pr = noncentral(1.0, n1, n0, a + b)
    return min(1.0, sum(v for v in pr.values() if v <= pr[a] * (1 + 1e-7)))


def exact_or_ci(a, n1, b, n0, alpha=0.05):
    """Conditional (Cornfield) exact interval for the odds ratio."""
    m = a + b

    def root(tail, inc):
        lo, hi = 1e-4, 1e4
        for _ in range(200):
            mid = math.sqrt(lo * hi)
            if (tail(mid) < alpha / 2) == inc:
                lo = mid
            else:
                hi = mid
        return math.sqrt(lo * hi)
    upper = lambda psi: sum(v for k, v in noncentral(psi, n1, n0, m).items() if k >= a)
    lower = lambda psi: sum(v for k, v in noncentral(psi, n1, n0, m).items() if k <= a)
    return root(upper, True), root(lower, False)


def clustered_or_ci(cases, group="date"):
    """Unpenalised y ~ 1 + heard (closed form), sandwich variance clustered by
    group with the G/(G-1) small-sample factor; Wald 95% interval for the OR."""
    a, n1, b, n0 = table2(cases)
    p = {1: a / n1, 0: b / n0}
    H = [[0.0, 0.0], [0.0, 0.0]]
    u = defaultdict(lambda: [0.0, 0.0])
    for c in cases:
        h = c[CUE]
        q = p[h]
        for i, xi in enumerate((1, h)):
            u[c[group]][i] += (c["y"] - q) * xi
            for j, xj in enumerate((1, h)):
                H[i][j] += q * (1 - q) * xi * xj
    det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
    hi = (-H[1][0] / det, H[0][0] / det)          # second row of H^-1
    g = len(u)
    var = sum((hi[0] * v[0] + hi[1] * v[1]) ** 2 for v in u.values()) * g / (g - 1)
    lor = math.log(odds_ratio(a, n1, b, n0))
    return math.exp(lor - 1.96 * math.sqrt(var)), math.exp(lor + 1.96 * math.sqrt(var)), g


def mantel_haenszel(cases, key, cue=CUE):
    num = den = 0.0
    for k in {c[key] for c in cases}:
        sub = [c for c in cases if c[key] == k]
        a, n1, b, n0 = table2(sub, cue)
        num += a * (n0 - b) / len(sub)
        den += b * (n1 - a) / len(sub)
    return num / den


LADDER = (("cue only", (CUE,)),
          ("own vowel history and previous type, no pause, no prev_ovl",
           ("prev_i", "own_i", "prev_sw", "prev_113", CUE)),
          ("cue + ln pause", ("log_gap", CUE)),
          ("cue + prev_ovl", ("prev_ovl", CUE)),
          ("cue + ln pause + prev_ovl", ("log_gap", "prev_ovl", CUE)),
          ("full planned M1", MODELS["M1"]))


def coefficient_ladder(cases):
    """Same ridge objective, all-date fit and leave-one-date-out fold signs,
    for nested covariate sets (post hoc)."""
    ys = [c["y"] for c in cases]
    out = []
    dates = sorted({c["date"] for c in cases})
    for name, cols in LADDER:
        w, _ = fit_predict(cases, ys, [], cols)
        neg = 0
        loss = {0: 0.0, 1: 0.0}
        for d in dates:
            tr = [c for c in cases if c["date"] != d]
            te = [c for c in cases if c["date"] == d]
            ty = [c["y"] for c in tr]
            for k, cs in ((0, cols[:-1]), (1, cols)):
                wf, ps = fit_predict(tr, ty, te, cs)
                loss[k] += sum(logloss(q, c["y"]) for q, c in zip(ps, te))
            neg += wf[-1] < 0
        out.append((name, w[-1], neg, len(dates), (loss[0] - loss[1]) / len(cases)))
    return out


_REJECT = {}


def fisher_power(n1, n0, base, ors, alpha=0.05):
    """Power of a two-sided Fisher exact test at level alpha with n1 cue and
    n0 no-cue cases, no-cue switch rate `base` and the given odds ratios."""
    def pmf(n, q):
        return [math.exp(lchoose(n, k) + k * math.log(q) + (n - k) * math.log(1 - q))
                for k in range(n + 1)]
    p0 = pmf(n0, base)
    j_max = max(j for j, v in enumerate(p0) if v > 1e-12)
    reject = _REJECT.setdefault((n1, n0, alpha), {})
    out = {}
    for orr in ors:
        od = orr * base / (1 - base)
        p1 = pmf(n1, od / (1 + od))
        pw = 0.0
        for i, u in enumerate(p1):
            if u < 1e-12:
                continue
            for j in range(j_max + 1):
                if (i, j) not in reject:
                    reject[(i, j)] = fisher_p(i, n1, j, n0) <= alpha
                if reject[(i, j)]:
                    pw += u * p0[j]
        out[orr] = pw
    return out


def min_detectable_or(n1, n0, base, target=0.8):
    lo, hi = 1.0, 10.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if fisher_power(n1, n0, base, [mid])[mid] >= target:
            hi = mid
        else:
            lo = mid
    return hi


def wilson(k, n, z=1.96):
    c = (k + z * z / 2) / (n + z * z)
    h = z * math.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return c - h, c + h


def label_reliability(rows, cases):
    """Exploratory: hand vs automated labels on the same wearer codas and on
    the codas behind each hand-label switch."""
    both = [r for r in rows if r["focal"] == 1 and r["vowel"]["hand"] and r["vowel"]["auto"]]
    agree = sum(r["vowel"]["hand"] == r["vowel"]["auto"] for r in both)
    dis = Counter((r["vowel"]["hand"], r["vowel"]["auto"]) for r in both
                  if r["vowel"]["hand"] != r["vowel"]["auto"])
    line = {r["line"]: r for r in rows}
    status = {}
    for c in cases:
        p, t = line[c["prev_line"]]["vowel"], line[c["line"]]["vowel"]
        if p["auto"] is None or t["auto"] is None:
            status[c["line"]] = "unchecked"
        elif p["auto"] == p["hand"] and t["auto"] == t["hand"]:
            status[c["line"]] = "same labels"
        else:
            status[c["line"]] = "labels differ"
    sw = Counter(("corroborated" if status[c["line"]] == "same labels" else
                  "cannot check" if status[c["line"]] == "unchecked" else "contradicted", c[CUE])
                 for c in cases if c["y"])
    agreed = [c for c in cases if status[c["line"]] == "same labels"]
    return len(both), agree, dis, sw, agreed


def pause_check(cases):
    """Does the cue travel with longer pauses in the eligible sample?"""
    def quart(v):
        v = sorted(v)
        q = [v[int(len(v) * f)] if len(v) * f != int(len(v) * f) else
             (v[int(len(v) * f) - 1] + v[int(len(v) * f)]) / 2 for f in (0.25, 0.5, 0.75)]
        return q
    pauses = {k: [math.exp(c["log_gap"]) for c in cases if c[CUE] == k] for k in (1, 0)}
    x = [c["log_gap"] for c in cases]
    h = [c[CUE] for c in cases]
    mx, mh = mean(x), mean(h)
    r = (sum((a - mx) * (b - mh) for a, b in zip(x, h))
         / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - mh) ** 2 for b in h)))
    lg = sorted(x)
    cut = (lg[len(lg) // 3], lg[2 * len(lg) // 3])
    tert = [dict(c, tertile=0 if c["log_gap"] < cut[0] else 1 if c["log_gap"] < cut[1] else 2)
            for c in cases]
    strata = [table2([c for c in tert if c["tertile"] == k]) for k in range(3)]
    return ({k: quart(v) for k, v in pauses.items()}, r, mantel_haenszel(tert, "tertile"), strata,
            mantel_haenszel(cases, "prev_ovl"))


def matching_check(rows, cases, nodup, tags_nodup):
    """Can the matching question (#168) be asked here? A non-wearer coda gets
    a known vowel only if it is a cross-view duplicate of a hand-labelled
    wearer coda on another tag of the same date. Uses the latest-finishing
    such coda in the gap; ambiguous if its twins carry both vowels."""
    by_date = defaultdict(list)
    for r in rows:
        if r["tdate"]:
            by_date[r["tdate"]].append(r)
    twin = defaultdict(set)
    for group in by_date.values():
        for a in group:
            if a["focal"] != 1 or a["vowel"]["hand"] is None:
                continue
            for b in group:
                if (b["tag"] != a["tag"] and b["focal"] == 0 and b["n"] == a["n"]
                        and len(b["gaps"]) == len(a["gaps"])
                        and all(abs(x - y) <= TOL for x, y in zip(a["gaps"], b["gaps"]))):
                    twin[b["line"]].add(a["vowel"]["hand"])
    line = {r["line"]: r for r in rows}

    def known(c, tag):
        e = line[c["prev_line"]]["end"]
        gap = [r for r in tag.started(c["start"] - HIST, c["start"])
               if r["focal"] == 0 and r["end"] is not None and e < r["end"] <= c["start"]
               and twin.get(r["line"])]
        return max(gap, key=lambda r: (r["end"], r["line"])) if gap else None

    with_flags = sum(1 for c in cases if c[CUE] and known(c, tags_nodup[c["tag"]]))
    out = Counter()
    for c in nodup:
        if not c[CUE]:
            continue
        r = known(c, tags_nodup[c["tag"]])
        if r is None:
            continue
        vo = twin[r["line"]]
        vp = line[c["prev_line"]]["vowel"]["hand"]
        moved = "switched" if c["y"] else "stayed"
        if len(vo) > 1:
            out[("ambiguous", moved)] += 1
        else:
            out[("other vowel differs" if vo != {vp} else "other vowel matches", moved)] += 1
    return with_flags, sum(c[CUE] for c in nodup), out


def summary(cases, tags, label):
    ys = [c["y"] for c in cases]
    g = gates(cases, ys, 0, random.Random(SEED))
    print(f"{label}: n {len(cases)}, heard=1 {sum(c[CUE] for c in cases)}, switches "
          f"{sum(ys)}; switch share heard=1 "
          f"{sum(c['y'] for c in cases if c[CUE])}/{sum(c[CUE] for c in cases)}, heard=0 "
          f"{sum(c['y'] for c in cases if not c[CUE])}/{sum(1 - c[CUE] for c in cases)}; "
          f"gain {g['gain']:+.3e}; all-date heard coefficient {g['b_all']:+.6f}; "
          f"> 0 in {sum(b > 0 for b in g['fold_b'].values())} of {len(g['fold_b'])} folds")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--cases")
    ap.add_argument("--shuffles", type=int, default=SHUFFLES)
    args = ap.parse_args()
    if args.test:
        self_test()
    if not args.root:
        return
    rows, tagdate = load(Path(args.root), manifest())
    flagged = flag_duplicates(rows)
    table, cases, tags = select(rows, flagged)
    _, nodup, _ = select(rows, set())
    kept = {c["line"] for c in cases}
    removed = [c for c in nodup if c["line"] not in kept]
    print(f"Rows {len(rows)}; duplicate-flagged rows {len(flagged)}")
    print(f"Rows without Focal labels (no candidates): "
          f"{sum(1 for r in rows if r['focal'] is None)} "
          f"({', '.join(sorted({r['tag'] for r in rows if r['focal'] is None}))})")
    print("\nCandidates (wearer rows) by tag and first failing reason")
    print("tag     date       | " + " | ".join(REASONS) + " | total")
    total = Counter()
    for t in sorted(tagdate):
        c = table.get(t, Counter())
        total += c
        print(f"{t:7} {tagdate[t]} " + " ".join(f"{c[r]:4d}" for r in REASONS)
              + f"  {sum(c.values()):5d}")
    ncand = sum(1 for r in rows if r["focal"] == 1)
    print("all                " + " ".join(f"{total[r]:4d}" for r in REASONS) +
          f"  {sum(total.values()):5d}  (wearer rows {ncand}; reconciled "
          f"{sum(total.values()) == ncand})")
    print(f"\nDuplicate rule removed {len(removed)} cases that would otherwise be retained "
          f"({sum(c[CUE] for c in removed)} with heard = 1)")

    ys = [c["y"] for c in cases]
    print(f"\nRetained cases {len(cases)}; switches {sum(ys)}; heard = 1 in "
          f"{sum(c[CUE] for c in cases)}")
    print("(heard = 0 means no annotated other-voice coda finished in the gap, not silence)")
    print("\nSwitch share by heard, by date and tag (switches / cases)")
    print("  date       tag      heard=0   heard=1")
    for d in sorted({c["date"] for c in cases}):
        for t in sorted({c["tag"] for c in cases if c["date"] == d}):
            sub = [c for c in cases if c["tag"] == t]
            cells = []
            for k in (0, 1):
                s = [c["y"] for c in sub if c[CUE] == k]
                cells.append(f"{sum(s):3d}/{len(s):<4d}")
            print(f"  {d} {t}  " + "  ".join(cells))
    cells = []
    for k in (0, 1):
        s = [c["y"] for c in cases if c[CUE] == k]
        cells.append(f"{sum(s)}/{len(s)} ({100 * mean(s):.1f}%)" if s else "--")
    print("  all                " + "  ".join(cells))

    rng = random.Random(SEED)
    g = gates(cases, ys, args.shuffles, rng)
    print(f"\nDominant tag {g['dom']} ({g['dom_date']}): {g['dom_cue']} of {g['ncue']} "
          f"cases with heard = 1")
    names = ("intercept",) + MODELS["M1"]
    print("All-date M1 coefficients (standardised): "
          + ", ".join(f"{n} {w:+.6f}" for n, w in zip(names, g["w1"])))
    print(f"heard coefficient > 0 in {sum(b > 0 for b in g['fold_b'].values())} of "
          f"{len(g['fold_b'])} folds; fold range {min(g['fold_b'].values()):+.6f} to "
          f"{max(g['fold_b'].values()):+.6f}")
    print(f"Held-out log loss (nats/case): M0 {g['ll']['M0']:.10f}, M1 {g['ll']['M1']:.10f}; "
          f"gain {g['gain']:+.3e}")
    print("Per-date gain (M0 - M1): cases, heard = 1, gain")
    for d, (n, q, v) in g["per"].items():
        print(f"  {d} {n:4d} {q:4d} {v:+.3e}{'  (eligible)' if d in g['elig'] else ''}")
    print(f"Eligible dates improved: {g['wins']} of {len(g['elig'])}")
    ptxt = "unknown (no shuffles)" if g["p"] is None else f"{g['p']:.4f}"
    print(f"Score statistic S = {g['S']:+.6f}; rotation p (one-sided, {args.shuffles}) = {ptxt}")
    print(f"Without {g['dom_date']} (dropped from training and test): gain {g['gain4']:+.3e}, "
          f"heard coefficient {g['b4']:+.6f}")
    for k in ("G1", "G2", "G3", "G4"):
        print(f"{k}: {'pass' if g[k] else 'fail'}")
    pw, _ = power(cases, ys, +1, random.Random(SEED + 1))
    _, rs = power(cases, ys, -1, random.Random(SEED + 2))
    print(f"\nPower (odds x2 planted when heard = 1): supported in {pw:.0%} of {POWER_REPS}")
    print(f"Reverse (odds /2 planted): supported in {rs} of {POWER_REPS}")
    verdict = verdict_of(g, pw)

    print("\nPlanned sensitivity analyses (not gates)")
    clean = [c for c in cases if not overlapped(c, tags[c["tag"]])]
    summary(clean, tags, "1. clean targets (no non-wearer overlap; uses marks after t0)")
    _, acases, _ = select(rows, flagged, "auto")
    summary(acases, tags, "2. automated label (autovbycoda)")
    report_common(cases, acases)
    print("\nPost hoc review diagnostics (after the #445 review by @siriusfreak; not gates)")
    fl40, stray = all_columns_flags(Path(args.root), manifest(), rows)
    _, c40, _ = select(rows, fl40)
    print(f"Records: flagged rows comparing all 40 stored ICI columns {len(fl40)} "
          f"(first n - 1 gaps: {len(flagged)}; differing lines "
          f"{', '.join(str(x) for x in sorted(fl40 ^ flagged))}); rows with non-zero gaps "
          f"beyond their click count {len(stray)}; retained cases under the all-column rule "
          f"{len(c40)}, same case list {[c['line'] for c in c40] == [c['line'] for c in cases]}")
    print("Per-date switches (heard = 1 | heard = 0 | all switches, share of the pooled switches)")
    for d, n, cells, sw, tot in per_date_switches(cases):
        print(f"  {d} n {n:4d}  {cells[0][0]:2d}/{cells[0][1]:<4d}| {cells[1][0]:2d}/{cells[1][1]:<4d}| "
              f"{sw:2d} of {tot}")
    top = max(per_date_switches(cases), key=lambda r: r[3])[0]
    rest = [c for c in cases if c["date"] != top]
    print(f"  without {top} (most switches): heard = 1 "
          f"{sum(c['y'] for c in rest if c[CUE])}/{sum(c[CUE] for c in rest)}, heard = 0 "
          f"{sum(c['y'] for c in rest if not c[CUE])}/{sum(1 - c[CUE] for c in rest)}")
    t = table2(cases)
    lo, hi = exact_or_ci(*t)
    clo, chi, g = clustered_or_ci(cases)
    print(f"Raw cue odds ratio {odds_ratio(*t):.3f}; exact conditional 95% CI {lo:.2f} to {hi:.2f}; "
          f"date-clustered Wald 95% CI ({g} dates) {clo:.2f} to {chi:.2f}; Fisher two-sided "
          f"p {fisher_p(*t):.3f}")
    print(f"Mantel-Haenszel cue odds ratio: by tag {mantel_haenszel(cases, 'tag'):.3f}, "
          f"by date {mantel_haenszel(cases, 'date'):.3f}")
    print("Cue coefficient by covariate set (standardised ridge, all dates; folds negative)")
    for name, b, neg, k, gn in coefficient_ladder(cases):
        print(f"  {name}: {b:+.3f} (negative in {neg} of {k} folds; held-out gain from adding "
              f"the cue {gn:+.2e})")
    ov = table2(cases, "prev_ovl")
    both = sum(1 for c in cases if c["prev_ovl"] and c[CUE])
    n = len(cases)
    n1, m1 = ov[1], sum(c[CUE] for c in cases)
    phi = (both * n - n1 * m1) / math.sqrt(n1 * (n - n1) * m1 * (n - m1))
    print(f"prev_ovl: {n1} cases, {both} of them with the cue (phi {phi:.2f}); switches "
          f"{ov[0]}/{ov[1]} with prev_ovl vs {ov[2]}/{ov[3]} without (OR {odds_ratio(*ov):.2f})")
    fp = fisher_power(t[1], t[3], t[2] / t[3], (1.5, 2.0, 2.5, 3.0))
    print(f"Detectable effect: two-sided Fisher power at alpha 0.05 with {t[1]} vs {t[3]} cases "
          f"and base rate {t[2]}/{t[3]}: "
          + ", ".join(f"OR {k:g} {v:.2f}" for k, v in fp.items())
          + f"; smallest OR with 80% power {min_detectable_or(t[1], t[3], t[2] / t[3]):.2f}")
    q, r, mh_t, strata, mh_o = pause_check(cases)
    print(f"Pause (s) quartiles: heard = 1 " + "/".join(f"{v:.2f}" for v in q[1])
          + ", heard = 0 " + "/".join(f"{v:.2f}" for v in q[0])
          + f"; correlation of heard with ln pause {r:.3f}; pause-tertile Mantel-Haenszel cue OR "
          f"{mh_t:.3f} (tertiles " + ", ".join(f"{a}/{n1} vs {b}/{n0}" for a, n1, b, n0 in strata)
          + f"); stratified by prev_ovl {mh_o:.3f}")
    _, nodup, tags_nodup = select(rows, set())
    wf, ncue_nodup, mt = matching_check(rows, cases, nodup, tags_nodup)
    print(f"Matching (#168): retained cue cases whose other-voice coda has a known vowel {wf} of "
          f"{sum(c[CUE] for c in cases)}; with duplicate flags off {sum(mt.values())} of "
          f"{ncue_nodup}: " + ", ".join(f"{a}: {b} {k}" for (a, b), k in sorted(mt.items())))
    nb, ag, dis, sw, agreed = label_reliability(rows, cases)
    print(f"Label reliability (exploratory): wearer codas with both labels {nb}, agree {ag}; "
          f"disagreements (hand, automated) "
          + ", ".join(f"{h}/{a} {k}" for (h, a), k in sorted(dis.items())))
    print("  hand-label switches by automated check (heard = 1 / heard = 0): "
          + ", ".join(f"{k} {sw[(k, 1)]}/{sw[(k, 0)]}" for k in ("corroborated", "contradicted",
                                                               "cannot check")))
    ta = table2(agreed)
    print(f"  cases whose two codas carry the same hand and automated labels: {len(agreed)}; "
          f"switches {ta[0]}/{ta[1]} vs {ta[2]}/{ta[3]}, OR {odds_ratio(*ta):.2f}, exact 95% CI "
          f"{exact_or_ci(*ta)[0]:.2f} to {exact_or_ci(*ta)[1]:.2f}, Fisher p {fisher_p(*ta):.2f}")
    pw2, n2 = power(cases, ys, +1, random.Random(SEED + 3), POSTHOC_REPS)
    _, r2 = power(cases, ys, -1, random.Random(SEED + 4), POSTHOC_REPS)
    print(f"Planned power check with {POSTHOC_REPS} replicates (post hoc; planned run above has "
          f"{POWER_REPS}): odds x2 supported in {n2} of {POSTHOC_REPS} ({pw2:.1%}, Wilson 95% "
          f"{wilson(n2, POSTHOC_REPS)[0]:.1%} to {wilson(n2, POSTHOC_REPS)[1]:.1%}); reverse "
          f"supported in {r2} of {POSTHOC_REPS}")
    print(f"\nVerdict: {verdict}")
    if args.cases:
        with open(args.cases, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["tag", "line", "date"] + list(COLS) + ["y"])
            for c in sorted(cases, key=lambda c: (c["tag"], c["line"])):
                w.writerow([c["tag"], c["line"], c["date"]]
                           + [c[k] if isinstance(c[k], int) else f"{c[k]:.12f}" for k in COLS]
                           + [c["y"]])


if __name__ == "__main__":
    sys.exit(main())
