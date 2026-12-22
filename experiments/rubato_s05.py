"""Bound on tempo following: does a whale's next coda move toward the one it just heard?

Run on the 2023 birth encounter (S05), planned as a replication. Its voices (SegmentWhale) are overlap lanes rebuilt from
timing, not caller identity, so the result is a descriptive check on annotation lanes. Frozen plan: experiments/rubato-s05-plan.md. Standard library only.

    python3 -I experiments/rubato_bound.py "$D/S05/Haifa_annotations.csv"
"""
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

SHA = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
GAPCOLS = [f"ICI{i}" for i in range(1, 40)] + [f"Var{i}" for i in range(44, 53)]
OWN_WINDOW, CUE_WINDOW, DUP_TOL = 60.0, 10.0, 0.002
KS = [round(0.05 * i, 2) for i in range(1, 11)]
LOAD_WHY = Counter()


def num(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return 0.0
    return 0.0 if math.isnan(x) else x


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        sys.exit("input differs from the release in SOURCES.md")
    recs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as s:
        for i, r in enumerate(csv.DictReader(s), start=2):  # i = file line number
            v = [num(r.get(c)) for c in GAPCOLS]
            k = 0
            while k < len(v) and v[k] > 0:
                k += 1
            if any(x > 0 for x in v[k:]):
                LOAD_WHY["positive gap after a zero"] += 1
                continue
            gaps = tuple(v[:k])
            rec = r["Recording"]
            # "date" is the cluster key; here one segment of the 8 July 2023 encounter.
            # SegmentWhale is an overlap lane rebuilt from timing (1 + the largest label still sounding), not caller
            # identity: "role" here means lane, so this run is a descriptive check on lanes (see rubato-following.md).
            recs[rec].append(dict(line=i, rec=rec, date=rec, n=k + 1, role=r["SegmentWhale"],
                                  t0=float(r["TfS"]), dur=sum(gaps), gaps=gaps))
    for rec, v in recs.items():
        drop = set()
        for a in range(len(v)):
            for b in range(a + 1, len(v)):
                x, y = v[a], v[b]
                if (x["role"] != y["role"] and abs(x["t0"] - y["t0"]) < DUP_TOL and len(x["gaps"]) == len(y["gaps"])
                        and all(abs(p - q) < DUP_TOL for p, q in zip(x["gaps"], y["gaps"]))):
                    drop |= {a, b}
        LOAD_WHY["double assignment (both rows dropped)"] += len(drop)
        recs[rec] = sorted((c for j, c in enumerate(v) if j not in drop), key=lambda c: (c["t0"], c["line"]))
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
                      for o in taken["encounter"])
            if dup:
                why["duplicate view on another tag"] += 1
                continue
            taken["encounter"].append(t)
            out.append(dict(date=t["date"], rec=rec, n=t["n"], role=t["role"], lines=(t["line"], p["line"], h["line"], f["line"]),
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
    K = len(lo)
    m = sum(1 for n, _, _ in o.values() if n >= 5)
    if m >= 5:
        better = sum(m1 < m0 for n, m0, m1 in o.values() if n >= 5)
        oos_ok = better >= math.ceil(0.7 * m)
    else:
        tot = sum(n for n, _, _ in o.values())
        oos_ok = sum(n * m1 for n, _, m1 in o.values()) / tot < sum(n * m0 for n, m0, _ in o.values()) / tot
    ok = ci[0] > 0 and pos >= math.ceil(0.7 * K) and oos_ok
    return dict(b=b, ci=ci, ci_h=ci_h, lodo=lo, oos=o, pos=pos, better=better, m=m, passed=ok)


def main():
    rows, why = opportunities(load(Path(sys.argv[1])))
    print("Load exclusions: " + ("; ".join(f"{k} {v}" for k, v in LOAD_WHY.items()) or "none"))
    g = by_date(rows)
    print(f"Opportunities: {len(rows)} on {len(g)} recordings (clusters), {len({r['rec'] for r in rows})} recordings")
    print("  per recording: " + ", ".join(f"{d} {len(v)}" for d, v in sorted(g.items())))
    print("  click counts: " + ", ".join(f"{n}:{c}" for n, c in sorted(Counter(r['n'] for r in rows).items())))
    print("Abstentions: " + "; ".join(f"{k} {v}" for k, v in why.most_common()))
    r = decide(rows)
    bh, bf, d = r["b"]
    print(f"\nPRIMARY  b_heard {bh:+.3f}  b_unheard {bf:+.3f}  D {d:+.3f}  "
          f"recording-bootstrap 95% D [{r['ci'][0]:+.3f}, {r['ci'][1]:+.3f}]  b_heard [{r['ci_h'][0]:+.3f}, {r['ci_h'][1]:+.3f}]")
    print("Leave-one-recording-out D: " + ", ".join(f"{k} {v:+.3f}" for k, v in r["lodo"].items()) + f"  ({r['pos']}/{len(r['lodo'])} positive)")
    print("Out-of-sample MSE own-only vs own+heard (x1000):")
    for k, (n, m0, m1) in r["oos"].items():
        print(f"  {k} n={n:3d}  {1000*m0:7.3f}  {1000*m1:7.3f}  {'better' if m1 < m0 else 'worse'}")
    print(f"  improved on {r['better']}/{len(r['oos'])} recordings ({r['m']} with >=5 targets)")
    # influence: drop rows with largest effect on D
    base = d
    infl = sorted(((abs(fit([x for x in rows if x is not q])[2] - base), q) for q in rows),
                  key=lambda t: -t[0])[:3]
    rest = [x for x in rows if all(x is not q for _, q in infl)]
    print("Most influential rows (target,own,heard,mirror file lines): " + "; ".join(str(q["lines"]) for _, q in infl)
          + f"  D without them {fit(rest)[2]:+.3f}")
    verdict = ("FOLLOWING REPLICATED" if r["passed"] else
               "NO DETECTABLE FOLLOWING" if r["ci"][0] <= 0 <= r["ci"][1] else
               "MIRROR WINS" if r["ci"][1] < 0 else "NOT SUPPORTED (criteria unmet)")
    big = max(len(v) for v in g.values())
    gate = len(rows) < 60 or len(g) < 6 or big > len(rows) / 2
    v1 = [x for x in rows if x["role"] == "1"]
    v2 = [x for x in rows if x["role"] != "1"]
    for name, part in (("target voice 1", v1), ("target voice not 1", v2)):
        b = fit(part) if len(part) >= 10 else None
        print(f"Secondary ({name}): n={len(part)}  " + (f"b_heard {b[0]:+.3f}  b_unheard {b[1]:+.3f}  D {b[2]:+.3f}" if b else "too few rows"))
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
    if gate:
        verdict = f"INCONCLUSIVE (size gate: {len(rows)} targets, {len(g)} recordings, largest {big})"
    print(f"VERDICT: {verdict}. Upper 95% bound on D: {r['ci'][1]:+.3f}")


if __name__ == "__main__":
    main()
