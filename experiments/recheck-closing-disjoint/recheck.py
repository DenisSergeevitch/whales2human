"""Recheck of #2656 (W01 Pacific pairs without reuse) and three break attempts.

Written from the plan text in plan.md; imports no repository code.
Usage: python3 -I recheck.py S02/pacific_coda_data.csv S05/Haifa_annotations.csv
"""
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal
from itertools import accumulate
from statistics import median

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
S05_SHA = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
UNCERTAIN = set(range(21927, 21963)) | {19264}


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def opening_pace(g):
    q = g[:8]
    if len(q) < 8 or min(q) < 0.015 - 1e-8 or max(q[:2]) > 0.23 + 1e-7:
        return None
    big = 1 if q[1] > q[0] else 0
    if q[big] >= 0.1 - 1e-10:
        p = median(q[big + 1:big + 7])
    else:
        p = median(q[:6])
    return p if 0.030 <= p <= 0.060 else None


class Call:
    __slots__ = ("row", "date", "loc", "year", "gaps", "pace", "t")

    def __init__(self, row, date, loc, year, gaps, pace):
        self.row, self.date, self.loc, self.year = row, date, loc, year
        self.gaps, self.pace = gaps, pace
        self.t = next((i for i in range(7, len(gaps)) if gaps[i] >= 0.100), None)


def load_s02(path):
    assert sha(path) == S02_SHA, "S02 checksum differs"
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            g = [float(v or 0) for k, v in r.items() if k.startswith("ICI")]
            while g and g[-1] == 0:
                g.pop()
            if len(g) >= 8 and min(g) <= 0:
                raise SystemExit(f"nonpositive internal gap in row {n}")
            p = opening_pace(g)
            if p is not None:
                out.append(Call(n, r["date"], r["loc"], r["date"][:4], g, p))
    return out


def load_s05(path, withhold):
    assert sha(path) == S05_SHA, "S05 checksum differs"
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            raw = [Decimal(r[f"ICI{i}"]) for i in range(1, 40)]
            while raw and raw[-1] == 0:
                raw.pop()
            start = Decimal(r["TfS"])
            times = {int((x * 10**9).to_integral_value()) for x in accumulate(raw, initial=start)}
            rows.append((n, r["Recording"], raw, times))
    owners = defaultdict(lambda: defaultdict(set))
    for n, rec, _, times in rows:
        for x in times:
            owners[rec][x].add(n)
    out, withheld = [], []
    for n, rec, raw, times in rows:
        g = [round(x * 10**9) / 10**9 for x in raw]
        if len(g) < 8:
            continue
        if opening_pace(g) is None or max(g[:2]) > 0.23 + 1e-10:
            continue
        g = [round(x, 7) for x in g]
        p = opening_pace(g)
        if p is None:
            continue
        if any(len(owners[rec][x]) > 1 for x in times):
            withheld.append(n)
            if withhold:
                continue
        out.append(Call(n, "2023-07-08", "birth", "2023", g, p))
    return out, withheld


def hit_at(c, t):
    return int(len(c.gaps) - t - 1 <= 2)


def candidates(calls, cap=3, tempo=False):
    """Per date: matched forecasts and candidate (forecast, peer, score) pairs."""
    by_date = defaultdict(list)
    for c in calls:
        by_date[c.date].append(c)
    res = {}
    for d, grp in by_date.items():
        fc, edges = [], []
        for c in grp:
            if c.t is None:
                continue
            t = c.t
            el = sum(c.gaps[:t + 1])
            ps = []
            for h in grp:
                if len(h.gaps) < t + 1 or max(h.gaps[7:t + 1]) >= 0.100:
                    continue
                de = abs(sum(h.gaps[:t + 1]) - el)
                dp = abs(h.pace - c.pace)
                if de <= 0.100 and dp <= 0.010:
                    if tempo and abs(h.gaps[t - 1] - c.gaps[t - 1]) > 0.010:
                        continue
                    ps.append((de + 4 * dp, h.row, h))
            if not ps:
                continue
            ps.sort(key=lambda x: (x[0], x[1]))
            near = ps if cap is None else ps[:cap]
            fh = hit_at(c, t)
            fc.append((c, fh, sum(hit_at(h, t) for _, _, h in near) / len(near)))
            for _, _, h in near:
                edges.append((c.row, h.row, fh - hit_at(h, t)))
        if fc:
            res[d] = (fc, edges)
    return res


def solve(edges):
    """Max number of disjoint pairs, then min and max summed score (two-step MILP)."""
    nodes = sorted({u for e in edges for u in e[:2]})
    ix = {u: i for i, u in enumerate(nodes)}
    m = len(edges)
    A = np.zeros((len(nodes), m))
    for j, (a, b, _) in enumerate(edges):
        A[ix[a], j] = 1
        A[ix[b], j] = 1
    s = np.array([e[2] for e in edges], float)
    integ = np.ones(m)
    bnd = Bounds(0, 1)
    con = LinearConstraint(A, 0, 1)
    r = milp(-np.ones(m), constraints=[con], integrality=integ, bounds=bnd)
    assert r.success
    size = int(round(-r.fun))
    fix = LinearConstraint(np.ones((1, m)), size, size)
    lo = milp(s, constraints=[con, fix], integrality=integ, bounds=bnd)
    hi = milp(-s, constraints=[con, fix], integrality=integ, bounds=bnd)
    assert lo.success and hi.success
    return size, int(round(lo.fun)), int(round(-hi.fun))


def solve_weighted(edges):
    """Second calculation: one lexicographic solve per bound with weight 1000."""
    nodes = sorted({u for e in edges for u in e[:2]})
    ix = {u: i for i, u in enumerate(nodes)}
    m = len(edges)
    A = np.zeros((len(nodes), m))
    for j, (a, b, _) in enumerate(edges):
        A[ix[a], j] = A[ix[b], j] = 1
    s = np.array([e[2] for e in edges], float)
    out = []
    for sign in (1, -1):
        r = milp(-1000 * np.ones(m) + sign * s, constraints=[LinearConstraint(A, 0, 1)],
                 integrality=np.ones(m), bounds=Bounds(0, 1))
        x = np.round(r.x)
        out.append((int(x.sum()), int(round(s @ x))))
    assert out[0][0] == out[1][0]
    return out[0][0], out[0][1], out[1][1]


def brute(edges):
    best = [0, None, None]

    def rec(i, used, n, sc):
        if i == len(edges):
            if n > best[0]:
                best[:] = [n, sc, sc]
            elif n == best[0]:
                best[1] = sc if best[1] is None else min(best[1], sc)
                best[2] = sc if best[2] is None else max(best[2], sc)
            return
        if n + (len(edges) - i) < best[0]:
            return
        a, b, s = edges[i]
        if a not in used and b not in used:
            rec(i + 1, used | {a, b}, n + 1, sc + s)
        rec(i + 1, used, n, sc)

    rec(0, frozenset(), 0, 0)
    if best[1] is None:
        best[1] = best[2] = 0
    return tuple(best)


def bound(calls, cap=3, tempo=False, check=False, label="", dates_out=False):
    cand = candidates(calls, cap, tempo)
    nf = sum(len(fc) for fc, _ in cand.values())
    hits = sum(fh for fc, _ in cand.values() for _, fh, _ in fc)
    exp = sum(e for fc, _ in cand.values() for _, _, e in fc)
    P = LO = HI = 0
    per = {}
    for d, (fc, edges) in sorted(cand.items()):
        sz, lo, hi = solve(edges)
        if check:
            assert solve_weighted(edges) == (sz, lo, hi), (d, "weighted")
            if len(edges) <= 22:
                assert brute(edges) == (sz, lo, hi), (d, "brute")
        per[d] = (len(fc), len(edges), sz, lo, hi)
        P, LO, HI = P + sz, LO + lo, HI + hi
    print(f"{label}: matched {hits}/{nf} vs {exp:.2f} on {len(cand)} dates; "
          f"disjoint pairs {P}, extra hits {LO:+d} to {HI:+d}")
    if dates_out:
        for d, v in per.items():
            print(f"    {d}: forecasts {v[0]}, pairs {v[1]}, max set {v[2]}, {v[3]:+d} to {v[4]:+d}")
    return P, LO, HI, per


def main(s02, s05):
    calls = load_s02(s02)
    fc = [c for c in calls if c.t is not None]
    print(f"S02 eligible {len(calls)}, forecasts {len(fc)}, hits "
          f"{sum(hit_at(c, c.t) for c in fc)}, forecast dates {len({c.date for c in fc})}")
    print(f"S02 eligible rows on uncertain dates: {sum(c.row in UNCERTAIN for c in calls)}")
    cand = candidates(calls)
    rows = [r for _, edges in cand.values() for e in edges for r in (e[1],)]
    print(f"S02 candidate pairs {sum(len(e) for _, e in cand.values())}, distinct peers "
          f"{len(set(rows))}, max reuse of one peer {max(rows.count(r) for r in set(rows))}")

    print("\n== R: reproduction of #2656 ==")
    bound(calls, check=True, label="All", dates_out=True)
    gal = [c for c in calls if not (c.loc == "GAL" and c.year == "2013")]
    og = [c for c in calls if not (c.loc == "JPN_Og" and c.year in ("2007", "2008"))]
    both = [c for c in gal if c in set(og)]
    bound(gal, check=True, label="Without GAL 2013")
    bound(og, check=True, label="Without JPN_Og 2007-08")
    bound(both, check=True, label="Without both")
    bound(calls, cap=None, check=True, label="All, every eligible peer")
    bound(both, cap=None, check=True, label="Without both, every eligible peer")
    _, _, _, per = bound(calls, label="(one-date removal base)")
    print("Minimum after removing each matched date: "
          f"{min(sum(v[3] for k, v in per.items() if k != d) for d in per):+d} to "
          f"{max(sum(v[3] for k, v in per.items() if k != d) for d in per):+d}")

    print("\n== B1: recent-tempo rival (gap before trigger within 10 ms) ==")
    b1 = bound(calls, tempo=True, check=True, label="B1 All", dates_out=True)
    bound(both, tempo=True, check=True, label="B1 Without both (not a vote)")
    near = 0
    for c in fc:
        for h in calls:
            if c.t is not None and len(h.gaps) > c.t and h.date == c.date and h is not c:
                if abs(abs(h.gaps[c.t - 1] - c.gaps[c.t - 1]) - 0.010) < 1e-9:
                    near += 1
    print(f"B1 comparisons within 1e-9 s of the 10 ms limit (any peer status): {near}")

    print("\n== B2: leave one location out ==")
    mlocs = sorted({c.loc for fcs, _ in cand.values() for c, _, _ in fcs})
    b2 = {}
    for loc in mlocs:
        b2[loc] = bound([c for c in calls if c.loc != loc], label=f"B2 without loc {loc}")

    print("\n== B3: S05 birth encounter ==")
    birth_all, wh = load_s05(s05, withhold=False)
    fb = [c for c in birth_all if c.t is not None]
    print(f"S05 eligible {len(birth_all)}, forecasts {len(fb)}, hits {sum(hit_at(c, c.t) for c in fb)}; "
          f"eligible rows sharing a time: {len(wh)} {wh}")
    birth, _ = load_s05(s05, withhold=True)
    fb = [c for c in birth if c.t is not None]
    print(f"S05 withheld: eligible {len(birth)}, forecasts {len(fb)}, hits {sum(hit_at(c, c.t) for c in fb)}")
    b3 = bound(birth, label="B3 S05 withheld, nearest three")
    bound(birth_all, label="S05 without withholding (not a vote)")
    bound(birth, tempo=True, label="S05 withheld + B1 rival (not a vote)")
    bound(birth, cap=None, label="S05 withheld, every eligible peer (not a vote)")

    print("\n== Verdict ==")
    breaks = []
    if b1[1] <= 0:
        breaks.append("B1")
    if any(v[1] <= 0 for v in b2.values()):
        breaks.append("B2 (" + ", ".join(k for k, v in b2.items() if v[1] <= 0) + ")")
    if b3[1] <= 0:
        breaks.append("B3")
    print("survives" if not breaks else "qualified: breaks " + "; ".join(breaks))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
