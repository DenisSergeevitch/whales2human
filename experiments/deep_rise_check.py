"""Independent check of experiments/deep_rise.py, written from the plan alone.

Same selection, features, outcome and model (L2 logistic, lambda 1, intercept
unpenalized, training-fold standardization with population SD, leave one date out).
Different code path: pure-Python lists, bisect time searches, explicit five-sample
medians and a Newton solver with Gaussian elimination. SciPy is used only to read
the .mat files.

    python -I experiments/deep_rise_check.py "$D"

After the frozen 13-tag sets it prints a post hoc extension (added after review
of PR #362): the three tags unavailable at first scoring (061b, 085a, 114b)
alone, and all 16 tags on the frozen 50 m / 120 s rules. A second post hoc
step adds 097a, 114a and 115b (no local file at first scoring either) and
prints all 19 tags.
"""
import bisect
import csv
import hashlib
import math
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

from scipy.io import loadmat

TAGS = "106a 106b 119a 119b 078a 078b 078c 090a 090b 091a 091b 100a 100b".split()
ADDED = "061b 085a 114b".split()   # post hoc: unavailable at first scoring
ADDED2 = "097a 114a 115b".split()  # post hoc, after the @siriusfreak recount; no W02 flags
# Raw W02 release flags; coverage ends MARGIN s before each (scorer reading).
# A post hoc sensitivity also uses margin 0 (listed values taken as the cut).
MARGIN = 30
RELEASE = dict(zip("106a 106b 119a 119b 078a 090b 061b 085a 114b".split(),
                   (30655, 32175, 33470, 31620, 35600, 32485, 26830, 34260, 23390)))


def verify(root, rel):
    want = {}
    for line in (Path(__file__).parent / "inputs.sha256").read_text().splitlines():
        h, p = line.split()
        want[p] = h
    data = (root / rel).read_bytes()
    assert hashlib.sha256(data).hexdigest() == want[rel], rel
    return root / rel


def read_rows(root):
    out = []
    with open(verify(root, "S01/sperm-whale-dialogues.csv"), encoding="utf-8-sig", newline="") as f:
        for num, r in enumerate(csv.DictReader(f), start=2):
            n = int(r["nClicks"])
            g = [Fraction(r["ICI%d" % j]) for j in range(1, n)]
            clicks = [Fraction(r["TsTo"])]
            for x in g:
                clicks.append(clicks[-1] + x)
            out.append({"num": num, "tag": r["REC"][2:6], "who": int(r["Whale"]),
                        "gaps": g, "first": clicks[0], "last": clicks[-1]})
    return out


def read_dates(root):
    codadate = {}
    with open(verify(root, "S01/DominicaCodas.csv"), encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            parts = r["Date"].strip().replace("-", "/").split("/")
            codadate[r["codaNUM2018"]] = (int(parts[2]), int(parts[1]), int(parts[0]))
    per = defaultdict(set)
    with open(verify(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv"), encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["codaNUM2018"] in codadate:
                per[r["Tag"][2:]].add(codadate[r["codaNUM2018"]])
    return {t: min(v) for t, v in per.items() if len(v) == 1}


def duplicates(rows, dates):
    tol = Fraction(2, 1000)
    w = [r for r in rows if r["who"] == 1 and r["tag"] in dates]
    bad = set()
    for a in range(len(w)):
        for b in range(a + 1, len(w)):
            x, y = w[a], w[b]
            if x["tag"] == y["tag"] or dates[x["tag"]] != dates[y["tag"]] or len(x["gaps"]) != len(y["gaps"]):
                continue
            if all(abs(p - q) <= tol for p, q in zip(x["gaps"], y["gaps"])):
                bad.add(x["num"])
                bad.add(y["num"])
    return bad


class Depth:
    def __init__(self, p):
        self.p = list(map(float, p))
        self.p[0] = self.p[1]
        self.cache = {}

    def __len__(self):
        return len(self.p)

    def __getitem__(self, i):
        if i < 4:
            return float("nan")
        if i not in self.cache:
            self.cache[i] = sorted(self.p[i - 4:i + 1])[2]
        return self.cache[i]


def last_index(d, tag, margin=MARGIN):
    n = len(d)
    e = n
    if tag in RELEASE:
        e = min(e, 10 * (RELEASE[tag] - margin))
    j = n - 1
    if d[j] <= 10:
        while j > 0 and d[j - 1] <= 10:
            j -= 1
        e = min(e, j)
    return e


def count_in(sorted_ends, lo, hi):
    """Number of values v with lo < v <= hi."""
    return bisect.bisect_right(sorted_ends, hi) - bisect.bisect_right(sorted_ends, lo)


def cases_for(tag, d, e, rows, bad, deep, hist):
    mine = [r for r in rows if r["tag"] == tag]
    ok_rows = [r for r in mine if r["num"] not in bad]
    any_end = sorted(r["last"] for r in ok_rows)
    own_end = sorted(r["last"] for r in ok_rows if r["who"] == 1)
    oth_end = sorted(r["last"] for r in ok_rows if r["who"] != 1)
    flagged = [(r["first"], r["last"]) for r in mine if r["num"] in bad]
    out, why = [], defaultdict(int)
    t = 0
    while 10 * t < len(d):
        i = 10 * t   # t is an integer, so floor(10 t) = 10 t exactly
        if i < 304 or i + 600 >= e:
            why["coverage"] += 1
        elif not (d[i] == d[i]) or d[i] < deep:
            why["shallow"] += 1
        elif (d[i] - d[i - 300]) / 30 < -0.1:
            why["rising"] += 1
        elif count_in(any_end, t - hist, t) == 0:
            why["no recent annotation"] += 1
        elif any(a <= t and b >= t - hist for a, b in flagged):
            why["duplicate"] += 1
        else:
            why["retained"] += 1
            future = min(d[j] for j in range(i + 1, i + 601))
            out.append({"t": t, "x": [d[i] / 100, (d[i] - d[i - 300]) / 30, (d[i] - d[i - 100]) / 10,
                                      1.0 if count_in(own_end, t - 30, t) else 0.0],
                        "cue": 1.0 if count_in(oth_end, t - 30, t) else 0.0,
                        "y": 1.0 if future <= d[i] - 10 else 0.0})
        t += 10
    return out, why


def coda_audit(tag, d, e, rows, bad):
    """Post hoc (after review of PR #362): wearer state at each unflagged coda's own
    first and last click, index floor(10 t), deep (>= 50 m) and 304 <= i < e."""
    c = defaultdict(int)
    for r in rows:
        if r["tag"] != tag or r["num"] in bad:
            continue
        for key in ("last", "first"):
            i = math.floor(10 * r[key])
            if i < 304 or i >= e or not (d[i] == d[i]) or d[i] < 50:
                continue
            v = (d[i] - d[i - 300]) / 30
            s = "rising" if v < -0.1 else ("level" if v <= 0.3 else "descending")
            c[(key, s, "own" if r["who"] == 1 else "other")] += 1
    return c


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[r]] for r, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[r][n] / M[r][r] for r in range(n)]


def logistic(X, y, lam=1.0):
    m = len(X[0])
    w = [0.0] * m
    for _ in range(200):
        p = [1 / (1 + math.exp(-sum(a * b for a, b in zip(x, w)))) for x in X]
        g = [sum((p[r] - y[r]) * X[r][j] for r in range(len(X))) + (lam * w[j] if j else 0) for j in range(m)]
        H = [[sum(p[r] * (1 - p[r]) * X[r][j] * X[r][k] for r in range(len(X))) + (lam if j == k and j else 0)
              for k in range(m)] for j in range(m)]
        s = solve(H, g)
        w = [a - b for a, b in zip(w, s)]
        if math.sqrt(sum(v * v for v in s)) < 1e-12:
            break
    return w


def standardize(train, test):
    m = len(train[0])
    mu = [sum(r[j] for r in train) / len(train) for j in range(m)]
    sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in train) / len(train)) or 1.0 for j in range(m)]
    f = lambda rows: [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(m)] for r in rows]
    return f(train), f(test)


def brier_by_date(cases):
    out = {}
    for dd in sorted({c["date"] for c in cases}):
        tr = [c for c in cases if c["date"] != dd]
        te = [c for c in cases if c["date"] == dd]
        res = []
        for withcue in (False, True):
            feat = lambda c: c["x"] + ([c["cue"]] if withcue else [])
            Xtr, Xte = standardize([feat(c) for c in tr], [feat(c) for c in te])
            w = logistic(Xtr, [c["y"] for c in tr])
            pr = [1 / (1 + math.exp(-sum(a * b for a, b in zip(x, w)))) for x in Xte]
            res.append(sum((q - c["y"]) ** 2 for q, c in zip(pr, te)) / len(te))
        out[dd] = res[0] - res[1]
    return out


def gate(cases):
    """Pre-rotation decision from the plan, plus the post hoc direction check added
    after review of PR #362: the plan predicts MORE rises after a coda, so a positive
    Brier gain with a lower rise rate after the cue is refuted, never supported.
    This checker does not run rotations; a case that passes every step here still
    needs the scorer's rotation null."""
    gains = brier_by_date(cases)
    sc, diffs = [], []
    for dd in sorted(gains):
        g = [c for c in cases if c["date"] == dd]
        cue = [c for c in g if c["cue"]]
        non = [c for c in g if not c["cue"]]
        ny = sum(c["y"] for c in g)
        if len(cue) >= 5 and len(non) >= 5 and 0 < ny < len(g):
            sc.append(dd)
            diffs.append(sum(c["y"] for c in cue) / len(cue) - sum(c["y"] for c in non) / len(non))
    if len(sc) < 3:
        return "evidence gap", sc, None
    eq = sum(gains[dd] for dd in sc) / len(sc)
    wins = sum(gains[dd] > 0 for dd in sc)
    if eq <= 0 or 2 * wins <= len(sc):
        return "refuted", sc, eq
    if sum(diffs) / len(diffs) <= 0:
        return "refuted (opposite direction)", sc, eq
    return "passes pre-rotation steps (rotation null in the scorer decides)", sc, eq


def self_test():
    # Three dates, 10 cue and 10 non-cue cases each; 0/10 rises after the cue, 10/10 without.
    syn = [{"date": "2015-01-0%d" % dd, "x": [1.0, 0.0, 0.0, 0.0], "cue": float(j < 10),
            "y": float(j >= 10)} for dd in (1, 2, 3) for j in range(20)]
    verdict, sc, eq = gate(syn)
    assert len(sc) == 3 and abs(eq - 0.24562090) < 1e-7 and verdict == "refuted (opposite direction)", (verdict, eq)
    fwd = [dict(c, y=1.0 - c["y"]) for c in syn]
    verdict, sc, eq = gate(fwd)
    assert eq > 0 and verdict.startswith("passes"), (verdict, eq)
    print("checker self-test ok (reverse-direction synthetic case is refuted)")


def main(root):
    self_test()
    rows = read_rows(root)
    dates = read_dates(root)
    bad = duplicates(rows, dates)
    print("flagged role-1 duplicates:", len(bad))
    runs = [("frozen 13 tags", TAGS, 50, 120, MARGIN), ("frozen 13 tags", TAGS, 20, 300, MARGIN),
            ("POST HOC added tags", ADDED, 50, 120, MARGIN), ("POST HOC all 16 tags", TAGS + ADDED, 50, 120, MARGIN),
            ("POST HOC literal coverage (margin 0 s), frozen 13 tags", TAGS, 50, 120, 0),
            ("POST HOC literal coverage (margin 0 s), all 16 tags", TAGS + ADDED, 50, 120, 0),
            ("POST HOC added tags 097a 114a 115b", ADDED2, 50, 120, MARGIN),
            ("POST HOC all 19 tags", TAGS + ADDED + ADDED2, 50, 120, MARGIN),
            ("POST HOC literal coverage (margin 0 s), all 19 tags", TAGS + ADDED + ADDED2, 50, 120, 0)]
    for name, tags, deep, hist, margin in runs:
        allc, tot, aud = [], defaultdict(int), defaultdict(int)
        for tag in tags:
            y, mth, dy = dates[tag]
            m = loadmat(verify(root, "S06/sw%02d_%sprh10.mat" % (y % 100, tag)), squeeze_me=True, variable_names=["p"])
            d = Depth(m["p"])
            cs, why = cases_for(tag, d, last_index(d, tag, margin), rows, bad, deep, hist)
            if deep == 50 and hist == 120 and margin == MARGIN:
                for k_, v in coda_audit(tag, d, last_index(d, tag, margin), rows, bad).items():
                    aud[k_] += v
            for c in cs:
                c["date"] = "%04d-%02d-%02d" % dates[tag]
            allc += cs
            for k_, v in why.items():
                tot[k_] += v
        print(f"\n{name}, depth >= {deep} m, window {hist} s:", dict(tot), "total", sum(tot.values()))
        print("  retained", len(allc), "cue", int(sum(c["cue"] for c in allc)), "rise", int(sum(c["y"] for c in allc)),
              "rise|cue", int(sum(c["y"] for c in allc if c["cue"])),
              "rise|none", int(sum(c["y"] for c in allc if not c["cue"])),
              "no-cue", int(sum(1 for c in allc if not c["cue"])))
        level = [c for c in allc if -0.1 <= c["x"][1] <= 0.3]
        print("  level", len(level), "level with cue", int(sum(c["cue"] for c in level)),
              "rises after cue", int(sum(c["y"] for c in allc if c["cue"])),
              "rises from level", int(sum(c["y"] for c in level)))
        if aud:
            for key in ("last", "first"):
                print(f"  POST HOC coda-time audit at {key} click:",
                      ", ".join(f"{st} {aud[(key, st, 'other')] + aud[(key, st, 'own')]}"
                                f" (other {aud[(key, st, 'other')]})" for st in ("rising", "level", "descending")))
        if allc:
            v = [c["x"][1] for c in allc]
            print(f"  retained v30 range {min(v):+.3f} to {max(v):+.3f}")
        for dd, g in brier_by_date(allc).items():
            print(f"  check {dd} gain {g:+.12f}")
        if deep == 50 and hist == 120:
            verdict, sc, _ = gate(allc)
            print(f"  scorable dates {len(sc)}; gate: {verdict}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
