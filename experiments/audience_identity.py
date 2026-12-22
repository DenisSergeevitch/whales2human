"""Does a larger calling audience predict that the tag wearer's next coda is 1+1+3?

Implements experiments/audience-identity-plan.md. Standard library only:

    python3 -I experiments/audience_identity.py "$D" [--test] [--cases FILE]
    python3 -I experiments/audience_identity.py --test

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv,
checked against experiments/audience-identity.sha256.
"""
import argparse
import bisect
import csv
import hashlib
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
SEED = 20261221
TOL = Fraction(2, 1000)        # duplicate rule: every gap within 2 ms
WIN = Fraction(60)             # feature window [t0 - 60, t0]
HIST = Fraction(120)           # rows started in [t0 - 120, t0) form the history
REACH = Fraction(10)           # post hoc sensitivity: an unknown end lies <= 10 s after the first click
CAP = 3
LAM = 1.0
SHUFFLES, POWER_REPS, POWER_SHUF = 10000, 20, 500
# post hoc (review 5): 200 planted-effect replicates. The seeded stream is
# sequential, so the first 20 of them are exactly the plan's 20 replicates.
POWER_REPS_POSTHOC = 200
EFFECT = math.log(1.5)
RECOVER_TOL = Fraction(1, 10 ** 9)   # post hoc zero-gap recovery: sum must equal Duration
IDENTITY = "1+1+3"
REASONS = ("not EC1 tag", "duplicate in target", "wearer already calling",
           "no recent own coda", "feature unknown", "duplicate in history", "retained")
BASE = ("own_prev", "own_frac", "oth_log", "oth_frac")
MODELS = {"M0": BASE, "M1": BASE + ("voices",)}


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("audience-identity.sha256").read_text().splitlines():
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


def recover_gaps(n, gap_strings, duration):
    """Post hoc sensitivity (not in the plan): a row whose first n - 1
    stored gaps contain a non-positive value is recovered as the first
    n - 1 positive stored gaps, if there are that many and their sum
    equals `Duration` within 1e-9 s. Returns the gap strings or None."""
    if n > 40 or all(Fraction(g) > 0 for g in gap_strings[:n - 1]):
        return None
    pos = [g for g in gap_strings if Fraction(g) > 0][:n - 1]
    if len(pos) != n - 1 or abs(sum(map(Fraction, pos)) - Fraction(duration)) > RECOVER_TOL:
        return None
    return pos


def make_row(line, tag, n, gap_strings, start, focal, whale="1", ctype="", date=None,
             duration=None):
    """One coda. `clicks` are the known click times: the onset and the
    stored gaps up to the first non-positive one. `end` is the last click
    only if every click is known (n <= 40 and all gaps > 0). With
    `duration` given (post hoc sensitivity), recover_gaps() runs first."""
    rec = recover_gaps(n, gap_strings, duration) if duration is not None else None
    if rec is not None:
        gap_strings = rec
    gaps = [Fraction(g) for g in gap_strings[:min(n - 1, 40)]]
    start = Fraction(start)
    clicks = [start]
    for g in gaps:
        if g <= 0:
            break
        clicks.append(clicks[-1] + g)
    known = n <= 40 and len(clicks) == n
    return dict(line=line, tag=tag, n=n, gaps=gaps, start=start, clicks=clicks,
                end=clicks[-1] if known else None, focal=focal, whale=whale,
                ctype=ctype, date=date, tdate=date, clan=None, recovered=rec is not None)


def load(root, hashes, recover=False):
    dates, clans = {}, {}
    with checked(root, S01, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
            clans[r["codaNUM2018"]] = r["Clan"].strip()
    rows = []
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            row = make_row(line, r["Tag"], int(r["nClicks"]),
                           [r[f"ICI{j}"] for j in range(1, 41)], r["TsTo"], focal,
                           r["Whale"].strip(), r["guy_coda_type"].strip(),
                           dates.get(r["codaNUM2018"]),
                           r["Duration"] if recover else None)
            row["sclan"] = clans.get(r["codaNUM2018"])
            row["stored"] = [Fraction(r[f"ICI{j}"]) for j in range(1, 41)]   # all 40 stored gaps
            row["rec"] = r["REC"].split("_")[0]          # recording section (post hoc diagnostics)
            row["bout"] = r["Bout"].strip()
            ipi = [Fraction(r[f"IPI{j}"]) for j in range(1, 41) if r[f"IPI{j}"].strip()]
            ipi = [v for v in ipi if v > 0]                  # S19A IPIs, ms (post hoc)
            row["ipi"] = statistics.median(ipi) if ipi else None
            row["duration"] = Fraction(r["Duration"])
            rows.append(row)
    tagdate, tagclan = {}, {}
    for t in sorted({r["tag"] for r in rows}):
        c = Counter(r["date"] for r in rows if r["tag"] == t and r["date"])
        k = Counter(r["sclan"] for r in rows if r["tag"] == t and r["sclan"])
        tagdate[t] = c.most_common(1)[0][0] if c else None
        tagclan[t] = k.most_common(1)[0][0] if k else None
    for r in rows:
        r["tdate"], r["clan"] = tagdate[r["tag"]], tagclan[r["tag"]]
    longest = max(r["clicks"][-1] - r["start"] for r in rows)
    assert longest < WIN, longest
    # the REACH sensitivity needs every stored Duration (3.453 s at most) below REACH
    assert max(r["duration"] for r in rows) < REACH
    return rows, tagdate, tagclan


def flag_duplicates(rows, literal=False):
    """A wearer row matched (same click count, every stored gap within
    2 ms) on another tag of the same date flags both rows. "Every stored
    gap" means the first n - 1 gaps (the ones that belong to the coda).
    `literal` = True (post hoc wording check, review 5) compares all 40
    stored ICI columns instead."""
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
                ga, gb = (a["stored"], b["stored"]) if literal else (a["gaps"], b["gaps"])
                if all(abs(x - y) <= TOL for x, y in zip(ga, gb)):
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


def evaluate(x, tag, flagged, lookback=None, reach=None):
    """(reason, None) or ("retained", case dict) for one wearer row.

    Step 3 follows the plan text: any wearer row that started before t0
    (no time limit) whose last click is after t0 or unknown. `lookback`
    = 120 reproduces the first run, which only checked rows started in
    [t0 - 120, t0); it is kept as a labelled sensitivity analysis.
    `reach` (post hoc sensitivity, not in the plan) bounds an unknown end
    at first click + reach: such a wearer row then blocks only if
    t0 - start <= reach. Steps 4-6 are unchanged."""
    if x["clan"] != "EC1":
        return "not EC1 tag", None
    if x["line"] in flagged:
        return "duplicate in target", None
    t0 = x["start"]
    earlier = [r for r in tag.started(t0 - HIST, t0) if r is not x]
    before = tag.started(t0 - lookback, t0) if lookback else tag[:bisect.bisect_left(tag.starts, t0)]
    for w in before:
        if w is x or w["focal"] != 1:
            continue
        if w["end"] is None:
            if reach is None or t0 - w["start"] <= reach:
                return "wearer already calling", None
        elif w["end"] > t0:
            return "wearer already calling", None
    own = [w for w in earlier if w["focal"] == 1 and w["end"] is not None
           and t0 - WIN <= w["end"] <= t0]
    if not own:
        return "no recent own coda", None
    if any(r["end"] is None and r["clicks"][-1] < t0 for r in earlier):
        return "feature unknown", None
    if any(r["line"] in flagged for r in earlier):
        return "duplicate in history", None
    oth = [r for r in earlier if r["focal"] == 0 and r["end"] is not None
           and t0 - WIN <= r["end"] <= t0]
    last = max(own, key=lambda w: (w["end"], w["start"], w["line"]))
    case = dict(tag=x["tag"], line=x["line"], date=x["tdate"], start=t0,
                own_prev=int(last["ctype"] == IDENTITY),
                own_frac=sum(w["ctype"] == IDENTITY for w in own) / len(own),
                oth_log=math.log(1 + len(oth)),
                oth_frac=(sum(r["ctype"] == IDENTITY for r in oth) / len(oth)) if oth else 0.0,
                voices=min(len({r["whale"] for r in oth}), CAP),
                y=int(x["ctype"] == IDENTITY))
    return "retained", case


def select(rows, flagged, lookback=None, reach=None):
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
            reason, case = evaluate(x, tags[t], flagged, lookback, reach)
            table[t][reason] += 1
            if case:
                cases.append(case)
    return table, cases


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


def fit(X, ys, lam=LAM):
    """Minimise sum log loss + lam/2 * sum beta_j^2 (intercept free).
    lam = 0 (unpenalised) is used only by the post hoc diagnostics."""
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
                g[i] += lam * w[i]
                H[i][i] += lam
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


def lodo(cases, ys, models=MODELS):
    dates = sorted({c["date"] for c in cases})
    err = {m: [0.0] * len(cases) for m in models}
    fold_b = {}
    for d in dates:
        tr = [i for i, c in enumerate(cases) if c["date"] != d]
        te = [i for i, c in enumerate(cases) if c["date"] == d]
        for m, cols in models.items():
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
    """Score statistic for adding voices to the all-date M0 and its
    within-tag rotation null."""
    _, p0 = fit_predict(cases, ys, cases, MODELS["M0"])
    (m, sd), = scaler(cases, ("voices",))
    v = [(c["voices"] - m) / sd if sd > 0 else 0.0 for c in cases]
    res = [y - p for y, p in zip(ys, p0)]
    obs = sum(a * b for a, b in zip(res, v))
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
            vals = [v[i] for i in idx]
            vals = vals[k:] + vals[:k]
            s += sum(res[i] * a for i, a in zip(idx, vals))
        if s >= obs - 1e-12:
            hits += 1
    return obs, (1 + hits) / (1 + shuffles)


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
        many = sum(cases[i]["voices"] >= 2 for i in idx)
        per[d] = (len(idx), many, mean([err["M0"][i] for i in idx]) - mean([err["M1"][i] for i in idx]))
    elig = [d for d in dates if per[d][1] >= 10]
    wins = sum(per[d][2] > 0 for d in elig)
    g2 = gain > 0 and len(elig) > 0 and wins * 2 >= len(elig)
    S, p = rotation_p(cases, ys, shuffles, rng)
    g3 = p is not None and p <= 0.05
    many_by_tag = Counter(c["tag"] for c in cases if c["voices"] >= 2)
    dom = max(sorted(many_by_tag), key=lambda t: many_by_tag[t]) if many_by_tag else None
    dom_date = next(c["date"] for c in cases if c["tag"] == dom) if dom else None
    keep = [i for i, c in enumerate(cases) if c["date"] != dom_date]
    rc, ry = [cases[i] for i in keep], [ys[i] for i in keep]
    if len({c["date"] for c in rc}) >= 2:
        _, e4, _ = lodo(rc, ry)
        gain4 = mean(e4["M0"]) - mean(e4["M1"])
        b4 = fit_predict(rc, ry, [], MODELS["M1"])[0][-1]
    else:
        gain4, b4 = float("nan"), float("nan")
    g4 = gain4 > 0 and b4 > 0
    res = dict(G1=g1, G2=g2, G3=g3, G4=g4, b_all=b_all, fold_b=fold_b, ll=ll, gain=gain,
               per=per, elig=elig, wins=wins, S=S, p=p, dom=dom, dom_date=dom_date,
               dom_many=many_by_tag.get(dom, 0), many=sum(many_by_tag.values()),
               gain4=gain4, b4=b4, w1=w1)
    res["supported"] = all(res[g] for g in ("G1", "G2", "G3", "G4"))
    return res


def power(cases, ys, sign, rng, reps=POWER_REPS):
    """Planted-effect replicates. Returns per-replicate dicts with the
    pass/fail of each gate and of "supported" (all four)."""
    _, p0 = fit_predict(cases, ys, cases, MODELS["M0"])
    mv = mean([c["voices"] for c in cases])
    out = []
    for _ in range(reps):
        syn = []
        for c, p in zip(cases, p0):
            z = math.log(p / (1 - p)) + sign * EFFECT * (c["voices"] - mv)
            syn.append(int(rng.random() < sigmoid(z)))
        g = gates(cases, syn, POWER_SHUF, rng)
        out.append({k: g[k] for k in ("G1", "G2", "G3", "G4", "supported")})
    return out


# ---------------------------------------------------------------- post hoc diagnostic

def overlaps(a, b):
    """Half-open [first click, last click) intervals intersect."""
    return a["start"] < b["end"] and b["start"] < a["end"]


def max_simultaneous(codas):
    """Most distinct labels whose [first, last) intervals share an instant."""
    best = 0
    for p in codas:
        t = p["start"]
        best = max(best, len({q["whale"] for q in codas if q["start"] <= t < q["end"]}))
    return best


def diagnostic(rows, cases):
    """Post hoc (third-party review of #446, @vezmenov; not in the plan).
    1. Group cases by tag and the exact base predictors (own_prev, own
       1+1+3 share as a fraction, other-coda count, other 1+1+3 count) and
       count strata where `voices` varies, and where y varies as well.
    2. Among voices = 2 and voices = 3 histories, how many have two codas
       of different labels overlapping on [first, last), and whether any
       instant has three labels calling at once."""
    tags = defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    tags = {t: Tag(v) for t, v in tags.items()}
    byline = {r["line"]: r for r in rows}
    strata, oth_of = defaultdict(list), {}
    for c in cases:
        x = byline[c["line"]]
        t0 = x["start"]
        earlier = [r for r in tags[c["tag"]].started(t0 - HIST, t0) if r is not x]
        own = [w for w in earlier if w["focal"] == 1 and w["end"] is not None
               and t0 - WIN <= w["end"] <= t0]
        oth = [r for r in earlier if r["focal"] == 0 and r["end"] is not None
               and t0 - WIN <= r["end"] <= t0]
        assert min(len({r["whale"] for r in oth}), CAP) == c["voices"]
        oth_of[c["line"]] = oth
        key = (c["tag"], c["own_prev"],
               Fraction(sum(w["ctype"] == IDENTITY for w in own), len(own)),
               len(oth), sum(r["ctype"] == IDENTITY for r in oth))
        strata[key].append(c)
    var = {k: v for k, v in strata.items() if len({c["voices"] for c in v}) > 1}
    both = {k: v for k, v in var.items() if len({c["y"] for c in v}) > 1}
    print("\n=== Post hoc diagnostic (third-party review, @vezmenov): within-tag support "
          "and concurrent calling ===")
    print(f"Exact strata (tag, own_prev, own share, other codas, other 1+1+3): {len(strata)}; "
          f"voices varies in {len(var)} strata / {sum(map(len, var.values()))} cases; "
          f"voices and outcome both vary in {len(both)} / {sum(map(len, both.values()))}")
    for k in sorted(var, key=lambda k: min(c["line"] for c in var[k])):
        v = sorted(var[k], key=lambda c: c["line"])
        print(f"  {k[0]} own_prev {k[1]} own share {k[2]} other {k[3]} (1+1+3 {k[4]}): "
              + ", ".join(f"line {c['line']} v{c['voices']} y{c['y']}" for c in v))
    for lev in (2, 3):
        sub = [c for c in cases if c["voices"] == lev]
        hit, pairs, most = [], set(), 0
        for c in sub:
            o = oth_of[c["line"]]
            ps = {tuple(sorted((a["line"], b["line"]))) for i, a in enumerate(o)
                  for b in o[i + 1:] if a["whale"] != b["whale"] and overlaps(a, b)}
            if ps:
                hit.append(c)
                pairs |= ps
            most = max(most, max_simultaneous(o))
        rest = [c for c in sub if c not in hit]
        print(f"voices = {lev}: {len(sub)} cases; two labels overlap in {len(hit)} "
              f"(1+1+3 {sum(c['y'] for c in hit)}/{len(hit)}), no overlap in {len(rest)} "
              f"(1+1+3 {sum(c['y'] for c in rest)}/{len(rest)}); distinct overlapping row "
              f"pairs {len(pairs)}; most labels calling at one instant {most}")


def wording_check(rows, flagged):
    """Post hoc (review 5, @siriusfreak): the plan's duplicate rule says
    "every stored gap"; the scorer compares the first n - 1 gaps. List rows
    with a non-zero stored ICI beyond gap n - 1 and the effect of reading
    the rule literally (all 40 stored ICI columns)."""
    stray = [r for r in rows if any(g != 0 for g in r["stored"][r["n"] - 1:])]
    lit = flag_duplicates(rows, literal=True)
    t1, c1 = select(rows, flagged)
    t2, c2 = select(rows, lit)
    a, b = sum(t1.values(), Counter()), sum(t2.values(), Counter())
    print("\n=== Post hoc wording check (review 5, @siriusfreak): duplicate rule on the "
          "first n-1 gaps vs all 40 stored ICI columns ===")
    print("Rows with a non-zero stored ICI beyond gap n-1 (file line, tag, n): "
          + "; ".join(f"{r['line']} {r['tag']} {r['n']}" for r in stray))
    print(f"Flagged rows: first n-1 gaps {len(flagged)}, all 40 columns {len(lit)}; "
          f"rows that change: {', '.join(map(str, sorted(flagged ^ lit)))}")
    print("Exclusion counts that change: " + "; ".join(
        f"{k} {a[k]} -> {b[k]}" for k in REASONS if a[k] != b[k]))
    same = sorted(c["line"] for c in c1) == sorted(c["line"] for c in c2)
    print(f"Retained cases identical: {same}")


def mh_or(strata):
    """Mantel-Haenszel odds ratio over 2x2 tables (a, b, c, d) =
    (exposed y=1, exposed y=0, unexposed y=1, unexposed y=0), with the
    Robins-Breslow-Greenland 95% interval."""
    R = S = PR = PSQR = QS = 0.0
    for a, b, c, d in strata:
        n = a + b + c + d
        if n == 0:
            continue
        r, s_, p, q = a * d / n, b * c / n, (a + d) / n, (b + c) / n
        R, S = R + r, S + s_
        PR, PSQR, QS = PR + p * r, PSQR + p * s_ + q * r, QS + q * s_
    o = R / S
    se = math.sqrt(PR / (2 * R * R) + PSQR / (2 * R * S) + QS / (2 * S * S))
    return o, math.exp(math.log(o) - 1.96 * se), math.exp(math.log(o) + 1.96 * se)


def raw_fit(cases, cols):
    """Unpenalised logistic fit on unstandardised features (post hoc)."""
    X = [[1.0] + [float(c[k]) for k in cols] for c in cases]
    return X, fit(X, [c["y"] for c in cases], lam=0.0)


def gradient_check(rows, cases):
    """Post hoc (review 5, @siriusfreak; not in the plan). What each step
    of the pooled 0 -> 1 -> 2 -> 3 voices gradient measures.
    1. 0 -> 1: voices = 0 exactly when no other-voice coda ended in the
       window, so the base model's oth_log encodes it. Correlation, the
       held-out log loss with oth_log replaced by voices, and annotation
       coverage: whether t0 lies between the first and last other-voice
       coda start of its recording section (S19A REC before '_').
    2. 1 -> 2: Mantel-Haenszel odds ratios for 2 vs 1 voices, stratified
       by own_prev, then by the other voices' 1+1+3 share class (0, in
       between, 1), then by date; unpenalised voices coefficients.
    3. The 3-voice cases by tag and S19A Bout."""
    print("\n=== Post hoc diagnostic (review 5, @siriusfreak): what each step of the pooled "
          "gradient measures ===")
    v = [float(c["voices"]) for c in cases]
    o = [c["oth_log"] for c in cases]
    mv, mo = mean(v), mean(o)
    r = (sum((a - mv) * (b - mo) for a, b in zip(v, o))
         / math.sqrt(sum((a - mv) ** 2 for a in v) * sum((b - mo) ** 2 for b in o)))
    same = all((c["voices"] == 0) == (c["oth_log"] == 0) for c in cases)
    swap = {"M0": BASE, "swap": ("own_prev", "own_frac", "voices", "oth_frac")}
    _, err, _ = lodo(cases, [c["y"] for c in cases], swap)
    print(f"0 -> 1: corr(voices, oth_log) {r:.4f}; voices = 0 exactly when oth_log = 0: {same}; "
          f"held-out log loss M0 {mean(err['M0']):.10f}, with oth_log replaced by voices "
          f"{mean(err['swap']):.10f}")
    span = defaultdict(list)
    for x in rows:
        if x["focal"] == 0:
            span[(x["tag"], x["rec"])].append(x["start"])
    byline = {x["line"]: x for x in rows}
    inside = {}
    for c in cases:
        k = (c["tag"], byline[c["line"]]["rec"])
        inside[c["line"]] = k in span and min(span[k]) <= c["start"] <= max(span[k])
    zero = [c for c in cases if c["voices"] == 0]
    nosec = sum((c["tag"], byline[c["line"]]["rec"]) not in span for c in zero)
    print(f"Coverage: {sum(not inside[c['line']] for c in zero)} of {len(zero)} zero-voice cases "
          f"lie outside the span of other-voice codas in their section; {nosec} are in "
          f"sections with no other-voice coda at all")
    for lab, keep in (("all cases", lambda c: True), ("t0 inside the span", lambda c: inside[c["line"]])):
        cells = []
        for k in range(CAP + 1):
            s_ = [c["y"] for c in cases if c["voices"] == k and keep(c)]
            cells.append(f"{k}: {sum(s_)}/{len(s_)} ({100 * mean(s_):.1f}%)" if s_ else f"{k}: --")
        print(f"  1+1+3 by voices, {lab}: " + "; ".join(cells))
    sub = [c for c in cases if c["voices"] in (1, 2)]

    def table(keyf):
        st = defaultdict(lambda: [0, 0, 0, 0])
        for c in sub:
            st[keyf(c)][(0 if c["voices"] == 2 else 2) + (0 if c["y"] else 1)] += 1
        return mh_or(st.values())

    def share(c):
        return "0" if c["oth_frac"] == 0 else ("1" if c["oth_frac"] == 1 else "between")
    print("1 -> 2: Mantel-Haenszel odds ratio of a 1+1+3 target, 2 vs 1 voices (RBG 95% CI)")
    for lab, f in (("crude", lambda c: 0),
                   ("within own_prev", lambda c: c["own_prev"]),
                   ("plus other voices' 1+1+3 share (0 / between / 1)",
                    lambda c: (c["own_prev"], share(c))),
                   ("plus date", lambda c: (c["own_prev"], share(c), c["date"]))):
        o_, lo, hi = table(f)
        print(f"  {lab}: {o_:.2f} ({lo:.2f} to {hi:.2f})")
    for lab, cols in (("voices alone", ("voices",)), ("oth_log + voices", ("oth_log", "voices")),
                      ("full M1", MODELS["M1"])):
        print(f"  unpenalised voices coefficient per voice, {lab}: {raw_fit(cases, cols)[1][-1]:+.4f}")
    three = sorted((c for c in cases if c["voices"] == 3), key=lambda c: c["line"])
    groups = Counter((c["tag"], byline[c["line"]]["bout"]) for c in three)
    print(f"3 voices: {sum(c['y'] for c in three)}/{len(three)} 1+1+3; by tag and S19A Bout: "
          + "; ".join(f"{t} bout {b}: {n}" for (t, b), n in sorted(groups.items()))
          + "; lines " + ", ".join(str(c["line"]) for c in three))


def label_check(rows, cases, close=Fraction(5, 100)):
    """Post hoc (review 5, @siriusfreak): are distinct `Whale` labels
    distinct whales? Each coda's IPI is the median of its positive S19A
    IPI values (ms); a label's IPI is the median over its codas. Counts
    voices >= 2 cases whose window holds two labels with IPIs closer than
    0.05 ms (#71's same-whale range is 0.000-0.058 ms)."""
    tags = defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    tags = {t: Tag(v) for t, v in tags.items()}
    byline = {r["line"]: r for r in rows}

    def lab_ipi(codas):
        out = {}
        for w in sorted({r["whale"] for r in codas}):
            v = [r["ipi"] for r in codas if r["whale"] == w and r["ipi"] is not None]
            if v:
                out[w] = statistics.median(v)
        return out
    many = [c for c in cases if c["voices"] >= 2]
    hit = []
    for c in many:
        x = byline[c["line"]]
        t0 = x["start"]
        oth = [r for r in tags[c["tag"]].started(t0 - HIST, t0) if r is not x and r["focal"] == 0
               and r["end"] is not None and t0 - WIN <= r["end"] <= t0]
        m = sorted(lab_ipi(oth).values())
        if any(b - a < close for a, b in zip(m, m[1:])):
            hit.append(c)
    print("\n=== Post hoc label check (review 5, @siriusfreak): annotated labels vs whales ===")
    print(f"voices >= 2 cases with two window labels whose median IPIs differ by < 0.05 ms: "
          f"{len(hit)} of {len(many)} (1+1+3 {sum(c['y'] for c in hit)}/{len(hit)}; others "
          f"{sum(c['y'] for c in many) - sum(c['y'] for c in hit)}/{len(many) - len(hit)})")
    for t in ("sw106a", "sw106b"):
        li = lab_ipi(list(tags[t]))
        print(f"  {t} all codas, median IPI (ms) by label: "
              + ", ".join(f"{w} {float(v):.4f}" for w, v in li.items()))


def robust_check(cases):
    """Post hoc (review 5, @siriusfreak): date-cluster-robust 95% interval
    for the odds ratio per extra voice in the unpenalised full M1
    (unstandardised features). Sandwich H^-1 (sum_g u_g u_g') H^-1 with
    the CR1 factor G/(G-1) * (n-1)/(n-k), and without it."""
    X, w = raw_fit(cases, MODELS["M1"])
    ys = [c["y"] for c in cases]
    k, n = len(w), len(X)
    H = [[0.0] * k for _ in range(k)]
    u = defaultdict(lambda: [0.0] * k)
    for x, y, c in zip(X, ys, cases):
        p = sigmoid(sum(a * b for a, b in zip(w, x)))
        for i in range(k):
            u[c["date"]][i] += (y - p) * x[i]
            for j in range(k):
                H[i][j] += p * (1 - p) * x[i] * x[j]
    Hi = [solve(H, [float(i == j) for i in range(k)]) for j in range(k)]   # columns
    hv = [Hi[k - 1][i] for i in range(k)]            # last row (H symmetric)
    meat = sum(sum(a * b for a, b in zip(hv, g)) ** 2 for g in u.values())
    G = len(u)
    b = w[-1]
    print("\n=== Post hoc uncertainty (review 5, @siriusfreak): date-cluster-robust interval ===")
    for lab, f in (("CR1", G / (G - 1) * (n - 1) / (n - k)), ("no small-sample factor", 1.0)):
        se = math.sqrt(meat * f)
        print(f"Unpenalised full M1, odds ratio per extra voice {math.exp(b):.3f}, {lab} 95% CI "
              f"{math.exp(b - 1.96 * se):.2f} to {math.exp(b + 1.96 * se):.2f} ({G} date clusters)")


# ---------------------------------------------------------------- self-tests

def self_test():
    W, O = 1, 0

    def setup(rows):
        for r in rows:
            r["clan"] = "EC1"
            r["tdate"] = "d"
        return Tag(rows)

    own = make_row(1, "t", 5, ["0.2"] * 4, "10", W, "1", IDENTITY)        # ends 10.8
    tgt = make_row(2, "t", 5, ["0.25"] * 4, "20", W, "1", "5R1")
    assert make_row(9, "t", 41, ["0.1"] * 40, "0", O)["end"] is None
    assert make_row(9, "t", 5, ["0.1", "0", "0.1", "0.1"], "0", O)["end"] is None
    r, c = evaluate(tgt, setup([own, tgt]), set())
    assert r == "retained" and c["voices"] == 0 and c["own_prev"] == 1 and c["y"] == 0
    # post hoc zero-gap recovery: first n - 1 positive gaps whose sum equals Duration
    z = ["0.2", "0", "0.3", "0.1"] + ["0"] * 36
    assert make_row(9, "t", 4, z, "0", O)["end"] is None
    zr = make_row(9, "t", 4, z, "0", O, duration="0.6")
    assert zr["recovered"] and zr["end"] == Fraction("0.6")
    assert make_row(9, "t", 4, z, "0", O, duration="0.7")["end"] is None      # sum mismatch
    assert make_row(9, "t", 5, z, "0", O, duration="0.6")["end"] is None      # too few gaps
    assert make_row(9, "t", 41, ["0.1"] * 40, "0", O, duration="4")["end"] is None
    ok = make_row(9, "t", 3, ["0.2", "0.3"] + ["0"] * 38, "0", O, duration="9")
    assert not ok["recovered"] and ok["end"] == Fraction("0.5")              # complete rows untouched
    # two other voices finished in the window; same label counted once
    a = make_row(3, "t", 3, ["0.1", "0.1"], "12", O, "2", IDENTITY)
    b = make_row(4, "t", 3, ["0.1", "0.1"], "13", O, "3", "5R1")
    b2 = make_row(5, "t", 3, ["0.1", "0.1"], "14", O, "3", "5R1")
    c = evaluate(tgt, setup([own, a, b, b2, tgt]), set())[1]
    assert c["voices"] == 2 and abs(c["oth_frac"] - 1 / 3) < 1e-12
    assert abs(c["oth_log"] - math.log(4)) < 1e-12
    # a coda ending after t0 cannot enter any feature (ends 20.0000001)
    late = make_row(6, "t", 2, ["1.0000001"], "19", O, "4", IDENTITY)
    c = evaluate(tgt, setup([own, late, tgt]), set())[1]
    assert c["voices"] == 0 and c["oth_log"] == 0 and c["oth_frac"] == 0
    lw = make_row(6, "t", 2, ["0.5000001"], "19.5", W, "1", "5R1")       # wearer, ends after t0
    assert evaluate(tgt, setup([own, lw, tgt]), set())[0] == "wearer already calling"
    # ...but one ending exactly at t0 counts
    edge = make_row(6, "t", 2, ["1"], "19", O, "4", IDENTITY)
    assert evaluate(tgt, setup([own, edge, tgt]), set())[1]["voices"] == 1
    # window start edge: ending exactly at t0 - 60 counts, earlier does not
    e1 = make_row(7, "t", 2, ["1"], "-41", O, "5", "5R1")                 # ends -40
    e2 = make_row(7, "t", 2, ["0.9999999"], "-41", O, "5", "5R1")
    assert evaluate(tgt, setup([own, e1, tgt]), set())[1]["voices"] == 1
    assert evaluate(tgt, setup([own, e2, tgt]), set())[1]["voices"] == 0
    # a row starting exactly at t0 is not history
    same = make_row(8, "t", 2, ["0.1"], "20", O, "4", IDENTITY)
    assert evaluate(tgt, setup([own, same, tgt]), set())[1]["voices"] == 0
    # unknown-end row whose known clicks end before t0: abstain
    unk = make_row(10, "t", 41, ["0.1"] * 40, "5", O, "4")
    assert evaluate(tgt, setup([own, unk, tgt]), set())[0] == "feature unknown"
    # an unknown-end wearer row counts as already calling
    unkw = make_row(10, "t", 41, ["0.1"] * 40, "5", W, "1")
    assert evaluate(tgt, setup([own, unkw, tgt]), set())[0] == "wearer already calling"
    # plan rule has no time limit; the 120 s sensitivity ignores older rows
    old = make_row(12, "t", 41, ["0.1"] * 40, "-500", W, "1")
    assert evaluate(tgt, setup([old, own, tgt]), set())[0] == "wearer already calling"
    assert evaluate(tgt, setup([old, own, tgt]), set(), 120)[0] == "retained"
    # REACH sensitivity: an unknown-end wearer row blocks only within 10 s of its first click
    assert evaluate(tgt, setup([old, own, tgt]), set(), None, REACH)[0] == "retained"
    near = make_row(13, "t", 41, ["0.01"] * 40, "10", W, "1")              # t0 - start = 10
    assert evaluate(tgt, setup([own, near, tgt]), set(), None, REACH)[0] == "wearer already calling"
    nearer = make_row(13, "t", 41, ["0.01"] * 40, "9.999", W, "1")        # 10.001 s before t0
    assert evaluate(tgt, setup([own, nearer, tgt]), set(), None, REACH)[0] == "feature unknown"
    # ...and a known end after t0 still blocks under REACH
    assert evaluate(tgt, setup([own, lw, tgt]), set(), None, REACH)[0] == "wearer already calling"
    # own coda must end in the window
    far = make_row(1, "t", 5, ["0.2"] * 4, "-45", W, "1", IDENTITY)       # ends -44.2
    assert evaluate(tgt, setup([far, tgt]), set())[0] == "no recent own coda"
    # flagged rows anywhere in the history, or the target, exclude the case
    quiet = make_row(11, "t", 3, ["0.1", "0.1"], "-90", O, "2")           # outside window
    assert evaluate(tgt, setup([quiet, own, tgt]), {11})[0] == "duplicate in history"
    assert evaluate(tgt, setup([own, tgt]), {1})[0] == "duplicate in history"
    assert evaluate(tgt, setup([own, tgt]), {2})[0] == "duplicate in target"
    # non-EC1 tag
    t2 = Tag([own, tgt])
    own["clan"] = tgt["clan"] = "EC2"
    assert evaluate(tgt, t2, set())[0] == "not EC1 tag"
    # duplicate flags mark both sides
    a = make_row(20, "a", 3, ["0.100", "0.200"], "0", W, date="d")
    b = make_row(21, "b", 3, ["0.1015", "0.1985"], "5", O, date="d")
    cc = make_row(22, "b", 3, ["0.103", "0.2"], "9", O, date="d")
    assert flag_duplicates([a, b, cc]) == {20, 21}
    # the selection path counts every candidate once
    rows = [own, tgt, make_row(30, "t", 3, ["0.1", "0.1"], "200", W, "1")]
    for r in rows:
        r["clan"] = "EC1"
        r["tdate"] = "d"
    table, cs = select(rows, set())
    assert sum(table["t"].values()) == 3 and len(cs) == 1
    # gates follow the predicted direction; unknown p blocks support
    rng = random.Random(1)
    cases, ys = [], []
    for d in range(5):
        for i in range(80):
            v = rng.randrange(4)
            c = dict(tag=f"t{d}", date=f"d{d}", line=i, start=i, voices=v,
                     own_prev=rng.randrange(2), own_frac=rng.random(),
                     oth_log=math.log(1 + v + rng.randrange(3)), oth_frac=rng.random())
            cases.append(c)
            ys.append(int(rng.random() < sigmoid(-1.5 + 1.0 * v)))
    g = gates(cases, ys, 300, random.Random(2))
    assert g["supported"], g
    rev = [int(rng.random() < sigmoid(1.5 - 1.0 * c["voices"])) for c in cases]
    g = gates(cases, rev, 300, random.Random(2))
    assert not g["G1"] and not g["G3"] and not g["supported"]
    g = gates(cases, ys, 0, random.Random(2))
    assert g["p"] is None and not g["supported"]
    # post hoc diagnostic: half-open overlap and simultaneous labels
    p = make_row(40, "t", 3, ["0.5", "0.5"], "0", O, "2")                # [0, 1)
    q = make_row(41, "t", 3, ["0.5", "0.5"], "1", O, "3")                # [1, 2): touches only
    r3 = make_row(42, "t", 3, ["0.5", "0.5"], "0.5", O, "4")             # [0.5, 1.5)
    assert not overlaps(p, q) and overlaps(p, r3) and overlaps(q, r3)
    assert max_simultaneous([p, q]) == 1 and max_simultaneous([p, q, r3]) == 2
    # post hoc Mantel-Haenszel: a single table gives the crude odds ratio
    assert abs(mh_or([(63, 11, 264, 154)])[0] - 63 * 154 / (11 * 264)) < 1e-12
    assert abs(mh_or([(2, 1, 1, 2), (4, 2, 2, 4)])[0] - 4) < 1e-12
    print("self-tests passed")


# ---------------------------------------------------------------- main

def report(rows, flagged, tagdate, tagclan, lookback, reach=None):
    table, cases = select(rows, flagged, lookback, reach)
    _, nodup = select(rows, set(), lookback, reach)
    kept = {c["line"] for c in cases}
    removed = [c for c in nodup if c["line"] not in kept]
    print("\nCandidates (wearer rows) by tag and first failing reason")
    print("tag     date       clan | " + " | ".join(REASONS) + " | total")
    total = Counter()
    for t in sorted(tagdate):
        c = table.get(t, Counter())
        total += c
        print(f"{t:7} {tagdate[t]} {tagclan[t]}  " + " ".join(f"{c[r]:4d}" for r in REASONS)
              + f"  {sum(c.values()):5d}")
    ncand = sum(1 for r in rows if r["focal"] == 1)
    print("all                     " + " ".join(f"{total[r]:4d}" for r in REASONS) +
          f"  {sum(total.values()):5d}  (wearer rows {ncand}; reconciled {sum(total.values()) == ncand})")
    print(f"Rows without Focal labels (no candidates): {sum(1 for r in rows if r['focal'] is None)}")
    print(f"\nDuplicate rule removed {len(removed)} cases that would otherwise be retained "
          f"({sum(c['voices'] >= 2 for c in removed)} with voices >= 2)")

    ys = [c["y"] for c in cases]
    lv = Counter(c["voices"] for c in cases)
    print(f"\nRetained cases {len(cases)}; 1+1+3 targets {sum(ys)}; voices levels "
          + ", ".join(f"{k}: {lv[k]}" for k in range(CAP + 1)))
    print("(voices 0 = no annotated other-voice coda ended in the 60 s, not silence)")
    print("\n1+1+3 share by voices level, by date and tag (n identity / n cases)")
    for d in sorted({c["date"] for c in cases}):
        for t in sorted({c["tag"] for c in cases if c["date"] == d}):
            sub = [c for c in cases if c["tag"] == t]
            cells = []
            for k in range(CAP + 1):
                s = [c["y"] for c in sub if c["voices"] == k]
                cells.append(f"{sum(s):3d}/{len(s):<3d}")
            print(f"  {d} {t}  " + "  ".join(cells))
    cells = []
    for k in range(CAP + 1):
        s = [c["y"] for c in cases if c["voices"] == k]
        cells.append(f"{sum(s)}/{len(s)} ({100 * mean(s):.1f}%)" if s else "--")
    print("  all            " + "  ".join(cells))

    rng = random.Random(SEED)
    g = gates(cases, ys, SHUFFLES, rng)
    print(f"\nDominant tag {g['dom']} ({g['dom_date']}): {g['dom_many']} of {g['many']} "
          f"cases with voices >= 2")
    names = ("intercept",) + MODELS["M1"]
    print("All-date M1 coefficients (standardised): "
          + ", ".join(f"{n} {w:+.6f}" for n, w in zip(names, g["w1"])))
    print(f"voices coefficient > 0 in {sum(b > 0 for b in g['fold_b'].values())} of "
          f"{len(g['fold_b'])} folds; fold range {min(g['fold_b'].values()):+.6f} to "
          f"{max(g['fold_b'].values()):+.6f}")
    print(f"Held-out log loss (nats/case): M0 {g['ll']['M0']:.10f}, M1 {g['ll']['M1']:.10f}; "
          f"gain {g['gain']:+.3e}")
    print("Per-date gain (M0 - M1): cases, voices >= 2, gain")
    for d, (n, q, v) in g["per"].items():
        print(f"  {d} {n:4d} {q:4d} {v:+.3e}{'  (eligible)' if d in g['elig'] else ''}")
    print(f"Eligible dates improved: {g['wins']} of {len(g['elig'])}")
    print(f"Score statistic S = {g['S']:+.6f}; rotation p (one-sided, {SHUFFLES}) = {g['p']:.4f}")
    print(f"Without {g['dom_date']} (dropped from training and test): gain {g['gain4']:+.3e}, "
          f"voices coefficient {g['b4']:+.6f}")
    for k in ("G1", "G2", "G3", "G4"):
        print(f"{k}: {'pass' if g[k] else 'fail'}")
    fw = power(cases, ys, +1, random.Random(SEED + 1), POWER_REPS_POSTHOC)
    rv = power(cases, ys, -1, random.Random(SEED + 2), POWER_REPS_POSTHOC)
    pw = mean([r["supported"] for r in fw[:POWER_REPS]])
    rs = sum(r["supported"] for r in rv[:POWER_REPS])
    print(f"\nPower (odds x1.5 per voice planted): supported in {pw:.0%} of {POWER_REPS}")
    print(f"Reverse (odds /1.5 per voice planted): supported in {rs} of {POWER_REPS}")
    print(f"Post hoc (review 5), {POWER_REPS_POSTHOC} replicates (the first {POWER_REPS} are the "
          f"ones above): supported in {mean([r['supported'] for r in fw]):.1%}; each gate alone "
          + ", ".join(f"{k} {mean([r[k] for r in fw]):.1%}" for k in ("G1", "G2", "G3", "G4"))
          + f"; reverse supported in {sum(r['supported'] for r in rv)} of {POWER_REPS_POSTHOC}")
    refuted = pw >= 0.8 and (g["b_all"] <= 0 or g["gain"] <= 0 or g["p"] > 0.05)
    verdict = "supported" if g["supported"] else ("refuted" if refuted else "inconclusive")
    return verdict, cases



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--cases")
    args = ap.parse_args()
    if args.test:
        self_test()
    if not args.root:
        return
    rows, tagdate, tagclan = load(Path(args.root), manifest())
    flagged = flag_duplicates(rows)
    print(f"Rows {len(rows)}; duplicate-flagged rows {len(flagged)}")
    unk = [r for r in rows if r["focal"] == 1 and r["end"] is None]
    print("Wearer rows with unknown end (tag, file line, start s, clicks): "
          + "; ".join(f"{r['tag']} {r['line']} {float(r['start']):.1f} {r['n']}" for r in unk))
    print("\n=== Primary analysis (plan step 3 as written: no time limit) ===")
    verdict, cases = report(rows, flagged, tagdate, tagclan, None)
    print(f"\nVerdict: {verdict}")
    diagnostic(rows, cases)
    wording_check(rows, flagged)
    gradient_check(rows, cases)
    label_check(rows, cases)
    robust_check(cases)
    print("\n=== Sensitivity (first run's step 3: only wearer rows started in the last 120 s) ===")
    sverdict, _ = report(rows, flagged, tagdate, tagclan, 120)
    print(f"\nSensitivity verdict: {sverdict}")
    print("\n=== Post hoc sensitivity (review): an unknown end is bounded at first click + 10 s ===")
    rverdict, rcases = report(rows, flagged, tagdate, tagclan, None, REACH)
    print(f"\nREACH sensitivity verdict: {rverdict}")
    rows2, tagdate2, tagclan2 = load(Path(args.root), manifest(), recover=True)
    flagged2 = flag_duplicates(rows2)
    rec = [r for r in rows2 if r["recovered"]]
    still = [r for r in rows2 if r["end"] is None]
    print("\n=== Post hoc sensitivity (review): zero stored gaps recovered when the first "
          "nClicks-1 positive gaps sum to Duration ===")
    print(f"Recovered rows {len(rec)} (file lines {', '.join(str(r['line']) for r in rec)}); "
          f"rows still without a known end {len(still)} "
          f"(file lines {', '.join(str(r['line']) for r in still)}); "
          f"duplicate-flagged rows {len(flagged2)}")
    print("\n--- zero-gap recovery with plan step 3 as written ---")
    zverdict, zcases = report(rows2, flagged2, tagdate2, tagclan2, None)
    print(f"\nRecovery sensitivity verdict: {zverdict}")
    print("\n--- zero-gap recovery with the REACH = 10 s bound ---")
    zrverdict, zrcases = report(rows2, flagged2, tagdate2, tagclan2, None, REACH)
    print(f"\nRecovery + REACH sensitivity verdict: {zrverdict}")
    if args.cases:
        write_cases(args.cases, cases)
        write_cases(args.cases + ".reach10", rcases)
        write_cases(args.cases + ".recover", zcases)
        write_cases(args.cases + ".recover-reach10", zrcases)


def write_cases(path, cases):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["tag", "line", "date", "voices", "own_prev", "own_frac", "oth_log",
                    "oth_frac", "y"])
        for c in sorted(cases, key=lambda c: (c["tag"], c["line"])):
            w.writerow([c["tag"], c["line"], c["date"], c["voices"], c["own_prev"],
                        f"{c['own_frac']:.12f}", f"{c['oth_log']:.12f}",
                        f"{c['oth_frac']:.12f}", c["y"]])


if __name__ == "__main__":
    sys.exit(main())
