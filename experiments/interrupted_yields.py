"""T-NEW: Does an interrupted whale wait longer before its next coda? See interrupted-yields-plan.md.

Usage: python3 -I experiments/interrupted_yields.py PATH/sperm-whale-dialogues.csv [--counts] [--cases]
Needs NumPy. Reads the pinned S01 CSV only; nothing is downloaded or written.
Corrected after review on 2026-12-22. The version frozen with the plan is this file at 4962701c1;
its score stays in the report beside the corrected one.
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
REC_START = False  # sensitivity: tell the baseline how long the recording has been annotated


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


def context(calls, c, at=None):
    """Other-role history and the caller's own recent rate before c, measured at time `at` (default: c's start)."""
    at = c["start"] if at is None else at
    prior = [o["start"] for o in others_of(calls, c) if o["start"] < c["start"]]
    age = min(60.0, at - calls[0]["start"])
    since = min(60.0, at - max(prior)) if prior else age if REC_START else 60.0
    own = sum(1 for o in calls if o["role"] == c["role"] and at - 30 <= o["start"] < c["start"])
    known = [float(bool(prior)), math.log1p(age)] if REC_START else []
    return [math.log1p(since), sum(1 for t in prior if t >= at - 30), own] + known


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


def build(calls, freq, counts):
    last = max(c["start"] for c in calls)
    seen, out = set(), []
    for c in calls:
        counts["calls"] += 1
        if not valid(c, LEAST):
            counts["short or invalid gaps"] += 1
            continue
        near = [o for o in others_of(calls, c) if o["start"] < c["start"] <= o["end"] + 2.0]
        if not near:
            counts["no recipient coda just before"] += 1
            continue
        r = near[-1]
        if r["row"] in seen:
            counts["recipient already used"] += 1
            continue
        seen.add(r["row"])
        rp = previous(calls, r, r["role"])
        nxt = [o for o in calls if o["role"] == r["role"] and o["start"] > r["start"]]
        if rp is None or not valid(r, LEAST):
            counts["no recipient history"] += 1
            continue
        if nxt and nxt[0]["start"] <= c["start"]:
            counts["recipient already continued"] += 1
            continue
        i0 = r["start"] - rp["start"]
        again = bool(nxt) and nxt[0]["start"] - r["start"] <= 60
        if again:
            y = float(nxt[0]["start"] - r["start"] > i0)
        elif r["start"] + 60 <= last:
            y = 1.0  # no next coda is annotated within 60 s; the sensitivity below abstains here
        else:
            counts["annotation ends too early"] += 1
            continue
        t, heard = r["start"], 1  # R's clicks up to C's onset; its later clicks are not known yet
        for g in r["gaps"]:
            t += g
            heard += t <= c["start"]
        out.append(dict(followed=again, row=c["row"], rec=c["rec"], role=c["role"], clicks=c["n"], tag=c["tag"],
                        k=n_class(heard), f=float(c["start"] <= r["end"]), y=y,
                        base=[math.log(i0), math.log1p(c["start"] - r["start"])] + context(calls, r, c["start"])
                        + classes(n_class(heard))))
    return out


JOIN = lambda raw, cs: raw  # caller part of the cue + recipient history -> cue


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


def cue_values(cs, order=None):
    """The cue of each case. `order` reassigns the caller's part and leaves the recipient's history in place."""
    raw = np.array([c["f"] for c in cs], dtype=float)
    return JOIN(raw if order is None else raw[order], cs)


def losses(cs, train, test, f=None):
    """Per-case loss on `test` after fitting on `train`: baseline if f is None, else baseline plus cue."""
    if KIND == "multiclass":
        g = np.zeros(len(cs), dtype=int) if f is None else f.astype(int)
        pr = table([(cs[i]["base"][0], g[i], cs[i]["y"]) for i in train], f is not None)
        return np.array([((pr(cs[i]["base"][0], g[i]) - np.eye(5)[cs[i]["y"]]) ** 2).sum() for i in test])
    X = np.array([c["base"] for c in cs])
    if f is not None:
        X = np.column_stack([X, f])
    y = np.array([c["y"] for c in cs], dtype=float)
    return (fit(X[train], y[train])[0](X[test]) - y[test]) ** 2


def folds(views):
    """One fold per development date: cases, split and baseline losses. views[t] holds the cases used when t is held out."""
    out = {}
    for t, cs in views.items():
        tag = np.array([c["tag"] for c in cs])
        tr, te = np.flatnonzero(tag != t), np.flatnonzero(tag == t)
        if len(te):
            out[t] = (cs, tr, te, losses(cs, tr, te))
    return out


def lodo(fs, order=None):
    return {t: (b.mean(), losses(cs, tr, te, cue_values(cs, order)).mean(), len(te), outcome_sum(cs, te))
            for t, (cs, tr, te, b) in fs.items()}


def outcome_sum(cs, idx):
    ys = [cs[i]["y"] for i in idx]
    return f"{np.mean(ys):.3f}" if KIND != "binary" else f"{int(sum(ys))}"


def shuffle(cs, rng):
    """Permute the caller's cue within date and stratum."""
    order, groups = np.arange(len(cs)), defaultdict(list)
    for i, c in enumerate(cs):
        groups[(c["tag"], c["k"])].append(i)
    for idx in groups.values():
        order[idx] = rng.permutation(idx)
    return order


def rotate(cs, rng):
    """Shift each caller's cue sequence within its recording, so serial dependence, recording and role are kept."""
    order, groups = np.arange(len(cs)), defaultdict(list)
    for i, c in enumerate(cs):
        groups[(c["rec"], c["role"])].append(i)
    for idx in groups.values():
        order[idx] = np.roll(idx, rng.integers(len(idx)))
    return order


def mean_gain(res):
    return float(np.mean([b - a for b, a, _, _ in res.values()]))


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
    A = np.column_stack([np.array([c["base"] for c in cs]), cue_values(cs)])
    return float(fit(A, np.array([c["y"] for c in cs], dtype=float))[1][-1])


def null_p(fs, cs, gain, draw, seed=SEED):
    rng = np.random.default_rng(seed)
    null = np.array([mean_gain(lodo(fs, draw(cs, rng))) for _ in range(PERMUTATIONS)])
    return (1 + int((null >= gain).sum())) / (PERMUTATIONS + 1), null


def variant(name, views, cs):
    """One sensitivity line: same rule on changed cases or baseline."""
    fs = folds(views)
    res = lodo(fs)
    g = [b - a for b, a, _, _ in res.values()]
    p = null_p(fs, cs, np.mean(g), shuffle)[0]
    print(f"sensitivity, {name}: {len(cs)} cases, gain {np.mean(g):+.5f} on {sum(x > 0 for x in g)}/{len(g)} dates, "
          f"coefficient {coefficient(cs):+.4f}, shuffle p = {p:.4f}")


def examples(fs):
    """Held-out cases where adding the cue hurt and helped the forecast most, at most one per date."""
    rows = []
    for t, (cs, tr, te, b) in fs.items():
        new = losses(cs, tr, te, cue_values(cs))
        f = cue_values(cs)
        rows += [(float(b[j] - new[j]), t, cs[i], float(f[i]), float(b[j]), float(new[j])) for j, i in enumerate(te)]
    for label, sign in (("hurt", 1), ("helped", -1)):
        used = set()
        for d, t, c, f, old, new in sorted(rows, key=lambda r: sign * r[0]):
            if t not in used and len(used) < 3:
                used.add(t)
                print(f"example, cue {label}: row {c['row']} ({t}, role {c['role']}, {c['clicks']} clicks) "
                      f"cue {f:+.3f}, outcome {c['y']:.3f}, loss {old:.4f} to {new:.4f}, change {-d:+.4f}")


def collect(recs, tags, freq, counts):
    cs = []
    for rec, calls in sorted(recs.items()):
        if rec[:6] in tags:
            cs += build(calls, freq(rec[:6]), counts)
    counts["eligible"] = len(cs)
    return cs


def views_of(recs, freq, dev):
    return dict.fromkeys(DEV, dev)


def main():
    global REC_START
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--cases", action="store_true")
    a = ap.parse_args()
    recs = read(a.csv)
    freq = frequencies(recs)
    counts = {"development": Counter(), "later": Counter()}
    dev = collect(recs, DEV, freq, counts["development"])
    later = collect(recs, LATER, freq, counts["later"])
    for name, n in counts.items():
        print(f"{name} counts: {dict(sorted(n.items()))}")
    if a.counts:
        return
    fs = folds(views_of(recs, freq, dev))
    gain, per = report("Leave one development date out", lodo(fs))
    drops = [np.mean(per[:i] + per[i + 1:]) for i in range(len(per))]
    print(f"drop-each-date equal-date gain: {min(drops):+.5f} to {max(drops):+.5f}")
    coef = coefficient(dev)
    print(f"pooled coefficient on the cue (expected sign {DIRECTION:+d}): {coef:+.4f}")
    p, null = null_p(fs, dev, gain, shuffle)
    print(f"shuffled cue: median gain {np.median(null):+.5f}, 95th pct {np.quantile(null, .95):+.5f}; "
          f"p = {p:.4f} (Bonferroni threshold {0.05 / TESTS:.4f})")
    pr, null = null_p(fs, dev, gain, rotate)
    print(f"cue rotated within recording and caller: median gain {np.median(null):+.5f}, "
          f"95th pct {np.quantile(null, .95):+.5f}; p = {pr:.4f}")
    sign_ok = KIND == "multiclass" or coef * DIRECTION > 0
    if gain > 0 and sum(x > 0 for x in per) >= 5 and sign_ok and max(p, pr) <= 0.05 / TESTS:
        verdict = "SUPPORT"
    elif gain <= 0 or not sign_ok:
        verdict = "FAIL"
    else:
        verdict = "INCONCLUSIVE"
    print(f"verdict: {verdict}")
    examples(fs)
    cs = [c for c in dev if c["followed"]]
    variant("only recipients with a next coda marked within 60 s", dict.fromkeys(DEV, cs), cs)
    if KIND != "multiclass":
        REC_START = True
        cs = collect(recs, DEV, freq, Counter())
        variant("baseline knows when the recording's marks began", views_of(recs, freq, cs), cs)
        REC_START = False
    res = {}
    for t in LATER:
        te = [c for c in later if c["tag"] == t]
        if te:
            both, n = dev + te, len(dev)
            idx, new = np.arange(n), np.arange(n, n + len(te))
            res[t] = (losses(both, idx, new).mean(), losses(both, idx, new, cue_values(both)).mean(),
                      len(te), outcome_sum(te, range(len(te))))
    report("Development rule on later dates", res)
    if a.cases:
        print("\nrow,tag,cue,outcome")
        for c, f in zip(dev + later, cue_values(dev + later)):
            print(f"{c['row']},{c['tag']},{f:.4f},{c['y']}")


if __name__ == "__main__":
    main()
