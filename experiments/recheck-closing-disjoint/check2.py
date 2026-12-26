"""Post hoc after review: second, separately structured recount of R, B1, B2, B3.

Builds candidate pairs with its own loader and peer search (first-crossing
index, heapq), solves each date by exhaustive search when small and otherwise
by a single weighted integer program. Also: B2 with the B1 rival, B2 without
both field efforts, and a count of same-date near-duplicate codas in S02.
Usage: python3 -I check2.py S02/pacific_coda_data.csv S05/Haifa_annotations.csv
"""
import csv
import heapq
import sys
from collections import defaultdict
from decimal import Decimal

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def pace_of(g):
    if len(g) < 8 or any(x < 0.015 - 1e-8 for x in g[:8]) or g[0] > 0.23 + 1e-7 or g[1] > 0.23 + 1e-7:
        return None
    j = 0 if g[0] >= g[1] else 1
    six = sorted(g[j + 1:j + 7] if g[j] >= 0.1 - 1e-10 else g[0:6])
    p = (six[2] + six[3]) / 2
    return p if 0.030 <= p <= 0.060 else None


def first_cross(g):
    for i in range(7, len(g)):
        if g[i] >= 0.100:
            return i
    return len(g) + 99


def s02(path):
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        ici = [i for i, h in enumerate(head) if h.startswith("ICI")]
        di, li = head.index("date"), head.index("loc")
        for n, r in enumerate(rd, 2):
            g = [float(r[i]) if r[i] else 0.0 for i in ici]
            while g and g[-1] == 0.0:
                g.pop()
            p = pace_of(g)
            if p is not None:
                out.append(dict(row=n, date=r[di], loc=r[li], yr=r[di][:4], g=g, p=p))
    return out


def s05(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    seen = defaultdict(int)
    parsed = []
    for n, r in enumerate(rows, 2):
        d = [Decimal(r["ICI%d" % i]) for i in range(1, 40)]
        while d and d[-1] == 0:
            d.pop()
        t, ts = Decimal(r["TfS"]), []
        ts.append(t)
        for x in d:
            t += x
            ts.append(t)
        key = {(r["Recording"], int((x * 10**9).to_integral_value())) for x in ts}
        for k in key:
            seen[k] += 1
        parsed.append((n, d, key))
    out = []
    for n, d, key in parsed:
        g = [int((x * 10**9).to_integral_value()) / 10**9 for x in d]
        if pace_of(g) is None or max(g[:2]) > 0.23 + 1e-10:
            continue
        g = [round(x, 7) for x in g]
        p = pace_of(g)
        if p is None or any(seen[k] > 1 for k in key):
            continue
        out.append(dict(row=n, date="birth", loc="birth", yr="2023", g=g, p=p))
    return out


def pairs(calls, tempo=None):
    by = defaultdict(list)
    for c in calls:
        c["fc"] = first_cross(c["g"])
        c["cum"] = np.cumsum(c["g"])
        by[c["date"]].append(c)
    res = {}
    for d, grp in by.items():
        E, F = [], []
        for c in grp:
            t = c["fc"]
            if t > len(c["g"]):
                continue
            el = float(sum(c["g"][:t + 1]))
            cand = []
            for h in grp:
                if h["fc"] <= t or len(h["g"]) < t + 1:
                    continue
                de = abs(float(sum(h["g"][:t + 1])) - el)
                dp = abs(h["p"] - c["p"])
                if de > 0.100 or dp > 0.010:
                    continue
                if tempo is not None and abs(h["g"][t - 1] - c["g"][t - 1]) > tempo:
                    continue
                cand.append((de + 4 * dp, h["row"], h))
            near = heapq.nsmallest(3, cand, key=lambda x: (x[0], x[1]))
            if not near:
                continue
            fh = len(c["g"]) - t <= 3
            ph = [len(h["g"]) - t <= 3 for _, _, h in near]
            F.append((fh, sum(ph) / len(ph)))
            E += [(c["row"], h["row"], int(fh) - int(x)) for (_, _, h), x in zip(near, ph)]
        if F:
            res[d] = (F, E)
    return res


def exhaustive(E):
    best = {}

    def go(i, used, n, s):
        if i == len(E):
            lo, hi = best.get(n, (s, s))
            best[n] = (min(lo, s), max(hi, s))
            return
        a, b, sc = E[i]
        if a not in used and b not in used:
            go(i + 1, used | {a, b}, n + 1, s + sc)
        go(i + 1, used, n, s)

    go(0, frozenset(), 0, 0)
    n = max(best)
    return n, best[n][0], best[n][1]


def weighted(E):
    nodes = {u: i for i, u in enumerate(sorted({x for e in E for x in e[:2]}))}
    A = np.zeros((len(nodes), len(E)))
    for j, (a, b, _) in enumerate(E):
        A[nodes[a], j] = A[nodes[b], j] = 1
    s = np.array([e[2] for e in E], float)
    r = []
    for sg in (1, -1):
        x = milp(-1000 + sg * s, constraints=[LinearConstraint(A, 0, 1)],
                 integrality=np.ones(len(E)), bounds=Bounds(0, 1)).x.round()
        r.append((int(x.sum()), int(s @ x)))
    return r[0][0], r[0][1], r[1][1]


def total(calls, label, tempo=None):
    res = pairs(calls, tempo)
    n = lo = hi = 0
    for d, (F, E) in res.items():
        a = exhaustive(E) if len(E) <= 18 else weighted(E)
        n, lo, hi = n + a[0], lo + a[1], hi + a[2]
    nf = sum(len(F) for F, _ in res.values())
    h = sum(f for F, _ in res.values() for f, _ in F)
    ex = sum(e for F, _ in res.values() for _, e in F)
    print(f"{label}: {h}/{nf} vs {ex:.2f}, {len(res)} dates, pairs {n}, {lo:+d} to {hi:+d}")


def main(p2, p5):
    c = s02(p2)
    print(f"S02 eligible {len(c)}")
    both = [x for x in c if not ((x["loc"] == "GAL" and x["yr"] == "2013") or
                                 (x["loc"] == "JPN_Og" and x["yr"] in ("2007", "2008")))]
    total(c, "R all")
    total(both, "R without both")
    total(c, "B1 all", tempo=0.010)
    total(both, "B1 without both", tempo=0.010)
    locs = sorted({x["loc"] for x in c})
    for L in locs:
        sub = [x for x in c if x["loc"] != L]
        if pairs(sub) != pairs(c):
            total(sub, f"B2 without {L}")
            total(sub, f"B2+B1 without {L}", tempo=0.010)
    b = s05(p5)
    print(f"S05 eligible after withholding {len(b)}")
    total(b, "B3 S05 withheld")
    total(b, "B3+B1 S05 withheld", tempo=0.010)
    dup = 0
    by = defaultdict(list)
    for x in c:
        by[x["date"]].append(x)
    for grp in by.values():
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                a, bb = grp[i]["g"], grp[j]["g"]
                if len(a) == len(bb) and max(abs(u - v) for u, v in zip(a, bb)) < 0.002:
                    dup += 1
    print(f"S02 same-date eligible pairs with equal length and all gaps within 2 ms: {dup}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
