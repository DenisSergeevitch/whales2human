"""Independent second implementation (recount) of experiments/shared-pause-plan.md.

Question: does the pause before a marked coda predict whether the local role
changes, inside the range of pauses that both outcomes produce?

Written from the frozen plan only, without reading the first implementation.
Standard library only.

Run:
    PYTHONUTF8=1 PYTHONIOENCODING=utf-8 python -I experiments/shared_pause_check.py <inputs>

<inputs> is the folder that holds S19A/dswp-2014-2016-retagged-maor-2025.csv.
It must lie outside the repository. The file's SHA-256 is checked first.

Interpretations where the plan left a choice
--------------------------------------------
1.  Time axis. `TsTo` is read as seconds since tag-on, the same axis as the
    W02 release flags. A row is dropped when TsTo >= flag - 30 s.
2.  Order of steps. The row filters run first; series are built from the rows
    that remain, so a filtered row does not break a series by itself. Rows are
    sorted within tag x REC by TsTo, then by file line number.
3.  Exclusion tallies are sequential: each row is counted under the first
    rule it fails, in the order: tag has no date, empty Whale, Focal not 0/1,
    Duration not positive, nClicks < 2, W02 flag. Unparseable numbers fail the
    rule for that column.
4.  Ties. Two consecutive kept rows tie when their starts differ by <= 0.010 s.
    Every row in a tie is removed from the series (it is neither a target nor
    a predecessor) and the series breaks there. A series also breaks where
    consecutive starts differ by more than 10 s (strictly greater).
5.  Target. Rows i-3, i-2, i-1, i are consecutive in one series and all three
    pauses (start of next minus start plus Duration of previous) are >= 0.
    The previous pause is start(i-1) - end(i-2). "Share a role" means the
    `Whale` values are equal.
6.  Standardization uses the unweighted mean and population SD (n in the
    denominator) of each predictor over the training targets that enter the
    fit; an SD of 0 is replaced by 1. Held-out targets use the training values.
7.  Fit objective: sum over training targets of w * (negative log-likelihood)
    + 0.5 * 0.001 * (sum of squared non-intercept coefficients), where each
    training date's targets share weight 1 equally. Newton's method from zero
    until every step component is below 1e-10 (at most 100 iterations).
8.  Quantiles: linear interpolation between order statistics at position
    q*(n-1), unweighted, pooled over training targets of each outcome.
    Membership is inclusive: lo <= p <= hi.
9.  Every date other than the held-out one trains, whether or not it is
    scored itself. Brier per held-out date is the unweighted mean over its
    targets in the comparison.
10. The all-targets comparison fits and scores every target and uses the same
    scoring rule (>= 10 targets, >= 3 of each outcome). The share of G_full
    carried by targets outside common support is: the mean over the dates
    scored in that comparison of (1/n_date) * sum over held-out targets outside
    that fold's [lo, hi] of (Brier M0 - Brier M1), divided by G_full.
11. Null. For permutation i, rng = random.Random(20261222 + i). Folds are
    taken in date order and only scored folds are drawn (one shuffle per
    group). Within a fold, the current pause is shuffled within each date
    (training and held-out) among that fold's member targets with the same
    value of "i-1 and i-2 share a role" (groups in date order, then False,
    True; members in file order). The previous pause is not permuted. M0 does
    not use p, so its fit and score are unchanged; M1 is refitted. The scored
    dates stay as observed. p = share of permutations with G >= observed G.
12. "Pause coefficient" is the M1 coefficient on standardized ln(1 + p); the
    coefficient per unit of ln(1 + p) (standardized / SD) is shown beside it.
13. Wins count dates with Brier M1 strictly below Brier M0; "at least two
    thirds" is 3 * wins >= 2 * scored. "G without each scored date" removes one
    date from the mean, with no refit.
14. Sensitivity "without 2015-03-02" removes that date's targets from both
    training and scoring and reruns the primary comparison. "One tag per
    date" keeps only the targets of the tag with the most targets on each date
    (counted over all targets; ties go to the earlier tag name) and reruns the
    primary comparison. The 5th/95th-percentile variant reruns the primary
    comparison with those limits. Sensitivities get no permutation test.
"""

import csv
import hashlib
import io
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
S19A = ("S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
DEPLOY = HERE / "galapagos-ocean" / "extensions" / "dominica" / "deployments.csv"
# W02 release flags (s); rows at or after flag - 30 s are dropped.
FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
         "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470,
         "sw119b": 31620}
GAP, TIE, MARGIN = 10.0, 0.010, 30.0
RIDGE = 0.001
NPERM = 1000
SEED = 20261222
BIG = "2015-03-02"
NAMES = ["focal", "ln_nclicks", "ln_dur", "same2", "same3", "ln1p_prev", "ln1p_p"]


def f6(x):
    return "nan" if x is None else f"{x:.6f}"


# ---------------------------------------------------------------- data

def tag_dates():
    with open(DEPLOY, encoding="utf-8", newline="") as fh:
        return {r["tag"]: r["date"] for r in csv.DictReader(fh)}


def num(s):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def load_rows(inputs):
    path = inputs / S19A[0]
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != S19A[1]:
        sys.exit(f"SHA-256 mismatch for {S19A[0]}: {digest}")
    dates = tag_dates()
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    tally = {k: 0 for k in ["rows read", "tag has no date", "empty Whale",
                            "Focal not 0/1", "Duration not positive",
                            "nClicks < 2", "at/after W02 flag - 30 s", "kept"]}
    kept = []
    for r in reader:
        line = reader.line_num
        tally["rows read"] += 1
        tag = r["Tag"].strip()
        whale = r["Whale"].strip()
        focal = num(r["Focal"])
        dur = num(r["Duration"])
        ncl = num(r["nClicks"])
        t = num(r["TsTo"])
        if tag not in dates:
            tally["tag has no date"] += 1
        elif whale == "":
            tally["empty Whale"] += 1
        elif focal not in (0.0, 1.0):
            tally["Focal not 0/1"] += 1
        elif dur is None or dur <= 0 or t is None:
            tally["Duration not positive"] += 1
        elif ncl is None or ncl < 2:
            tally["nClicks < 2"] += 1
        elif tag in FLAGS and t >= FLAGS[tag] - MARGIN:
            tally["at/after W02 flag - 30 s"] += 1
        else:
            tally["kept"] += 1
            kept.append({"tag": tag, "rec": r["REC"].strip(), "t": t,
                         "end": t + dur, "dur": dur, "n": ncl,
                         "focal": focal, "whale": whale,
                         "date": dates[tag], "line": line})
    return kept, tally


def build_targets(rows):
    groups = {}
    for r in rows:
        groups.setdefault((r["tag"], r["rec"]), []).append(r)
    tally = {"tie rows removed": 0, "series": 0, "rows in series": 0,
             "fewer than 3 predecessors": 0, "a negative pause among the last three": 0,
             "targets": 0}
    targets = []
    for key in sorted(groups):
        g = sorted(groups[key], key=lambda r: (r["t"], r["line"]))
        tied = [False] * len(g)
        for j in range(1, len(g)):
            if g[j]["t"] - g[j - 1]["t"] <= TIE:
                tied[j] = tied[j - 1] = True
        series, cur = [], []
        for j, r in enumerate(g):
            if tied[j]:
                tally["tie rows removed"] += 1
                if cur:
                    series.append(cur)
                cur = []
                continue
            if cur and r["t"] - cur[-1]["t"] > GAP:
                series.append(cur)
                cur = []
            cur.append(r)
        if cur:
            series.append(cur)
        for s in series:
            tally["series"] += 1
            tally["rows in series"] += len(s)
            for j, d in enumerate(s):
                if j < 3:
                    tally["fewer than 3 predecessors"] += 1
                    continue
                a, b, c = s[j - 3], s[j - 2], s[j - 1]
                p3, p2, p = b["t"] - a["end"], c["t"] - b["end"], d["t"] - c["end"]
                if min(p3, p2, p) < 0:
                    tally["a negative pause among the last three"] += 1
                    continue
                tally["targets"] += 1
                same2 = 1.0 if c["whale"] == b["whale"] else 0.0
                same3 = 1.0 if (c["whale"] == b["whale"] == a["whale"]) else 0.0
                targets.append({
                    "date": d["date"], "tag": d["tag"], "line": d["line"], "p": p,
                    "y": 1.0 if d["whale"] != c["whale"] else 0.0,
                    "same2": same2,
                    "x": [c["focal"], math.log(c["n"]), math.log(c["dur"]),
                          same2, same3, math.log1p(p2), math.log1p(p)]})
    targets.sort(key=lambda r: (r["date"], r["tag"], r["line"]))
    return targets, tally


# ---------------------------------------------------------------- statistics

def quantile(vals, q):
    v = sorted(vals)
    n = len(v)
    if n == 0:
        return None
    pos = q * (n - 1)
    k = int(math.floor(pos))
    if k >= n - 1:
        return v[-1]
    return v[k] + (pos - k) * (v[k + 1] - v[k])


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def solve(A, b):
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / pv
            if f:
                Mr, Mc = M[r], M[c]
                for k in range(c, n + 1):
                    Mr[k] -= f * Mc[k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        s = M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))
        x[r] = s / M[r][r]
    return x


def fit(X, y, w, beta=None):
    """Weighted ridge logistic regression; X rows start with 1 (intercept)."""
    k = len(X[0])
    beta = [0.0] * k if beta is None else list(beta)
    for _ in range(100):
        g = [0.0] * k
        H = [[0.0] * k for _ in range(k)]
        for xi, yi, wi in zip(X, y, w):
            z = 0.0
            for bj, xj in zip(beta, xi):
                z += bj * xj
            mu = sigmoid(z)
            r = wi * (mu - yi)
            s = wi * mu * (1.0 - mu)
            for a in range(k):
                xa = xi[a]
                g[a] += r * xa
                sa = s * xa
                Ha = H[a]
                for c in range(a + 1):
                    Ha[c] += sa * xi[c]
        for a in range(k):
            for c in range(a):
                H[c][a] = H[a][c]
        for a in range(1, k):
            g[a] += RIDGE * beta[a]
            H[a][a] += RIDGE
        step = solve(H, g)
        beta = [b - s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta


def predict(beta, xi):
    return sigmoid(sum(b * x for b, x in zip(beta, xi)))


def standardizer(train):
    m = len(train[0]["x"])
    n = len(train)
    mu = [sum(t["x"][j] for t in train) / n for j in range(m)]
    sd = []
    for j in range(m):
        v = sum((t["x"][j] - mu[j]) ** 2 for t in train) / n
        sd.append(math.sqrt(v) if v > 0 else 1.0)
    return mu, sd


def design(ts, mu, sd, cols):
    return [[1.0] + [(t["x"][j] - mu[j]) / sd[j] for j in cols] for t in ts]


def date_weights(ts):
    cnt = {}
    for t in ts:
        cnt[t["date"]] = cnt.get(t["date"], 0) + 1
    return [1.0 / cnt[t["date"]] for t in ts]


M0COLS = list(range(6))
M1COLS = list(range(7))


def run(targets, qlo, qhi, support, keep_perm=False):
    """Leave one date out. Returns per-date results (date order)."""
    dates = sorted({t["date"] for t in targets})
    out = []
    for D in dates:
        train = [t for t in targets if t["date"] != D]
        test = [t for t in targets if t["date"] == D]
        p0 = [t["p"] for t in train if t["y"] == 0]
        p1 = [t["p"] for t in train if t["y"] == 1]
        lo = max(quantile(p0, qlo), quantile(p1, qlo))
        hi = min(quantile(p0, qhi), quantile(p1, qhi))
        if support:
            tr = [t for t in train if lo <= t["p"] <= hi]
            te = [t for t in test if lo <= t["p"] <= hi]
        else:
            tr, te = train, test
        sw = sum(1 for t in te if t["y"] == 1)
        res = {"date": D, "n": len(te), "sw": sw, "lo": lo, "hi": hi,
               "scored": len(te) >= 10 and sw >= 3 and len(te) - sw >= 3,
               "b0": None, "b1": None, "coef": None, "coef_raw": None,
               "outside_gain": 0.0}
        if te:
            mu, sd = standardizer(tr)
            w = date_weights(tr)
            ytr = [t["y"] for t in tr]
            X0, X1 = design(tr, mu, sd, M0COLS), design(tr, mu, sd, M1COLS)
            b0, b1 = fit(X0, ytr, w), fit(X1, ytr, w)
            T0, T1 = design(te, mu, sd, M0COLS), design(te, mu, sd, M1COLS)
            e0 = [(predict(b0, x) - t["y"]) ** 2 for x, t in zip(T0, te)]
            e1 = [(predict(b1, x) - t["y"]) ** 2 for x, t in zip(T1, te)]
            res["b0"] = sum(e0) / len(te)
            res["b1"] = sum(e1) / len(te)
            res["coef"] = b1[-1]
            res["coef_raw"] = b1[-1] / sd[6]
            res["outside_gain"] = sum(a - b for a, b, t in zip(e0, e1, te)
                                      if not lo <= t["p"] <= hi) / len(te)
            if keep_perm and res["scored"]:
                allm = tr + te
                X = design(allm, mu, sd, M1COLS)
                groups = []
                for dd in sorted({t["date"] for t in allm}):
                    for s2 in (0.0, 1.0):
                        idx = [i for i, t in enumerate(allm)
                               if t["date"] == dd and t["same2"] == s2]
                        if len(idx) > 1:
                            groups.append(idx)
                res["perm"] = {"X": X, "y": [t["y"] for t in allm], "w": w,
                               "ntr": len(tr), "groups": groups,
                               "b1": b1, "b0brier": res["b0"]}
        out.append(res)
    return out


def summary(res):
    sc = [r for r in res if r["scored"]]
    gains = [r["b0"] - r["b1"] for r in sc]
    G = sum(gains) / len(gains) if gains else None
    wins = sum(1 for g in gains if g > 0)
    loo = []
    for i, r in enumerate(sc):
        rest = gains[:i] + gains[i + 1:]
        loo.append((r["date"], sum(rest) / len(rest) if rest else None))
    return {"G": G, "wins": wins, "scored": len(sc), "loo": loo, "gains": gains}


# ---------------------------------------------------------------- permutation

_FOLDS = None


def _init(folds):
    global _FOLDS
    _FOLDS = folds


def _perm_G(i):
    rng = random.Random(SEED + i)
    gains = []
    for f in _FOLDS:
        X, y, w, ntr = f["X"], f["y"], f["w"], f["ntr"]
        col = [row[-1] for row in X]
        for g in f["groups"]:
            vals = [col[j] for j in g]
            rng.shuffle(vals)
            for j, v in zip(g, vals):
                col[j] = v
        Xp = [row[:-1] + [v] for row, v in zip(X, col)]
        beta = fit(Xp[:ntr], y[:ntr], w, f["b1"])
        te = Xp[ntr:]
        yt = y[ntr:]
        b1 = sum((predict(beta, x) - yy) ** 2 for x, yy in zip(te, yt)) / len(te)
        gains.append(f["b0brier"] - b1)
    return sum(gains) / len(gains)


def permutation(res, nperm):
    folds = [r["perm"] for r in res if r["scored"]]
    workers = min(os.cpu_count() or 1, 16)
    with ProcessPoolExecutor(max_workers=workers, initializer=_init,
                             initargs=(folds,)) as ex:
        return list(ex.map(_perm_G, range(nperm), chunksize=8))


# ---------------------------------------------------------------- printing

def print_comparison(title, res, support_label):
    print(f"\n== {title} ==")
    print("date        n    switches  lo         hi         Brier_M0   Brier_M1   gain       "
          "pause_coef  coef_per_ln1p  scored")
    for r in res:
        gain = None if r["b0"] is None else r["b0"] - r["b1"]
        print(f"{r['date']}  {r['n']:4d}  {r['sw']:4d}      {f6(r['lo']):9s}  {f6(r['hi']):9s}  "
              f"{f6(r['b0']):9s}  {f6(r['b1']):9s}  {f6(gain):9s}  {f6(r['coef']):10s}  "
              f"{f6(r['coef_raw']):13s}  {'yes' if r['scored'] else 'no'}")
    s = summary(res)
    print(f"support: {support_label}")
    print(f"G = {f6(s['G'])}   wins = {s['wins']} of {s['scored']} scored dates")
    print("G without each scored date (no refit):")
    for d, g in s["loo"]:
        print(f"  without {d}: {f6(g)}")
    if s["loo"]:
        print(f"  minimum: {f6(min(g for _, g in s['loo']))}")
    signs = [(r["date"], r["coef"]) for r in res if r["scored"]]
    pos = sum(1 for _, c in signs if c > 0)
    print(f"pause coefficient > 0 in {pos} of {len(signs)} scored folds; "
          f"in all folds with a fit: {sum(1 for r in res if r['coef'] is not None and r['coef'] > 0)}"
          f" of {sum(1 for r in res if r['coef'] is not None)}")
    return s


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python -I experiments/shared_pause_check.py <inputs folder>")
    inputs = Path(sys.argv[1]).resolve()
    if inputs == REPO or REPO in inputs.parents:
        sys.exit("refusing: the inputs folder is inside the repository")
    nperm = int(os.environ.get("SHARED_PAUSE_NPERM", NPERM))

    rows, rt = load_rows(inputs)
    print(f"S19A {S19A[0]} SHA-256 {S19A[1]} verified")
    print("\n== Row exclusions (first failing rule) ==")
    for k, v in rt.items():
        print(f"  {k}: {v}")
    targets, tt = build_targets(rows)
    print("\n== Series and targets ==")
    for k, v in tt.items():
        print(f"  {k}: {v}")

    print("\n== Targets and role changes by date and tag ==")
    by = {}
    for t in targets:
        k = (t["date"], t["tag"])
        by.setdefault(k, [0, 0])
        by[k][0] += 1
        by[k][1] += int(t["y"])
    dates = sorted({t["date"] for t in targets})
    for d in dates:
        nd = sum(v[0] for k, v in by.items() if k[0] == d)
        sd = sum(v[1] for k, v in by.items() if k[0] == d)
        print(f"  {d}: targets {nd}, role changes {sd}")
        for k in sorted(k for k in by if k[0] == d):
            print(f"      {k[1]}: targets {by[k][0]}, role changes {by[k][1]}")
    print(f"  total: {len(targets)} targets, {sum(int(t['y']) for t in targets)} role changes, "
          f"{len(dates)} dates")

    # All targets (reported, not deciding)
    full = run(targets, 0.10, 0.90, support=False)
    sf = print_comparison("All targets (G_full, not deciding)", full,
                          "none (lo/hi shown are the fold's 10/90 limits)")
    if sf["G"]:
        sc = [r for r in full if r["scored"]]
        outside = sum(r["outside_gain"] for r in sc) / len(sc)
        print(f"part of G_full from held-out targets outside common support = {f6(outside)}; "
              f"share = {f6(outside / sf['G'])}")

    # Primary
    prim = run(targets, 0.10, 0.90, support=True, keep_perm=True)
    sp = print_comparison("PRIMARY: common support 10th-90th percentiles", prim,
                          "lo = max of 10th pct by outcome, hi = min of 90th pct (training only)")
    perm = permutation(prim, nperm)
    ge = sum(1 for g in perm if g >= sp["G"])
    pval = ge / len(perm)
    perm_sorted = sorted(perm)
    print(f"\npermutations: {len(perm)}; G >= observed in {ge}; p = {f6(pval)}")
    print(f"null G: mean {f6(sum(perm) / len(perm))}, 95th pct {f6(quantile(perm_sorted, 0.95))}, "
          f"max {f6(perm_sorted[-1])}")

    # Sensitivities
    print("\n######## Sensitivity checks (not deciding) ########")
    s1 = print_comparison(f"Sensitivity: without {BIG} (removed from training and scoring)",
                          run([t for t in targets if t["date"] != BIG], 0.10, 0.90, True),
                          "10/90")
    s2 = print_comparison("Sensitivity: common support 5th-95th percentiles",
                          run(targets, 0.05, 0.95, True), "5/95")
    best = {}
    for d in dates:
        tags = sorted((k[1] for k in by if k[0] == d), key=lambda tg: (-by[(d, tg)][0], tg))
        best[d] = tags[0]
    print("\none tag per date: " + ", ".join(f"{d} {best[d]}" for d in dates))
    s3 = print_comparison("Sensitivity: one tag per date (most targets)",
                          run([t for t in targets if t["tag"] == best[t["date"]]], 0.10, 0.90, True),
                          "10/90")
    print("\nSensitivity: sign of the pause coefficient in each primary fold")
    for r in prim:
        sign = "n/a" if r["coef"] is None else ("+" if r["coef"] > 0 else "-")
        print(f"  {r['date']}: {sign} ({f6(r['coef'])}){'' if r['scored'] else '  [not scored]'}")

    # Decision
    print("\n######## Decision (frozen rules, primary comparison) ########")
    n = sp["scored"]
    c0 = n >= 6
    c1 = sp["G"] is not None and sp["G"] >= 0.005
    c2 = 3 * sp["wins"] >= 2 * n and n > 0
    c3 = pval <= 0.05
    c4 = bool(sp["loo"]) and all(g is not None and g > 0 for _, g in sp["loo"])
    print(f"  scored dates >= 6: {n} -> {'pass' if c0 else 'FAIL'}")
    print(f"  G >= 0.005: G = {f6(sp['G'])} -> {'pass' if c1 else 'FAIL'}")
    print(f"  M1 better on >= 2/3 of scored dates: {sp['wins']} of {n} -> {'pass' if c2 else 'FAIL'}")
    print(f"  permutation p <= 0.05: p = {f6(pval)} -> {'pass' if c3 else 'FAIL'}")
    mloo = min((g for _, g in sp["loo"]), default=None)
    print(f"  G > 0 without any single scored date: min = {f6(mloo)} -> {'pass' if c4 else 'FAIL'}")
    if not c0:
        verdict = "INCONCLUSIVE"
    elif c1 and c2 and c3 and c4:
        verdict = "SUPPORTED"
    else:
        verdict = "FAILED"
    print(f"  VERDICT: {verdict}")
    _ = (s1, s2, s3)


if __name__ == "__main__":
    main()
