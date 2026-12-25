"""Bound on tempo following: does a whale's next coda move toward the one it just heard?

Frozen plan: experiments/rubato-bound-plan.md. Standard library only.

    python3 -I experiments/rubato_bound.py "$D/S01/sperm-whale-dialogues.csv"
"""
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = {  # development dates only; later dates are spent (experiments/README.md)
    "sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29",
    "sw061": "2015-03-02", "sw078": "2015-03-19", "sw085": "2015-03-26",
    "sw090": "2015-03-31",
}
OWN_WINDOW, CUE_WINDOW, DUP_TOL = 60.0, 10.0, 0.002
KS = [round(0.05 * i, 2) for i in range(1, 11)]


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        sys.exit("input differs from the release in SOURCES.md")
    recs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as s:
        for i, r in enumerate(csv.DictReader(s), start=2):  # i = file line number
            if r["REC"][:5] not in DATES:
                continue
            n = int(r["nClicks"])
            gaps = tuple(float(r[f"ICI{k}"]) for k in range(1, n))
            recs[r["REC"]].append(dict(line=i, rec=r["REC"], date=DATES[r["REC"][:5]], n=n,
                                       role=r["Whale"], t0=float(r["TsTo"]),
                                       dur=float(r["Duration"]), gaps=gaps))
    for v in recs.values():
        v.sort(key=lambda c: (c["t0"], c["line"]))
    return recs


def opportunities(recs):
    out, why, taken = [], Counter(), defaultdict(list)
    for rec in sorted(recs):
        codas = recs[rec]
        for j, t in enumerate(codas):
            if t["n"] < 3 or t["dur"] <= 0:
                why["n<3 or zero duration"] += 1
                continue
            same = [c for c in codas if c["n"] == t["n"] and c["dur"] > 0]
            p = [c for c in same if c["role"] == t["role"] and c is not t
                 and t["t0"] - OWN_WINDOW <= c["t0"] < t["t0"]]
            if not p:
                why["no own previous coda of this length"] += 1
                continue
            p = p[-1]
            h = [c for c in same if c["role"] != t["role"] and c["t0"] > p["t0"]
                 and t["t0"] - CUE_WINDOW <= c["t0"] + c["dur"] <= t["t0"]]
            if not h:
                why["no heard cue"] += 1
                continue
            h = max(h, key=lambda c: c["t0"] + c["dur"])
            t_end = t["t0"] + t["dur"]
            f = [c for c in same if c["role"] == h["role"] and t_end < c["t0"] <= t_end + CUE_WINDOW]
            if not f:
                why["no unheard mirror"] += 1
                continue
            f = f[0]
            dup = any(o["rec"] != rec and len(o["gaps"]) == len(t["gaps"])
                      and all(abs(a - b) < DUP_TOL for a, b in zip(o["gaps"], t["gaps"]))
                      for o in taken[t["date"]])
            if dup:
                why["duplicate view on another tag"] += 1
                continue
            taken[t["date"]].append(t)
            out.append(dict(date=t["date"], rec=rec, n=t["n"], lines=(t["line"], p["line"], h["line"], f["line"]),
                            y=math.log(t["dur"]), p=math.log(p["dur"]),
                            h=math.log(h["dur"]), f=math.log(f["dur"])))
    return out, why


def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[piv][c]) < 1e-12:
            return None
        m[c], m[piv] = m[piv], m[c]
        for r in range(n):
            if r != c:
                k = m[r][c] / m[c][c]
                m[r] = [x - k * y for x, y in zip(m[r], m[c])]
    return [m[i][n] / m[i][i] for i in range(n)]


def ols(xs, ys):
    k = len(xs[0])
    xtx = [[sum(x[i] * x[j] for x in xs) for j in range(k)] for i in range(k)]
    xty = [sum(x[i] * y for x, y in zip(xs, ys)) for i in range(k)]
    return solve(xtx, xty)


def fit(rows, yk="y"):
    xs = [(1.0, r["h"] - r["p"], r["f"] - r["p"]) for r in rows]
    ys = [r[yk] - r["p"] for r in rows]
    b = ols(xs, ys)
    return None if b is None else (b[1], b[2], b[1] - b[2])


def by_date(rows):
    g = defaultdict(list)
    for r in rows:
        g[r["date"]].append(r)
    return g


def boot(rows, yk="y", reps=10000, seed=20261220):
    g = by_date(rows)
    keys = sorted(g)
    rng = random.Random(seed)
    ds, bh = [], []
    for _ in range(reps):
        s = [r for k in (rng.choice(keys) for _ in keys) for r in g[k]]
        b = fit(s, yk)
        if b:
            bh.append(b[0])
            ds.append(b[2])
    ds.sort()
    bh.sort()
    q = lambda v, p: v[min(len(v) - 1, int(p * len(v)))]
    return (q(ds, .025), q(ds, .975)), (q(bh, .025), q(bh, .975))


def lodo(rows, yk="y"):
    g = by_date(rows)
    out = {}
    for d in sorted(g):
        b = fit([r for r in rows if r["date"] != d], yk)
        out[d] = b[2] if b else float("nan")
    return out


def oos(rows, yk="y"):
    g = by_date(rows)
    res = {}
    for d in sorted(g):
        tr = [r for r in rows if r["date"] != d]
        b0 = ols([(1.0, r["p"]) for r in tr], [r[yk] for r in tr])
        b1 = ols([(1.0, r["p"], r["h"]) for r in tr], [r[yk] for r in tr])
        te = g[d]
        m0 = sum((r[yk] - b0[0] - b0[1] * r["p"]) ** 2 for r in te) / len(te)
        m1 = sum((r[yk] - b1[0] - b1[1] * r["p"] - b1[2] * r["h"]) ** 2 for r in te) / len(te)
        res[d] = (len(te), m0, m1)
    return res


def decide(rows, yk="y", reps=10000):
    b = fit(rows, yk)
    ci, ci_h = boot(rows, yk, reps)
    lo = lodo(rows, yk)
    o = oos(rows, yk)
    pos = sum(v > 0 for v in lo.values())
    better = sum(m1 < m0 for _, m0, m1 in o.values())
    ok = ci[0] > 0 and pos >= 5 and better >= 5
    return dict(b=b, ci=ci, ci_h=ci_h, lodo=lo, oos=o, pos=pos, better=better, passed=ok)


def main():
    rows, why = opportunities(load(Path(sys.argv[1])))
    g = by_date(rows)
    print(f"Opportunities: {len(rows)} on {len(g)} dates, {len({r['rec'] for r in rows})} recordings")
    print("  per date: " + ", ".join(f"{d} {len(v)}" for d, v in sorted(g.items())))
    print("  click counts: " + ", ".join(f"{n}:{c}" for n, c in sorted(Counter(r['n'] for r in rows).items())))
    print("Abstentions: " + "; ".join(f"{k} {v}" for k, v in why.most_common()))
    r = decide(rows)
    bh, bf, d = r["b"]
    print(f"\nPRIMARY  b_heard {bh:+.3f}  b_unheard {bf:+.3f}  D {d:+.3f}  "
          f"date-bootstrap 95% D [{r['ci'][0]:+.3f}, {r['ci'][1]:+.3f}]  b_heard [{r['ci_h'][0]:+.3f}, {r['ci_h'][1]:+.3f}]")
    print("Leave-one-date-out D: " + ", ".join(f"{k} {v:+.3f}" for k, v in r["lodo"].items()) + f"  ({r['pos']}/{len(r['lodo'])} positive)")
    print("Out-of-sample MSE own-only vs own+heard (x1000):")
    for k, (n, m0, m1) in r["oos"].items():
        print(f"  {k} n={n:3d}  {1000*m0:7.3f}  {1000*m1:7.3f}  {'better' if m1 < m0 else 'worse'}")
    print(f"  improved on {r['better']}/{len(r['oos'])} dates")
    # influence: drop rows with largest effect on D
    base = d
    infl = sorted(((abs(fit([x for x in rows if x is not q])[2] - base), q) for q in rows),
                  key=lambda t: -t[0])[:3]
    rest = [x for x in rows if all(x is not q for _, q in infl)]
    print("Most influential rows (target,own,heard,mirror file lines): " + "; ".join(str(q["lines"]) for _, q in infl)
          + f"  D without them {fit(rest)[2]:+.3f}")
    verdict = ("FOLLOWING SUPPORTED" if r["passed"] else
               "NO DETECTABLE FOLLOWING" if r["ci"][0] <= 0 <= r["ci"][1] else "NOT SUPPORTED (criteria unmet)")
    # sensitivity
    print("\nSensitivity: inject y' = y + k(h - y), rerun the frozen decision (2,000 resamples each)")
    thr = None
    for k in KS:
        for x in rows:
            x["yk"] = x["y"] + k * (x["h"] - x["y"])
        s = decide(rows, "yk", 2000)
        print(f"  k={k:.2f}  D {s['b'][2]:+.3f} [{s['ci'][0]:+.3f}, {s['ci'][1]:+.3f}]  lodo+ {s['pos']}/{len(s['lodo'])}  oos {s['better']}/{len(s['oos'])}  {'PASS' if s['passed'] else 'fail'}")
        if s["passed"] and thr is None:
            thr = k
    print("Sign check: inject toward the unheard mirror, y' = y + k(f - y)")
    for k in (0.2, 0.4):
        for x in rows:
            x["yk"] = x["y"] + k * (x["f"] - x["y"])
        print(f"  k={k:.2f}  D {fit(rows, 'yk')[2]:+.3f}")
    print(f"\nDetection threshold: k = {thr}")
    if thr is None or thr > 0.5:
        verdict = "INCONCLUSIVE (test cannot see k <= 0.5)"
    print(f"VERDICT: {verdict}. Upper 95% bound on D: {r['ci'][1]:+.3f}")


if __name__ == "__main__":
    main()
