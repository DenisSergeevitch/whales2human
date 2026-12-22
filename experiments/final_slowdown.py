"""T-240: retrospective comparison at annotated coda endings. Does the last gap help forecast another annotated start?

See final-slowdown-plan.md. A coda's end is known only from its complete annotation, so this is not a live forecast.

Usage: python3 -I experiments/final_slowdown.py PATH/sperm-whale-dialogues.csv [--horizon 2.0] [--cases]
Needs NumPy. Reads the pinned S01 CSV only; nothing is downloaded or written.
"""
import argparse
import csv
import math
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
               "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
LATER = "sw091b sw097a sw100b sw115b sw133b sw134a".split()
PERMUTATIONS, SEED, RIDGE = 200, 20261220, 1.0


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Expected the pinned S01 dialogue CSV from SOURCES.md")
    recs = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row, d in enumerate(csv.DictReader(f), 2):
            n = int(d["nClicks"])
            gaps = [float(d[f"ICI{k}"]) for k in range(1, n)]
            start = float(d["TsTo"])
            recs[d["REC"]].append(dict(row=row, rec=d["REC"], role=d["Whale"], n=n, gaps=gaps,
                                       start=start, end=start + sum(gaps)))
    return recs


def n_class(n):
    return 0 if n == 4 else 1 if n == 5 else 2 if n <= 9 else 3


def cases(recs, tags, horizon, counts, at_end=False, rec_start=False):
    """at_end and rec_start are sensitivities: history measured at the last click; baseline knows the recording's age."""
    out = []
    for rec, calls in sorted(recs.items()):
        if rec[:6] not in tags:
            continue
        last_onset = max(c["start"] for c in calls)
        for c in calls:
            counts["calls"] += 1
            if c["n"] < 4 or not all(0 < g <= 1.0 for g in c["gaps"]):
                counts["short or invalid gaps"] += 1
                continue
            others = [o for o in calls if o["role"] != c["role"]]
            if any(c["start"] <= o["start"] <= c["end"] or o["start"] < c["end"] < o["end"] for o in others):
                counts["other voice already calling"] += 1
                continue
            if c["end"] + horizon > last_onset:
                counts["annotation ends too early"] += 1
                continue
            prior = [o["start"] for o in others if o["start"] < c["start"]]
            at = c["end"] if at_end else c["start"]
            age = min(60.0, at - min(o["start"] for o in calls))
            since = min(60.0, at - max(prior)) if prior else age if rec_start else 60.0
            own = sum(1 for o in calls if o["role"] == c["role"] and at - 30 <= o["start"] < c["start"])
            y = any(c["end"] < o["start"] <= c["end"] + horizon for o in others)
            nxt_own = min((o["start"] for o in calls if o["role"] == c["role"] and o["start"] > c["end"]),
                          default=math.inf)
            k = n_class(c["n"])
            base = [math.log1p(since), sum(1 for t in prior if t >= at - 30), own,
                    math.log(c["end"] - c["start"]), *(float(k == j) for j in range(4))]
            if rec_start:
                base += [float(bool(prior)), math.log1p(age)]
            s = math.log(c["gaps"][-1] / median(c["gaps"][:-1]))
            out.append(dict(c, tag=rec[:6], y=float(y), base=base, s=s, k=k,
                            own_soon=nxt_own <= c["end"] + 2.0))
            counts["eligible"] += 1
    return out


def fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    w = np.zeros(Z.shape[1])
    pen = np.full(len(w), RIDGE)
    pen[0] = 0
    for _ in range(50):
        p = 1 / (1 + np.exp(-Z @ w))
        H = Z.T @ (Z * (p * (1 - p))[:, None]) + np.diag(pen)
        step = np.linalg.solve(H, Z.T @ (y - p) - pen * w)
        w += step
        if np.abs(step).max() < 1e-10:
            break
    return lambda Xn: 1 / (1 + np.exp(-(np.column_stack([np.ones(len(Xn)), (Xn - mu) / sd]) @ w))), w / np.r_[1, sd]


def design(cs, s=None):
    s = [c["s"] for c in cs] if s is None else s
    y = np.array([c["y"] for c in cs])
    B = np.array([c["base"] for c in cs])
    return B, np.column_stack([B, s]), y


def lodo(cs, s=None):
    """Brier gain (baseline - augmented) per held-out date."""
    gains = {}
    B, A, y = design(cs, s)
    tag = np.array([c["tag"] for c in cs])
    for t in sorted(set(tag)):
        tr, te = tag != t, tag == t
        pb, pa = fit(B[tr], y[tr])[0](B[te]), fit(A[tr], y[tr])[0](A[te])
        gains[t] = (np.mean((pb - y[te]) ** 2), np.mean((pa - y[te]) ** 2), int(te.sum()), int(y[te].sum()))
    return gains


def permuted(cs, rng):
    s = np.array([c["s"] for c in cs])
    groups = defaultdict(list)
    for i, c in enumerate(cs):
        groups[(c["tag"], c["k"])].append(i)
    for idx in groups.values():
        s[idx] = rng.permutation(s[idx])
    return s


def report(name, gains):
    print(f"\n{name}\n{'tag':8}{'date':>12}{'cases':>7}{'starts':>8}{'baseline':>10}{'with s':>10}{'gain':>10}")
    for t, (b, a, n, k) in gains.items():
        print(f"{t:8}{DEV.get(t, 'later'):>12}{n:>7}{k:>8}{b:>10.5f}{a:>10.5f}{b - a:>+10.5f}")
    g = [b - a for b, a, _, _ in gains.values()]
    print(f"equal-date gain {np.mean(g):+.5f}; positive on {sum(x > 0 for x in g)}/{len(g)} dates")
    return float(np.mean(g)), g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--horizon", type=float, default=2.0)
    ap.add_argument("--cases", action="store_true")
    a = ap.parse_args()
    recs = read(a.csv)
    counts = defaultdict(int)
    dev = cases(recs, DEV, a.horizon, counts)
    print(f"Horizon {a.horizon} s. Development counts: {dict(counts)}")
    gain, per = report("Leave one development date out", lodo(dev))
    drops = [np.mean(per[:i] + per[i + 1:]) for i in range(len(per))]
    print(f"drop-each-date equal-date gain: {min(drops):+.5f} to {max(drops):+.5f}")
    B, A, y = design(dev)
    coef = fit(A, y)[1][-1]
    print(f"pooled coefficient on s (per unit of ln ratio): {coef:+.4f}")
    rng = np.random.default_rng(SEED)
    null = sorted(np.mean([b - a for b, a, _, _ in lodo(dev, permuted(dev, rng)).values()])
                  for _ in range(PERMUTATIONS))
    p95 = null[int(0.95 * PERMUTATIONS) - 1]
    above = sum(x >= gain for x in null)
    print(f"permuted s: median gain {median(null):+.5f}, 95th pct {p95:+.5f}; {above}/{PERMUTATIONS} >= observed")
    support = gain > 0 and sum(x > 0 for x in per) >= 5 and gain > p95 and coef > 0
    verdict = "SUPPORT" if support else "FAIL" if gain <= 0 or coef <= 0 else "INCONCLUSIVE"
    print(f"verdict: {verdict}")
    for label, kw in (("history measured at the last click", dict(at_end=True)),
                      ("same, and the baseline knows when the recording's marks began", dict(at_end=True, rec_start=True))):
        g = [b - x for b, x, _, _ in lodo(cases(recs, DEV, a.horizon, defaultdict(int), **kw)).values()]
        print(f"sensitivity, {label}: gain {np.mean(g):+.5f}, positive on {sum(x > 0 for x in g)}/{len(g)} dates")
    for flag, label in ((False, "caller's own next coda more than 2 s away"), (True, "caller resumes within 2 s")):
        sub = [c for c in dev if c["own_soon"] == flag]
        yy = [c["y"] for c in sub]
        hi = [c["y"] for c in sub if c["s"] > median(c2["s"] for c2 in sub)]
        print(f"retrospective, {label}: {len(sub)} cases, other starts {sum(yy):.0f}; "
              f"rate above median s {np.mean(hi):.3f} vs all {np.mean(yy):.3f}")
    later_counts = defaultdict(int)
    later = cases(recs, set(LATER), a.horizon, later_counts)
    print(f"\nLater (reused) dates counts: {dict(later_counts)}")
    Bl, Al, yl = design(later)
    pb, pa = fit(B, y)[0], fit(A, y)[0]
    lg = {}
    for t in LATER:
        m = np.array([c["tag"] == t for c in later])
        if m.any():
            lg[t] = (np.mean((pb(Bl[m]) - yl[m]) ** 2), np.mean((pa(Al[m]) - yl[m]) ** 2), int(m.sum()), int(yl[m].sum()))
    report("Frozen development rule on later dates", lg)
    if a.cases:
        print("\nrow,tag,role,nClicks,s,other_starts,own_resumes_2s")
        for c in dev + later:
            print(f"{c['row']},{c['tag']},{c['role']},{c['n']},{c['s']:.4f},{int(c['y'])},{int(c['own_soon'])}")


if __name__ == "__main__":
    main()
