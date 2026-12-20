"""T-NEW: When a whale repeats its own coda type, does the other stay with its type too? See steady-caller-plan.md.

Usage: python3 -I experiments/steady_caller.py PATH/sperm-whale-dialogues.csv [--counts] [--power] [--cases]
Needs NumPy. Reads the pinned S01 CSV only; nothing is downloaded or written.
--counts prints eligibility counts only, without outcomes.
"""
import argparse
import csv
import math
from bisect import bisect_left
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
               "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
LATER = "sw091b sw097a sw100b sw115b sw133b sw134a".split()
TESTS = 21  # T-240 plus the twenty hypotheses of this series, all on the same dates
PERMUTATIONS, SEED, RIDGE = 1000, 20261220, 1.0


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Expected the pinned S01 dialogue CSV from SOURCES.md")
    recs = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row, d in enumerate(csv.DictReader(f), 2):
            n = int(d["nClicks"])
            gaps = [float(d[f"ICI{k}"]) for k in range(1, n)]
            start = float(d["TsTo"])
            recs[d["REC"]].append(dict(row=row, rec=d["REC"], tag=d["REC"][:6], role=d["Whale"], n=n,
                                       gaps=gaps, start=start, end=start + sum(gaps), dur=sum(gaps)))
    for calls in recs.values():
        calls.sort(key=lambda c: (c["start"], c["row"]))
    return recs


def valid(c, least=3):
    return c["n"] >= least and all(0 < g <= 1.0 for g in c["gaps"])


def n_class(n):
    return 0 if n <= 3 else 1 if n == 4 else 2 if n == 5 else 3 if n <= 9 else 4


def classes(k):
    return [float(k == j) for j in range(5)]


def tempo(c):
    return math.log(c["dur"] / (c["n"] - 1))


def cv(c):
    g = np.array(c["gaps"])
    return float(g.std() / g.mean())


def slowdown(c):
    return math.log(c["gaps"][-1] / median(c["gaps"][:-1]))


def others_of(calls, c):
    return [o for o in calls if o["role"] != c["role"]]


def busy(calls, c):
    """Another role started during c or is still calling at its end."""
    return any(c["start"] <= o["start"] <= c["end"] or o["start"] < c["end"] < o["end"] for o in others_of(calls, c))


def context(calls, c):
    """Information available at c's end: other-role history and the caller's own recent rate."""
    prior = [o["start"] for o in others_of(calls, c) if o["start"] < c["start"]]
    since = min(60.0, c["start"] - max(prior)) if prior else 60.0
    own = sum(1 for o in calls if o["role"] == c["role"] and c["start"] - 30 <= o["start"] < c["start"])
    return [math.log1p(since), sum(1 for t in prior if t >= c["start"] - 30), own]


def other_starts(calls, c, lo, hi):
    return any(lo < o["start"] <= hi for o in others_of(calls, c))


def previous(calls, c, role, within=60.0, before=None):
    before = c["start"] if before is None else before
    prev = [o for o in calls if o["role"] == role and before - within <= o["start"] < before and o is not c]
    return prev[-1] if prev else None


def reply(calls, c, within=10.0):
    """First coda by another role starting after c ends, within `within` seconds."""
    nxt = [o for o in others_of(calls, c) if c["end"] < o["start"] <= c["end"] + within]
    return nxt[0] if nxt else None


def frequencies(recs):
    """Share of each click count per development tag, for leave-own-date-out rarity."""
    per = defaultdict(Counter)
    for calls in recs.values():
        if calls[0]["tag"] in DEV:
            for c in calls:
                per[c["tag"]][c["n"]] += 1

    def freq(tag):
        tot = Counter()
        for t, cnt in per.items():
            if t != tag:
                tot.update(cnt)
        total = sum(tot.values())
        return lambda n: (tot[n] + 1) / (total + 1)
    return freq


# ---------------------------------------------------------------- hypothesis
KIND, DIRECTION, LEAST = 'binary', 1, 3

def pair(calls, c, counts):
    """The reply R (first other-role coda within 10 s of c's end) and R's own last coda before c."""
    if not valid(c, LEAST):
        counts["short or invalid gaps"] += 1
        return None
    if busy(calls, c):
        counts["other voice already calling"] += 1
        return None
    r = reply(calls, c)
    if r is None:
        counts["no reply within 10 s"] += 1
        return None
    rl = previous(calls, c, r["role"])
    if rl is None or not valid(rl, LEAST) or not valid(r, LEAST):
        counts["no valid recipient history or reply"] += 1
        return None
    return r, rl


def reply_context(calls, c, r):
    return context(calls, c) + [math.log(r["start"] - c["end"])]


def build(calls, freq, counts):
    out = []
    for c in calls:
        counts["calls"] += 1
        got = pair(calls, c, counts)
        if not got:
            continue
        r, rl = got
        cp = previous(calls, c, c["role"])
        if cp is None:
            counts["no caller history"] += 1
            continue
        rp = previous(calls, rl, rl["role"], before=rl["start"])
        own = [float(rl["n"] == rp["n"]) if rp else 0.5, float(rp is None)]
        out.append(dict(row=c["row"], tag=c["tag"], k=n_class(c["n"]), f=float(c["n"] == cp["n"]),
                        y=float(r["n"] == rl["n"]), base=own + classes(n_class(rl["n"])) + reply_context(calls, c, r)))
    return out

# ---------------------------------------------------------------- models


def standardize(X, ref):
    mu, sd = ref.mean(0), ref.std(0)
    sd[sd == 0] = 1
    return np.column_stack([np.ones(len(X)), (X - mu) / sd]), sd


def fit(X, y):
    Z, sd = standardize(X, X)
    pen = np.full(Z.shape[1], RIDGE)
    pen[0] = 0
    if KIND == "binary":
        w = np.zeros(Z.shape[1])
        for _ in range(60):
            p = 1 / (1 + np.exp(-Z @ w))
            H = Z.T @ (Z * (p * (1 - p))[:, None]) + np.diag(pen)
            step = np.linalg.solve(H, Z.T @ (y - p) - pen * w)
            w += step
            if np.abs(step).max() < 1e-10:
                break
        link = lambda v: 1 / (1 + np.exp(-v))
    else:
        w = np.linalg.solve(Z.T @ Z + np.diag(pen), Z.T @ y)
        link = lambda v: v
    return (lambda Xn: link(standardize(Xn, X)[0] @ w)), w[1:] / sd


def table(rows, test):
    """Multiclass: smoothed transition tables. Baseline uses the recipient's last class only."""
    base = defaultdict(lambda: np.ones(5))
    joint = defaultdict(lambda: np.zeros(5))
    for b, f, y in rows:
        base[b][y] += 1
        joint[(b, f)][y] += 1

    def predict(b, f):
        pb = base[b] / base[b].sum()
        if not test:
            return pb
        j = joint[(b, f)]
        return (j + 5 * pb) / (j.sum() + 5)
    return predict


def loss(cs, train, test, f):
    """Mean loss of baseline and test model on `test` after fitting on `train` (index arrays)."""
    if KIND == "multiclass":
        out = []
        for use in (False, True):
            pr = table([(cs[i]["base"][0], f[i], cs[i]["y"]) for i in train], use)
            out.append(np.mean([((pr(cs[i]["base"][0], f[i]) - np.eye(5)[cs[i]["y"]]) ** 2).sum() for i in test]))
        return out
    B = np.array([c["base"] for c in cs])
    A = np.column_stack([B, f])
    y = np.array([c["y"] for c in cs], dtype=float)
    pb = fit(B[train], y[train])[0](B[test])
    pa = fit(A[train], y[train])[0](A[test])
    return [np.mean((pb - y[test]) ** 2), np.mean((pa - y[test]) ** 2)]


def lodo(cs, f):
    tag = np.array([c["tag"] for c in cs])
    out = {}
    for t in DEV:
        te = np.flatnonzero(tag == t)
        if len(te):
            out[t] = (*loss(cs, np.flatnonzero(tag != t), te, f), len(te), outcome_sum(cs, te))
    return out


def outcome_sum(cs, idx):
    ys = [cs[i]["y"] for i in idx]
    return f"{np.mean(ys):.3f}" if KIND != "binary" else f"{int(sum(ys))}"


def shuffled(cs, rng):
    f = np.array([c["f"] for c in cs], dtype=float)
    groups = defaultdict(list)
    for i, c in enumerate(cs):
        groups[(c["tag"], c["k"])].append(i)
    for idx in groups.values():
        f[idx] = rng.permutation(f[idx])
    return f


def report(name, res):
    print(f"\n{name}\n{'tag':8}{'date':>12}{'cases':>7}{'outcome':>9}{'baseline':>10}{'with cue':>10}{'gain':>10}")
    for t, (b, a, n, k) in res.items():
        print(f"{t:8}{DEV.get(t, 'later'):>12}{n:>7}{k:>9}{b:>10.5f}{a:>10.5f}{b - a:>+10.5f}")
    g = [b - a for b, a, _, _ in res.values()]
    print(f"equal-date gain {np.mean(g):+.5f}; positive on {sum(x > 0 for x in g)}/{len(g)} dates")
    return float(np.mean(g)), g


def coefficient(cs):
    if KIND == "multiclass":
        return float("nan")
    B = np.array([c["base"] for c in cs])
    A = np.column_stack([B, [c["f"] for c in cs]])
    return float(fit(A, np.array([c["y"] for c in cs], dtype=float))[1][-1])


def gains_for(cs, f):
    return np.mean([b - a for b, a, _, _ in lodo(cs, f).values()])


def power(cs, threshold, runs=100):
    """Post hoc: plant an effect of known size on the baseline fit and apply the rule."""
    if KIND == "multiclass":
        print("power: not run for the multiclass table")
        return
    B = np.array([c["base"] for c in cs])
    y = np.array([c["y"] for c in cs], dtype=float)
    p0 = fit(B, y)[0](B)
    f = np.array([c["f"] for c in cs], dtype=float)
    z = (f - f.mean()) / (f.std() or 1)
    rng = np.random.default_rng(SEED + 1)
    sizes = (1.0, 1.5, 2.0) if KIND == "binary" else (0.0, 0.1, 0.2)
    for size in sizes:
        hits = 0
        for _ in range(runs):
            if KIND == "binary":
                lg = np.log(p0 / (1 - p0)) + DIRECTION * math.log(size) * z
                ys = (rng.random(len(cs)) < 1 / (1 + np.exp(-lg))).astype(float)
            else:
                ys = p0 + rng.permutation(y - p0) + DIRECTION * size * (y - p0).std() * z
            sim = [dict(c, y=v) for c, v in zip(cs, ys)]
            g = [b - a for b, a, _, _ in lodo(sim, f).values()]
            hits += np.mean(g) > threshold and sum(x > 0 for x in g) >= 5 and coefficient(sim) * DIRECTION > 0
        unit = "odds ratio" if KIND == "binary" else "residual SD"
        print(f"power: planted {unit} {size:.2f} per SD of cue -> SUPPORT in {hits}/{runs}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--power", action="store_true")
    ap.add_argument("--cases", action="store_true")
    a = ap.parse_args()
    recs = read(a.csv)
    freq = frequencies(recs)
    sets = {}
    for name, tags in (("development", DEV), ("later", set(LATER))):
        counts = Counter()
        cs = []
        for rec, calls in sorted(recs.items()):
            if rec[:6] in tags:
                cs += build(calls, freq(rec[:6]), counts)
        counts["eligible"] = len(cs)
        print(f"{name} counts: {dict(sorted(counts.items()))}")
        sets[name] = cs
    if a.counts:
        return
    dev = sets["development"]
    f = np.array([c["f"] for c in dev], dtype=float)
    gain, per = report("Leave one development date out", lodo(dev, f))
    drops = [np.mean(per[:i] + per[i + 1:]) for i in range(len(per))]
    print(f"drop-each-date equal-date gain: {min(drops):+.5f} to {max(drops):+.5f}")
    coef = coefficient(dev)
    print(f"pooled coefficient on the cue (expected sign {DIRECTION:+d}): {coef:+.4f}")
    rng = np.random.default_rng(SEED)
    null = np.array([gains_for(dev, shuffled(dev, rng)) for _ in range(PERMUTATIONS)])
    p = (1 + int((null >= gain).sum())) / (PERMUTATIONS + 1)
    cut = float(np.quantile(null, 1 - 0.05 / TESTS))
    print(f"shuffled cue: median gain {np.median(null):+.5f}, 95th pct {np.quantile(null, .95):+.5f}, "
          f"{1 - 0.05 / TESTS:.4f} quantile {cut:+.5f}; p = {p:.4f} (Bonferroni threshold {0.05 / TESTS:.4f})")
    sign_ok = KIND == "multiclass" or coef * DIRECTION > 0
    dates_ok = sum(x > 0 for x in per) >= 5
    if gain > 0 and dates_ok and sign_ok and p <= 0.05 / TESTS:
        verdict = "SUPPORT"
    elif gain <= 0 or not sign_ok:
        verdict = "FAIL"
    else:
        verdict = "INCONCLUSIVE"
    print(f"verdict: {verdict}")
    if a.power:
        power(dev, cut)
    later = sets["later"]
    if later:
        allidx = np.arange(len(dev))
        res = {}
        for t in LATER:
            te = [c for c in later if c["tag"] == t]
            if te:
                both = dev + te
                fb = np.array([c["f"] for c in both], dtype=float)
                res[t] = (*loss(both, allidx, np.arange(len(dev), len(both)), fb), len(te),
                          outcome_sum(te, range(len(te))))
        report("Frozen development rule on later dates", res)
    if a.cases:
        print("\nrow,tag,cue,outcome")
        for c in dev + later:
            print(f"{c['row']},{c['tag']},{c['f']:.4f},{c['y']}")


if __name__ == "__main__":
    main()
